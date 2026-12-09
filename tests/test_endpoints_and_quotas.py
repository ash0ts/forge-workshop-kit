"""Tests for Dedicated endpoint isolation, actor personas, payload hygiene, and ingestion quotas."""
from __future__ import annotations

import httpx
import pytest

from forge_workshop_kit import WorkshopSession, agent_lens, aria_client
from forge_workshop_kit.endpoints import (
    IngestionQuotaStop,
    agent_lens_api_base_url,
    aria_base_url,
    forge_app_base_url,
    inference_base_url,
    reserve_ingestion_bytes,
    resolve_actor_persona,
    sanitize_telemetry_value,
    trace_server_base_url,
)
from forge_workshop_kit.provider import MODEL, Provider


def test_default_cloud_endpoints_match_multitenant_hosts(monkeypatch):
    for var in (
        "WANDB_BASE_URL",
        "FORGE_APP_BASE_URL",
        "WF_TRACE_SERVER_URL",
        "AGENT_LENS_API_BASE_URL",
        "WANDB_INFERENCE_BASE_URL",
        "WB_AGENT_BASE_URL",
    ):
        monkeypatch.delenv(var, raising=False)
    assert forge_app_base_url() == "https://forge.coreweave.com"
    assert trace_server_base_url() == "https://trace.wandb.ai"
    assert agent_lens_api_base_url() == "https://forge.coreweave.com/api/pulse/"
    assert inference_base_url() == "https://api.inference.wandb.ai"
    assert aria_base_url() == "https://wb-agent.wandb.ai"


def test_dedicated_base_url_blocks_implicit_cloud_credential_leaks(monkeypatch):
    monkeypatch.setenv("WANDB_BASE_URL", "https://acme.wandb.io/api")
    monkeypatch.delenv("FORGE_APP_BASE_URL", raising=False)
    monkeypatch.delenv("WF_TRACE_SERVER_URL", raising=False)
    monkeypatch.delenv("WANDB_INFERENCE_BASE_URL", raising=False)
    monkeypatch.delenv("WB_AGENT_BASE_URL", raising=False)

    assert forge_app_base_url() == "https://acme.wandb.io"
    assert trace_server_base_url() == "https://acme.wandb.io/traces"
    assert agent_lens_api_base_url() == "https://acme.wandb.io/api/pulse/"

    with pytest.raises(PermissionError, match="WANDB_INFERENCE_BASE_URL"):
        inference_base_url()
    with pytest.raises(PermissionError, match="Multi-tenant Cloud"):
        aria_base_url()

    # Pointing a Dedicated workspace back at multi-tenant cloud services is blocked.
    monkeypatch.setenv("FORGE_APP_BASE_URL", "https://forge.coreweave.com")
    with pytest.raises(PermissionError, match="multi-tenant cloud"):
        forge_app_base_url()
    monkeypatch.setenv("FORGE_APP_BASE_URL", "https://forge.acme.internal")
    assert forge_app_base_url() == "https://forge.acme.internal"

    # Explicit Dedicated inference & ARIA endpoints work cleanly.
    monkeypatch.setenv("WANDB_INFERENCE_BASE_URL", "https://inference.acme.internal")
    monkeypatch.setenv("WB_AGENT_BASE_URL", "https://aria.acme.internal")
    assert inference_base_url() == "https://inference.acme.internal"
    assert aria_base_url() == "https://aria.acme.internal"

    seen_hosts = []
    client = aria_client.AriaClient(
        api_key="DEDICATED_KEY",
        transport=httpx.MockTransport(
            lambda req: seen_hosts.append(req.url.host)
            or httpx.Response(
                202,
                json={
                    "id": "t-1",
                    "thread_id": "th-1",
                    "state": "queued",
                    "wandb_entity": "acme",
                    "wandb_project": "bio",
                },
            )
        ),
    )
    try:
        client.submit({"entity": "acme", "project": "bio", "user_prompt": []})
    finally:
        client.close()
    assert seen_hosts == ["aria.acme.internal"]


def test_actor_persona_resolution_and_provider_recording(tmp_path, monkeypatch):
    for var in ("WORKSHOP_ACTOR_PERSONA", "WANDB_SERVICE_ACCOUNT", "CODEX_SANDBOX", "CLAUDECODE", "OPENCODE"):
        monkeypatch.delenv(var, raising=False)
    assert resolve_actor_persona() == "human_interactive"

    monkeypatch.setenv("CODEX_SANDBOX", "seatbelt")
    assert resolve_actor_persona() == "coding_agent"

    monkeypatch.setenv("WANDB_SERVICE_ACCOUNT", "1")
    assert resolve_actor_persona() == "service_account"

    with pytest.raises(ValueError, match="Actor persona"):
        resolve_actor_persona("untrusted_guest")

    monkeypatch.delenv("WANDB_SERVICE_ACCOUNT", raising=False)
    monkeypatch.setattr("forge_workshop_kit.provider.credentials", lambda: "test-key")
    session = WorkshopSession("team/lab", "pending-direct-teaching", state_dir=tmp_path, actor_persona="coding_agent")
    prov = Provider(
        session,
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                200,
                json={"model": MODEL, "choices": [{"message": {"content": "{}"}}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}},
            )
        ),
        sleeper=lambda _: None,
    )
    rec = prov.complete("req-1", [{"role": "user", "content": "hi"}])
    assert rec["actor_persona"] == "coding_agent"


def test_payload_sanitization_redacts_presigned_urls_blobs_and_sensitive_keys():
    blob = "data:image/png;base64," + ("A" * 120)
    signed = "https://storage.googleapis.com/assay-bucket/plate1.parquet?X-Goog-Algorithm=GOOG4-RSA-SHA256&X-Goog-Signature=deadbeef1234"
    raw = {
        "compound_id": "CMP-104",
        "proprietary_smiles": "CC1=C(C=C(C=C1)NC(=O)C2=CC=C(C=C2)CN3CCN(CC3)C)NC4=NC=CC(=N4)C5=CN=CC=C5",
        "download_url": signed,
        "micrograph": blob,
        "public_ic50_nm": 18.4,
    }
    cleaned, stats = sanitize_telemetry_value(raw)
    assert cleaned["compound_id"] == "CMP-104"
    assert cleaned["public_ic50_nm"] == 18.4
    assert cleaned["proprietary_smiles"] == "[REDACTED_SENSITIVE_FIELD]"
    assert "X-Goog-Signature" not in cleaned["download_url"]
    assert "[REDACTED_PRESIGNED_QUERY]" in cleaned["download_url"]
    assert cleaned["micrograph"].startswith("[REDACTED_INLINE_DATA_URI:")
    assert stats == {
        "presigned_urls_redacted": 1,
        "inline_blobs_redacted": 1,
        "sensitive_fields_redacted": 1,
    }


def test_workspace_ingestion_byte_quota_is_idempotent_and_blocks_runaway_exports(tmp_path):
    session = WorkshopSession("team/quota-guard", "bio-triage-mini", state_dir=tmp_path, ingestion_budget_bytes=2048)
    r1 = reserve_ingestion_bytes(session, "trace/one", 900, {"presigned_urls_redacted": 1}, largest_span_bytes=400)
    assert r1["used_bytes"] == 900
    # Retrying the same trace export key never double-charges bytes.
    r1_retry = reserve_ingestion_bytes(session, "trace/one", 900, {"presigned_urls_redacted": 1}, largest_span_bytes=400)
    assert r1_retry["used_bytes"] == 900

    # Oversized single span fails immediately.
    with pytest.raises(IngestionQuotaStop, match="per-span hygiene cap"):
        reserve_ingestion_bytes(session, "trace/giant-span", 500, largest_span_bytes=800, max_span_bytes=600)

    # Exceeding workspace quota stops before network export and records blocked_exports.
    with pytest.raises(IngestionQuotaStop, match="telemetry ingestion quota"):
        reserve_ingestion_bytes(session, "trace/overflow", 1500, largest_span_bytes=400)

    summary = session.telemetry_summary()
    assert summary["used_bytes"] == 900
    assert summary["blocked_exports"] == 2
    assert summary["redactions"]["presigned_urls_redacted"] == 1


def test_lens_client_server_side_aggregation_methods():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, str(request.url)))
        if request.url.path.endswith("/agents/spans/stats"):
            return httpx.Response(200, json={"buckets": [{"p50_ms": 410, "p95_ms": 920, "total_tokens": 1840}]})
        if request.url.path.endswith("/insights/category-breakdowns"):
            return httpx.Response(200, json={"data": [{"category_id": "tox-fn", "title": "Missed reactive PAINS alert", "turn_count": 14}]})
        if "/example-turns" in request.url.path:
            return httpx.Response(200, json={"data": [{"trace_id": "tr-1", "conversation_id": "cv-1"}]})
        if request.url.path.endswith("/instrumentation/health"):
            return httpx.Response(200, json={"data": {"span_count": 4, "issues": []}})
        return httpx.Response(404)

    client = agent_lens.LensClient("acme/bio-lab", api_key="test-key", transport=httpx.MockTransport(handler))
    try:
        stats = client.span_stats(agent_name="lead-triage-chemist")
        assert stats["buckets"][0]["p95_ms"] == 920
        cats = client.insights_breakdowns(agent_name="lead-triage-chemist")
        assert cats[0]["category_id"] == "tox-fn"
        turns = client.insights_example_turns("tox-fn", limit=5)
        assert turns[0]["conversation_id"] == "cv-1"
        health = client.diagnose_health(conversation_id="cv-1")
        assert health["span_count"] == 4
    finally:
        client.close()
    assert len(seen) == 4
