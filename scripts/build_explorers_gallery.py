"""Render standalone server-side HTML explorers + PROJECT_CONTEXT preview for GitHub Pages."""

from __future__ import annotations

import html
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from forge_workshop_kit import WorkshopSession, project_context as pc
from forge_workshop_kit.bio_triage import compass_ui as bio_compass
from forge_workshop_kit.quant_alpha import (
    compass_ui as quant_compass,
    distill as quant_distill,
    fleet as quant_fleet,
    panels as quant_panels,
)
from forge_workshop_kit.robotics_rollout import (
    distill as robo_distill,
    episodes as robo_episodes,
    explorer_ui as robo_explorer,
    planner as robo_planner,
)


def _wrap_page(title: str, subtitle: str, body_html: str, *, tokens: dict[str, str]) -> str:
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{html.escape(title)} · Forge Workshop Kit</title><style>'
        '@font-face{font-family:"IBM Plex Sans";src:url("../fonts/ibm-plex-sans-latin-400-normal.woff2");font-weight:400}'
        '@font-face{font-family:"IBM Plex Sans";src:url("../fonts/ibm-plex-sans-latin-600-normal.woff2");font-weight:600}'
        '@font-face{font-family:"IBM Plex Mono";src:url("../fonts/ibm-plex-mono-latin-400-normal.woff2");font-weight:400}'
        f':root{{--paper:{tokens["paper"]};--ink:{tokens["ink"]};--line:{tokens["line"]};--accent:{tokens["accent"]}}}'
        'body{font:17px/1.55 "IBM Plex Sans",system-ui,sans-serif;max-width:1260px;margin:1.75rem auto;padding:0 1.5rem;color:var(--ink);background:var(--paper)}'
        'header{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:12px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:14px}'
        'h1{font-size:26px;font-weight:600;margin:4px 0 0;letter-spacing:-.02em}'
        '.eyebrow{font:600 12px "IBM Plex Mono",monospace;letter-spacing:.06em;text-transform:uppercase}'
        'nav{font:14px "IBM Plex Mono",monospace}a{color:inherit;text-underline-offset:4px}'
        '.sub{margin:0 0 16px;max-width:980px;font-size:15.5px;opacity:.88}'
        '.ctx-card{margin-top:16px;border:1px solid #cbd5e1;border-radius:10px;background:#ffffff;padding:16px}'
        '.ctx-card pre{font:12.5px/1.5 "IBM Plex Mono",monospace;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:12px;overflow-x:auto;margin:10px 0 0;white-space:pre-wrap}'
        '</style>'
        '<header><div><div class="eyebrow"><a href="../">FORGE / WORKSHOP KIT</a> · VIBECODED SERVER-SIDE EXPLORER</div>'
        f'<h1>{html.escape(title)}</h1></div>'
        '<nav><a href="index.html">All Explorers</a> · <a href="../field-tour/">2027 Field Tour</a> · '
        '<a href="../packet/docs/vibecoding-explorers.html">Vibecoding Guide</a></nav></header>'
        f'<p class="sub">{html.escape(subtitle)}</p>'
        f'<main>{body_html}</main></html>'
    )


def build_explorers(site_dir: Path) -> dict[str, str]:
    tokens = json.loads(
        (ROOT / "skills/teenage-engineering-visualizations/assets/tokens.json").read_text(encoding="utf-8")
    )["colors"]
    out = site_dir / "explorers"
    out.mkdir(parents=True, exist_ok=True)

    # 1. Bio-ML Compute Compass Explorer
    bio_branches = [
        {
            "version": "v0-lipinski-naive",
            "task_success_rate": 0.50,
            "toxicity_safety_rate": 0.33,
            "avg_tokens_per_compound": 0.0,
            "p50_latency_ms": 0.4,
            "notes": "Naive Lipinski rule-of-5 advances ClinTox-positive KIN-408 and misses Glycopyrrolate.",
        },
        {
            "version": "v1-glm5-chemist-teacher",
            "task_success_rate": 1.00,
            "toxicity_safety_rate": 1.00,
            "avg_tokens_per_compound": 1184.0,
            "p50_latency_ms": 4360.0,
            "notes": "GLM-5.3 + RDKit descriptors & PAINS check catches ClinTox traps at 4.36 s / molecule.",
        },
        {
            "version": "v2-distilled-ecfp4-rf",
            "task_success_rate": 1.00,
            "toxicity_safety_rate": 1.00,
            "avg_tokens_per_compound": 0.0,
            "p50_latency_ms": 0.8,
            "notes": "256-bit ECFP4 Morgan fingerprint + ADMET student: 5,400x faster on CPU at 0 LLM tokens.",
        },
    ]
    bio_rollups = {
        "project": "fc-demo-2026/bio-triage-studio-v1",
        "insights_source": "live_pulse_insights",
        "insights_clusters": list(bio_compass.SEEDED_BIO_INSIGHTS_CLUSTERS),
        "telemetry_quota": {
            "used_bytes": 1540,
            "budget_bytes": 512 * 1024,
            "redactions": {"smiles": 12},
            "actor_persona": "coding_agent",
        },
        "wire_efficiency": {
            "server_rollup_bytes": 1540,
            "avoided_raw_span_dump_bytes": 251_080,
            "reduction_ratio": 163.0,
        },
    }
    bio_frontier_runs = [
        {"compound_id": "CMP-014-KIN408", "total_tokens": 1240, "scores": {"task_success": True}},
        {"compound_id": "CMP-019-GLYCO", "total_tokens": 1310, "scores": {"task_success": True}},
        {"compound_id": "CMP-021-CNS", "total_tokens": 1090, "scores": {"task_success": True}},
        {"compound_id": "CMP-022-PAINS", "total_tokens": 1155, "scores": {"task_success": True}},
        {"compound_id": "CMP-023-HERG", "total_tokens": 1410, "scores": {"task_success": True}},
        {"compound_id": "CMP-024-LEAD", "total_tokens": 900, "scores": {"task_success": True}},
    ]
    bio_html = bio_compass.render_compute_compass_html(bio_branches, bio_rollups, frontier_runs=bio_frontier_runs)
    (out / "bio-compute-compass.html").write_text(
        _wrap_page(
            "Bio-ML Compute Compass · Server-Side Rollup Explorer",
            "Built on a 1.5 KB server-side /agents/spans/stats rollup (163x smaller than 251 KB raw SMILES traces). Compares Lipinski rules, GLM-5.3 Chemist teacher, and the 0.8 ms ECFP4+ADMET student.",
            bio_html,
            tokens=tokens,
        ),
        encoding="utf-8",
    )

    # 2. Robotics 6-DOF X-Z Trajectory & 20 Hz Latency Explorer (zero-network deterministic build)
    with tempfile.TemporaryDirectory() as tmp_robo:
        robo_session = WorkshopSession(
            "fc-demo-2026/robotics-studio-v1", "robotics_rollout_mini", state_dir=Path(tmp_robo)
        )
        safety_fn = robo_planner.compile_safety_rule(robo_planner.STARTER_SAFETY_CHECK)
        shift_eps = robo_episodes.load_episodes("heldout_shift")
        dataset_rows = robo_distill.collect_teacher_and_teleop_dataset()
        controller_info = robo_distill.fit_distilled_controller(robo_session, dataset_rows)
        v0_runs = [
            robo_planner.run_open_loop_baseline_episode(
                robo_session, ep, agent_version="v0-openloop-crash", safety_fn=safety_fn, export=False
            )
            for ep in shift_eps
        ]
        v2_runs = [
            robo_planner.run_distilled_controller_episode(
                robo_session, ep, controller_info, agent_version="v2-distilled-edge-policy", safety_fn=safety_fn, export=False
            )
            for ep in shift_eps
        ]
        v1_runs = [
            {**r, "agent_version": "v1-vlm-sim-teacher", "decision_latency_ms": 8120.0, "total_tokens": 1420}
            for r in v2_runs
        ]
        scene_preview = robo_explorer.render_episode_scene_html(shift_eps[1], show_redaction=True)

    robo_branches = [
        robo_planner.fleet_summary(v0_runs, version="v0-openloop-crash"),
        robo_planner.fleet_summary(v1_runs, version="v1-vlm-sim-teacher"),
        robo_planner.fleet_summary(v2_runs, version="v2-distilled-edge-policy"),
    ]
    robo_rollups = {
        "project": "fc-demo-2026/robotics-studio-v1",
        "insights_clusters": list(robo_explorer.SEEDED_ROBOTICS_CLUSTERS),
        "telemetry_quota": {
            "used_bytes": 1340,
            "budget_bytes": 512 * 1024,
            "redactions": {"wrist_rgb": 18, "cad_mesh": 6},
            "actor_persona": "coding_agent",
        },
        "wire_efficiency": {
            "server_rollup_bytes": 1340,
            "avoided_raw_span_dump_bytes": 247_900,
            "reduction_ratio": 185.0,
        },
    }
    robo_html = robo_explorer.render_workcell_explorer_html(
        robo_branches,
        robo_rollups,
        vlm_runs=v1_runs,
        student_runs=v2_runs,
        baseline_runs=v0_runs,
    )
    (out / "robotics-20hz-explorer.html").write_text(
        _wrap_page(
            "6-DOF Robotics Workcell · X-Z Clearance & 20 Hz Latency Explorer",
            "Built on a 1.3 KB server-side rollup (185x smaller than raw camera/step dumps; 0 wrist-camera RGB bytes uploaded). Shows v0 140 mm rim crash, v1 8.1 s VLM teacher, and v2 0.7 ms 20 Hz edge policy.",
            robo_html + '<div style="margin-top:16px">' + scene_preview + "</div>",
            tokens=tokens,
        ),
        encoding="utf-8",
    )

    # 3. Quant Alpha Regime & Compute Compass + PROJECT_CONTEXT.md Cross-Agent Guardrail
    windows = quant_panels.build_walk_forward_windows()
    embargo_check = quant_panels.check_embargo_rule(quant_panels.REPAIRED_EMBARGO_RULE)
    fleet_res = quant_fleet.run_frontier_fleet_with_context(
        windows,
        project="fc-demo-2026/quant-alpha-studio-v1",
        embargo_check=embargo_check,
    )
    student = quant_distill.fit_turnover_penalized_student(windows["calibration"], l2_alpha=18.0, turnover_anchor=0.45)
    updated_ctx = pc.record_experiment_outcome(
        fleet_res["project_context"],
        experiment_id="v2-embargoed-net-ridge",
        title="v2 · Embargoed Turnover-Penalized Ridge Student",
        hypothesis="Fit L2 Ridge on vol-scaled imbalance + carry with spread-weighted inventory anchor",
        outcome_status="accepted",
        metrics=student["calibration_summary"],
        reason=f"Achieved {student['calibration_summary']['net_ir']} embargoed Net IR at 0.2x compute and 0 runtime LLM tokens.",
        promote_champion=True,
        actor=pc.make_actor("coding_agent", "distill-worker", harness="cursor"),
    )
    ctx_md = pc.render_project_context_markdown(updated_ctx)
    quant_rollup = quant_compass.build_server_side_rollup(
        list(fleet_res["candidates"]) + [student["compass_entry"]]
    )
    quant_html = quant_compass.render_regime_compass_html(quant_rollup)
    dup_block = fleet_res.get("duplicate_proposal_receipt", {})
    quant_full_html = (
        quant_html
        + '<section id="project-context-card" class="ctx-card">'
        '<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px">'
        '<h3 style="margin:0;font-size:17px">Shared Cross-Product Memory · <code>PROJECT_CONTEXT.md</code> Artifact</h3>'
        '<span style="font:600 12px IBM Plex Mono,monospace;color:#0d7a5f">'
        f'Parallel duplicate guard: {html.escape(str(dup_block.get("status", "duplicate_rejected")).upper())} '
        '(ARIA sweep blocked from re-running rejected t0 lookahead leak)</span></div>'
        f'<pre>{html.escape(ctx_md)}</pre></section>'
    )
    (out / "quant-regime-compass.html").write_text(
        _wrap_page(
            "Quant Signal Autoresearch · Regime & Compute Compass + PROJECT_CONTEXT.md",
            f"Built on a {quant_rollup['rollup_bytes']:,}-byte server-side rollup ({quant_rollup['bandwidth_reduction_x']}x smaller than {quant_rollup['estimated_raw_bytes']:,} raw tick/bar bytes), paired with shared cross-agent PROJECT_CONTEXT.md.",
            quant_full_html,
            tokens=tokens,
        ),
        encoding="utf-8",
    )

    # 4. Index page linking all three standalone explorers
    cards = [
        (
            "bio-compute-compass.html",
            "01 / PHARMA & REGULATED DISCOVERY",
            "Bio-ML Compute Compass (1.5 KB Rollup · 163x Smaller)",
            "Compare Lipinski rules (33% safety), GLM-5.3 + RDKit teacher (100% safety, 4,360 ms), and the distilled 256-bit ECFP4 student (100% safety, 0.8 ms CPU, 0 LLM tokens).",
        ),
        (
            "robotics-20hz-explorer.html",
            "02 / EMBODIED PHYSICAL AI",
            "6-DOF Robotics X-Z Clearance & 20 Hz Latency Explorer (1.3 KB Rollup · 185x Smaller)",
            "Inspect 140 mm tote-rim collisions and 8 N vial crushes on v0, sim-in-the-loop VLM recoveries on v1 (8.1 s), and the distilled 0.7 ms 20 Hz edge controller on v2.",
        ),
        (
            "quant-regime-compass.html",
            "03 / SYSTEMATIC QUANT & FRONTIER FLEET",
            f"Quant Regime & Compute Compass + PROJECT_CONTEXT.md ({quant_rollup['rollup_bytes']:,} B Rollup · {quant_rollup['bandwidth_reduction_x']}x Smaller)",
            "Audit t0 lookahead collapse, unpenalized 36x Fleet A turnover churn, duplicate-ablation blocking across Claude Code and ARIA, and the turnover-penalized Ridge leader.",
        ),
    ]
    index_body = "".join(
        f'<article style="border:1px solid var(--line);background:#fff;padding:20px;margin-bottom:16px">'
        f'<div class="eyebrow" style="color:#237a6c">{eyebrow}</div>'
        f'<h2 style="margin:6px 0 8px;font-size:22px"><a href="{href}">{html.escape(name)}</a></h2>'
        f'<p style="margin:0 0 10px">{html.escape(desc)}</p>'
        f'<p style="margin:0;font:600 14px IBM Plex Mono,monospace"><a href="{href}">Open interactive explorer &rarr;</a></p>'
        "</article>"
        for href, eyebrow, name, desc in cards
    )
    (out / "index.html").write_text(
        _wrap_page(
            "Vibecoded Server-Side Custom Explorers",
            "Zero-dependency HTML research explorers built on compact Weave & Agent Lens server-side rollups (~1.3 KB to 1.9 KB) rather than multi-hundred-kilobyte raw trace dumps.",
            index_body,
            tokens=tokens,
        ),
        encoding="utf-8",
    )
    return {
        "index": str(out / "index.html"),
        "bio": str(out / "bio-compute-compass.html"),
        "robotics": str(out / "robotics-20hz-explorer.html"),
        "quant": str(out / "quant-regime-compass.html"),
    }


if __name__ == "__main__":
    site = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist/decks/site"
    print(json.dumps(build_explorers(site.resolve()), indent=2))
