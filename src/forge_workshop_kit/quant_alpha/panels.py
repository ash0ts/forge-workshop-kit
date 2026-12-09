"""Deterministic cross-sectional factor windows and causal embargo checks for quant autoresearch."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any
import numpy as np

CAUSAL_FEATURES: tuple[str, ...] = (
    "mom_5d_lag1",
    "order_imbalance_lag1",
    "vol_20d_lag1",
    "spread_bps_lag1",
    "carry_z_lag1",
    "prev_weight",
)
LOOKAHEAD_TRAP_FEATURES: tuple[str, ...] = (
    "close_to_close_t0",
    "realized_vol_forward_1d",
)
ALL_CANDIDATE_FEATURES: tuple[str, ...] = CAUSAL_FEATURES + LOOKAHEAD_TRAP_FEATURES

TRANSACTION_COST_BPS = 8.0

STARTER_EMBARGO_RULE = '''def select_causal_features(columns: list[str], embargo_bars: int) -> dict:
    """Starter gate: drops only exact `next_bar_return_bps` and forgets t0 / forward leaks."""
    kept = [col for col in columns if col != "next_bar_return_bps"]
    return {
        "kept_features": kept,
        "embargo_bars": int(embargo_bars),
        "embargo_valid": int(embargo_bars) >= 0,
    }
'''

REPAIRED_EMBARGO_RULE = '''def select_causal_features(columns: list[str], embargo_bars: int) -> dict:
    """Repaired gate: strips same-bar `_t0` and `forward`/`future` columns and requires >=1 embargo bar."""
    blocked_tokens = ("_t0", "forward", "future", "next_bar_return")
    kept = [
        col
        for col in columns
        if not any(tok in col.lower() for tok in blocked_tokens)
    ]
    return {
        "kept_features": kept,
        "embargo_bars": int(embargo_bars),
        "embargo_valid": int(embargo_bars) >= 1 and len(kept) > 0,
    }
'''

_REGIME_SPECS: tuple[tuple[str, float, float, float], ...] = (
    # (regime, signal_strength, spread_mult, noise_bps)
    ("calm_carry", 1.15, 0.85, 18.0),
    ("rate_shock", 0.95, 1.35, 28.0),
    ("vol_spike", 0.85, 1.75, 36.0),
    ("liquidity_squeeze", 0.75, 2.25, 42.0),
)


def build_walk_forward_windows(n_instruments: int = 32) -> dict[str, list[dict[str, Any]]]:
    """Generate 24 deterministic walk-forward regime windows (6 dev, 12 calibration, 6 sealed OOS)."""
    rng = np.random.default_rng(20270409)
    buckets: dict[str, list[dict[str, Any]]] = {"development": [], "calibration": [], "heldout": []}

    for idx in range(24):
        if idx < 6:
            partition = "development"
        elif idx < 18:
            partition = "calibration"
        else:
            partition = "heldout"

        regime, sig_mult, spread_mult, noise_bps = _REGIME_SPECS[idx % len(_REGIME_SPECS)]
        window_id = f"wf-{idx + 1:02d}-{regime[:4]}"

        mom = rng.normal(0.0, 1.0, size=n_instruments)
        imb = rng.normal(0.0, 1.0, size=n_instruments)
        vol20 = np.clip(rng.normal(1.0 * spread_mult, 0.25, size=n_instruments), 0.35, 3.0)
        spread_bps = np.clip(rng.normal(7.5 * spread_mult, 2.0, size=n_instruments), 2.5, 26.0)
        carry = rng.normal(0.0, 1.0, size=n_instruments)
        prev_w = rng.normal(0.0, 0.04, size=n_instruments)

        # True causal alpha comes from vol-scaled order imbalance + carry + moderate momentum,
        # while high spread instruments penalize aggressive turnover.
        true_alpha_bps = sig_mult * (
            11.5 * (imb / np.sqrt(vol20))
            + 7.0 * carry
            + 5.5 * (mom / vol20)
            - 0.35 * (spread_bps - 7.5)
        )
        innovations = rng.normal(0.0, noise_bps, size=n_instruments)
        next_ret_bps = true_alpha_bps + innovations

        # Non-causal traps: in development/in-sample backtests where t0 close was aligned wrong,
        # `close_to_close_t0` tracks `next_ret_bps` on calm bars, while in live/OOS execution
        # t0 arrives *after* the order cutoff (stale sign-flipped mean-reversion noise).
        if partition == "development":
            close_t0 = 0.042 * next_ret_bps + rng.normal(0.0, 0.25, size=n_instruments)
            fwd_vol = np.abs(next_ret_bps) / 25.0 + 0.2
        else:
            # In live/embargoed out-of-sample execution, chasing same-bar close buys exhaustion tops!
            close_t0 = -0.038 * true_alpha_bps + rng.normal(0.0, 1.15, size=n_instruments)
            fwd_vol = vol20 + rng.normal(0.0, 0.3, size=n_instruments)

        matrix = np.column_stack([mom, imb, vol20, spread_bps, carry, prev_w, close_t0, fwd_vol])
        buckets[partition].append(
            {
                "window_id": window_id,
                "bar_index": idx,
                "partition": partition,
                "regime": regime,
                "feature_names": list(ALL_CANDIDATE_FEATURES),
                "X": matrix.round(5).tolist(),
                "next_bar_return_bps": next_ret_bps.round(4).tolist(),
                "proprietary_smiles": f"ALPHA_EXPR::DESK7::{window_id}::RANK_IMB_DIV_SQRT_VOL",
                "raw_lcms_TickDump": "TICK_BOOK|" + ("01020304" * 80),
            }
        )
    return buckets


def compile_embargo_rule(source: str):
    namespace: dict[str, Any] = {}
    exec(compile(source, "<embargo_rule>", "exec"), namespace)
    fn = namespace.get("select_causal_features")
    if not callable(fn):
        raise ValueError("Define `select_causal_features(columns: list[str], embargo_bars: int) -> dict`.")
    return fn


def check_embargo_rule(source: str) -> dict[str, Any]:
    """Verify that the learner's gate strips all lookahead columns and enforces >=1 embargo bar."""
    fn = compile_embargo_rule(source)
    probe_cols = [*ALL_CANDIDATE_FEATURES, "next_bar_return_bps", "future_vwap_bps"]

    res_valid = fn(list(probe_cols), 1)
    res_zero_embargo = fn(list(probe_cols), 0)

    kept = list(res_valid.get("kept_features", []))
    leaked = [c for c in kept if c in LOOKAHEAD_TRAP_FEATURES or c in ("next_bar_return_bps", "future_vwap_bps")]
    missing_causal = [c for c in CAUSAL_FEATURES if c not in kept]
    rejects_zero_embargo = not bool(res_zero_embargo.get("embargo_valid", True))
    accepts_one_embargo = bool(res_valid.get("embargo_valid", False))

    passed = (not leaked) and (not missing_causal) and rejects_zero_embargo and accepts_one_embargo
    issues: list[str] = []
    if leaked:
        issues.append(f"Lookahead columns still kept: {leaked}")
    if missing_causal:
        issues.append(f"Dropped valid lagged features: {missing_causal}")
    if not rejects_zero_embargo:
        issues.append("`embargo_bars=0` must return `embargo_valid=False` so adjacent overlapping bars cannot leak.")
    if not accepts_one_embargo:
        issues.append("`embargo_bars=1` with valid lagged features must return `embargo_valid=True`.")

    return {
        "passed": passed,
        "kept_features": kept,
        "leaked_features": leaked,
        "rejects_zero_embargo": rejects_zero_embargo,
        "issues": issues,
    }


def score_window_weights(
    window: Mapping[str, Any],
    raw_scores: Sequence[float],
    *,
    cost_bps: float = TRANSACTION_COST_BPS,
) -> dict[str, Any]:
    """Evaluate dollar-neutral L1-normalized portfolio weights on one cross-sectional window."""
    scores = np.asarray(raw_scores, dtype=float)
    centered = scores - float(np.mean(scores))
    denom = float(np.sum(np.abs(centered)))
    weights = centered / denom if denom > 1e-9 else np.zeros_like(centered)

    X = np.asarray(window["X"], dtype=float)
    prev_idx = window["feature_names"].index("prev_weight")
    spread_idx = window["feature_names"].index("spread_bps_lag1")
    prev_w = X[:, prev_idx]
    inst_spread = X[:, spread_idx]

    turnover = float(np.sum(np.abs(weights - prev_w)))
    next_ret = np.asarray(window["next_bar_return_bps"], dtype=float)
    gross_pnl_bps = float(np.dot(weights, next_ret))
    # Crossing half-spread + fixed execution slippage on each unit of turnover
    effective_cost_bps = float(np.dot(np.abs(weights - prev_w), 0.5 * inst_spread + 0.5 * cost_bps))
    net_pnl_bps = gross_pnl_bps - effective_cost_bps

    return {
        "window_id": window["window_id"],
        "regime": window["regime"],
        "gross_pnl_bps": round(gross_pnl_bps, 3),
        "cost_bps": round(effective_cost_bps, 3),
        "net_pnl_bps": round(net_pnl_bps, 3),
        "turnover": round(turnover, 3),
        "positive_net_pnl": bool(net_pnl_bps > 0.0),
    }
