"""Contract and extensibility tests for condensed 55-minute mini workshops."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from forge_workshop_kit.authoring import exercise_reference, load_cells, validate_authored
from forge_workshop_kit.manifest import (
    get_mini_workshop,
    get_workshop,
    list_mini_workshops,
    list_templates,
    list_workshops,
    mini_deck_templates,
    template,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import release_support


def _header_metadata(header: str) -> dict:
    lines = header.splitlines()
    end = lines.index("# ///", 1)
    return tomllib.loads("\n".join(line.removeprefix("# ") for line in lines[1:end]))


def test_mini_workshops_preserve_core_catalog_invariants():
    assert len(list_workshops()) == 6
    assert {row["slug"] for row in list_templates()} == {
        "starter",
        "facilitator",
        "pending_inc",
        "solar_autoresearch",
        "request_routing",
        "visual_inspection",
        "transit_factory",
        "airline_monitoring",
    }
    minis = list_mini_workshops()
    assert len(minis) >= 1
    pending_mini = get_mini_workshop("pending")
    assert pending_mini["slug"] == "pending_inc_mini"
    assert get_mini_workshop("pending_inc_mini")["id"] == "pending-mini-teaching"
    assert get_mini_workshop("pending-mini-teaching")["parent_workshop"] == "pending_inc"
    assert get_workshop("pending-mini-teaching")["slug"] == "pending_inc_mini"
    assert template("pending_inc_mini")["mini_slug"] == "pending"
    assert len(mini_deck_templates()) >= 1
    with pytest.raises(ValueError, match="Unknown mini workshop"):
        get_mini_workshop("nonexistent")


@pytest.mark.parametrize("mini", list_mini_workshops(), ids=lambda row: row["slug"])
def test_each_registered_mini_workshop_validates_cells_runbook_and_pins(mini):
    parent = template(mini["parent_workshop"])
    assert parent["kind"] == "workshop"
    assert mini["kind"] == "mini_workshop"
    assert 3 <= len(mini["steps"]) <= 6

    result = validate_authored(ROOT, mini["slug"])
    assert result["status"] == "passed", result
    assert result["actions"] >= len(mini["steps"])

    reference = exercise_reference(ROOT, mini["slug"])
    assert mini["title"] in reference

    notebook_path = ROOT / mini["authoring"]["notebook"]
    runbook_path = ROOT / mini["authoring"]["runbook"]
    assert notebook_path.is_file()
    assert runbook_path.is_file()

    header = release_support.notebook_header(mini["slug"], mini["title"])
    parsed = _header_metadata(header)
    dependencies = parsed["dependencies"]
    version = release_support.project_metadata()["version"]
    assert f"v{version}/forge_workshop_kit-{version}" in dependencies[0]
    assert set(dependencies[1:]) == set(release_support.locked_requirements(tuple(mini["extras"])))
    assert any(item.startswith("torch==") for item in dependencies) == (
        "solar" in mini["extras"] or "inspection" in mini["extras"]
    )

    check_run = subprocess.run(
        [sys.executable, "-m", "marimo", "check", str(notebook_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert check_run.returncode == 0, check_run.stdout + check_run.stderr


def test_adding_another_mini_workshop_builds_without_script_changes(tmp_path):
    """Adding a second mini workshop entry requires only manifest + cells_module."""
    for name in (
        "scripts/build_notebooks.py",
        "scripts/notebook_builder.py",
        "scripts/pending_mini_cells.py",
        "scripts/release_support.py",
        "src/forge_workshop_kit/workshops.json",
        "src/forge_workshop_kit/pending/teaching.py",
        "pyproject.toml",
        "uv.lock",
    ):
        destination = tmp_path / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination)
    (tmp_path / "notebooks").mkdir()

    # Author a minimal second mini workshop (for example transit_factory_mini)
    (tmp_path / "scripts/transit_mini_cells.py").write_text(
        'from notebook_builder import Cell\n'
        'cells = [\n'
        '    Cell("import marimo as mo", cell_id="transit_factory_mini/imports"),\n'
        '    Cell("def check_board(x):\\n    return x + 1", hide=False),\n'
        '    Cell(\'run_board_btn = mo.ui.run_button(label="Run mini board check")\\nrun_board_btn\'),\n'
        '    Cell("mo.stop(not run_board_btn.value)\\nout = check_board(2)\\nmo.md(str(out))", hide=False),\n'
        ']\n',
        encoding="utf-8",
    )

    manifest_path = tmp_path / "src/forge_workshop_kit/workshops.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["mini_workshops"].append(
        {
            "slug": "transit_factory_mini",
            "mini_slug": "transit",
            "parent_workshop": "transit_factory",
            "id": "transit-mini-teaching",
            "session_workshop_id": "transit-software-factory",
            "kind": "mini_workshop",
            "title": "Transit software factory · 55-minute mini workshop",
            "short_title": "Transit software factory",
            "duration": "90 min (55m live + 35m Q&A)",
            "compute_summary": "~5 min live runtime",
            "situation": "Coordinate two coding agents on a condensed departure-board sprint.",
            "dataset": "Frozen historical MBTA GTFS schedule.",
            "workflow_version": "1",
            "extras": [],
            "steps": [["setup", "Connect"], ["verify", "Verify build"], ["report", "Report"]],
            "checkpoint_prefixes": [],
            "comparison_labels": {},
            "authoring": {
                "cells_module": "transit_mini_cells",
                "notebook": "notebooks/transit_factory_mini.py",
                "runbook": "docs/run-transit-mini.md",
                "deck": {
                    "directory": "transit_mini",
                    "route": "mini/transit",
                    "title": "Transit software factory · 55-minute mini workshop",
                    "file_stem": "forge-workshop-transit-mini-slides",
                    "slide_count": 15,
                },
                "exercises": [
                    {
                        "id": "board-check",
                        "step": "verify",
                        "cell_id": "transit_factory_mini/action/run_board_btn",
                        "function": "check_board",
                        "activity": "implement",
                        "task": "Run the departure-board check.",
                        "check_control": None,
                        "run_control": "run_board_btn",
                        "prerequisites": [],
                        "expected_output": "Returns 3.",
                        "forge_investigation": "Inspect the trace.",
                    }
                ],
            },
        }
    )
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    validation = validate_authored(tmp_path, "transit_factory_mini")
    assert validation["status"] == "passed", validation

    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    subprocess.run(
        [sys.executable, "scripts/build_notebooks.py", "--only", "transit_factory_mini"],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        timeout=120,
    )
    built = tmp_path / "notebooks/transit_factory_mini.py"
    assert built.is_file()
    check_run = subprocess.run(
        [sys.executable, "-m", "marimo", "check", str(built)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert check_run.returncode == 0, check_run.stdout + check_run.stderr


def test_pending_mini_table_normalization_handles_mixed_ticket_spans():
    import wandb

    from forge_workshop_kit.media import wandb_table_data
    from forge_workshop_kit.pending import teaching

    cells = load_cells(ROOT, "pending_inc_mini")
    namespace = teaching.compile_code(cells[0].code)
    table_safe_comparison_rows = namespace["table_safe_comparison_rows"]

    mock_runs = {
        "starting": [
            {
                "case_id": "double-charge",
                "mission": "Refund duplicate inv-1 payment.",
                "draft": {"summary": "Refunded pay-2.", "resolution": "completed", "questions": []},
                "scores": {"task_success": True},
                "explanation_judgment": {"grounded": True, "complete": True, "reason": "Matches refund."},
                "trace": {
                    "url": "https://forge.coreweave.com/agent-lens/team/proj/conversations/conv1",
                    "trace_id": "trace1",
                    "conversation_id": "conv1",
                    "verified": True,
                    "stored_spans": 5,
                    "span_ids": {"stage-billing": ["s1", "s2"]},
                },
                "harness_fingerprint": "fp1",
                "stage_id": "stage-billing",
            },
            {
                "case_id": "missing-seat",
                "mission": "Add alex@example.test.",
                "draft": {
                    "summary": "Confirmed Alex membership after timeout.",
                    "resolution": "completed",
                    "questions": ["Need confirmation?"],
                },
                "scores": {"task_success": True},
                "explanation_judgment": {"grounded": True, "complete": True, "reason": "Read status."},
                "trace": {
                    "url": "https://forge.coreweave.com/agent-lens/team/proj/conversations/conv2",
                    "trace_id": "trace2",
                    "conversation_id": "conv2",
                    "verified": True,
                    "stored_spans": 6,
                    "span_ids": {"stage-onboarding": ["s3", "s4", "s5"]},
                },
                "harness_fingerprint": "fp1",
                "stage_id": "stage-onboarding",
            },
        ]
    }
    normalized = table_safe_comparison_rows(mock_runs)
    columns, data = wandb_table_data(normalized["starting"])
    table = wandb.Table(columns=columns, data=data)
    assert len(table.data) == 2
    assert normalized["starting"][0]["evidence"]["agent_lens"].endswith("/conv1")
    assert normalized["starting"][1]["prediction"]["questions_text"] == "Need confirmation?"
