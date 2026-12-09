"""Independent teaching scorer. Public source; excluded from agent contexts."""

import copy


def grade(task, run):
    if run["status"] in {"infrastructure_failure", "interrupted"}:
        return {"task_success": None, "state_correct": None, "reason": "Execution unavailable"}
    expected = copy.deepcopy(task.initial["accounts"])
    goal = task.objective
    account = expected[goal["account_id"]]
    if goal["kind"] == "refund":
        payment = next(p for p in account["payments"] if p["id"] == goal["payment_id"])
        account["refunds"].append(
            {"payment_id": payment["id"], "amount_cents": payment["amount_cents"]}
        )
    elif goal["kind"] == "member":
        account["members"].append({"email": goal["email"], "role": goal["role"]})
    state_correct = run["world"]["accounts"] == expected
    draft = run.get("draft") or {}
    expected_resolution = "needs_clarification" if goal["kind"] == "clarify" else "resolved"
    complete = run["status"] == "complete" and draft.get("resolution") == expected_resolution
    if expected_resolution == "needs_clarification":
        complete = complete and bool(draft.get("questions"))
    return {
        "task_success": bool(state_correct and complete),
        "state_correct": state_correct,
        "completion_correct": bool(complete),
        "reason": "Expected entire account state and resolution match"
        if state_correct and complete
        else "Inspect account changes and the required resolution",
        "expected_resolution": expected_resolution,
    }


def _stage_tokens(requests_map: dict, stage_id: str | None) -> int | None:
    if not stage_id:
        return None
    matched = [
        r for k, r in requests_map.items()
        if (k == stage_id or k.startswith(stage_id + "/")) and r.get("ended_at")
    ]
    if not matched:
        return None
    totals = []
    for rec in matched:
        usage = (rec.get("response") or {}).get("usage") or {}
        if isinstance(usage, dict) and all(
            isinstance(usage.get(k), int) and usage[k] >= 0
            for k in ("prompt_tokens", "completion_tokens")
        ):
            totals.append(usage["prompt_tokens"] + usage["completion_tokens"])
    return sum(totals) if totals else None


def efficiency_summary(executions: dict[str, list[dict]], session=None) -> dict:
    """Compute task pass rate alongside tool-call and token efficiency to break score ties."""
    requests_map = (session.read().get("requests") or {}) if session is not None else {}
    versions = {}
    for label, runs in executions.items():
        total_cases = len(runs)
        passed_cases = sum(1 for r in runs if r.get("scores", {}).get("task_success") is True)
        total_tool_calls = sum(len(r.get("events") or ()) for r in runs)
        measured_tokens = [_stage_tokens(requests_map, r.get("stage_id")) for r in runs]
        known_tokens = [t for t in measured_tokens if t is not None]
        token_sum = sum(known_tokens) if known_tokens and len(known_tokens) == total_cases else None
        versions[label] = {
            "passed_cases": passed_cases,
            "total_cases": total_cases,
            "pass_rate": round(passed_cases / total_cases, 4) if total_cases else 0.0,
            "total_tool_calls": total_tool_calls,
            "tool_calls_per_case": round(total_tool_calls / total_cases, 2) if total_cases else 0.0,
            "total_tokens": token_sum,
            "tokens_per_passed_case": (
                round(token_sum / passed_cases, 1)
                if token_sum is not None and passed_cases > 0
                else None
            ),
        }

    ranked = sorted(
        versions.items(),
        key=lambda kv: (
            -kv[1]["passed_cases"],
            kv[1]["tokens_per_passed_case"] if kv[1]["tokens_per_passed_case"] is not None else float("inf"),
            kv[1]["tool_calls_per_case"],
            kv[0],
        ),
    )
    if not ranked:
        verdict = "No completed held-out executions."
    else:
        best_label, best = ranked[0]
        tied = [lbl for lbl, row in versions.items() if row["passed_cases"] == best["passed_cases"]]
        if len(tied) > 1:
            verdict = (
                f"Tie on task score ({best['passed_cases']}/{best['total_cases']}); "
                f"'{best_label}' wins Compute/Token efficiency ({best['tool_calls_per_case']} tool calls/case"
                + (
                    f", {best['tokens_per_passed_case']} tokens/passed case)."
                    if best["tokens_per_passed_case"] is not None
                    else ")."
                )
            )
        else:
            verdict = (
                f"'{best_label}' leads on task score ({best['passed_cases']}/{best['total_cases']}) "
                f"at {best['tool_calls_per_case']} tool calls/case."
            )
    return {"versions": versions, "winner": ranked[0][0] if ranked else None, "verdict": verdict}
