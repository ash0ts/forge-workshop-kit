"""Dedicated-ready Forge service URLs, actor persona attribution, and telemetry quotas.

Importing this module performs no network requests or authentication lookups.
When WANDB_BASE_URL targets a Dedicated or single-tenant cluster, multi-tenant
SaaS hosts are never used implicitly, preventing cross-boundary credential leaks.
"""
from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from urllib.parse import quote, urlparse, urlunparse

DEFAULT_CLOUD_WANDB_URL = "https://api.wandb.ai"
DEFAULT_CLOUD_FORGE_URL = "https://forge.coreweave.com"
DEFAULT_CLOUD_TRACE_URL = "https://trace.wandb.ai"
DEFAULT_CLOUD_EVALUATIONS_URL = "https://evaluations.wandb.ai"
DEFAULT_CLOUD_INFERENCE_URL = "https://api.inference.wandb.ai"
DEFAULT_CLOUD_ARIA_URL = "https://wb-agent.wandb.ai"

MULTITENANT_WANDB_HOSTS = frozenset({"api.wandb.ai", "wandb.ai"})
MULTITENANT_SERVICE_HOSTS = frozenset({
    "api.wandb.ai",
    "wandb.ai",
    "forge.coreweave.com",
    "trace.wandb.ai",
    "evaluations.wandb.ai",
    "api.inference.wandb.ai",
    "wb-agent.wandb.ai",
})

VALID_ACTOR_PERSONAS = ("human_interactive", "coding_agent", "service_account")
CODING_AGENT_ENV_MARKERS = (
    "CODEX_SANDBOX",
    "CODEX_CI",
    "CLAUDECODE",
    "CLAUDE_CODE_ENTRYPOINT",
    "OPENCODE",
)

DEFAULT_INGESTION_BUDGET_BYTES = 8 * 1024 * 1024  # 8 MiB per workspace session
MAX_SPAN_ATTRIBUTE_BYTES = 64 * 1024  # 64 KiB per span/event payload

DEFAULT_SENSITIVE_KEYS = frozenset({
    "api_key",
    "apikey",
    "authorization",
    "access_token",
    "refresh_token",
    "secret_key",
    "client_secret",
    "proprietary_smiles",
    "proprietary_cad_uri",
    "proprietary_alpha_expr",
    "internal_desk_book",
    "internal_assay_notes",
    "patient_identifier",
})

_PRESIGNED_QUERY_RE = re.compile(
    r"(?:^|[?&])(?:X-Amz-Signature|X-Amz-Credential|X-Amz-Security-Token|"
    r"X-Goog-Signature|X-Goog-Credential|SharedAccessSignature|sig|Signature)=",
    re.IGNORECASE,
)
_INLINE_DATA_URI_RE = re.compile(
    r"data:(?:image|audio|video|application)/[a-zA-Z0-9.+_-]+;base64,[A-Za-z0-9+/=\s]{64,}"
)
_URL_TOKEN_RE = re.compile(r"https?://[^\s\"'<>]+")


class IngestionQuotaStop(RuntimeError):
    """Raised before telemetry export when a span or workspace exceeds its byte quota."""


def _validated_base_url(raw: str, env_name: str) -> str:
    value = raw.strip().rstrip("/")
    parsed = urlparse(value)
    allow_local_http = (
        os.getenv("WORKSHOP_ALLOW_LOCAL_HTTP") == "1"
        and parsed.scheme == "http"
        and parsed.hostname in ("localhost", "127.0.0.1")
    )
    if (parsed.scheme != "https" and not allow_local_http) or not parsed.netloc:
        raise ValueError(f"{env_name} must be an https:// origin (got {raw!r}).")
    return value


def wandb_base_url() -> str:
    raw = os.getenv("WANDB_BASE_URL", DEFAULT_CLOUD_WANDB_URL)
    return _validated_base_url(raw, "WANDB_BASE_URL")


def is_multitenant_cloud() -> bool:
    host = (urlparse(wandb_base_url()).hostname or "").lower()
    return host in MULTITENANT_WANDB_HOSTS


def _guard_dedicated_leak(url: str, env_name: str, *, allow_cloud_override_env: str | None = None) -> str:
    if is_multitenant_cloud():
        return url
    if allow_cloud_override_env and os.getenv(allow_cloud_override_env) == "1":
        return url
    host = (urlparse(url).hostname or "").lower()
    if host in MULTITENANT_SERVICE_HOSTS:
        raise PermissionError(
            f"{env_name} points to multi-tenant cloud ({host}) while WANDB_BASE_URL is Dedicated "
            f"({wandb_base_url()}). Configure your Dedicated endpoint so credentials do not cross boundaries."
        )
    return url


def forge_app_base_url() -> str:
    explicit = os.getenv("FORGE_APP_BASE_URL")
    if explicit:
        checked = _validated_base_url(explicit, "FORGE_APP_BASE_URL")
        return _guard_dedicated_leak(checked, "FORGE_APP_BASE_URL")
    if is_multitenant_cloud():
        return DEFAULT_CLOUD_FORGE_URL
    parsed = urlparse(wandb_base_url())
    clean_path = parsed.path.removesuffix("/api")
    return urlunparse((parsed.scheme, parsed.netloc, clean_path.rstrip("/"), "", "", "")).rstrip("/")


def trace_server_base_url() -> str:
    explicit = os.getenv("WF_TRACE_SERVER_URL")
    if explicit:
        checked = _validated_base_url(explicit, "WF_TRACE_SERVER_URL")
        return _guard_dedicated_leak(checked, "WF_TRACE_SERVER_URL")
    if is_multitenant_cloud():
        return DEFAULT_CLOUD_TRACE_URL
    return forge_app_base_url() + "/traces"


def evaluations_service_base_url() -> str:
    explicit = os.getenv("CES_BASE_URL")
    if explicit:
        checked = _validated_base_url(explicit, "CES_BASE_URL")
        return _guard_dedicated_leak(checked, "CES_BASE_URL")
    if is_multitenant_cloud():
        return DEFAULT_CLOUD_EVALUATIONS_URL
    return forge_app_base_url() + "/evaluations"


def agent_lens_api_base_url() -> str:
    explicit = os.getenv("AGENT_LENS_API_BASE_URL")
    if explicit:
        checked = _validated_base_url(explicit, "AGENT_LENS_API_BASE_URL")
        return _guard_dedicated_leak(checked, "AGENT_LENS_API_BASE_URL") + "/"
    return forge_app_base_url() + "/api/pulse/"


def inference_base_url() -> str:
    explicit = os.getenv("WANDB_INFERENCE_BASE_URL")
    if explicit:
        checked = _validated_base_url(explicit, "WANDB_INFERENCE_BASE_URL")
        return _guard_dedicated_leak(
            checked,
            "WANDB_INFERENCE_BASE_URL",
            allow_cloud_override_env="WORKSHOP_ALLOW_CLOUD_INFERENCE_WITH_DEDICATED",
        )
    if is_multitenant_cloud():
        return DEFAULT_CLOUD_INFERENCE_URL
    raise PermissionError(
        "Dedicated WANDB_BASE_URL detected; set WANDB_INFERENCE_BASE_URL for your deployment's "
        "inference gateway so Dedicated credentials are never sent to multi-tenant cloud."
    )


def aria_base_url() -> str:
    cloud_only_msg = (
        "This direct ARIA path supports W&B Multi-tenant Cloud. "
        "Use your deployment’s native ARIA or the recorded activity."
    )
    explicit = os.getenv("WB_AGENT_BASE_URL")
    if explicit:
        checked = _validated_base_url(explicit, "WB_AGENT_BASE_URL")
        if not is_multitenant_cloud() and (urlparse(checked).hostname or "").lower() == "wb-agent.wandb.ai":
            raise PermissionError(cloud_only_msg)
        return checked
    if is_multitenant_cloud():
        return DEFAULT_CLOUD_ARIA_URL
    raise PermissionError(cloud_only_msg)


def agent_lens_conversation_url(project: str, conversation_id: str) -> str:
    return f"{forge_app_base_url()}/agent-lens/{project}/conversations/{quote(str(conversation_id), safe='')}"


def agent_lens_tag_url(project: str, tag_id: str) -> str:
    return f"{forge_app_base_url()}/agent-lens/{project}/tags/{quote(str(tag_id), safe='')}"


def forge_run_url(project: str, run_id: str) -> str:
    return f"{forge_app_base_url()}/wandb/{project}/runs/{quote(str(run_id), safe='')}"


def evaluation_studio_url(
    project: str,
    tab: str = "overview",
    resource_id: str | None = None,
) -> str:
    clean_tab = quote(str(tab).strip("/"), safe="")
    base = f"{forge_app_base_url()}/evaluation-studio/{project}/{clean_tab}"
    if resource_id:
        return f"{base}/{quote(str(resource_id), safe='')}"
    return base


def ces_enabled(
    explicit: bool | None = None,
    *,
    environ: Mapping[str, str] | None = None,
) -> bool:
    """Return True when the optional CoreWeave Evaluation Studio (CES) add-on mode is enabled."""
    if explicit is not None:
        return bool(explicit)
    env = os.environ if environ is None else environ
    raw = str(env.get("WORKSHOP_ENABLE_CES", "")).strip().lower()
    if raw in ("", "0", "false", "no", "off"):
        return False
    if raw in ("1", "true", "yes", "on"):
        return True
    raise ValueError(
        f"WORKSHOP_ENABLE_CES must be 0/1 or true/false (got {env.get('WORKSHOP_ENABLE_CES')!r})."
    )


def aria_thread_url(thread_id: str) -> str:
    return f"{forge_app_base_url()}/aria/threads/{quote(str(thread_id), safe='')}"


def resolve_actor_persona(explicit: str | None = None) -> str:
    candidate = (explicit or os.getenv("WORKSHOP_ACTOR_PERSONA") or "").strip()
    if candidate:
        if candidate not in VALID_ACTOR_PERSONAS:
            raise ValueError(f"Actor persona must be one of {VALID_ACTOR_PERSONAS} (got {candidate!r}).")
        return candidate
    if os.getenv("WANDB_SERVICE_ACCOUNT") == "1":
        return "service_account"
    if any(os.getenv(marker) for marker in CODING_AGENT_ENV_MARKERS):
        return "coding_agent"
    return "human_interactive"


def _scrub_string(text: str, stats: dict[str, int], *, allow_inline_blobs: bool) -> str:
    if not allow_inline_blobs and "base64," in text:
        def _replace_blob(match: re.Match[str]) -> str:
            stats["inline_blobs_redacted"] += 1
            return f"[REDACTED_INLINE_DATA_URI:{len(match.group(0))}B]"
        text = _INLINE_DATA_URI_RE.sub(_replace_blob, text)

    if "http://" in text or "https://" in text:
        def _replace_url(match: re.Match[str]) -> str:
            raw_url = match.group(0)
            parsed = urlparse(raw_url)
            if parsed.query and _PRESIGNED_QUERY_RE.search("?" + parsed.query):
                stats["presigned_urls_redacted"] += 1
                return urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "[REDACTED_PRESIGNED_QUERY]", ""))
            return raw_url
        text = _URL_TOKEN_RE.sub(_replace_url, text)
    return text


def sanitize_telemetry_value(
    value,
    *,
    redact_keys: tuple[str, ...] | frozenset[str] = (),
    allow_inline_blobs: bool = False,
):
    """Scrub presigned URLs, inline base64 blobs, and sensitive keys before span export."""
    sensitive = DEFAULT_SENSITIVE_KEYS | {k.lower() for k in redact_keys}
    stats = {
        "presigned_urls_redacted": 0,
        "inline_blobs_redacted": 0,
        "sensitive_fields_redacted": 0,
    }

    def _walk(item):
        if isinstance(item, str):
            return _scrub_string(item, stats, allow_inline_blobs=allow_inline_blobs)
        if isinstance(item, dict):
            cleaned = {}
            for key, sub in item.items():
                key_str = str(key)
                if key_str.lower() in sensitive:
                    stats["sensitive_fields_redacted"] += 1
                    cleaned[key] = "[REDACTED_SENSITIVE_FIELD]"
                else:
                    cleaned[key] = _walk(sub)
            return cleaned
        if isinstance(item, list):
            return [_walk(sub) for sub in item]
        if isinstance(item, tuple):
            return [_walk(sub) for sub in item]
        return item

    return _walk(value), stats


def encoded_byte_length(value) -> int:
    return len(json.dumps(value, ensure_ascii=False, default=str).encode("utf-8"))


def reserve_ingestion_bytes(
    session,
    export_key: str,
    payload_bytes: int,
    redaction_stats: dict[str, int] | None = None,
    *,
    largest_span_bytes: int = 0,
    max_span_bytes: int = MAX_SPAN_ATTRIBUTE_BYTES,
) -> dict:
    """Enforce per-span and per-workspace byte quotas idempotently before trace export."""
    budget = int(getattr(session, "ingestion_budget_bytes", DEFAULT_INGESTION_BUDGET_BYTES))
    stats = dict(redaction_stats or {})
    stop_error: IngestionQuotaStop | None = None
    result: dict = {}
    with session.transaction() as state:
        ledger = state.setdefault(
            "telemetry_ingestion",
            {
                "budget_bytes": budget,
                "used_bytes": 0,
                "blocked_exports": 0,
                "redactions": {
                    "presigned_urls_redacted": 0,
                    "inline_blobs_redacted": 0,
                    "sensitive_fields_redacted": 0,
                },
                "exports": {},
            },
        )
        ledger["budget_bytes"] = budget
        existing = ledger["exports"].get(export_key)
        if existing is not None:
            return dict(existing, used_bytes=ledger["used_bytes"], budget_bytes=budget)

        if largest_span_bytes > max_span_bytes:
            ledger["blocked_exports"] = int(ledger.get("blocked_exports", 0)) + 1
            stop_error = IngestionQuotaStop(
                f"Span payload ({largest_span_bytes:,} B) exceeds the {max_span_bytes:,} B per-span hygiene cap. "
                "Log artifact references or scalar summaries instead of raw inline blobs."
            )
        else:
            used = int(ledger.get("used_bytes", 0))
            if used + payload_bytes > budget:
                ledger["blocked_exports"] = int(ledger.get("blocked_exports", 0)) + 1
                stop_error = IngestionQuotaStop(
                    f"Trace export ({payload_bytes:,} B) would exceed this workspace's {budget:,} B telemetry ingestion quota "
                    f"({used:,} B already used). Sample high-volume traces or increase ingestion_budget_bytes."
                )
            else:
                ledger["used_bytes"] = used + payload_bytes
                redactions = ledger.setdefault("redactions", {})
                for field in ("presigned_urls_redacted", "inline_blobs_redacted", "sensitive_fields_redacted"):
                    redactions[field] = int(redactions.get(field, 0)) + int(stats.get(field, 0))
                receipt = {
                    "bytes": payload_bytes,
                    "largest_span_bytes": largest_span_bytes,
                    "redactions": stats,
                }
                ledger["exports"][export_key] = receipt
                result = dict(receipt, used_bytes=ledger["used_bytes"], budget_bytes=budget)
    if stop_error is not None:
        raise stop_error
    return result


def record_redaction_stats(session, redaction_key: str, redaction_stats: dict[str, int] | None) -> None:
    """Record pre-export boundary redaction counts idempotently in session telemetry."""
    if not redaction_stats:
        return
    budget = int(getattr(session, "ingestion_budget_bytes", DEFAULT_INGESTION_BUDGET_BYTES))
    with session.transaction() as state:
        ledger = state.setdefault(
            "telemetry_ingestion",
            {
                "budget_bytes": budget,
                "used_bytes": 0,
                "blocked_exports": 0,
                "redactions": {
                    "presigned_urls_redacted": 0,
                    "inline_blobs_redacted": 0,
                    "sensitive_fields_redacted": 0,
                },
                "exports": {},
            },
        )
        seen = ledger.setdefault("recorded_redaction_keys", [])
        if redaction_key in seen:
            return
        seen.append(redaction_key)
        redactions = ledger.setdefault("redactions", {})
        for field in ("presigned_urls_redacted", "inline_blobs_redacted", "sensitive_fields_redacted"):
            redactions[field] = int(redactions.get(field, 0)) + int(redaction_stats.get(field, 0))

