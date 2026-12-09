"""End-to-end unit and notebook authoring tests for Systematic Signal Autoresearch (quant_alpha_mini)."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from forge_workshop_kit import WorkshopSession
from forge_workshop_kit.authoring import load_cells, validate_authored
from forge_workshop_kit.manifest import get_mini_workshop
from forge_workshop_kit.quant_alpha import compass_ui, distill, fleet, panels

ROOT = Path(__file__).resolve().parents[1]


def test_quant_alpha_embargo_fleet_compass_and_oos_gates(tmp_path):
    # 1. Starter rule leaks t0 and forward columns; repaired rule passes cleanly
    starter_chk = panels.check_embargo_rule(panels.STARTER_EMBARGO_RULE)
    assert starter_chk["passed"] is False
    assert "close_to_close_t0" in starter_chk["leaked_features"]

    repaired_chk = panels.check_embargo_rule(panels.REPAIRED_EMBARGO_RULE)
    assert repaired_chk["passed"] is True
    assert repaired_chk["leaked_features"] == []

    # 2. Frontier Fleet + Project Context blocks duplicate t0 ablation and emits clean spans
    windows = panels.build_walk_forward_windows()
    fl = fleet.run_frontier_fleet_with_context(windows, project="quant/alpha", embargo_check=repaired_chk)
    assert fl["blocked_duplicate"]["status"] == "duplicate_rejected"
    assert fl["blocked_duplicate"]["blocked_by"] == "v0-leaked-naive"
    assert fl["trace_audit"]["contract"]["verdict"] == "clean"
    assert fl["trace_audit"]["redacted_count"] >= 1

    # 3. Turnover-penalized Ridge student beats leaked v0 and unpenalized Fleet A out-of-sample
    student = distill.fit_turnover_penalized_student(windows["calibration"])
    oos = distill.evaluate_sealed_heldout_comparison(windows["heldout"], student)
    v0_sum = oos["summaries"]["v0-leaked-naive"]
    v1_sum = oos["summaries"]["v1-unpenalized-fleet-a"]
    v2_sum = oos["summaries"]["v2-embargoed-net-ridge"]

    assert v0_sum["net_ir"] < 0.0
    assert v1_sum["gross_ir"] > 1.0 and v1_sum["net_ir"] < 0.0
    assert v2_sum["net_ir"] > 2.0
    assert v2_sum["regime_net_bps"]["liquidity_squeeze"] > 0.0

    # 4. Server-side rollup explorer stays compact (<3 KB vs >300 KB raw dump)
    rollup = compass_ui.build_server_side_rollup([*fl["candidates"], student["compass_entry"]])
    assert rollup["rollup_bytes"] < 3_000
    assert rollup["bandwidth_reduction_x"] > 100.0
    rendered = compass_ui.render_regime_compass_html(rollup)
    assert "PARETO LEADER" in rendered
    assert "v2-embargoed-net-ridge" in rendered


def test_quant_alpha_mini_manifest_deck_and_notebook_cells_validate(tmp_path, monkeypatch):
    entry = get_mini_workshop("quant-alpha")
    assert entry["slug"] == "quant_alpha_mini"
    assert entry["parent_workshop"] == "solar_autoresearch"

    validation = validate_authored(ROOT, "quant_alpha_mini")
    assert validation["status"] == "passed", validation

    deck_dir = ROOT / "decks/quant_alpha_mini"
    slide_map = json.loads((deck_dir / "notes/slide-map.json").read_text(encoding="utf-8"))
    slides_md = (deck_dir / "slides.md").read_text(encoding="utf-8")
    assert slide_map["total_slides"] == 15
    assert slide_map["main_slides"] == 15
    assert all(s["clicks"] == 0 for s in slide_map["slides"])
    assert "$clicks" not in slides_md

    # Execute helper functions from Cell 0 against an offline session
    cells = load_cells(ROOT, "quant_alpha_mini")
    ns: dict = {}
    exec(compile(cells[0].code, "<quant_alpha_mini_cell0>", "exec"), ns)

    ws = WorkshopSession("quant/alpha", "quant-alpha-mini", state_dir=tmp_path / "ws", enable_ces=False)

    class _FakeRun:
        id = "run-quant-1"
        url = "https://forge.coreweave.com/wandb/quant/alpha/runs/run-quant-1"
        summary = {}

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def log(self, *args, **kwargs):
            return None

        def log_artifact(self, art, aliases=None):
            return SimpleNamespace(qualified_name="quant/alpha/quant-ridge-student:v0")

    ws.publisher = SimpleNamespace(run=lambda **kw: _FakeRun())
    monkeypatch.setitem(
        ns,
        "publish_comparison",
        lambda session, name, versions: {
            arm: {"wandb_status": "published", "weave_status": "published", "native_status": "published", "ces_status": "disabled"}
            for arm in versions
        },
    )
    monkeypatch.setitem(ns, "publish_report", lambda session, conclusion, links: "https://forge.coreweave.com/wandb/quant/alpha/reports/demo")

    fl_res = ns["run_fleet_and_project_context"](ws, panels.REPAIRED_EMBARGO_RULE)
    assert (ws.root / "PROJECT_CONTEXT.md").is_file()
    comp_res = ns["build_quant_compass"](ws, fl_res)
    assert Path(comp_res["standalone_file"]).is_file()
    stu_res = ns["fit_and_record_quant_student"](ws, fl_res)
    final_res = ns["evaluate_oos_and_promote_quant"](ws, stu_res, ns["DEFAULT_QUANT_CONCLUSION"], "wandb-registry-model/quant-alpha-signals")
    assert all(final_res["checks"].values())
