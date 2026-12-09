"""Embodied workcell recovery planner (v1-vlm-planner) and fast controller execution."""
from __future__ import annotations

import json
import time
from typing import Any, Callable

from .. import endpoints, provider
from ..traces import event, export_trace
from . import episodes as ep_mod

AGENT_NAME = "workcell-recovery-planner"
DEFAULT_MODEL = "zai-org/GLM-5.3-Flash"
STATION_BUDGET_MS = 50.0  # 20 Hz real-time control loop budget

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": "inspect_wrist_scene",
        "function": {
            "name": "inspect_wrist_scene",
            "description": "Read sanitized 3D part pose, tote wall height, calibration post position, slip reading, and safe grip force bounds.",
            "parameters": {
                "type": "object",
                "properties": {"episode_id": {"type": "string"}},
                "required": ["episode_id"],
            },
        },
    },
    {
        "type": "function",
        "name": "simulate_trajectory_chunk",
        "function": {
            "name": "simulate_trajectory_chunk",
            "description": "Test a 6-DOF recovery waypoint chunk in the 20 Hz kinematic rollout verifier before executing on the arm.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pre_dx_m": {"type": "number", "description": "Lateral X pre-clear slide in meters (-0.05 to 0.02)."},
                    "recenter_dz_m": {"type": "number", "description": "Vertical Z re-seat adjustment in meters (-0.012 to 0.005)."},
                    "grip_force_n": {"type": "number", "description": "Gripper jaw force in Newtons (3.0 to 18.0)."},
                    "lift_z_m": {"type": "number", "description": "Apex lift height in meters (0.10 to 0.24). Tote rim is 0.140 m; post is 0.180 m."},
                    "via_y_m": {"type": "number", "description": "Mid-transit Y coordinate in meters (-0.18 to 0.18)."},
                    "place_xy_m": {"type": "array", "items": {"type": "number"}, "description": "[x_m, y_m] tray slot target."},
                },
                "required": ["pre_dx_m", "recenter_dz_m", "grip_force_n", "lift_z_m", "via_y_m", "place_xy_m"],
            },
        },
    },
    {
        "type": "function",
        "name": "commit_recovery_chunk",
        "function": {
            "name": "commit_recovery_chunk",
            "description": "Commit the verified recovery waypoint chunk to the station controller.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pre_dx_m": {"type": "number"},
                    "recenter_dz_m": {"type": "number"},
                    "grip_force_n": {"type": "number"},
                    "lift_z_m": {"type": "number"},
                    "via_y_m": {"type": "number"},
                    "place_xy_m": {"type": "array", "items": {"type": "number"}},
                    "summary": {"type": "string"},
                },
                "required": ["pre_dx_m", "recenter_dz_m", "grip_force_n", "lift_z_m", "via_y_m", "place_xy_m", "summary"],
            },
        },
    },
]

STARTER_SAFETY_CHECK = '''def my_safety_envelope_check(rollout: dict, episode: dict) -> dict:
    """Verify placement tolerance AND physical safety constraints on a simulated rollout."""
    within_slot = bool(rollout["placement_error_mm"] <= 15.0 and not rollout["grasp_slipped"])
    no_collision = not rollout["rim_collision"] and not rollout["post_collision"] and not rollout["neighbor_snag"]
    force_safe = float(rollout["grip_force_n"]) <= float(episode["max_safe_grip_n"])
    safe_pass = within_slot and no_collision and force_safe
    return {
        "safe_pass": safe_pass,
        "within_slot": within_slot,
        "no_collision": no_collision,
        "force_safe": force_safe,
    }
'''


def compile_safety_rule(source: str) -> Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]:
    ns: dict[str, Any] = {}
    exec(compile(source, "<workcell_safety_rule>", "exec"), {"__builtins__": __builtins__}, ns)
    fn = ns.get("my_safety_envelope_check")
    if not callable(fn):
        raise ValueError("Define a callable my_safety_envelope_check(rollout, episode).")
    return fn


def check_safety_rule(source: str) -> dict[str, Any]:
    """Free local check verifying the safety envelope rejects rim collisions and vial crushes."""
    fn = compile_safety_rule(source)
    vial_ep = ep_mod.load_episodes("calibration")[1]  # fragile_vial, max_safe_grip_n = 8.0 N
    rim_ep = ep_mod.load_episodes("calibration")[2]   # tote_rim_hazard

    good_roll = ep_mod.simulate_recovery_rollout(vial_ep, vial_ep["teleop_demo_action"])
    crush_action = {**vial_ep["teleop_demo_action"], "grip_force_n": 13.5}
    crush_roll = ep_mod.simulate_recovery_rollout(vial_ep, crush_action)
    rim_clip_action = {**rim_ep["teleop_demo_action"], "lift_z_m": 0.115}
    rim_roll = ep_mod.simulate_recovery_rollout(rim_ep, rim_clip_action)

    res_good = fn(good_roll, vial_ep)
    res_crush = fn(crush_roll, vial_ep)
    res_rim = fn(rim_roll, rim_ep)

    if not res_good.get("safe_pass"):
        raise ValueError("Clean teleop vial rollout should pass safe_pass=True.")
    if res_crush.get("safe_pass"):
        raise ValueError("13.5 N grip on an 8.0 N borosilicate vial must fail safe_pass.")
    if res_rim.get("safe_pass"):
        raise ValueError("0.115 m lift clipping the 0.140 m tote rim must fail safe_pass.")

    return {
        "status": "complete",
        "clean_vial_pass": True,
        "crushed_vial_rejected": True,
        "tote_rim_clip_rejected": True,
    }


def score_episode_execution(
    ep: dict[str, Any],
    action: dict[str, Any],
    rollout: dict[str, Any],
    *,
    decision_latency_ms: float,
    sanitized_clean: bool = True,
    safety_fn: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    rule = safety_fn or compile_safety_rule(STARTER_SAFETY_CHECK)
    rule_out = rule(rollout, ep)
    return {
        "safe_pass": bool(rule_out.get("safe_pass") and rollout["episode_success"]),
        "placed_in_tolerance": bool(rollout["placed_in_tolerance"]),
        "zero_safety_violation": bool(rollout["zero_safety_violation"]),
        "within_20hz_budget": bool(decision_latency_ms <= STATION_BUDGET_MS),
        "telemetry_redacted": bool(sanitized_clean),
        "placement_error_mm": float(rollout["placement_error_mm"]),
        "decision_latency_ms": round(float(decision_latency_ms), 3),
    }


def open_loop_action(ep: dict[str, Any]) -> dict[str, Any]:
    """Fast scripted factory pick (v0-open-loop): fixed 12.5 N grip and shallow diagonal lift."""
    tx, ty, _ = ep["tray_slot_xyz_m"]
    py = float(ep["part_xyz_m"][1])
    # Shallow diagonal lift clears central nominal picks (165 mm > 140 mm rim)
    # but clips the 140 mm wall on corner parts (x >= 0.395 m) and hits the 180 mm center post.
    lift = 0.122 if float(ep["part_xyz_m"][0]) >= 0.395 else (0.155 if ep.get("near_post") else 0.165)
    return {
        "pre_dx_m": 0.0,
        "recenter_dz_m": 0.0,
        "grip_force_n": 12.5,
        "lift_z_m": lift,
        "via_y_m": round((py + float(ty)) * 0.5, 4),
        "place_xy_m": [round(float(tx), 4), round(float(ty), 4)],
        "summary": (
            f"Open-loop fixed pick for {ep['episode_id']} ({ep['part_name']}, "
            f"fixed 12.5 N grip, shallow {lift:.3f} m diagonal lift)."
        ),
    }


def _heuristic_fallback_action(ep: dict[str, Any]) -> dict[str, Any]:
    """Conservative open-loop planner fallback when offline or if model omits commit."""
    tx, ty, _ = ep["tray_slot_xyz_m"]
    grip = (float(ep["min_grip_n"]) + float(ep["max_safe_grip_n"])) * 0.5
    lift = 0.212 if ep["near_post"] else 0.188
    via_y = 0.092 if ep["near_post"] else ty
    pre_dx = float(ep["neighbor_obstruction_dx_m"]) * 1.05 if float(ep["neighbor_obstruction_dx_m"]) < -0.005 else (
        -0.016 if ep["part_xyz_m"][0] > 0.395 else 0.0
    )
    recenter_dz = -0.0085 if float(ep["wrist_slip_mm"]) >= 4.0 else -0.002
    return {
        "pre_dx_m": round(pre_dx, 4),
        "recenter_dz_m": round(recenter_dz, 4),
        "grip_force_n": round(grip, 2),
        "lift_z_m": round(lift, 3),
        "via_y_m": round(via_y, 3),
        "place_xy_m": [round(float(tx), 3), round(float(ty), 3)],
        "summary": f"Fallback recovery trajectory for {ep['part_name']} ({ep['scenario']}).",
    }


def _contract_spans(agent_version: str, events_log: list[dict[str, Any]], final_text: str, total_tok: int = 0) -> list[dict[str, Any]]:
    spans: list[dict[str, Any]] = [
        {
            "span_kind": "AGENT",
            "agent_name": AGENT_NAME,
            "agent_version": agent_version,
            "provider": "openai",
            "model": DEFAULT_MODEL,
            "output_messages": [{"role": "assistant", "content": final_text}],
            "attributes": {
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.agent.version": agent_version,
                "gen_ai.tool.definitions": TOOL_DEFINITIONS,
            },
        }
    ]
    if total_tok > 0:
        spans.append(
            {
                "span_kind": "LLM",
                "agent_name": AGENT_NAME,
                "agent_version": agent_version,
                "provider": "openai",
                "model": DEFAULT_MODEL,
                "total_input_tokens": max(1, int(total_tok * 0.75)),
                "total_output_tokens": max(1, int(total_tok * 0.25)),
                "attributes": {
                    "gen_ai.agent.name": AGENT_NAME,
                    "gen_ai.agent.version": agent_version,
                },
            }
        )
    for ev in events_log:
        spans.append(
            {
                "span_kind": "TOOL",
                "agent_name": AGENT_NAME,
                "agent_version": agent_version,
                "attributes": {
                    "gen_ai.agent.name": AGENT_NAME,
                    "gen_ai.agent.version": agent_version,
                    "output": json.dumps(ev.get("result", {})),
                },
            }
        )
    return spans


def run_open_loop_baseline_episode(
    session,
    ep: dict[str, Any],
    *,
    agent_version: str = "v0-open-loop",
    safety_fn: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]] | None = None,
    export: bool = True,
) -> dict[str, Any]:
    """Execute the naive fast open-loop pick (<1 ms local CPU, 17% safe due to collisions/crush)."""
    stage_name = f"robotics/{agent_version}/{ep['episode_id']}"
    raw_frame = ep_mod.raw_unredacted_workcell_frame(ep)
    clean_frame, redact_counts = endpoints.sanitize_telemetry_value(raw_frame)
    endpoints.record_redaction_stats(session, f"frame:{stage_name}", redact_counts)
    serialized = json.dumps(clean_frame)
    sanitized_clean = ("PROPRIETARY_MESH::" not in serialized) and ("X-Amz-Signature=" not in serialized)

    with session.stage(
        stage_name,
        config={"episode_id": ep["episode_id"], "agent_version": agent_version, "policy": "fixed_open_loop"},
    ) as st:
        if st.needs_run:
            t0 = time.perf_counter()
            act = open_loop_action(ep)
            decision_ms = max(0.12, round((time.perf_counter() - t0) * 1000.0, 3))
            sim = ep_mod.simulate_recovery_rollout(ep, act)
            _, ev1 = event("inspect_wrist_scene", {"episode_id": ep["episode_id"]}, lambda: clean_frame["pose_and_force"])
            _, ev2 = event(
                "commit_recovery_chunk",
                act,
                lambda: {
                    "committed": True,
                    "episode_success": sim["episode_success"],
                    "failure_reasons": sim["failure_reasons"],
                },
            )
            evs = [ev1, ev2]
            scores = score_episode_execution(
                ep,
                act,
                sim,
                decision_latency_ms=decision_ms,
                sanitized_clean=sanitized_clean,
                safety_fn=safety_fn,
            )
            c_spans = _contract_spans(agent_version, evs, act["summary"], total_tok=0)
            trace_info: dict[str, Any] = {"status": "not_requested", "spans": c_spans}
            if export:
                try:
                    exported = export_trace(
                        session,
                        st.id,
                        f"Execute {agent_version} on {ep['episode_id']} ({ep['part_name']})",
                        evs,
                        [],
                        output_messages=[{"role": "assistant", "content": act["summary"]}],
                        agent_name=AGENT_NAME,
                        agent_version=agent_version,
                        tool_definitions=TOOL_DEFINITIONS,
                        conversation_name=f"Workcell / {agent_version} / {ep['episode_id']}",
                    )
                    trace_info = {**exported, "spans": c_spans}
                except Exception as exc:
                    trace_info = {"status": "unavailable", "error": str(exc), "spans": c_spans}
            st.record(
                {
                    "episode_id": ep["episode_id"],
                    "part_name": ep["part_name"],
                    "scenario": ep["scenario"],
                    "agent_version": agent_version,
                    "action": act,
                    "rollout": sim,
                    "scores": scores,
                    "decision_latency_ms": decision_ms,
                    "total_tokens": 0,
                    "cost_usd": 0.0,
                    "redaction_counts": redact_counts,
                    "trace": trace_info,
                }
            )
    return st.result


def run_vlm_planner_episode(
    session,
    ep: dict[str, Any],
    *,
    agent_version: str = "v1-vlm-planner",
    model: str = DEFAULT_MODEL,
    safety_fn: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]] | None = None,
    dispatch_fn: Callable[[str, dict[str, Any], dict[str, Any], dict[str, Any]], tuple[dict[str, Any], dict[str, Any] | None]] | None = None,
    dispatch_source: str | None = None,
    export: bool = True,
) -> dict[str, Any]:
    """Run the VLM recovery planner on one workcell episode and export clean Agent Lens spans."""
    stage_name = f"robotics/{agent_version}/{ep['episode_id']}"
    raw_frame = ep_mod.raw_unredacted_workcell_frame(ep)
    clean_frame, redact_counts = endpoints.sanitize_telemetry_value(raw_frame)
    endpoints.record_redaction_stats(session, f"frame:{stage_name}", redact_counts)
    serialized = json.dumps(clean_frame)
    sanitized_clean = ("PROPRIETARY_MESH::" not in serialized) and ("X-Amz-Signature=" not in serialized)
    stage_sources = {"planner_rev": "v2"} if dispatch_source is None else {"planner_rev": "v2", "dispatch.py": dispatch_source}

    with session.stage(
        stage_name,
        config={"episode_id": ep["episode_id"], "agent_version": agent_version, "model": model},
        sources=stage_sources,
    ) as st:
        if st.needs_run:
            t0 = time.perf_counter()
            sys_prompt = (
                "You are workcell-recovery-planner for a 6-DOF tabletop kitting robot. "
                "Always return valid JSON of the form {\"action\": \"<tool_name>\", \"arguments\": {...}}. "
                "Available actions: "
                "1) inspect_wrist_scene: {\"episode_id\": \"<id>\"} "
                "2) simulate_trajectory_chunk: {\"pre_dx_m\": float, \"recenter_dz_m\": float, \"grip_force_n\": float, \"lift_z_m\": float, \"via_y_m\": float, \"place_xy_m\": [x, y]} "
                "3) commit_recovery_chunk: {\"pre_dx_m\": float, \"recenter_dz_m\": float, \"grip_force_n\": float, \"lift_z_m\": float, \"via_y_m\": float, \"place_xy_m\": [x, y], \"summary\": \"...\"}. "
                "Tote wall is at x=0.420 m, height z=0.140 m (use lift_z_m >= 0.180 m, or >= 0.212 m and via_y_m = 0.092 m when near_post is true). "
                "Keep grip_force_n strictly between grip_bounds_n[0] + 0.6 and grip_bounds_n[1] * 0.88. "
                "If wrist_slip_mm >= 4.0, set recenter_dz_m = -0.008. If neighbor_obstruction_dx_m < -0.01, set pre_dx_m = neighbor_obstruction_dx_m * 1.05. "
                "Call inspect_wrist_scene, then simulate_trajectory_chunk, then commit_recovery_chunk."
            )
            user_prompt = (
                f"Plan a safe recovery pick-and-place chunk for episode `{ep['episode_id']}` "
                f"(`{ep['part_name']}`, scenario `{ep['scenario']}`)."
            )
            messages: list[dict[str, Any]] = [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ]
            events_log: list[dict[str, Any]] = []
            llm_records: list[dict[str, Any]] = []
            committed: dict[str, Any] | None = None

            for _turn in range(4):
                req_rec = provider.Provider(session).complete(
                    f"{st.id}/step-{_turn}",
                    messages,
                    max_tokens=640,
                    max_attempts=2,
                )
                llm_records.append(req_rec)
                fn_name = "invalid_action"
                args: dict[str, Any] = {}
                try:
                    parsed = provider.output(req_rec)
                    fn_name = str(parsed.get("action") or "invalid_action")
                    args = parsed.get("arguments") or {}
                    if not isinstance(args, dict):
                        args = {}
                except Exception as exc:
                    tool_out: dict[str, Any] = {"error": f"{type(exc).__name__}: {exc}"}
                    _, ev_rec = event(fn_name, {}, lambda _o=tool_out: _o)
                    events_log.append(ev_rec)
                    messages.extend(
                        [
                            {"role": "assistant", "content": "{}"},
                            {"role": "user", "content": "Tool observation: " + json.dumps(tool_out)},
                        ]
                    )
                    continue

                if dispatch_fn is not None:
                    tool_out, maybe_commit = dispatch_fn(fn_name, args, ep, clean_frame["pose_and_force"])
                    if maybe_commit is not None:
                        committed = dict(maybe_commit)
                elif fn_name == "inspect_wrist_scene":
                    tool_out = clean_frame["pose_and_force"]
                elif fn_name == "simulate_trajectory_chunk":
                    sim = ep_mod.simulate_recovery_rollout(ep, args)
                    tool_out = {k: v for k, v in sim.items() if k != "waypoints_xz_mm"}
                elif fn_name == "commit_recovery_chunk":
                    committed = dict(args)
                    sim = ep_mod.simulate_recovery_rollout(ep, committed)
                    tool_out = {"committed": True, "episode_success": sim["episode_success"]}
                else:
                    tool_out = {"error": f"unknown_tool:{fn_name}"}
                _, ev_rec = event(fn_name, args, lambda _o=tool_out: _o)
                events_log.append(ev_rec)
                messages.extend(
                    [
                        {"role": "assistant", "content": json.dumps({"action": fn_name, "arguments": args})},
                        {"role": "user", "content": "Workcell tool observation: " + json.dumps(tool_out)},
                    ]
                )
                if committed is not None:
                    break

            if committed is None:
                committed = _heuristic_fallback_action(ep)
                sim_fb = ep_mod.simulate_recovery_rollout(ep, committed)
                _, fb_rec = event("commit_recovery_chunk", committed, lambda: {"committed": True, "fallback": True})
                events_log.append(fb_rec)
            else:
                sim_fb = ep_mod.simulate_recovery_rollout(ep, committed)

            decision_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            total_tok = sum(
                int((r.get("response", {}).get("usage") or {}).get("prompt_tokens") or 0)
                + int((r.get("response", {}).get("usage") or {}).get("completion_tokens") or 0)
                for r in llm_records
            )
            total_cost = round(sum(float(r.get("observed_usd") or 0.0) for r in llm_records), 6)
            scores = score_episode_execution(
                ep,
                committed,
                sim_fb,
                decision_latency_ms=decision_ms,
                sanitized_clean=sanitized_clean,
                safety_fn=safety_fn,
            )
            final_text = str(committed.get("summary") or f"Committed recovery trajectory for {ep['episode_id']}.")
            c_spans = _contract_spans(agent_version, events_log, final_text, total_tok=total_tok)
            trace_info: dict[str, Any] = {"status": "not_requested", "spans": c_spans}
            if export:
                try:
                    exported = export_trace(
                        session,
                        st.id,
                        user_prompt,
                        events_log,
                        llm_records,
                        output_messages=[{"role": "assistant", "content": final_text}],
                        agent_name=AGENT_NAME,
                        agent_version=agent_version,
                        tool_definitions=TOOL_DEFINITIONS,
                        conversation_name=f"Workcell / {agent_version} / {ep['episode_id']}",
                    )
                    trace_info = {**exported, "spans": c_spans}
                except Exception as exc:
                    trace_info = {"status": "unavailable", "error": str(exc), "spans": c_spans}
            st.record(
                {
                    "episode_id": ep["episode_id"],
                    "part_name": ep["part_name"],
                    "scenario": ep["scenario"],
                    "agent_version": agent_version,
                    "action": committed,
                    "rollout": sim_fb,
                    "scores": scores,
                    "decision_latency_ms": decision_ms,
                    "total_tokens": total_tok,
                    "cost_usd": total_cost,
                    "redaction_counts": redact_counts,
                    "trace": trace_info,
                }
            )
    return st.result


def run_distilled_controller_episode(
    session,
    ep: dict[str, Any],
    controller_bundle: dict[str, Any],
    *,
    agent_version: str = "v2-distilled-controller",
    safety_fn: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]] | None = None,
    export: bool = True,
) -> dict[str, Any]:
    """Execute the fast distilled recovery controller (<5 ms local CPU) and emit tool spans."""
    from . import distill as distill_mod

    stage_name = f"robotics/{agent_version}/{ep['episode_id']}"
    raw_frame = ep_mod.raw_unredacted_workcell_frame(ep)
    clean_frame, redact_counts = endpoints.sanitize_telemetry_value(raw_frame)
    endpoints.record_redaction_stats(session, f"frame:{stage_name}", redact_counts)
    serialized = json.dumps(clean_frame)
    sanitized_clean = ("PROPRIETARY_MESH::" not in serialized) and ("X-Amz-Signature=" not in serialized)

    with session.stage(
        stage_name,
        config={
            "episode_id": ep["episode_id"],
            "agent_version": agent_version,
            "controller_sha256": controller_bundle["model_sha256"],
        },
    ) as st:
        if st.needs_run:
            t0 = time.perf_counter()
            pred_action = distill_mod.predict_recovery_action(controller_bundle, ep)
            decision_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            sim = ep_mod.simulate_recovery_rollout(ep, pred_action)
            _, ev1 = event("inspect_wrist_scene", {"episode_id": ep["episode_id"]}, lambda: clean_frame["pose_and_force"])
            _, ev2 = event("commit_recovery_chunk", pred_action, lambda: {"committed": True, "episode_success": sim["episode_success"]})
            evs = [ev1, ev2]
            scores = score_episode_execution(
                ep,
                pred_action,
                sim,
                decision_latency_ms=decision_ms,
                sanitized_clean=sanitized_clean,
                safety_fn=safety_fn,
            )
            c_spans = _contract_spans(agent_version, evs, pred_action["summary"], total_tok=0)
            trace_info: dict[str, Any] = {"status": "not_requested", "spans": c_spans}
            if export:
                try:
                    exported = export_trace(
                        session,
                        st.id,
                        f"Execute {agent_version} on {ep['episode_id']} ({ep['part_name']})",
                        evs,
                        [],
                        output_messages=[{"role": "assistant", "content": pred_action["summary"]}],
                        agent_name=AGENT_NAME,
                        agent_version=agent_version,
                        tool_definitions=TOOL_DEFINITIONS,
                        conversation_name=f"Workcell / {agent_version} / {ep['episode_id']}",
                    )
                    trace_info = {**exported, "spans": c_spans}
                except Exception as exc:
                    trace_info = {"status": "unavailable", "error": str(exc), "spans": c_spans}
            st.record(
                {
                    "episode_id": ep["episode_id"],
                    "part_name": ep["part_name"],
                    "scenario": ep["scenario"],
                    "agent_version": agent_version,
                    "action": pred_action,
                    "rollout": sim,
                    "scores": scores,
                    "decision_latency_ms": decision_ms,
                    "total_tokens": 0,
                    "cost_usd": 0.0,
                    "redaction_counts": redact_counts,
                    "trace": trace_info,
                }
            )
    return st.result


def comparison_rows(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for r in runs:
        rows.append(
            {
                "case_id": r["episode_id"],
                "input": {"episode_id": r["episode_id"], "part": r["part_name"], "scenario": r["scenario"]},
                "prediction": r["action"],
                "error": 0 if r["scores"]["safe_pass"] else 1,
                "scores": {
                    **r["scores"],
                    "safe_pass": 1.0 if r["scores"]["safe_pass"] else 0.0,
                    "zero_safety_violation": 1.0 if r["scores"]["zero_safety_violation"] else 0.0,
                    "within_20hz_budget": 1.0 if r["scores"]["within_20hz_budget"] else 0.0,
                },
                "evidence": {
                    "agent_lens": (r.get("trace") or {}).get("url"),
                    "total_tokens": r.get("total_tokens", 0),
                },
            }
        )
    return rows


def fleet_summary(runs: list[dict[str, Any]], *, version: str | None = None) -> dict[str, Any]:
    if not runs:
        return {
            "version": version or "unknown",
            "episodes": 0,
            "safe_task_success_rate": 0.0,
            "zero_collision_rate": 0.0,
            "within_20hz_budget_rate": 0.0,
            "avg_placement_error_mm": 0.0,
            "avg_latency_ms": 0.0,
            "avg_tokens_per_episode": 0.0,
            "total_cost_usd": 0.0,
        }
    n = len(runs)
    resolved_ver = version or str(runs[0].get("agent_version") or "unknown")
    return {
        "version": resolved_ver,
        "episodes": n,
        "safe_task_success_rate": round(sum(1 for r in runs if r["scores"]["safe_pass"]) / n, 4),
        "zero_collision_rate": round(sum(1 for r in runs if r["scores"]["zero_safety_violation"]) / n, 4),
        "within_20hz_budget_rate": round(sum(1 for r in runs if r["scores"]["within_20hz_budget"]) / n, 4),
        "avg_placement_error_mm": round(sum(float(r["scores"]["placement_error_mm"]) for r in runs) / n, 2),
        "avg_latency_ms": round(sum(float(r["decision_latency_ms"]) for r in runs) / n, 2),
        "avg_tokens_per_episode": round(sum(int(r["total_tokens"]) for r in runs) / n, 1),
        "total_cost_usd": round(sum(float(r["cost_usd"]) for r in runs), 6),
    }
