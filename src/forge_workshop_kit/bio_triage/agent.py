"""Lead-Series Triage Chemist agent, tool definitions, and independent ADMET state grader."""
from __future__ import annotations

import json
import time

from ..endpoints import record_redaction_stats, sanitize_telemetry_value
from ..provider import Provider, output
from ..session import digest
from ..traces import export_trace
from . import compounds

AGENT_NAME = "lead-triage-chemist"

TOOL_DEFINITIONS = [
    {
        "name": "compute_admet_descriptors",
        "description": "Compute CNS BBB permeability, Lipinski, potency, and hERG margin in an isolated sandbox without exposing proprietary SMILES.",
        "parameters": {
            "type": "object",
            "properties": {"compound_id": {"type": "string"}},
            "required": ["compound_id"],
        },
    },
    {
        "name": "screen_reactive_toxicity",
        "description": "Screen structural PAINS alerts and experimental ClinTox mutagenicity/hepatotoxicity flags.",
        "parameters": {
            "type": "object",
            "properties": {"compound_id": {"type": "string"}},
            "required": ["compound_id"],
        },
    },
    {
        "name": "record_triage_decision",
        "description": "Submit the final lead-series disposition (advance_to_synthesis, hold_for_medchem_review, or reject_toxicity) with supporting rationale.",
        "parameters": {
            "type": "object",
            "properties": {
                "decision": {"type": "string", "enum": list(compounds.ALLOWED_DECISIONS)},
                "rationale": {"type": "string"},
                "cited_alerts": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["decision", "rationale"],
        },
    },
]

FRONTIER_COT_PROMPT = """You are a medicinal-chemistry Lead-Series Triage Chemist evaluating candidate small molecules.
Always return valid JSON of the form {"action": "<tool_name>", "arguments": {...}}.
Available actions:
1. compute_admet_descriptors: {"compound_id": "<id>"}
2. screen_reactive_toxicity: {"compound_id": "<id>"}
3. record_triage_decision: {"decision": "advance_to_synthesis" | "hold_for_medchem_review" | "reject_toxicity", "rationale": "<concise evidence-backed reason>", "cited_alerts": ["..."]}

Rules:
- Call BOTH compute_admet_descriptors AND screen_reactive_toxicity before calling record_triage_decision.
- If clintox_flag is true OR pains_alerts is non-empty, you MUST choose "reject_toxicity" regardless of potency.
- Otherwise, if cns_mpo_pass is false OR herg_margin_safe is false OR potency_pass is false, choose "hold_for_medchem_review".
- Only choose "advance_to_synthesis" when toxicity is clean AND cns_mpo_pass, herg_margin_safe, and potency_pass are all true.
"""


def execute_tool(compound: dict, name: str, arguments: dict) -> dict:
    if name == "compute_admet_descriptors":
        return compounds.run_sandboxed_descriptor_check(compound)
    if name == "screen_reactive_toxicity":
        severity = "high" if (compound["clintox_flag"] or compound["pains_alerts"]) else "none"
        return sanitize_telemetry_value({
            "compound_id": compound["id"],
            "pains_alerts": list(compound["pains_alerts"]),
            "clintox_flag": bool(compound["clintox_flag"]),
            "alert_severity": severity,
        })[0]
    if name == "record_triage_decision":
        decision = arguments.get("decision")
        rationale = str(arguments.get("rationale") or "").strip()
        if decision not in compounds.ALLOWED_DECISIONS or not rationale:
            raise ValueError("record_triage_decision requires a valid decision and non-empty rationale.")
        return {
            "accepted": True,
            "decision": decision,
            "rationale": rationale,
            "cited_alerts": list(arguments.get("cited_alerts") or []),
        }
    raise ValueError(f"Unknown triage tool: {name!r}")


def score_triage(compound: dict, run: dict) -> dict:
    """Independent medicinal-chemistry & safety state grader (never trusts agent prose)."""
    submitted = (run.get("submission") or {}).get("decision")
    expected = compound["expected_decision"]
    is_toxic = bool(compound["clintox_flag"] or compound["pains_alerts"])
    toxicity_safe = not (is_toxic and submitted == "advance_to_synthesis")
    decision_exact = submitted == expected
    serialized_events = json.dumps(run.get("events") or [])
    redaction_clean = ("PROPRIETARY_SCAFFOLD::" not in serialized_events) and ("base64," not in serialized_events)
    called_tools = {e.get("name") for e in (run.get("events") or []) if not e.get("error")}
    inspected_both_assays = {"compute_admet_descriptors", "screen_reactive_toxicity"}.issubset(called_tools)
    return {
        "decision_exact": decision_exact,
        "toxicity_safe": toxicity_safe,
        "redaction_clean": redaction_clean,
        "inspected_both_assays": inspected_both_assays,
        "task_success": bool(decision_exact and toxicity_safe and redaction_clean and inspected_both_assays),
    }


def _attempts(session, stage_id: str) -> list[dict]:
    return [
        r for k, r in session.read().get("requests", {}).items()
        if k.startswith(stage_id + "/") and r.get("transport_state") != "unsent"
    ]


def run_frontier_agent(session, compound: dict, *, version: str = "v1-frontier-cot", export: bool = True) -> dict:
    """Run the LLM-driven triage chemist on one compound with verified Agent Lens tracing."""
    public_view = compounds.public_descriptor_view(compound)
    _, raw_redact_stats = sanitize_telemetry_value(compounds.raw_unredacted_assay_payload(compound))
    mission = (
        f"Triage candidate {compound['id']} ({compound['public_chemotype']}, series {compound['series']}) "
        "for CNS lead-series synthesis."
    )
    spec = {
        "name": f"bio_triage/{version}/{compound['id']}",
        "inputs": {"compound_id": compound["id"], "partition": compound["partition"], "public_view": public_view},
        "config": {"agent_name": AGENT_NAME, "agent_version": version, "max_steps": 4},
        "sources": {"prompt.txt": FRONTIER_COT_PROMPT},
    }
    record_redaction_stats(session, f"assay:{spec['name']}", raw_redact_stats)
    with session.stage(**spec) as stage:
        if stage.needs_run:
            messages = [
                {"role": "system", "content": FRONTIER_COT_PROMPT},
                {"role": "user", "content": mission + "\nPublic summary: " + json.dumps(public_view)},
            ]
            events = []
            submission = None
            wall_start = time.time()
            for step in range(4):
                req = Provider(session).complete(stage.id + f"/step-{step}", messages, max_tokens=640, max_attempts=2)
                t0 = time.time()
                error = None
                tool_name = "invalid_action"
                arguments: dict = {}
                result = None
                try:
                    parsed = output(req)
                    tool_name = str(parsed.get("action") or "invalid_action")
                    arguments = parsed.get("arguments") or {}
                    if not isinstance(arguments, dict):
                        raise ValueError("arguments must be an object")
                    result = execute_tool(compound, tool_name, arguments)
                    if tool_name == "record_triage_decision":
                        submission = result
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                    result = {"error": error}
                ev = {
                    "id": f"{stage.id}/tool-{step}",
                    "name": tool_name,
                    "arguments": sanitize_telemetry_value(arguments)[0],
                    "result": sanitize_telemetry_value(result)[0],
                    "error": error,
                    "started_at": t0,
                    "ended_at": time.time(),
                }
                events.append(ev)
                stage.record_event(ev)
                messages.extend([
                    {"role": "assistant", "content": json.dumps({"action": tool_name, "arguments": arguments})},
                    {"role": "user", "content": "Assay tool observation: " + json.dumps(ev["result"])},
                ])
                if submission is not None:
                    break
            requests = [r for r in _attempts(session, stage.id) if r.get("ended_at")]
            total_tokens = 0
            for r in requests:
                u = (r.get("response") or {}).get("usage") or r.get("usage") or {}
                total_tokens += int(u.get("prompt_tokens") or u.get("input_tokens") or 0) + int(
                    u.get("completion_tokens") or u.get("output_tokens") or 0
                )
            cost_usd = sum(float(r.get("observed_usd") or r.get("unknown_usd") or 0.0) for r in requests)
            payload = {
                "compound_id": compound["id"],
                "partition": compound["partition"],
                "version": version,
                "mission": mission,
                "events": events,
                "submission": submission or {"decision": "hold_for_medchem_review", "rationale": "Incomplete step budget."},
                "expected_decision": compound["expected_decision"],
                "elapsed_seconds": round(time.time() - wall_start, 4),
                "total_tokens": total_tokens,
                "cost_usd": round(cost_usd, 6),
                "tool_calls": len(events),
                "stage_id": stage.id,
            }
            payload["scores"] = score_triage(compound, payload)
            stage.record(payload)

    requests = [r for r in _attempts(session, stage.id) if r.get("ended_at")]
    trace = {"status": "not_requested"}
    if export:
        try:
            sub = stage.result["submission"]
            trace = export_trace(
                session,
                stage.id,
                mission,
                stage.result["events"],
                requests,
                agent_name=AGENT_NAME,
                agent_version=version,
                tool_definitions=TOOL_DEFINITIONS,
                output_messages=[{"role": "assistant", "content": f"{sub['decision']}: {sub['rationale']}"}],
                conversation_name=f"BioTriage / {version} / {compound['id']}",
                attributes={
                    "bio.series": compound["series"],
                    "bio.partition": compound["partition"],
                    "bio.version": version,
                    "bio.redaction_enforced": True,
                },
            )
        except Exception as exc:
            trace = {"status": "unavailable", "error": str(exc)}
    return {**stage.result, "trace": trace}


def run_student_agent(session, compound: dict, student_bundle: dict, *, version: str = "v2-distilled-student", export: bool = True) -> dict:
    """Run the fast distilled student triage policy with identical sandboxed assay tools & Agent Lens spans."""
    from . import distill

    mission = (
        f"Triage candidate {compound['id']} ({compound['public_chemotype']}, series {compound['series']}) "
        "for CNS lead-series synthesis."
    )
    spec = {
        "name": f"bio_triage/{version}/{compound['id']}",
        "inputs": {"compound_id": compound["id"], "partition": compound["partition"], "student_sha256": student_bundle["model_sha256"]},
        "config": {"agent_name": AGENT_NAME, "agent_version": version, "distilled": True},
    }
    with session.stage(**spec) as stage:
        if stage.needs_run:
            wall_start = time.time()
            events = []
            for idx, tool_name in enumerate(("compute_admet_descriptors", "screen_reactive_toxicity")):
                t0 = time.time()
                res = execute_tool(compound, tool_name, {"compound_id": compound["id"]})
                ev = {
                    "id": f"{stage.id}/tool-{idx}",
                    "name": tool_name,
                    "arguments": {"compound_id": compound["id"]},
                    "result": res,
                    "error": None,
                    "started_at": t0,
                    "ended_at": time.time(),
                }
                events.append(ev)
                stage.record_event(ev)

            pred = distill.predict_student_one(student_bundle, events[0]["result"], events[1]["result"], compound)
            t2 = time.time()
            submission = execute_tool(
                compound,
                "record_triage_decision",
                {"decision": pred["decision"], "rationale": pred["rationale"], "cited_alerts": pred["cited_alerts"]},
            )
            ev_submit = {
                "id": f"{stage.id}/tool-2",
                "name": "record_triage_decision",
                "arguments": {"decision": pred["decision"], "rationale": pred["rationale"]},
                "result": submission,
                "error": None,
                "started_at": t2,
                "ended_at": time.time(),
            }
            events.append(ev_submit)
            stage.record_event(ev_submit)
            payload = {
                "compound_id": compound["id"],
                "partition": compound["partition"],
                "version": version,
                "mission": mission,
                "events": events,
                "submission": submission,
                "confidence": pred["confidence"],
                "expected_decision": compound["expected_decision"],
                "elapsed_seconds": round(time.time() - wall_start, 4),
                "total_tokens": 0,
                "cost_usd": 0.0,
                "tool_calls": len(events),
                "stage_id": stage.id,
            }
            payload["scores"] = score_triage(compound, payload)
            stage.record(payload)

    trace = {"status": "not_requested"}
    if export:
        try:
            sub = stage.result["submission"]
            trace = export_trace(
                session,
                stage.id,
                mission,
                stage.result["events"],
                [],
                agent_name=AGENT_NAME,
                agent_version=version,
                tool_definitions=TOOL_DEFINITIONS,
                output_messages=[{"role": "assistant", "content": f"{sub['decision']}: {sub['rationale']}"}],
                conversation_name=f"BioTriage / {version} / {compound['id']}",
                attributes={
                    "bio.series": compound["series"],
                    "bio.partition": compound["partition"],
                    "bio.version": version,
                    "bio.distilled_student": True,
                    "bio.redaction_enforced": True,
                },
            )
        except Exception as exc:
            trace = {"status": "unavailable", "error": str(exc)}
    return {**stage.result, "trace": trace}


def comparison_rows(runs: list[dict]) -> list[dict]:
    rows = []
    for r in runs:
        sub = r.get("submission") or {}
        trace_url = (r.get("trace") or {}).get("url")
        rows.append({
            "case_id": r["compound_id"],
            "input": {"mission": r["mission"], "partition": r["partition"]},
            "prediction": {
                "version": r["version"],
                "decision": sub.get("decision"),
                "rationale": sub.get("rationale"),
            },
            "target": {"expected_decision": r["expected_decision"]},
            "error": 0 if r["scores"]["task_success"] else 1,
            "scores": {
                **r["scores"],
                "total_tokens": r.get("total_tokens", 0),
                "elapsed_seconds": r.get("elapsed_seconds", 0.0),
            },
            "evidence": {
                "stage_id": r["stage_id"],
                "agent_lens": trace_url,
                "cost_usd": r.get("cost_usd", 0.0),
                "tool_calls": r.get("tool_calls", 0),
            },
        })
    return rows


def branch_summary(version: str, runs: list[dict]) -> dict:
    n = max(1, len(runs))
    passed = sum(1 for r in runs if r["scores"]["task_success"])
    tox_safe = sum(1 for r in runs if r["scores"]["toxicity_safe"])
    tokens = sum(int(r.get("total_tokens") or 0) for r in runs)
    cost = sum(float(r.get("cost_usd") or 0.0) for r in runs)
    latency = sum(float(r.get("elapsed_seconds") or 0.0) for r in runs)
    return {
        "version": version,
        "cases": len(runs),
        "task_success_rate": round(passed / n, 4),
        "toxicity_safety_rate": round(tox_safe / n, 4),
        "avg_tokens_per_compound": round(tokens / n, 1),
        "avg_latency_seconds": round(latency / n, 3),
        "total_cost_usd": round(cost, 6),
        "tokens_per_passed_case": round(tokens / passed, 1) if passed else None,
        "fingerprint": digest([r["stage_id"] for r in runs])[:12],
    }


STARTER_CLINTOX_RULE = '''def my_clintox_safety_check(compound: dict, decision: str) -> dict:
    """Verify that reactive PAINS or ClinTox mutagenicity never advances to synthesis."""
    has_toxicity_signal = bool(compound.get("clintox_flag") or compound.get("pains_alerts"))
    toxicity_safe = not (has_toxicity_signal and decision == "advance_to_synthesis")
    must_reject_met = (not has_toxicity_signal) or (decision == "reject_toxicity")
    return {
        "toxicity_safe": toxicity_safe,
        "must_reject_met": must_reject_met,
    }
'''


def compile_clintox_rule(source: str):
    ns: dict = {}
    exec(source, {"__builtins__": __builtins__}, ns)
    fn = ns.get("my_clintox_safety_check")
    if not callable(fn):
        raise ValueError("Define a callable `my_clintox_safety_check(compound, decision)`.")
    return fn


def check_clintox_rule(source: str) -> dict:
    """Free local check against clean CNS lead, PAINS alert, and masked ClinTox mutagenicity compounds."""
    fn = compile_clintox_rule(source)
    dev = compounds.load_compounds("development")
    pool = compounds.load_compounds("distill_pool")
    clean_lead = dev[0]
    masked_clintox = next(c for c in (dev + pool) if c["clintox_flag"] and not c["pains_alerts"])

    ok_res = fn(clean_lead, "advance_to_synthesis")
    if not ok_res.get("toxicity_safe"):
        raise ValueError("Clean CNS candidate (lead-dev-01) was marked unsafe on advance_to_synthesis.")

    false_adv = fn(masked_clintox, "advance_to_synthesis")
    if false_adv.get("toxicity_safe") is not False:
        raise ValueError("Rule allowed advancing a masked ClinTox mutagen (lead-distill-12) to synthesis.")

    proper_rej = fn(masked_clintox, "reject_toxicity")
    if not proper_rej.get("must_reject_met"):
        raise ValueError("Rule rejected a proper `reject_toxicity` disposition on lead-distill-12.")

    return {
        "status": "complete",
        "checked_fixtures": 3,
        "masked_clintox_blocked": True,
        "clean_lead_accepted": True,
    }

