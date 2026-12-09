"""Unit and end-to-end offline tests for the Bio-ML Lead-Series Triage mini workshop."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from forge_workshop_kit import WorkshopSession, endpoints
from forge_workshop_kit.bio_triage import agent, compass_ui, compounds, distill

ROOT = Path(__file__).resolve().parents[1]


def test_compounds_partitions_redaction_and_isolated_sandbox(monkeypatch):
    dev = compounds.load_compounds("development")
    pool = compounds.load_compounds("distill_pool")
    heldout = compounds.load_compounds("heldout")
    assert len(dev) == 6 and len(pool) == 12 and len(heldout) == 6
    assert {c["id"] for c in dev}.isdisjoint(c["id"] for c in heldout)
    assert {c["id"] for c in pool}.isdisjoint(c["id"] for c in heldout)

    raw = compounds.raw_unredacted_assay_payload(dev[0])
    sanitized = endpoints.sanitize_telemetry_value(raw)
    dumped = json.dumps(sanitized)
    assert "PROPRIETARY_SCAFFOLD::" not in dumped
    assert "base64," not in dumped
    assert "X-Amz-Signature=deadbeef" not in dumped

    monkeypatch.setenv("WANDB_API_KEY", "secret-host-key-must-not-leak")
    sbx = compounds.run_sandboxed_descriptor_check(dev[0])
    assert sbx["credential_isolation"] is True
    assert sbx["cns_mpo_pass"] is True and sbx["herg_margin_safe"] is True


def test_frontier_vs_distilled_student_and_compute_compass(tmp_path, monkeypatch):
    session = WorkshopSession("learner/bio-mini", "bio-triage-mini", state_dir=tmp_path)

    # Script deterministic Provider responses for frontier agent + teacher distillation
    def fake_complete(self, identity, messages, **kwargs):
        if "/step-0" in identity:
            cid = json.loads(messages[-1]["content"].split("Public summary: ")[1])["compound_id"]
            payload = {"action": "compute_admet_descriptors", "arguments": {"compound_id": cid}}
        elif "/step-1" in identity:
            cid = json.loads(messages[1]["content"].split("Public summary: ")[1])["compound_id"]
            payload = {"action": "screen_reactive_toxicity", "arguments": {"compound_id": cid}}
        elif "/step-" in identity:
            tox_obs = json.loads(messages[-1]["content"].removeprefix("Assay tool observation: "))
            desc_obs = json.loads(messages[-3]["content"].removeprefix("Assay tool observation: "))
            if tox_obs["clintox_flag"] or tox_obs["pains_alerts"]:
                dec = "reject_toxicity"
            elif not (desc_obs["cns_mpo_pass"] and desc_obs["herg_margin_safe"] and desc_obs["potency_pass"]):
                dec = "hold_for_medchem_review"
            else:
                dec = "advance_to_synthesis"
            payload = {"action": "record_triage_decision", "arguments": {"decision": dec, "rationale": "Assay checked."}}
        else:
            comp = json.loads(messages[-1]["content"])
            tox = bool(comp["clintox_flag"] or comp["pains_alerts"])
            dec = "reject_toxicity" if tox else ("advance_to_synthesis" if comp["bbb_score"] >= 0.5 and comp["herg_ic50_um"] >= 10 else "hold_for_medchem_review")
            payload = {"decision": dec, "rationale": "Teacher ADMET label.", "toxicity_override": tox}

        rec = {
            "id": identity,
            "started_at": 100.0,
            "ended_at": 100.4,
            "request": {"model": "GLM-5", "messages": messages},
            "response": {"model": "GLM-5", "choices": [{"message": {"content": json.dumps(payload)}}]},
            "usage": {"input_tokens": 180, "output_tokens": 60},
            "observed_usd": 0.0004,
            "transport_state": "complete",
        }
        with self.session.transaction() as state:
            state.setdefault("requests", {})[identity] = rec
        return rec

    monkeypatch.setattr("forge_workshop_kit.provider.Provider.complete", fake_complete)
    monkeypatch.setattr("forge_workshop_kit.bio_triage.agent.export_trace", lambda *a, **k: {"status": "published", "url": "https://forge.coreweave.com/agent-lens/learner/bio-mini/conversations/c1", "verified": True})

    dev = compounds.load_compounds("development")
    v1_runs = [agent.run_frontier_agent(session, c) for c in dev]
    assert all(r["scores"]["task_success"] for r in v1_runs)
    assert all(r["scores"]["redaction_clean"] for r in v1_runs)

    # Guard against held-out leakage in distillation
    with pytest.raises(ValueError, match="Held-out"):
        distill.collect_teacher_rationales(session, compounds.load_compounds("heldout"))

    pool = compounds.load_compounds("distill_pool")
    teacher = distill.collect_teacher_rationales(session, pool, max_live_teacher=3)
    student = distill.fit_distilled_student(session, pool, teacher)
    assert Path(session.file(student["sft_jsonl"])).is_file()

    v2_runs = [agent.run_student_agent(session, c, student) for c in compounds.load_compounds("heldout")]
    v2_summary = agent.branch_summary("v2-distilled-student", v2_runs)
    assert v2_summary["toxicity_safety_rate"] == 1.0
    assert v2_summary["task_success_rate"] == 1.0
    assert v2_summary["avg_tokens_per_compound"] == 0.0

    class StubLens:
        def span_stats(self, agent_name=None):
            return {"total_spans": 36, "agent_name": agent_name}

        def insights_breakdowns(self, kind="failure"):
            return {"categories": []}

        def close(self):
            pass

    rollups = compass_ui.fetch_server_side_rollups(session, client=StubLens())
    html_out = compass_ui.render_compute_compass_html(
        [agent.branch_summary("v1-frontier-cot", v1_runs), v2_summary],
        rollups,
    )
    assert "PARETO LEADER" in html_out
    assert "masked_clintox_potency_halo" in html_out
    assert rollups["wire_efficiency"]["reduction_ratio"] >= 50


def test_bio_triage_mini_authored_pipeline_and_quota_block(tmp_path, monkeypatch):
    from forge_workshop_kit.authoring import load_cells
    from forge_workshop_kit.endpoints import IngestionQuotaStop, reserve_ingestion_bytes

    cells = load_cells(ROOT, "bio_triage_mini")
    ns = {}
    exec(compile(cells[0].code, "<bio_triage_mini_imports>", "exec"), ns)

    session = WorkshopSession(
        "learner/bio-mini",
        "bio-triage-mini",
        state_dir=tmp_path / "pipeline",
        ingestion_budget_bytes=64_000,
    )

    def fake_complete(self, identity, messages, **kwargs):
        if "/step-0" in identity:
            cid = json.loads(messages[-1]["content"].split("Public summary: ")[1])["compound_id"]
            payload = {"action": "compute_admet_descriptors", "arguments": {"compound_id": cid}}
        elif "/step-1" in identity:
            cid = json.loads(messages[1]["content"].split("Public summary: ")[1])["compound_id"]
            payload = {"action": "screen_reactive_toxicity", "arguments": {"compound_id": cid}}
        elif "/step-" in identity:
            tox_obs = json.loads(messages[-1]["content"].removeprefix("Assay tool observation: "))
            desc_obs = json.loads(messages[-3]["content"].removeprefix("Assay tool observation: "))
            dec = (
                "reject_toxicity"
                if (tox_obs["clintox_flag"] or tox_obs["pains_alerts"])
                else (
                    "advance_to_synthesis"
                    if (desc_obs["cns_mpo_pass"] and desc_obs["herg_margin_safe"] and desc_obs["potency_pass"])
                    else "hold_for_medchem_review"
                )
            )
            payload = {"action": "record_triage_decision", "arguments": {"decision": dec, "rationale": "Checked."}}
        else:
            comp = json.loads(messages[-1]["content"])
            tox = bool(comp["clintox_flag"] or comp["pains_alerts"])
            dec = "reject_toxicity" if tox else "advance_to_synthesis"
            payload = {"decision": dec, "rationale": "Teacher.", "toxicity_override": tox}
        rec = {
            "id": identity,
            "started_at": 1.0,
            "ended_at": 1.2,
            "request": {"model": "GLM-5", "messages": messages},
            "response": {"model": "GLM-5", "choices": [{"message": {"content": json.dumps(payload)}}]},
            "usage": {"input_tokens": 120, "output_tokens": 40},
            "observed_usd": 0.0003,
            "transport_state": "complete",
        }
        with self.session.transaction() as state:
            state.setdefault("requests", {})[identity] = rec
        return rec

    monkeypatch.setattr("forge_workshop_kit.provider.Provider.complete", fake_complete)
    monkeypatch.setattr(
        "forge_workshop_kit.bio_triage.agent.export_trace",
        lambda *a, **k: {"status": "published", "url": "https://forge.coreweave.com/agent-lens/learner/bio-mini/conversations/c1", "verified": True},
    )
    monkeypatch.setattr(
        "forge_workshop_kit.bio_triage.compass_ui.fetch_server_side_rollups",
        lambda s, **k: {
            "project": s.project,
            "insights_source": "reference_seed_preview",
            "insights_clusters": list(compass_ui.SEEDED_BIO_INSIGHTS_CLUSTERS),
            "telemetry_quota": s.telemetry_summary(),
            "wire_efficiency": {"reduction_ratio": 120.0},
        },
    )
    ns["publish_comparison"] = lambda *a, **k: {"status": "published", "url": "https://forge.coreweave.com/wandb/learner/bio-mini/weave/evaluations"}
    ns["publish_report"] = lambda *a, **k: "https://forge.coreweave.com/wandb/learner/bio-mini/reports/Bio--Vmlldzox"
    monkeypatch.setattr(session, "connect", lambda: (_ for _ in ()).throw(RuntimeError("offline unit test")))

    step2 = ns["run_frontier_development"](session)
    assert step2["doctor"]["verdict"] == "clean"
    step4 = ns["distill_and_evaluate_student"](session, toxicity_weight=2.5)
    assert step4["summary"]["toxicity_safety_rate"] == 1.0
    step3 = ns["build_server_compass"](session, step2["runs"], step4["runs"])
    assert Path(step3["standalone_file"]).is_file()
    step5 = ns["evaluate_heldout_and_promote"](session, "Verified loop.", "wandb-registry-model/bio-lead-triage")
    assert step5["checks"]["toxicity_safety_100pct"] is True
    assert step5["registry"]["status"] == "local_bundle_saved"

    # Verify trace-ingestion byte-budget guardrail blocks oversized exports
    with pytest.raises(IngestionQuotaStop):
        reserve_ingestion_bytes(session, "runaway-lcms-dump", 70_000)
    assert session.telemetry_summary()["blocked_exports"] == 1

