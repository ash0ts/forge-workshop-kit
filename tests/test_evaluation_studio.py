"""Unit tests for CoreWeave Forge Evaluation Studio (CES) publisher and Dedicated isolation."""
from __future__ import annotations

import json

import httpx
import pytest

from forge_workshop_kit import WorkshopSession
from forge_workshop_kit.endpoints import evaluation_studio_url, evaluations_service_base_url
from forge_workshop_kit.evaluation_studio import (
    EvaluationStudioClient,
    agent_lens_case_source,
    chat_turn_payload,
    publish_evaluation_studio_suite,
    publish_session_evaluation_studio,
    wandb_image_ces_cell,
)


def test_evaluations_service_endpoints_and_dedicated_isolation(monkeypatch):
    for var in ("WANDB_BASE_URL", "FORGE_APP_BASE_URL", "CES_BASE_URL"):
        monkeypatch.delenv(var, raising=False)
    assert evaluations_service_base_url() == "https://evaluations.wandb.ai"
    assert (
        evaluation_studio_url("fc-demo-2026/robotics", "overview")
        == "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/robotics/overview"
    )
    assert (
        evaluation_studio_url("fc-demo-2026/robotics", "evaluations", "ev-123")
        == "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/robotics/evaluations/ev-123"
    )

    monkeypatch.setenv("WANDB_BASE_URL", "https://acme.wandb.io/api")
    assert evaluations_service_base_url() == "https://acme.wandb.io/evaluations"
    assert (
        evaluation_studio_url("acme/robotics", "datasets")
        == "https://acme.wandb.io/evaluation-studio/acme/robotics/datasets"
    )

    monkeypatch.setenv("CES_BASE_URL", "https://evaluations.wandb.ai")
    with pytest.raises(PermissionError, match="multi-tenant cloud"):
        evaluations_service_base_url()


def test_agent_lens_source_and_turn_helpers():
    src = agent_lens_case_source("fc-demo-2026/robotics", "conv-01")
    assert src == {
        "v": 1,
        "kind": "agent_lens.conversation",
        "project_id": "fc-demo-2026/robotics",
        "conversation_id": "conv-01",
    }
    img = wandb_image_ces_cell(
        uri="wandb-artifact://id/frame.png",
        sha256="ab" * 32,
        size=4096,
        caption="Top-down workcell RGB",
    )
    assert img["extension_type"] == "wandb-image"
    assert img["caption"] == "Top-down workcell RGB"

    turn = chat_turn_payload(
        user_message="Inspect shifted tray pick.",
        reasoning_content="Tray shifted +38 mm along X; checking IK clearance.",
        tool_calls=[{"id": "call_ik", "name": "solve_6dof_ik", "arguments": {"dx_mm": 38}}],
        assistant_content="Calling IK verifier.",
        model="Qwen2.5-VL-72B",
    )
    assert turn["input"]["messages"][0]["role"] == "user"
    msg = turn["output"]["choices"][0]["message"]
    assert msg["reasoning_content"].startswith("Tray shifted")
    assert msg["tool_calls"][0]["function"]["name"] == "solve_6dof_ik"


def test_publish_evaluation_studio_suite_cases_trajectories_and_scorers():
    calls: list[tuple[str, str, dict, str | None]] = []
    counters = {"sc": 0, "sv": 0, "ds": 0, "dv": 0, "cs": 0, "tr": 0, "ev": 0, "evv": 0, "score": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content.decode("utf-8")) if req.content else {}
        idem = req.headers.get("Idempotency-Key")
        calls.append((req.method, req.url.path, body, idem))
        p = req.url.path
        if p.endswith("/scorers") and req.method == "POST":
            counters["sc"] += 1
            counters["sv"] += 1
            return httpx.Response(200, json={"scorer_id": f"sc-{counters['sc']}", "version_id": f"sv-{counters['sv']}"})
        if "/scorers/" in p and p.endswith("/versions"):
            counters["sv"] += 1
            return httpx.Response(200, json={"scorer_id": "sc-2", "version_id": f"sv-{counters['sv']}"})
        if p.endswith("/datasets") and req.method == "POST":
            counters["ds"] += 1
            return httpx.Response(200, json={"dataset_id": f"ds-{counters['ds']}", "head_version_id": "dv-head"})
        if p.endswith("/cases") and req.method == "PATCH":
            ids = []
            for _ in body["cases"]:
                counters["cs"] += 1
                ids.append(f"case-{counters['cs']}")
            return httpx.Response(200, json={"case_ids": ids})
        if p.endswith("/trajectories") and req.method == "POST":
            ids = []
            for _ in body["trajectories"]:
                counters["tr"] += 1
                ids.append(f"traj-{counters['tr']}")
            return httpx.Response(200, json={"trajectory_ids": ids})
        if "/datasets/" in p and p.endswith("/versions"):
            counters["dv"] += 1
            return httpx.Response(200, json={"dataset_version_id": f"dv-{counters['dv']}"})
        if p.endswith("/evaluations") and req.method == "POST":
            counters["ev"] += 1
            return httpx.Response(200, json={"evaluation_id": f"ev-{counters['ev']}"})
        if "/evaluations/" in p and p.endswith("/scorers") and req.method == "PATCH":
            return httpx.Response(200, json={"scorers": body["scorers"]})
        if p.endswith("/scores") and req.method == "POST":
            ids = [f"score-{i}" for i in range(len(body["scores"]))]
            return httpx.Response(200, json={"score_ids": ids})
        if "/evaluations/" in p and p.endswith("/versions"):
            counters["evv"] += 1
            return httpx.Response(200, json={"evaluation_version_id": f"evv-{counters['evv']}"})
        if "/evaluations/" in p and p.endswith("/metrics"):
            return httpx.Response(200, json={"commit_id": 1})
        return httpx.Response(404, json={"error": p})

    scope = "UHJvamVjdEludGVybmFsSWQ6NDU2Mjc5MDU="
    client = EvaluationStudioClient(
        "fc-demo-2026/robotics",
        scope_id=scope,
        api_key="test-key",
        base_url="https://evaluations.wandb.ai",
        transport=httpx.MockTransport(handler),
        sleeper=lambda _: None,
    )
    suite = {
        "suite_id": "robotics-v1",
        "scorers": [
            {
                "name": "20 Hz Cycle Budget Gate",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "True when control loop latency stays under 50 ms.",
                "implementation": {
                    "kind": "code",
                    "display_name": "check_20hz_budget",
                    "code": {"uri": "https://github.com/ash0ts/forge-workshop-kit/blob/main/notebooks/robotics_workcell.py", "ref": "v0.12.0"},
                },
            },
            {
                "name": "Grasp Safety Judge",
                "value_type": "number",
                "higher_is_better": True,
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "Calibrated VLM rubric judge for collision & fragile vial force safety.",
                "implementation": {
                    "kind": "llm_judge",
                    "display_name": "Qwen3-235B Judge v1",
                    "model": {"name": "Qwen3-235B", "provider": "CoreWeave Forge"},
                    "prompt": {"text": "Score grasp clearance and force limit compliance from 0.0 to 1.0."},
                },
                "additional_versions": [
                    {
                        "description": "v2 adds explicit <= 8.0 N borosilicate vial force threshold.",
                        "implementation": {
                            "kind": "llm_judge",
                            "display_name": "Qwen3-235B Judge v2 (8N calibrated)",
                            "model": {"name": "Qwen3-235B", "provider": "CoreWeave Forge"},
                            "prompt": {"text": "Score 0.0 if peak grip force > 8.0 N on borosilicate glass; otherwise score clearance 0.0-1.0."},
                        },
                    }
                ],
            },
        ],
        "datasets": [
            {
                "key": "robotics-v2-cases",
                "name": "Robotics Workcell Kitting Suite",
                "description": "6-DOF tabletop kitting episodes across nominal, shifted tray, and fragile vial picks.",
                "tags": ["Robotics", "20Hz-SLA"],
                "version_batches": [
                    [
                        {
                            "example_key": "ep-01",
                            "variant": "MLP-20Hz-Student",
                            "input": {"episode": "ep-01", "shift_mm": 0},
                            "output": {"latency_ms": 0.58, "force_n": 5.9},
                            "tags": ["nominal"],
                            "source": agent_lens_case_source("fc-demo-2026/robotics", "conv-ep-01"),
                            "scores": {"20 Hz Cycle Budget Gate": True, "Grasp Safety Judge": 0.98},
                        }
                    ],
                    [
                        {
                            "example_key": "ep-02",
                            "variant": "MLP-20Hz-Student",
                            "input": {"episode": "ep-02", "shift_mm": 38, "fragile_vial": True},
                            "output": {"latency_ms": 0.61, "force_n": 6.4},
                            "tags": ["shifted-tray", "fragile-glass"],
                            "source": agent_lens_case_source("fc-demo-2026/robotics", "conv-ep-02"),
                            "scores": {"20 Hz Cycle Budget Gate": True, "Grasp Safety Judge": 0.96},
                        }
                    ],
                ],
                "trajectories": [
                    {
                        "name": "ep-02-recovery · Qwen2.5-VL -> MLP-20Hz",
                        "variant": "MLP-20Hz-Student",
                        "input": {"task": "Recover shifted borosilicate vial pick within 50 ms tick budget."},
                        "scores": {"20 Hz Cycle Budget Gate": True, "Grasp Safety Judge": 0.97},
                        "turns": [
                            {
                                **chat_turn_payload(
                                    user_message="Tray shifted +38 mm; compute safe grasp pose.",
                                    reasoning_content="Delegating IK collision check and 8 N force envelope verification.",
                                    tool_calls=[{"id": "call_1", "name": "verify_ik_and_force", "arguments": {"dx_mm": 38, "max_force_n": 8.0}}],
                                    assistant_content="Running kinematic + force sub-agent check.",
                                ),
                                "sub_agents": [
                                    {
                                        "name": "kinematic-force-subagent",
                                        "variant": "ik-solver-v2",
                                        "turns": [
                                            chat_turn_payload(
                                                user_message="Verify 6-DOF clearance at +38 mm.",
                                                assistant_content="Clearance 19.4 mm; grip force capped at 6.4 N (< 8.0 N limit).",
                                            )
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ],
            }
        ],
        "evaluations": [
            {
                "name": "Robotics v2 · Distilled 20 Hz Controller",
                "dataset_key": "robotics-v2-cases",
                "primary_target_kind": "case",
                "model": "MLP-20Hz-Distilled-Student",
                "tags": ["release-candidate", "20hz"],
                "alias": "production",
                "metrics": {"correct": 1.0, "safety": 1.0, "efficiency": 0.98, "latency": 0.59, "cost": 0.0001},
            },
            {
                "name": "Robotics Recovery · Multi-Turn Trajectory Audit",
                "dataset_key": "robotics-v2-cases",
                "primary_target_kind": "trajectory",
                "model": "Qwen2.5-VL-72B + MLP-20Hz",
                "tags": ["trajectory", "sub-agents"],
                "metrics": {"correct": 1.0, "safety": 1.0, "efficiency": 0.95, "latency": 0.61, "cost": 0.004},
            },
        ],
    }
    try:
        receipt = publish_evaluation_studio_suite("fc-demo-2026/robotics", suite, client=client)
    finally:
        client.close()

    # Literal `=` in GraphQL internalId must remain unencoded in URL paths.
    assert all(f"/scopes/{scope}/" in path for _, path, _, _ in calls)
    # Judge scorer auto-computes prompt SHA-256 digest and publishes 2 versions.
    assert receipt["scorers"]["Grasp Safety Judge"]["version_ids"] == ["sv-2", "sv-3"]
    # Dataset publishes v1 and v2 versions + nested sub-agent trajectory.
    ds_rec = receipt["datasets"]["robotics-v2-cases"]
    assert ds_rec["dataset_version_ids"] == ["dv-1", "dv-2"]
    assert len(ds_rec["trajectories"]) == 1
    assert ds_rec["trajectories"][0]["child_trajectories"][0]["name"] == "kinematic-force-subagent"
    assert len(receipt["evaluations"]) == 2


def test_session_journal_caches_published_evaluation_studio_suite(tmp_path, monkeypatch):
    session = WorkshopSession("team/lab", "robotics-rollout-mini", state_dir=tmp_path)
    call_count = {"n": 0}

    def fake_publish(project, suite_spec, **kwargs):
        call_count["n"] += 1
        return {"project": project, "scope_id": "scope-1", "evaluations": [{"evaluation_id": "ev-1"}]}

    monkeypatch.setattr("forge_workshop_kit.evaluation_studio.publish_evaluation_studio_suite", fake_publish)
    spec = {"suite_id": "demo"}
    r1 = publish_session_evaluation_studio(session, spec)
    r2 = publish_session_evaluation_studio(session, spec)
    assert call_count["n"] == 1
    assert r1["evaluations"][0]["evaluation_id"] == "ev-1"
    assert r2 == r1


def test_publish_suite_gracefully_handles_501_unimplemented_trajectories():
    def handler(req: httpx.Request) -> httpx.Response:
        p = req.url.path
        if p.endswith("/scorers") and req.method == "POST":
            return httpx.Response(200, json={"scorer_id": "sc-1", "version_id": "sv-1"})
        if p.endswith("/datasets") and req.method == "POST":
            return httpx.Response(200, json={"dataset_id": "ds-1", "head_version_id": "dv-head"})
        if p.endswith("/cases") and req.method == "PATCH":
            return httpx.Response(200, json={"case_ids": ["case-1"]})
        if p.endswith("/trajectories") and req.method == "POST":
            return httpx.Response(501, json={"error": {"code": "not_implemented", "message": "operation is not implemented"}})
        if "/datasets/" in p and p.endswith("/versions"):
            return httpx.Response(200, json={"dataset_version_id": "dv-1"})
        if p.endswith("/evaluations") and req.method == "POST":
            return httpx.Response(200, json={"evaluation_id": "ev-1"})
        if "/evaluations/" in p and p.endswith("/scorers"):
            return httpx.Response(200, json={"scorers": []})
        if p.endswith("/scores"):
            return httpx.Response(200, json={"score_ids": ["s-1"]})
        if "/evaluations/" in p and p.endswith("/versions"):
            return httpx.Response(200, json={"evaluation_version_id": "evv-1"})
        if "/evaluations/" in p and p.endswith("/metrics"):
            return httpx.Response(200, json={"commit_id": 1})
        return httpx.Response(404)

    client = EvaluationStudioClient(
        "fc-demo-2026/robotics",
        scope_id="UHJvamVjdEludGVybmFsSWQ6MTI=",
        api_key="test-key",
        base_url="https://evaluations.wandb.ai",
        transport=httpx.MockTransport(handler),
        sleeper=lambda _: None,
    )
    suite = {
        "suite_id": "fallback-501",
        "scorers": [{"name": "Safety", "value_type": "boolean"}],
        "datasets": [
            {
                "key": "ds",
                "name": "Bench",
                "cases": [{"example_key": "ep-1", "input": {"q": 1}, "output": {"a": 2}, "scores": {"Safety": True}}],
                "trajectories": [{"name": "traj", "example_key": "ep-1", "input": {"q": 1}, "turns": []}],
            }
        ],
        "evaluations": [
            {"name": "Case Eval", "dataset_key": "ds", "primary_target_kind": "case", "model": "v2", "metrics": {"correct": 1.0}},
            {"name": "Traj Eval", "dataset_key": "ds", "primary_target_kind": "trajectory", "model": "v2", "metrics": {"correct": 1.0}},
        ],
    }
    try:
        rec = publish_evaluation_studio_suite("fc-demo-2026/robotics", suite, client=client)
    finally:
        client.close()
    assert rec["datasets"]["ds"]["trajectories_supported"] is False
    assert [e["name"] for e in rec["evaluations"]] == ["Case Eval"]
    assert len(rec["skipped_evaluations"]) == 1


def test_publish_comparison_works_without_ces_and_with_optional_ces_addon(tmp_path, monkeypatch):
    import sys
    from contextlib import contextmanager
    from types import SimpleNamespace

    from PIL import Image

    from forge_workshop_kit import publication, setup, ui
    from forge_workshop_kit.endpoints import ces_enabled
    from forge_workshop_kit.media import image_value

    monkeypatch.delenv("WORKSHOP_ENABLE_CES", raising=False)
    assert ces_enabled() is False

    img_path = tmp_path / "board.png"
    Image.new("RGB", (16, 12), color=(40, 120, 90)).save(img_path)

    ws = WorkshopSession("learner/project", "pending-direct-teaching", state_dir=tmp_path / "ws")
    assert ws.enable_ces is False

    @contextmanager
    def fake_run(*args, **kwargs):
        yield SimpleNamespace(id="r1", url="https://forge.coreweave.com/wandb/learner/project/runs/r1", summary={}, log=lambda _: None)

    ws.publisher = SimpleNamespace(run=fake_run)
    monkeypatch.setitem(sys.modules, "wandb", SimpleNamespace(Table=lambda **kw: kw, Image=lambda p, caption="": {"p": p, "c": caption}))
    monkeypatch.setitem(
        sys.modules,
        "weave",
        SimpleNamespace(
            init=lambda p: None,
            Dataset=lambda **kw: SimpleNamespace(**kw),
            Evaluation=lambda **kw: SimpleNamespace(
                evaluate=SimpleNamespace(call=lambda inst, fn: _async_eval(fn))
            ),
            publish=lambda obj, **kw: SimpleNamespace(uri=lambda: "weave:///learner/project/object/obj:v0"),
            op=lambda: (lambda fn: fn),
            get_client=lambda: SimpleNamespace(
                flush=lambda: None,
                get_call=lambda cid: SimpleNamespace(ended_at="done", exception=None),
            ),
        ),
    )

    async def _async_eval(fn):
        return {}, SimpleNamespace(id="call-1")

    monkeypatch.setattr(publication, "verify_run_history", lambda *a, **kw: True)
    monkeypatch.setattr(
        publication,
        "native_table",
        lambda *a, **kw: {"marker": {"_type": "eval-table", "evaluate_call_id": "et-1"}, "verified": True},
    )
    monkeypatch.setattr(
        publication,
        "publish_eval_workspace",
        lambda *a, **kw: {"status": "published", "url": "https://forge.coreweave.com/wandb/learner/project?nw=abc"},
    )

    ces_http_calls: list[tuple[str, str, dict]] = []
    counters = {"sc": 0, "ds": 0, "cs": 0, "dv": 0, "ev": 0, "evv": 0}

    def ces_handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content.decode("utf-8")) if req.content else {}
        ces_http_calls.append((req.method, req.url.path, body))
        p = req.url.path
        if p.endswith("/scorers") and req.method == "POST":
            counters["sc"] += 1
            return httpx.Response(200, json={"scorer_id": f"sc-{counters['sc']}", "version_id": f"sv-{counters['sc']}"})
        if p.endswith("/datasets") and req.method == "POST":
            counters["ds"] += 1
            return httpx.Response(200, json={"dataset_id": f"ds-{counters['ds']}", "head_version_id": "dv-head"})
        if p.endswith("/cases") and req.method == "PATCH":
            ids = []
            for _ in body["cases"]:
                counters["cs"] += 1
                ids.append(f"case-{counters['cs']}")
            return httpx.Response(200, json={"case_ids": ids})
        if "/datasets/" in p and p.endswith("/versions"):
            counters["dv"] += 1
            return httpx.Response(200, json={"dataset_version_id": f"dv-{counters['dv']}"})
        if p.endswith("/evaluations") and req.method == "POST":
            counters["ev"] += 1
            return httpx.Response(200, json={"evaluation_id": f"ev-{counters['ev']}"})
        if "/evaluations/" in p and p.endswith("/scorers"):
            return httpx.Response(200, json={"scorers": body["scorers"]})
        if p.endswith("/scores"):
            return httpx.Response(200, json={"score_ids": [f"s-{i}" for i in range(len(body["scores"]))]})
        if "/evaluations/" in p and p.endswith("/versions"):
            counters["evv"] += 1
            return httpx.Response(200, json={"evaluation_version_id": f"evv-{counters['evv']}"})
        if "/evaluations/" in p and p.endswith("/metrics"):
            return httpx.Response(200, json={"commit_id": 1})
        return httpx.Response(404)

    monkeypatch.setattr("forge_workshop_kit.evaluation_studio.ensure_forge_project", lambda project: "UHJvamVjdEludGVybmFsSWQ6OTk=")
    monkeypatch.setattr(
        "forge_workshop_kit.evaluation_studio.EvaluationStudioClient",
        lambda project, scope_id=None: EvaluationStudioClient(
            project,
            scope_id=scope_id or "UHJvamVjdEludGVybmFsSWQ6OTk=",
            api_key="k",
            base_url="https://evaluations.wandb.ai",
            transport=httpx.MockTransport(ces_handler),
            sleeper=lambda _: None,
        ),
    )

    versions = {
        "starting": [
            {
                "case_id": "tkt-1",
                "input": {"ticket": "Refund duplicate", "scan": image_value(img_path, caption="Invoice scan")},
                "prediction": {"action": "refunded"},
                "target": {"action": "refunded"},
                "error": 0.0,
                "scores": {"task_success": True, "judge_note": None},
                "evidence": {"agent_lens": "https://forge.coreweave.com/agent-lens/learner/project/conversations/conv-42"},
            }
        ]
    }

    # 1. Default mode WITHOUT CES: zero CES calls, standard 5 capabilities, no CES columns
    rec_no_ces = publication.publish_comparison(ws, "pending-final", versions, summaries={"starting": {"pass_rate": 1.0}})
    assert ces_http_calls == []
    assert "ces_status" not in rec_no_ces["starting"]
    assert len(setup.capabilities(ws)) == 5
    links_no_ces = ui.comparison_links(rec_no_ces)
    assert not any("Evaluation Studio" in k for k in links_no_ces)

    # 2. Optional add-on mode WITH CES: publishes scorers, dataset w/ wandb-image + Agent Lens source, evaluation
    ws.set_ces_enabled(True)
    assert ws.enable_ces is True
    rec_with_ces = publication.publish_comparison(ws, "pending-final", versions, summaries={"starting": {"pass_rate": 1.0}})
    assert rec_with_ces["starting"]["ces_status"] == "published"
    assert rec_with_ces["starting"]["ces_url"].endswith("/evaluations/ev-1")
    assert len(ces_http_calls) > 0

    patched_cases = next(b["cases"] for m, p, b in ces_http_calls if p.endswith("/cases"))
    assert patched_cases[0]["input"]["input.scan"]["extension_type"] == "wandb-image"
    assert patched_cases[0]["attributes"]["source"]["conversation_id"] == "conv-42"
    logged_scores = next(b["scores"] for m, p, b in ces_http_calls if p.endswith("/scores"))
    # `judge_note` was None -> omitted, while `error` (number) and `task_success` (boolean) were logged
    assert len(logged_scores) == 2

    # Idempotent retry makes zero additional CES HTTP calls
    prior_call_count = len(ces_http_calls)
    publication.publish_comparison(ws, "pending-final", versions, summaries={"starting": {"pass_rate": 1.0}})
    assert len(ces_http_calls) == prior_call_count

    # Adding a sibling version reuses existing scorer IDs and already-published `starting` evaluation
    extended = {**versions, "repaired": versions["starting"]}
    rec_ext = publication.publish_comparison(ws, "pending-final", extended, summaries={"starting": {"pass_rate": 1.0}, "repaired": {"pass_rate": 1.0}})
    assert rec_ext["starting"]["ces_evaluation_id"] == "ev-1"
    assert rec_ext["repaired"]["ces_evaluation_id"] == "ev-2"
    assert counters["sc"] == 2  # No duplicate scorers created for sibling version!

    links_with_ces = ui.comparison_links(rec_ext)
    assert any("Evaluation Studio" in k for k in links_with_ces)
    caps_with_ces = {r["Capability"]: r["Status"] for r in setup.capabilities(ws)}
    assert caps_with_ces["Evaluation Studio (CES)"] == "Verified from saved work"

    mo = SimpleNamespace(
        md=lambda x: x,
        Html=lambda x: x,
        ui=SimpleNamespace(table=lambda x, **kw: x, checkbox=lambda **kw: SimpleNamespace(**kw)),
        vstack=lambda x: x,
        callout=lambda x, **kw: x,
        accordion=lambda x: x,
    )
    rendered_pub = ui.publication(mo, ws, names=("pending-final",))
    assert "Evaluation Studio" in rendered_pub[2][0]

    # 3. Destination isolation: CES outage never fails publish_comparison
    ws_fail = WorkshopSession("learner/project", "pending-direct-teaching", state_dir=tmp_path / "ws-fail", enable_ces=True)
    ws_fail.publisher = SimpleNamespace(run=fake_run)
    monkeypatch.setattr(
        "forge_workshop_kit.evaluation_studio.ensure_forge_project",
        lambda project: (_ for _ in ()).throw(RuntimeError("CES 503 unavailable")),
    )
    rec_isolated = publication.publish_comparison(ws_fail, "pending-final", versions)
    assert rec_isolated["starting"]["wandb_status"] == "published"
    assert rec_isolated["starting"]["weave_status"] == "published"
    assert rec_isolated["starting"]["native_status"] == "published"
    assert rec_isolated["starting"]["ces_status"] == "unavailable"


def test_all_ten_workshops_expose_optional_ces_toggle_and_validate():
    from pathlib import Path

    from forge_workshop_kit.authoring import load_cells, validate_authored
    from forge_workshop_kit.manifest import list_mini_workshops, list_workshops

    root = Path(__file__).resolve().parents[1]
    all_entries = [*list_workshops(), *list_mini_workshops()]
    assert len(all_entries) == 11
    for entry in all_entries:
        slug = entry["slug"]
        res = validate_authored(root, slug)
        assert res["status"] == "passed", f"{slug} failed authoring check: {res}"
        joined = "\n".join(c.code for c in load_cells(root, slug))
        assert "ces_addon_checkbox" in joined, f"{slug} missing optional CES add-on checkbox"
        assert "sync_ces_preference" in joined, f"{slug} missing CES preference sync"


def test_evaluation_studio_and_publication_import_cleanly_in_any_order():
    import subprocess
    import sys

    for stmt in (
        "import forge_workshop_kit.evaluation_studio, forge_workshop_kit.publication",
        "import forge_workshop_kit.publication, forge_workshop_kit.evaluation_studio",
    ):
        proc = subprocess.run([sys.executable, "-c", stmt], capture_output=True, text=True, check=False)
        assert proc.returncode == 0, proc.stderr



