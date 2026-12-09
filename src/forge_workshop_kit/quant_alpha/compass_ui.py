"""Server-side aggregation rollup and standalone HTML Regime & Compute Compass explorer."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import html
import json
from typing import Any


def build_server_side_rollup(
    candidates: Sequence[Mapping[str, Any]],
    *,
    raw_window_count: int = 24,
    instruments_per_window: int = 32,
) -> dict[str, Any]:
    """Build compact server-side rollup (~1.6 KB) instead of pulling raw tick/bar matrices client-side."""
    compact_rows = [
        {
            "candidate_id": str(c["candidate_id"]),
            "label": str(c["label"]),
            "fork_from": str(c.get("fork_from", "root")),
            "compute_units": float(c["compute_units"]),
            "llm_tokens_per_window": int(c.get("llm_tokens_per_window", 0)),
            "embargo_clean": bool(c.get("embargo_clean", True)),
            "net_ir": float(c["net_ir"]),
            "gross_ir": float(c["gross_ir"]),
            "mean_net_bps": float(c["mean_net_bps"]),
            "mean_turnover": float(c["mean_turnover"]),
            "max_drawdown_bps": float(c["max_drawdown_bps"]),
            "regime_net_bps": dict(c.get("regime_net_bps", {})),
            "compass_status": str(c.get("compass_status", "CANDIDATE")),
        }
        for c in candidates
    ]
    rollup_bytes = len(json.dumps(compact_rows).encode("utf-8"))
    estimated_raw_bytes = raw_window_count * instruments_per_window * 410
    return {
        "endpoint": "/agents/spans/stats + project summaryMetrics(keys=[...])",
        "rollup_bytes": rollup_bytes,
        "estimated_raw_bytes": estimated_raw_bytes,
        "bandwidth_reduction_x": round(estimated_raw_bytes / max(rollup_bytes, 1), 1),
        "candidates": compact_rows,
    }


def render_regime_compass_html(rollup: Mapping[str, Any]) -> str:
    """Render self-contained light-mode technical HTML explorer for Net IR vs Compute & Regime Drawdowns."""
    rows = list(rollup.get("candidates", []))
    max_cu = max([float(r["compute_units"]) for r in rows] + [10.0])
    min_ir = min([float(r["net_ir"]) for r in rows] + [-1.0]) - 0.3
    max_ir = max([float(r["net_ir"]) for r in rows] + [2.0]) + 0.3

    width, height = 680, 250
    pad_l, pad_r, pad_t, pad_b = 64, 28, 26, 42

    def sx(cu: float) -> float:
        import math

        log_max = math.log10(max_cu + 1.0)
        frac = math.log10(max(cu, 0.05) + 1.0) / max(log_max, 1e-6)
        return round(pad_l + frac * (width - pad_l - pad_r), 1)

    def sy(ir: float) -> float:
        frac = (ir - min_ir) / max(max_ir - min_ir, 1e-6)
        return round(height - pad_b - frac * (height - pad_t - pad_b), 1)

    zero_y = sy(0.0)
    dots_svg: list[str] = []
    palette = {
        "PARETO LEADER": "#0d7a5f",
        "FRONTIER STEPPING STONE": "#2563eb",
        "UNDERPERFORMING COMPUTE": "#d97706",
        "LOOKAHEAD INVALID": "#dc2626",
    }
    for row in rows:
        cx = sx(float(row["compute_units"]))
        cy = sy(float(row["net_ir"]))
        status = str(row.get("compass_status", "CANDIDATE"))
        color = palette.get(status, "#334155")
        short = html.escape(str(row["candidate_id"]))
        dots_svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="7" fill="{color}" stroke="#ffffff" stroke-width="2" />'
            f'<text x="{cx + 10}" y="{cy + 4}" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" fill="#1e293b">{short} ({row["net_ir"]:+.2f} IR · {row["compute_units"]}x)</text>'
        )

    regimes = ("calm_carry", "rate_shock", "vol_spike", "liquidity_squeeze")
    table_rows_html: list[str] = []
    for row in rows:
        reg_cells = "".join(
            f'<td style="padding:7px 10px;text-align:right;font-variant-numeric:tabular-nums;color:{"#0d7a5f" if float(row.get("regime_net_bps", {}).get(rg, 0.0)) >= 0 else "#b91c1c"};">'
            f'{float(row.get("regime_net_bps", {}).get(rg, 0.0)):+.1f}</td>'
            for rg in regimes
        )
        status = html.escape(str(row.get("compass_status", "")))
        badge_color = palette.get(row.get("compass_status", ""), "#475569")
        table_rows_html.append(
            "<tr>"
            f'<td style="padding:7px 10px;font-weight:600;">{html.escape(str(row["label"]))}</td>'
            f'<td style="padding:7px 10px;text-align:right;">{row["net_ir"]:+.2f}</td>'
            f'<td style="padding:7px 10px;text-align:right;">{row["mean_turnover"]:.2f}</td>'
            f'<td style="padding:7px 10px;text-align:right;">{row["max_drawdown_bps"]:.1f}</td>'
            f'<td style="padding:7px 10px;text-align:right;">{row["compute_units"]:.1f}x</td>'
            f"{reg_cells}"
            f'<td style="padding:7px 10px;"><span style="font-size:11px;padding:2px 7px;border-radius:3px;background:{badge_color}18;color:{badge_color};font-weight:600;">{status}</span></td>'
            "</tr>"
        )

    return (
        '<div style="font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;background:#fafaf8;border:1px solid #d6d3cd;border-radius:8px;padding:16px;color:#18181b;">'
        '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px;gap:12px;flex-wrap:wrap;">'
        '<div><strong style="font-size:15px;">Compute Compass &amp; Regime Stress Explorer</strong>'
        '<div style="font-size:12px;color:#57534e;">Built on server-side summary rollups ('
        f'{rollup.get("rollup_bytes", 0)} B fetched vs. ~{rollup.get("estimated_raw_bytes", 0):,} B raw tick dump · {rollup.get("bandwidth_reduction_x", 1)}x smaller)</div></div>'
        '<span style="font-family:ui-monospace,monospace;font-size:11px;background:#e7e5e4;padding:3px 8px;border-radius:4px;">8.0 bps crossing cost · 1-bar embargo</span>'
        "</div>"
        f'<svg viewBox="0 0 {width} {height}" width="100%" style="background:#ffffff;border:1px solid #e5e5e0;border-radius:6px;margin-bottom:12px;">'
        f'<line x1="{pad_l}" y1="{zero_y}" x2="{width - pad_r}" y2="{zero_y}" stroke="#cbd5e1" stroke-dasharray="4 4" />'
        f'<text x="10" y="{zero_y + 4}" font-size="10" font-family="ui-monospace,monospace" fill="#64748b">0.0 IR</text>'
        f'<text x="{pad_l}" y="{height - 10}" font-size="11" fill="#475569">Log Compute Units (lower left = faster, cheaper) -&gt;</text>'
        f'<text x="12" y="18" font-size="11" fill="#475569">Embargoed Net IR (after spread + turnover)</text>'
        + "".join(dots_svg)
        + "</svg>"
        '<div style="overflow-x:auto;">'
        '<table style="width:100%;border-collapse:collapse;font-size:12px;background:#ffffff;border:1px solid #e5e5e0;">'
        '<thead><tr style="background:#f5f5f2;border-bottom:1px solid #d6d3cd;text-align:left;">'
        '<th style="padding:7px 10px;">Candidate</th>'
        '<th style="padding:7px 10px;text-align:right;">Net IR</th>'
        '<th style="padding:7px 10px;text-align:right;">Turnover</th>'
        '<th style="padding:7px 10px;text-align:right;">Max DD (bps)</th>'
        '<th style="padding:7px 10px;text-align:right;">Compute</th>'
        '<th style="padding:7px 10px;text-align:right;">Calm</th>'
        '<th style="padding:7px 10px;text-align:right;">Rate Shock</th>'
        '<th style="padding:7px 10px;text-align:right;">Vol Spike</th>'
        '<th style="padding:7px 10px;text-align:right;">Liq Squeeze</th>'
        '<th style="padding:7px 10px;">Compass Gate</th>'
        "</tr></thead><tbody>"
        + "".join(table_rows_html)
        + "</tbody></table></div></div>"
    )
