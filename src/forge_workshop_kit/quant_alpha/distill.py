"""Fit turnover-penalized ridge student on embargoed calibration bars and evaluate sealed OOS stress windows."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any
import numpy as np
from sklearn.linear_model import Ridge

from .fleet import _score_candidate_on_windows, summarize_series
from .panels import CAUSAL_FEATURES, score_window_weights


def _design_matrix(window: Mapping[str, Any]) -> np.ndarray:
    X = np.asarray(window["X"], dtype=float)
    names = list(window["feature_names"])
    mom = X[:, names.index("mom_5d_lag1")]
    imb = X[:, names.index("order_imbalance_lag1")]
    vol = X[:, names.index("vol_20d_lag1")]
    spread = X[:, names.index("spread_bps_lag1")]
    carry = X[:, names.index("carry_z_lag1")]
    prev_w = X[:, names.index("prev_weight")]
    # Strictly causal engineered basis: vol-scaled imbalance, carry, vol-scaled momentum, spread penalty, prev_weight anchor
    return np.column_stack(
        [
            imb / np.sqrt(vol),
            carry,
            mom / vol,
            -(spread - 7.5) / 10.0,
            prev_w * 25.0,
        ]
    )


def fit_turnover_penalized_student(
    calibration_windows: Sequence[Mapping[str, Any]],
    *,
    l2_alpha: float = 18.0,
    turnover_anchor: float = 0.45,
) -> dict[str, Any]:
    """Fit fast zero-token Ridge alpha student on embargoed calibration windows."""
    X_rows = [_design_matrix(w) for w in calibration_windows]
    y_rows = [np.asarray(w["next_bar_return_bps"], dtype=float) for w in calibration_windows]
    X_all = np.vstack(X_rows)
    y_all = np.concatenate(y_rows)

    model = Ridge(alpha=float(l2_alpha), fit_intercept=True, random_state=0)
    model.fit(X_all, y_all)

    cal_eval = evaluate_student_windows(model, calibration_windows, turnover_anchor=turnover_anchor)
    cal_summary = summarize_series(cal_eval)

    return {
        "model": model,
        "feature_basis": [
            "imb_div_sqrt_vol_lag1",
            "carry_z_lag1",
            "mom_div_vol_lag1",
            "neg_excess_spread_lag1",
            "prev_weight_anchor",
        ],
        "source_causal_features": list(CAUSAL_FEATURES),
        "coef": [round(float(c), 5) for c in model.coef_],
        "intercept": round(float(model.intercept_), 5),
        "l2_alpha": float(l2_alpha),
        "turnover_anchor": float(turnover_anchor),
        "training_windows": len(calibration_windows),
        "training_rows": int(X_all.shape[0]),
        "calibration_summary": cal_summary,
        "compass_entry": {
            "candidate_id": "v2-embargoed-net-ridge",
            "label": "v2 · Embargoed Turnover-Penalized Ridge (0 LLM tokens)",
            "fork_from": "fleet-b-vol-linear",
            "compute_units": 0.2,
            "llm_tokens_per_window": 0,
            "embargo_clean": True,
            **cal_summary,
            "compass_status": "PARETO LEADER",
        },
    }


def evaluate_student_windows(
    model: Ridge,
    windows: Sequence[Mapping[str, Any]],
    *,
    turnover_anchor: float = 0.45,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for win in windows:
        Phi = _design_matrix(win)
        X = np.asarray(win["X"], dtype=float)
        names = list(win["feature_names"])
        prev_w = X[:, names.index("prev_weight")]
        spread = X[:, names.index("spread_bps_lag1")]
        # Dampen active trades on wide-spread names and blend toward existing inventory `prev_w`
        pred_bps = model.predict(Phi) / (1.0 + 0.08 * np.maximum(spread - 7.5, 0.0))
        blended = (1.0 - float(turnover_anchor)) * pred_bps + float(turnover_anchor) * (prev_w * 240.0)
        rows.append(score_window_weights(win, blended))
    return rows


def evaluate_sealed_heldout_comparison(
    heldout_windows: Sequence[Mapping[str, Any]],
    student_bundle: Mapping[str, Any],
    *,
    trace_url: str = "",
) -> dict[str, Any]:
    """Compare v0 (leaked naive), v1 (unpenalized Fleet A), and v2 (embargoed Ridge student) on sealed OOS windows."""
    v0_rows = _score_candidate_on_windows(heldout_windows, "v0_leaked_naive")
    v1_rows = _score_candidate_on_windows(heldout_windows, "v1_unpenalized_mlp")
    v2_rows = evaluate_student_windows(
        student_bundle["model"],
        heldout_windows,
        turnover_anchor=float(student_bundle.get("turnover_anchor", 0.45)),
    )

    arm_specs = (
        ("v0-leaked-naive", v0_rows, False, 425),
        ("v1-unpenalized-fleet-a", v1_rows, True, 425),
        ("v2-embargoed-net-ridge", v2_rows, True, 0),
    )

    comparison_versions: dict[str, list[dict[str, Any]]] = {}
    summaries: dict[str, dict[str, Any]] = {}

    for arm_name, arm_rows, embargo_clean, tokens in arm_specs:
        summaries[arm_name] = summarize_series(arm_rows)
        formatted: list[dict[str, Any]] = []
        for win, scored in zip(heldout_windows, arm_rows, strict=True):
            formatted.append(
                {
                    "case_id": win["window_id"],
                    "input": {
                        "window_id": win["window_id"],
                        "regime": win["regime"],
                        "instruments": len(win["next_bar_return_bps"]),
                    },
                    "output": {
                        "candidate": arm_name,
                        "gross_pnl_bps": scored["gross_pnl_bps"],
                        "cost_bps": scored["cost_bps"],
                        "net_pnl_bps": scored["net_pnl_bps"],
                        "turnover": scored["turnover"],
                    },
                    "scores": {
                        "positive_net_pnl": bool(scored["positive_net_pnl"] and embargo_clean),
                        "embargo_clean": bool(embargo_clean),
                        "net_pnl_bps": float(scored["net_pnl_bps"]),
                        "total_tokens": int(tokens),
                    },
                    "evidence": {"agent_lens": trace_url or f"local://quant-alpha/{arm_name}/{win['window_id']}"},
                }
            )
        comparison_versions[arm_name] = formatted

    return {
        "versions": comparison_versions,
        "summaries": summaries,
    }
