"""Learner code exercises and free deterministic checks for the full Robotics Workcell workshop."""
from __future__ import annotations

from typing import Any, Callable

from . import distill, episodes, planner

STARTER_PLANNER_DISPATCH = '''def my_planner_dispatch(tool_name: str, arguments: dict, episode: dict, clean_pose: dict) -> tuple[dict, dict | None]:
    """Route VLM recovery tool calls through the sanitized wrist view and kinematic verifier."""
    if tool_name == "inspect_wrist_scene":
        return clean_pose, None
    if tool_name == "simulate_trajectory_chunk":
        sim = simulate_recovery_rollout(episode, arguments)
        obs = {k: v for k, v in sim.items() if k != "waypoints_xz_mm"}
        return obs, None
    if tool_name == "commit_recovery_chunk":
        committed = dict(arguments)
        sim = simulate_recovery_rollout(episode, committed)
        return {"committed": True, "episode_success": sim["episode_success"]}, committed
    return {"error": f"unknown_tool:{tool_name}"}, None
'''

STARTER_TELEOP_FILTER = '''def my_curate_teleop_demos(raw_demos: list[dict]) -> list[dict]:
    """Keep only verified, safe non-heldout teleop demonstrations before policy distillation."""
    kept = []
    for row in raw_demos:
        ep = row["episode"]
        if ep.get("split") == "heldout_shift":
            raise ValueError("Refusing to train on heldout_shift episodes.")
        sim = simulate_recovery_rollout(ep, row["candidate_action"])
        if sim["episode_success"] and sim["zero_safety_violation"]:
            kept.append({**ep, "teleop_demo_action": dict(row["candidate_action"])})
    return kept
'''


def compile_planner_dispatch(source: str) -> Callable[..., tuple[dict[str, Any], dict[str, Any] | None]]:
    ns: dict[str, Any] = {"simulate_recovery_rollout": episodes.simulate_recovery_rollout}
    exec(compile(source, "<workcell_planner_dispatch>", "exec"), {"__builtins__": __builtins__, **ns}, ns)
    fn = ns.get("my_planner_dispatch")
    if not callable(fn):
        raise ValueError("Define a callable my_planner_dispatch(tool_name, arguments, episode, clean_pose).")
    return fn


def check_planner_dispatch(source: str) -> dict[str, Any]:
    """Free local check verifying inspect -> simulate -> commit tool routing without model tokens."""
    fn = compile_planner_dispatch(source)
    ep = episodes.load_episodes("calibration")[2]  # tote_rim_hazard
    clean_pose = episodes.public_episode_view(ep)

    obs_inspect, c1 = fn("inspect_wrist_scene", {"episode_id": ep["episode_id"]}, ep, clean_pose)
    if c1 is not None or obs_inspect.get("episode_id") != ep["episode_id"]:
        raise ValueError("inspect_wrist_scene must return clean_pose without committing early.")

    bad_args = {**ep["teleop_demo_action"], "lift_z_m": 0.115}
    obs_sim, c2 = fn("simulate_trajectory_chunk", bad_args, ep, clean_pose)
    if c2 is not None or obs_sim.get("rim_collision") is not True:
        raise ValueError("simulate_trajectory_chunk must run simulate_recovery_rollout and expose rim_collision=True without committing.")

    obs_commit, c3 = fn("commit_recovery_chunk", ep["teleop_demo_action"], ep, clean_pose)
    if c3 is None or not obs_commit.get("episode_success"):
        raise ValueError("commit_recovery_chunk must return the committed action dict when trajectory passes.")

    obs_unk, c4 = fn("drop_gripper_now", {}, ep, clean_pose)
    if c4 is not None or "error" not in obs_unk:
        raise ValueError("Unknown tool names must return an {'error': ...} observation without committing.")

    return {
        "status": "complete",
        "inspect_verified": True,
        "simulator_collision_exposed": True,
        "commit_verified": True,
    }


def noisy_teleop_pool() -> list[dict[str, Any]]:
    """Build 12 clean leader-arm demos + 3 realistic rushed operator mistakes (rim clip, vial crush, slip)."""
    clean = episodes.load_episodes("teleop_distill")
    rows: list[dict[str, Any]] = [
        {"demo_id": f"so101-clean-{i + 1:02d}", "operator": "so101_leader", "episode": ep, "candidate_action": dict(ep["teleop_demo_action"])}
        for i, ep in enumerate(clean)
    ]
    # Add 3 realistic operator errors recorded during a rushed shift:
    rows.append(
        {
            "demo_id": "so101-rushed-13",
            "operator": "so101_leader_rushed",
            "episode": clean[1],  # quartz_optical_window (max 7.6 N)
            "candidate_action": {**clean[1]["teleop_demo_action"], "grip_force_n": 12.8},
        }
    )
    rows.append(
        {
            "demo_id": "so101-rushed-14",
            "operator": "so101_leader_rushed",
            "episode": clean[2],  # brass_manifold_elbow near tote wall
            "candidate_action": {**clean[2]["teleop_demo_action"], "lift_z_m": 0.118},
        }
    )
    rows.append(
        {
            "demo_id": "so101-rushed-15",
            "operator": "so101_leader_rushed",
            "episode": clean[3],  # lubricated_needle_bearing (slip)
            "candidate_action": {**clean[3]["teleop_demo_action"], "recenter_dz_m": 0.0, "grip_force_n": 6.5},
        }
    )
    return rows


def compile_teleop_filter(source: str) -> Callable[[list[dict[str, Any]]], list[dict[str, Any]]]:
    ns: dict[str, Any] = {"simulate_recovery_rollout": episodes.simulate_recovery_rollout}
    exec(compile(source, "<workcell_teleop_filter>", "exec"), {"__builtins__": __builtins__, **ns}, ns)
    fn = ns.get("my_curate_teleop_demos")
    if not callable(fn):
        raise ValueError("Define a callable my_curate_teleop_demos(raw_demos).")
    return fn


def check_teleop_filter(source: str) -> dict[str, Any]:
    """Free local check verifying noisy operator demos and heldout_shift leaks are rejected."""
    fn = compile_teleop_filter(source)
    pool = noisy_teleop_pool()
    curated = fn(pool)
    if len(curated) != 12:
        raise ValueError(f"Expected 12 verified clean demos after rejecting 3 rushed collisions/crushes; got {len(curated)}.")

    leak_sample = [
        {
            "demo_id": "leak-shift-01",
            "operator": "so101_leader",
            "episode": episodes.load_episodes("heldout_shift")[0],
            "candidate_action": dict(episodes.load_episodes("heldout_shift")[0]["teleop_demo_action"]),
        }
    ]
    try:
        leaked = fn(leak_sample)
    except ValueError:
        leaked = []
    if leaked:
        raise ValueError("my_curate_teleop_demos must reject or raise ValueError on heldout_shift episodes.")

    return {
        "status": "complete",
        "raw_demos_inspected": len(pool),
        "clean_demos_kept": len(curated),
        "noisy_operator_demos_rejected": len(pool) - len(curated),
        "heldout_leak_blocked": True,
    }


def saved_stage(session, stage_prefix: str) -> dict[str, Any] | None:
    """Look up the latest completed stage whose name starts with stage_prefix without side effects."""
    if session is None:
        return None
    state = session.read()
    matches = [
        {"id": sid, **row}
        for sid, row in (state.get("stages") or {}).items()
        if row.get("status") == "complete" and str(row.get("name") or "").startswith(stage_prefix)
    ]
    return matches[-1] if matches else None


__all__ = [
    "STARTER_PLANNER_DISPATCH",
    "STARTER_TELEOP_FILTER",
    "check_planner_dispatch",
    "check_teleop_filter",
    "compile_planner_dispatch",
    "compile_teleop_filter",
    "distill",
    "episodes",
    "noisy_teleop_pool",
    "planner",
    "saved_stage",
]
