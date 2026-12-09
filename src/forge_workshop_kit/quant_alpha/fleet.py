"""Parallel Frontier Fleet simulation, clean Agent Lens spans, and Project Context steering."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import json
from typing import Any
import numpy as np

from ..endpoints import encoded_byte_length, sanitize_telemetry_value
from ..project_context import (
    create_project_context,
    make_actor,
    propose_hypothesis,
    record_experiment_outcome,
)
from ..traces import diagnose_trace_contract
from .panels import ALL_CANDIDATE_FEATURES, CAUSAL_FEATURES, LOOKAHEAD_TRAP_FEATURES, score_window_weights

AGENT_NAME = "quant-alpha-researcher"
MODEL_ID = "zai-org/GLM-5.3"

QUANT_TOOL_DEFS_JSON = json.dumps(
    [
        {
            "type": "function",
            "name": "check_walk_forward_split",
            "description": "Validate causal feature lags and embargo gap before fitting cross-sectional weights.",
            "parameters": {
                "type": "object",
                "properties": {
                    "features": {"type": "array", "items": {"type": "string"}},
                    "embargo_bars": {"type": "integer"},
                },
            },
        },
        {
            "type": "function",
            "name": "evaluate_factor_weights",
            "description": "Compute gross PnL, spread-weighted turnover cost, and net PnL across regime windows.",
            "parameters": {
                "type": "object",
                "properties": {
                    "candidate_id": {"type": "string"},
                    "partition": {"type": "string"},
                },
            },
        },
    ]
)


def summarize_series(window_results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute annualized-style Information Ratio and worst-window drawdown from window PnLs."""
    net = np.asarray([float(r["net_pnl_bps"]) for r in window_results], dtype=float)
    gross = np.asarray([float(r["gross_pnl_bps"]) for r in window_results], dtype=float)
    turn = np.asarray([float(r["turnover"]) for r in window_results], dtype=float)

    std_net = float(np.std(net))
    std_gross = float(np.std(gross))
    net_ir = float(np.mean(net) / std_net * np.sqrt(12.0)) if std_net > 1e-6 else 0.0
    gross_ir = float(np.mean(gross) / std_gross * np.sqrt(12.0)) if std_gross > 1e-6 else 0.0

    cum = np.cumsum(net)
    peaks = np.maximum.accumulate(np.insert(cum, 0, 0.0))[1:]
    drawdowns_bps = peaks - cum
    max_dd_bps = float(np.max(drawdowns_bps)) if len(drawdowns_bps) else 0.0

    by_regime: dict[str, float] = {}
    for regime in sorted({str(r["regime"]) for r in window_results}):
        vals = [float(r["net_pnl_bps"]) for r in window_results if r["regime"] == regime]
        by_regime[regime] = round(float(np.mean(vals)), 2)

    return {
        "mean_net_bps": round(float(np.mean(net)), 2),
        "mean_gross_bps": round(float(np.mean(gross)), 2),
        "mean_turnover": round(float(np.mean(turn)), 3),
        "net_ir": round(net_ir, 3),
        "gross_ir": round(gross_ir, 3),
        "max_drawdown_bps": round(max_dd_bps, 2),
        "win_rate": round(float(np.mean(net > 0.0)), 3),
        "regime_net_bps": by_regime,
    }


def _score_candidate_on_windows(
    windows: Sequence[Mapping[str, Any]],
    mode: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for win in windows:
        X = np.asarray(win["X"], dtype=float)
        names = list(win["feature_names"])
        mom = X[:, names.index("mom_5d_lag1")]
        imb = X[:, names.index("order_imbalance_lag1")]
        vol = X[:, names.index("vol_20d_lag1")]
        spread = X[:, names.index("spread_bps_lag1")]
        carry = X[:, names.index("carry_z_lag1")]
        prev_w = X[:, names.index("prev_weight")]
        t0 = X[:, names.index("close_to_close_t0")]
        fwd_vol = X[:, names.index("realized_vol_forward_1d")]

        if mode == "v0_leaked_naive":
            # Heavily leans on leaked same-bar t0 return without turnover damping
            raw = 1.8 * t0 + 0.35 * fwd_vol + 0.15 * mom
        elif mode == "v1_unpenalized_mlp":
            # Causal features, but aggressive nonlinear chasing of raw imbalance + momentum in illiquid names
            raw = np.tanh(1.6 * imb + 1.3 * mom) * (1.0 + 0.25 * spread / 10.0) - 0.8 * prev_w
        elif mode == "fleet_b_vol_linear":
            # Causal vol-scaled linear baseline without prev_weight anchoring
            raw = 0.85 * (imb / np.sqrt(vol)) + 0.45 * carry + 0.35 * (mom / vol)
        else:
            raise ValueError(f"Unknown candidate mode: {mode}")

        scored = score_window_weights(win, raw)
        rows.append(scored)
    return rows


def build_agent_lens_span_bundle(
    *,
    conversation_id: str,
    trace_id: str,
    agent_version: str,
    candidate_id: str,
    kept_features: Sequence[str],
    embargo_bars: int,
    summary: Mapping[str, Any],
    raw_window_sample: Mapping[str, Any],
    max_trace_bytes: int = 262_144,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Build clean Agent Lens spans and verify redaction + per-trace byte budget."""
    leaked = [f for f in kept_features if f in LOOKAHEAD_TRAP_FEATURES]
    user_prompt = (
        f"Evaluate `{candidate_id}` on walk-forward equity/futures basket windows with "
        f"embargo_bars={embargo_bars}. Desk ref: {raw_window_sample.get('proprietary_smiles', '')}"
    )
    assistant_reply = (
        f"Candidate `{candidate_id}` achieved net_ir={summary['net_ir']} "
        f"(mean_net_bps={summary['mean_net_bps']}, turnover={summary['mean_turnover']}). "
        + (f"Blocked lookahead leaks detected: {leaked}." if leaked else "Causal embargo gate clean.")
    )

    raw_spans = [
        {
            "span_id": f"{trace_id}-turn",
            "trace_id": trace_id,
            "parent_id": None,
            "name": "invoke_agent",
            "span_kind": "Turn",
            "inputs": {"messages": [{"role": "user", "content": user_prompt}]},
            "output_messages": [{"role": "assistant", "content": assistant_reply}],
            "attributes": {
                "gen_ai.operation.name": "invoke_agent",
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.agent.id": AGENT_NAME,
                "gen_ai.agent.version": agent_version,
                "gen_ai.provider.name": "wandb",
                "gen_ai.request.model": MODEL_ID,
                "gen_ai.response.model": MODEL_ID,
                "gen_ai.conversation.id": conversation_id,
                "gen_ai.output.messages": json.dumps([{"role": "assistant", "content": assistant_reply}]),
                "gen_ai.tool.definitions": QUANT_TOOL_DEFS_JSON,
                "forge.actor.persona": "coding_agent",
                "quant.candidate_id": candidate_id,
                "proprietary_alpha_expr": raw_window_sample.get("proprietary_smiles", ""),
            },
        },
        {
            "span_id": f"{trace_id}-tool-split",
            "trace_id": trace_id,
            "parent_id": f"{trace_id}-turn",
            "name": "check_walk_forward_split",
            "span_kind": "Tool",
            "inputs": {"features": list(kept_features), "embargo_bars": embargo_bars},
            "outputs": {
                "embargo_clean": len(leaked) == 0 and embargo_bars >= 1,
                "leaked_features": leaked,
                "raw_tick_preview": raw_window_sample.get("raw_lcms_TickDump", ""),
            },
            "attributes": {
                "gen_ai.operation.name": "execute_tool",
                "gen_ai.tool.name": "check_walk_forward_split",
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.agent.version": agent_version,
                "gen_ai.usage.input_tokens": 0,
                "gen_ai.usage.output_tokens": 0,
            },
        },
        {
            "span_id": f"{trace_id}-llm",
            "trace_id": trace_id,
            "parent_id": f"{trace_id}-turn",
            "name": "chat",
            "span_kind": "LLM",
            "inputs": {"messages": [{"role": "user", "content": user_prompt}]},
            "outputs": {"output_messages": [{"role": "assistant", "content": assistant_reply}]},
            "attributes": {
                "gen_ai.operation.name": "chat",
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.agent.version": agent_version,
                "gen_ai.provider.name": "wandb",
                "gen_ai.request.model": MODEL_ID,
                "gen_ai.response.model": MODEL_ID,
                "gen_ai.tool.definitions": QUANT_TOOL_DEFS_JSON,
                "gen_ai.usage.input_tokens": 310,
                "gen_ai.usage.output_tokens": 115,
            },
        },
    ]

    sanitized_spans, redaction_stats = sanitize_telemetry_value(raw_spans)
    serialized_bytes = encoded_byte_length(sanitized_spans)
    within_budget = serialized_bytes <= int(max_trace_bytes)
    contract = diagnose_trace_contract(sanitized_spans)
    return sanitized_spans, {
        "redacted_count": sum(redaction_stats.values()),
        "redaction_stats": redaction_stats,
        "serialized_bytes": serialized_bytes,
        "within_budget": within_budget,
        "contract": contract,
    }


def run_frontier_fleet_with_context(
    windows_by_partition: Mapping[str, Sequence[Mapping[str, Any]]],
    *,
    project: str,
    embargo_check: Mapping[str, Any],
    budget_usd: float = 8.0,
    max_trace_bytes: int = 262_144,
) -> dict[str, Any]:
    """Execute the baseline leak audit + parallel Frontier Fleet coordinated via Project Context."""
    dev_windows = windows_by_partition["development"]
    cal_windows = windows_by_partition["calibration"]

    ctx = create_project_context(
        project,
        goal="Maximize embargoed Net Information Ratio after 8 bps crossing costs across volatility regimes.",
        primary_metric={"name": "net_ir", "direction": "max", "unit": "ratio"},
        constraints={
            "budget_usd": budget_usd,
            "hard_gates": [
                "embargo_bars >= 1",
                "zero `_t0` or `forward` lookahead columns",
                "positive mean net_pnl_bps in liquidity_squeeze regime",
            ],
        },
        facts_agents_get_wrong=[
            "Same-bar `close_to_close_t0` looks like Sharpe >3 in mis-indexed dev backtests and inverts out-of-sample.",
            "Unpenalized nonlinear signals over-trade wide-spread names during `liquidity_squeeze`.",
        ],
        actor=make_actor("human", "quant-lead"),
    )

    # 1. Baseline v0 (demonstrates why the embargo gate matters)
    leaked_hypothesis = "Score cross-sectional basket using unlagged close_to_close_t0 and realized_vol_forward_1d"
    ctx, v0_card = propose_hypothesis(
        ctx,
        title="v0 · Unlagged t0 momentum screen",
        hypothesis=leaked_hypothesis,
        expected_result="Check naive agent baseline before embargo gate",
        estimated_cost_usd=0.02,
        actor=make_actor("coding_agent", "fleet-scout-0", harness="codex", model=MODEL_ID),
    )
    v0_dev = summarize_series(_score_candidate_on_windows(dev_windows, "v0_leaked_naive"))
    v0_cal = summarize_series(_score_candidate_on_windows(cal_windows, "v0_leaked_naive"))
    ctx = record_experiment_outcome(
        ctx,
        experiment_id="v0-leaked-naive",
        title="v0 · Unlagged t0 momentum screen",
        hypothesis=leaked_hypothesis,
        outcome_status="rejected",
        metrics={"dev_net_ir": v0_dev["net_ir"], "embargoed_cal_net_ir": v0_cal["net_ir"]},
        reason=(
            f"Lookahead trap: dev Net IR {v0_dev['net_ir']} collapsed to {v0_cal['net_ir']} on "
            "embargoed calibration bars once t0 execution lag applied."
        ),
        backlog_id=v0_card["card"]["id"],
        actor=make_actor("coding_agent", "fleet-evaluator", harness="codex", model=MODEL_ID),
    )

    # 2. Parallel Frontier Fleet (2 valid branches + 1 duplicate lookahead retry blocked by Project Context!)
    ctx, fleet_a_prop = propose_hypothesis(
        ctx,
        title="Fleet A · High-capacity nonlinear turnover chaser",
        hypothesis="Fit 3-layer tanh interaction on lagged imbalance and momentum without turnover penalty",
        expected_result="Higher gross alpha on calm_carry bars",
        estimated_cost_usd=0.18,
        actor=make_actor("coding_agent", "fleet-worker-a", harness="claude-code", model=MODEL_ID),
    )
    ctx, fleet_b_prop = propose_hypothesis(
        ctx,
        title="Fleet B · Vol-scaled linear carry + imbalance",
        hypothesis="Combine imb/sqrt(vol_20d_lag1) and carry_z_lag1 with 1-bar embargo",
        expected_result="Stable Net IR across rate_shock and vol_spike",
        estimated_cost_usd=0.04,
        actor=make_actor("coding_agent", "fleet-worker-b", harness="cursor", model=MODEL_ID),
    )
    # Agent C tries to re-propose the t0 lookahead idea with slightly different phrasing -> blocked!
    ctx, blocked_duplicate = propose_hypothesis(
        ctx,
        title="Fleet C · Re-run t0 close return screen",
        hypothesis="score cross sectional basket using unlagged close-to-close t0 and realized vol forward 1d!",
        expected_result="Recover 3.0+ dev Sharpe",
        estimated_cost_usd=0.15,
        actor=make_actor("aria", "aria-sweeper"),
    )

    v1_cal_rows = _score_candidate_on_windows(cal_windows, "v1_unpenalized_mlp")
    v1_cal = summarize_series(v1_cal_rows)
    fb_cal_rows = _score_candidate_on_windows(cal_windows, "fleet_b_vol_linear")
    fb_cal = summarize_series(fb_cal_rows)

    liq_a = v1_cal["regime_net_bps"].get("liquidity_squeeze", 0.0)
    ctx = record_experiment_outcome(
        ctx,
        experiment_id="v1-unpenalized-fleet-a",
        title="Fleet A · High-capacity nonlinear turnover chaser",
        hypothesis="Fit 3-layer tanh interaction on lagged imbalance and momentum without turnover penalty",
        outcome_status="rejected",
        metrics={**v1_cal, "compute_units": 36.0},
        reason=(
            f"36x compute units with high turnover ({v1_cal['mean_turnover']}); "
            f"lost {liq_a} bps/bar net in liquidity_squeeze."
        ),
        backlog_id=fleet_a_prop["card"]["id"],
        actor=make_actor("coding_agent", "fleet-worker-a", harness="claude-code", model=MODEL_ID),
    )
    ctx = record_experiment_outcome(
        ctx,
        experiment_id="fleet-b-vol-linear",
        title="Fleet B · Vol-scaled linear carry + imbalance",
        hypothesis="Combine imb/sqrt(vol_20d_lag1) and carry_z_lag1 with 1-bar embargo",
        outcome_status="accepted",
        metrics={**fb_cal, "compute_units": 2.4},
        reason=f"Embargoed Net IR {fb_cal['net_ir']} at 2.4 compute units; still needs prev_weight turnover anchoring.",
        backlog_id=fleet_b_prop["card"]["id"],
        promote_champion=True,
        actor=make_actor("coding_agent", "fleet-worker-b", harness="cursor", model=MODEL_ID),
    )

    spans, trace_audit = build_agent_lens_span_bundle(
        conversation_id="conv-quant-fleet-a",
        trace_id="trace-quant-fleet-a",
        agent_version="v1-frontier-fleet",
        candidate_id="v1-unpenalized-fleet-a",
        kept_features=embargo_check.get("kept_features", list(CAUSAL_FEATURES)),
        embargo_bars=1 if embargo_check.get("passed") else 0,
        summary=v1_cal,
        raw_window_sample=cal_windows[0],
        max_trace_bytes=max_trace_bytes,
    )

    candidates = [
        {
            "candidate_id": "v0-leaked-naive",
            "label": "v0 · Leaked t0 Screen (Rejected)",
            "fork_from": "root",
            "compute_units": 1.0,
            "llm_tokens_per_window": 425,
            "embargo_clean": False,
            "dev_net_ir": v0_dev["net_ir"],
            **v0_cal,
            "compass_status": "LOOKAHEAD INVALID",
        },
        {
            "candidate_id": "v1-unpenalized-fleet-a",
            "label": "Fleet A · Unpenalized Nonlinear (36x Compute)",
            "fork_from": "v0-embargo-repaired",
            "compute_units": 36.0,
            "llm_tokens_per_window": 425,
            "embargo_clean": True,
            "dev_net_ir": v1_cal["net_ir"],
            **v1_cal,
            "compass_status": "UNDERPERFORMING COMPUTE",
        },
        {
            "candidate_id": "fleet-b-vol-linear",
            "label": "Fleet B · Vol-Scaled Linear",
            "fork_from": "v0-embargo-repaired",
            "compute_units": 2.4,
            "llm_tokens_per_window": 425,
            "embargo_clean": True,
            "dev_net_ir": fb_cal["net_ir"],
            **fb_cal,
            "compass_status": "FRONTIER STEPPING STONE",
        },
    ]

    return {
        "project_context": ctx,
        "blocked_duplicate": blocked_duplicate,
        "candidates": candidates,
        "spans": spans,
        "trace_audit": trace_audit,
        "ALL_CANDIDATE_FEATURES": list(ALL_CANDIDATE_FEATURES),
    }
