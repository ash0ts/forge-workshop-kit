"""Forge scopes over durable operation records, with stored-span readback and Agent Lens contract checks."""
from __future__ import annotations

import contextvars
import json
import time
from datetime import datetime, timezone

import httpx

from .endpoints import (
    MAX_SPAN_ATTRIBUTE_BYTES,
     _INLINE_DATA_URI_RE,
    _PRESIGNED_QUERY_RE,
    agent_lens_conversation_url,
    encoded_byte_length,
    reserve_ingestion_bytes,
    resolve_actor_persona,
    sanitize_telemetry_value,
    trace_server_base_url,
)
from .manifest import get_workshop, template
from .publication import credentials
from .session import digest, safe_name

PLACEHOLDER_AGENT_NAMES = frozenset({"", "researcher", "unknown", "default", "participant"})
_ACTIVE_AGENT_SPAN_ATTRS: contextvars.ContextVar[dict[str, str] | None] = contextvars.ContextVar(
    "workshop_active_agent_span_attrs", default=None
)


def stamp(value):
    return datetime.fromtimestamp(value, timezone.utc)


def _workshop_agent_profile(session) -> dict[str, str]:
    row = {}
    for lookup in (get_workshop, template):
        try:
            row = lookup(session.workshop)
            break
        except ValueError:
            continue
    profile = dict(row.get("agent_lens_profile") or {})
    fallback_name = f"{safe_name(session.workshop)}-agent"
    name = (profile.get("agent_name") or "").strip()
    if name.lower() in PLACEHOLDER_AGENT_NAMES:
        name = fallback_name
    version = (profile.get("agent_version") or "").strip() or f"v{session.version}"
    description = (
        (profile.get("agent_description") or "").strip()
        or f"{row.get('title', session.workshop)} instrumented Forge workshop agent."
    )
    return {
        "agent_name": name,
        "agent_version": version,
        "agent_description": description,
    }


def resolve_agent_identity(
    session,
    stage: dict | None = None,
    *,
    agent_name: str | None = None,
    agent_version: str | None = None,
    agent_description: str | None = None,
) -> dict[str, str]:
    profile = _workshop_agent_profile(session)
    candidate_name = (agent_name or "").strip()
    resolved_name = (
        candidate_name
        if candidate_name and candidate_name.lower() not in PLACEHOLDER_AGENT_NAMES
        else profile["agent_name"]
    )
    candidate_version = (agent_version or "").strip()
    if candidate_version:
        resolved_version = candidate_version
    else:
        fp = ((stage or {}).get("source_fingerprint") or "").strip()
        base_ver = profile["agent_version"]
        resolved_version = f"{base_ver}-{fp[:8]}" if fp else base_ver
    resolved_desc = (agent_description or "").strip() or profile["agent_description"]
    return {
        "agent_name": resolved_name,
        "agent_version": resolved_version,
        "agent_description": resolved_desc,
    }


def normalize_tool_definitions(events=(), tool_definitions=None) -> list[dict]:
    """Ensure every tool definition carries a top-level 'name' key for AgentChatView."""
    raw_items = []
    if isinstance(tool_definitions, str) and tool_definitions.strip():
        raw_items = json.loads(tool_definitions)
    elif isinstance(tool_definitions, (list, tuple)):
        raw_items = list(tool_definitions)

    normalized: list[dict] = []
    seen_names: set[str] = set()
    for entry in raw_items:
        if not isinstance(entry, dict):
            continue
        nested = entry.get("function") if isinstance(entry.get("function"), dict) else {}
        name = str(entry.get("name") or nested.get("name") or "").strip()
        if not name or name in seen_names:
            continue
        seen_names.add(name)
        normalized.append({
            "type": str(entry.get("type") or "function"),
            "name": name,
            "description": str(entry.get("description") or nested.get("description") or f"Execute {name}."),
            "parameters": entry.get("parameters") or nested.get("parameters") or {"type": "object", "properties": {}},
        })

    for ev in events:
        tname = str((ev or {}).get("name") or "").strip()
        if not tname or tname in seen_names:
            continue
        seen_names.add(tname)
        args = (ev or {}).get("arguments")
        props = {str(k): {"type": "string"} for k in args.keys()} if isinstance(args, dict) else {}
        normalized.append({
            "type": "function",
            "name": tname,
            "description": str((ev or {}).get("description") or f"Workshop tool operation {tname}."),
            "parameters": {"type": "object", "properties": props},
        })
    return normalized


def _install_agent_context_processor() -> None:
    """Attach an idempotent OTel SpanProcessor so custom learner writers inherit child agent tags."""
    try:
        from opentelemetry import trace as otel_trace
        from opentelemetry.sdk.trace import SpanProcessor
    except Exception:
        return

    provider = otel_trace.get_tracer_provider()
    if getattr(provider, "_workshop_agent_processor_installed", False):
        return
    if not hasattr(provider, "add_span_processor"):
        return

    class _AgentAttributionProcessor(SpanProcessor):
        def on_start(self, span, parent_context=None) -> None:
            active = _ACTIVE_AGENT_SPAN_ATTRS.get()
            if not active or not hasattr(span, "set_attribute"):
                return
            existing = getattr(span, "attributes", None) or {}
            for attr_key, attr_val in active.items():
                if attr_val and not existing.get(attr_key):
                    span.set_attribute(attr_key, attr_val)

        def on_end(self, span) -> None:
            return None

        def shutdown(self) -> None:
            return None

        def force_flush(self, timeout_millis: int = 30000) -> bool:
            return True

    provider.add_span_processor(_AgentAttributionProcessor())
    setattr(provider, "_workshop_agent_processor_installed", True)


def _synthesize_output_messages(tracing_mod, output_messages, requests, events, mission: str):
    if output_messages:
        return [tracing_mod.Message(**message) for message in output_messages]
    for record in reversed(list(requests)):
        res = (record or {}).get("response") or {}
        choice = (res.get("choices") or [{}])[0]
        content = ((choice.get("message") or {}).get("content") or "").strip()
        if content:
            return [tracing_mod.Message(role="assistant", content=content)]
    if events:
        names = ", ".join(str(ev.get("name", "tool")) for ev in events[:4])
        suffix = "" if len(events) <= 4 else f" (+{len(events) - 4} more)"
        summary = f"Completed {len(events)} tool operation(s) ({names}{suffix}) for: {mission}"
    else:
        summary = f"Completed trace check for: {mission}"
    return [tracing_mod.Message(role="assistant", content=summary)]


def stored_spans(project, trace_id, *, expected, timeout=25):
    endpoint = trace_server_base_url() + "/agents/spans/query"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        response = httpx.post(
            endpoint,
            auth=("api", credentials()),
            timeout=20,
            json={
                "project_id": project,
                "query": {"$expr": {"$eq": [{"$getField": "trace_id"}, {"literal" if False else "$literal": trace_id}]}},
                "include_details": True,
                "include_costs": True,
                "limit": 1000,
            },
        )
        response.raise_for_status()
        rows = response.json().get("spans", [])
        if len(rows) >= expected:
            return rows
        time.sleep(1)
    raise RuntimeError("Stored trace is incomplete. Retry readback/export; do not repeat the execution.")


def export_trace(
    session,
    identity,
    mission,
    events,
    requests=(),
    *,
    tool_writer=None,
    model_writer=None,
    agent_name=None,
    worker_id=None,
    task_id=None,
    dispatch_id=None,
    parent_conversation_id=None,
    conversation_name=None,
    turns=None,
    attributes=None,
    conversation_id=None,
    messages=None,
    output_messages=None,
    agent_version=None,
    agent_description=None,
    tool_definitions=None,
    redact_keys=(),
):
    if turns is not None:
        return export_turns(
            session,
            identity,
            mission,
            events,
            requests,
            turns,
            tool_writer=tool_writer,
            model_writer=model_writer,
            agent_name=agent_name,
            conversation_name=conversation_name,
            attributes=attributes,
            agent_version=agent_version,
            agent_description=agent_description,
            tool_definitions=tool_definitions,
            redact_keys=redact_keys,
        )
    from coreweave.forge.agentlens import tracing as tracing
    from opentelemetry import trace

    key = "trace/" + identity
    prior = session.read()["publications"].get(key)
    if prior and prior.get("verified"):
        return prior

    sanitized_events = []
    agg_redactions = {
        "presigned_urls_redacted": 0,
        "inline_blobs_redacted": 0,
        "sensitive_fields_redacted": 0,
    }
    largest_span_bytes = 0
    for raw_event in events:
        clean_args, r_args = sanitize_telemetry_value(raw_event.get("arguments"), redact_keys=tuple(redact_keys))
        clean_res, r_res = sanitize_telemetry_value(raw_event.get("result"), redact_keys=tuple(redact_keys))
        for k in agg_redactions:
            agg_redactions[k] += r_args[k] + r_res[k]
        ev_copy = {**raw_event, "arguments": clean_args, "result": clean_res}
        largest_span_bytes = max(largest_span_bytes, encoded_byte_length({"arguments": clean_args, "result": clean_res}))
        sanitized_events.append(ev_copy)

    clean_attrs, r_attrs = sanitize_telemetry_value(attributes or {}, redact_keys=tuple(redact_keys))
    for k in agg_redactions:
        agg_redactions[k] += r_attrs[k]
    largest_span_bytes = max(largest_span_bytes, encoded_byte_length(clean_attrs))

    for record in requests:
        largest_span_bytes = max(largest_span_bytes, encoded_byte_length(record.get("request") or {}))

    # An interrupted export first checks its original trace before consuming quota or re-sending.
    if prior and prior.get("trace_id"):
        try:
            return verify_trace(session, key, prior, sanitized_events, requests)
        except RuntimeError:
            pass

    total_payload_bytes = encoded_byte_length({
        "mission": mission,
        "events": sanitized_events,
        "requests": [r.get("request") for r in requests],
        "attributes": clean_attrs,
    })
    ingestion_receipt = reserve_ingestion_bytes(
        session,
        key,
        total_payload_bytes,
        agg_redactions,
        largest_span_bytes=largest_span_bytes,
    )

    sdk = tracing.init(
        session.project,
        base_url=trace_server_base_url(),
        service_name="forge-workshop-kit",
        autopatch_integrations=False,
    )
    _install_agent_context_processor()

    conversation_id = conversation_id or identity
    times = [r["started_at"] for r in requests] + [e["started_at"] for e in sanitized_events]
    ends = [r["ended_at"] for r in requests] + [e["ended_at"] for e in sanitized_events]
    stages = session.read()["stages"]
    stage = stages.get(identity) or stages.get(conversation_id, {})
    stage_name = stage.get("name", mission)

    resolved = resolve_agent_identity(
        session,
        stage,
        agent_name=agent_name,
        agent_version=agent_version,
        agent_description=agent_description,
    )
    eff_agent = resolved["agent_name"]
    eff_version = resolved["agent_version"]
    eff_desc = resolved["agent_description"]
    eff_provider = "wandb" if requests else "forge-workshop-runtime"
    eff_model = (
        next((r["request"].get("model") for r in requests if (r.get("request") or {}).get("model")), None)
        or ("zai-org/GLM-5.3-Flash" if requests else "deterministic-tool-harness")
    )
    persona = resolve_actor_persona(getattr(session, "actor_persona", None))
    normalized_tools = normalize_tool_definitions(sanitized_events, tool_definitions)
    tools_json = json.dumps(normalized_tools, ensure_ascii=False)

    context = {
        ctx_key: value
        for ctx_key, value in {
            "workshop.worker_id": worker_id,
            "workshop.task_id": task_id,
            "workshop.dispatch_id": dispatch_id,
            "workshop.parent_conversation_id": parent_conversation_id,
        }.items()
        if value is not None
    }
    label = conversation_name or f"{session.workshop} / {stage_name}"
    if worker_id and not conversation_name:
        label += f" / {worker_id}"

    sys_instructions = []
    if requests:
        sys_instructions = [
            m["content"] for m in (requests[0].get("request") or {}).get("messages", []) if m.get("role") == "system"
        ]

    in_msgs = (
        [tracing.Message(**message) for message in messages]
        if messages
        else [tracing.Message(role="user", content=mission)]
    )
    out_msgs = _synthesize_output_messages(tracing, output_messages, requests, sanitized_events, mission)

    token = _ACTIVE_AGENT_SPAN_ATTRS.set({
        "gen_ai.agent.name": eff_agent,
        "gen_ai.agent.version": eff_version,
    })
    try:
        with tracing.Conversation(
            conversation_id=conversation_id,
            agent_name=eff_agent,
            agent_id=eff_agent,
            agent_description=eff_desc,
            agent_version=eff_version,
            model=eff_model,
            conversation_name=label,
            attributes={
                **clean_attrs,
                "forge.actor.persona": persona,
                "workshop.id": session.workshop,
                "workshop.workspace": session.workspace_id,
                "workshop.release": session.version,
                "workshop.stage": stage_name,
                "workshop.source_fingerprint": stage.get("source_fingerprint", ""),
                **context,
            },
        ):
            with tracing.Turn(
                agent_name=eff_agent,
                agent_id=eff_agent,
                agent_description=eff_desc,
                agent_version=eff_version,
                model=eff_model,
                system_instructions=sys_instructions,
                messages=in_msgs,
                output_messages=out_msgs,
                started_at=stamp(min(times) if times else time.time()),
                ended_at=stamp(max(ends) if ends else time.time()),
            ) as turn_span:
                turn_attrs = {
                    "gen_ai.provider.name": eff_provider,
                    "gen_ai.response.model": eff_model,
                    "forge.actor.persona": persona,
                }
                if normalized_tools:
                    turn_attrs["gen_ai.tool.definitions"] = tools_json
                turn_span.set_attributes(turn_attrs)

                tid = format(trace.get_current_span().get_span_context().trace_id, "032x")
                receipt = dict(
                    trace_id=tid,
                    conversation_id=conversation_id,
                    verified=False,
                    expected=1 + len(sanitized_events) + len(requests),
                    url=agent_lens_conversation_url(session.project, conversation_id),
                    span_ids={},
                    context=context,
                    agent_name=eff_agent,
                    agent_version=eff_version,
                    actor_persona=persona,
                    ingestion=ingestion_receipt,
                )
                with session.transaction() as state:
                    state["publications"][key] = receipt

                for record in requests:
                    if model_writer is not None:
                        model_writer(record)
                        continue
                    req, res = record["request"], record.get("response") or {}
                    choice = (res.get("choices") or [{}])[0]
                    llm = tracing.LLM(
                        model=req["model"],
                        provider_name=eff_provider,
                        response_id=res.get("id", ""),
                        response_model=res.get("model") or req["model"],
                        request_max_tokens=req.get("max_tokens"),
                        request_temperature=req.get("temperature"),
                        system_instructions=[m["content"] for m in req["messages"] if m["role"] == "system"],
                        input_messages=[
                            tracing.Message(role=m["role"], content=m["content"])
                            for m in req["messages"]
                            if m["role"] != "system"
                        ],
                        output_messages=[
                            tracing.Message(role="assistant", content=(choice.get("message") or {}).get("content") or "")
                        ],
                        started_at=stamp(record["started_at"]),
                        ended_at=stamp(record["ended_at"]),
                    )
                    usage = res.get("usage") or {}
                    if not isinstance(usage, dict):
                        usage = {}
                    measured_usage = all(
                        type(usage.get(k)) is int and usage[k] >= 0 for k in ("prompt_tokens", "completion_tokens")
                    )
                    if measured_usage:
                        llm.usage = tracing.Usage(
                            input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"]
                        )
                    with llm:
                        llm_attrs = {
                            "gen_ai.agent.name": eff_agent,
                            "gen_ai.agent.version": eff_version,
                            "workshop.request_id": record["id"],
                            "workshop.usage_available": measured_usage,
                        }
                        if normalized_tools:
                            llm_attrs["gen_ai.tool.definitions"] = tools_json
                        llm.set_attributes(llm_attrs)
                        if record.get("error"):
                            llm.record_error(RuntimeError(record["error"]))

                for ev in sanitized_events:
                    if tool_writer is not None:
                        receipt["span_ids"][ev["id"]] = tool_writer(ev)
                        continue
                    with tracing.Tool(
                        name=ev["name"],
                        arguments=ev["arguments"],
                        result=ev["result"],
                        tool_call_id=ev["id"],
                        tool_type=ev.get("tool_type") or "function",
                        tool_description=ev.get("description") or f"Workshop tool {ev['name']}.",
                        started_at=stamp(ev["started_at"]),
                        ended_at=stamp(ev["ended_at"]),
                    ) as tool:
                        receipt["span_ids"][ev["id"]] = format(
                            trace.get_current_span().get_span_context().span_id, "016x"
                        )
                        tool_attrs = {
                            "gen_ai.agent.name": eff_agent,
                            "gen_ai.agent.version": eff_version,
                            "gen_ai.provider.name": eff_provider,
                            "gen_ai.request.model": eff_model,
                        }
                        if normalized_tools:
                            tool_attrs["gen_ai.tool.definitions"] = tools_json
                        tool.set_attributes(tool_attrs)
                        if ev.get("error"):
                            tool.record_error(RuntimeError(ev["error"]))
                            if ev.get("error_type"):
                                tool.set_attributes({"error.type": ev["error_type"]})

                with session.transaction() as state:
                    state["publications"][key] = receipt
    finally:
        _ACTIVE_AGENT_SPAN_ATTRS.reset(token)

    if not sdk.force_flush():
        raise RuntimeError("Trace export did not finish. Execution is saved; retry export.")
    return verify_trace(session, key, receipt, sanitized_events, requests)


def export_turns(session, identity, mission, events, requests, turns, **options):
    """Export real multi-turn conversations while retaining each turn's trace identity."""
    event_map = {row["id"]: row for row in events}
    request_map = {row["id"]: row for row in requests}
    event_ids = [key for turn in turns for key in turn.get("event_ids", [])]
    request_ids = [key for turn in turns for key in turn.get("request_ids", [])]
    if (
        len(event_map) != len(events)
        or len(request_map) != len(requests)
        or sorted(event_ids) != sorted(event_map)
        or sorted(request_ids) != sorted(request_map)
    ):
        raise ValueError("Each recorded operation must belong to exactly one actual turn.")
    turn_ids = [turn.get("id") for turn in turns]
    if not turns or not all(isinstance(key, str) and key for key in turn_ids) or len(set(turn_ids)) != len(turn_ids):
        raise ValueError("Explicit turns require distinct nonempty identities.")
    receipts = []
    for turn in turns:
        if not turn.get("messages"):
            raise ValueError("Record the actual turn input before exporting it.")
        receipts.append(
            export_trace(
                session,
                identity + "/turn/" + turn["id"],
                mission,
                [event_map[key] for key in turn.get("event_ids", [])],
                [request_map[key] for key in turn.get("request_ids", [])],
                conversation_id=identity,
                messages=turn["messages"],
                output_messages=turn.get("output_messages", []),
                **options,
            )
        )
    receipt = dict(
        conversation_id=identity,
        verified=all(row["verified"] for row in receipts),
        url=agent_lens_conversation_url(session.project, identity),
        turns=receipts,
        trace_id=receipts[-1]["trace_id"],
        stored_spans=sum(row["stored_spans"] for row in receipts),
        span_ids={key: value for row in receipts for key, value in row["span_ids"].items()},
        agent_name=receipts[-1].get("agent_name"),
        agent_version=receipts[-1].get("agent_version"),
    )
    with session.transaction() as state:
        state["publications"]["trace/" + identity] = receipt
    return receipt


def verify_trace(session, key, receipt, events, requests):
    rows = stored_spans(session.project, receipt["trace_id"], expected=receipt["expected"])
    tools = [r for r in rows if r.get("operation_name") == "execute_tool"]
    calls = [r for r in rows if r.get("operation_name") == "chat"]
    if len(tools) != len(events) or len(calls) != len(requests):
        raise RuntimeError("Stored span coverage does not match the independent receipts.")
    for ev in events:
        matching = [r for r in tools if r.get("tool_call_id") == ev["id"]]
        if len(matching) != 1:
            raise RuntimeError("Missing or duplicate tool span")
        for field, value in [("tool_call_arguments", ev["arguments"]), ("tool_call_result", ev["result"])]:
            actual = matching[0].get(field)
            if isinstance(actual, str):
                # Forge omits the serialized result when a raised tool call returned nothing.
                actual = json.loads(actual) if actual else (None if field == "tool_call_result" and value is None else {})
            if actual != value:
                raise RuntimeError("Stored tool arguments/result differ from the actual operation.")
    for request in requests:
        matching = [r for r in calls if r.get("response_id") == (request.get("response") or {}).get("id")]
        if (request.get("response") or {}).get("id") and len(matching) != 1:
            raise RuntimeError("Missing provider response span")
        if matching:
            row = matching[0]
            if row.get("request_model") != request["request"]["model"]:
                raise RuntimeError("Stored model differs")
            usage = (request.get("response") or {}).get("usage") or {}
            measured_usage = isinstance(usage, dict) and all(
                type(usage.get(k)) is int and usage[k] >= 0 for k in ("prompt_tokens", "completion_tokens")
            )
            for source, dest in [("prompt_tokens", "input_tokens"), ("completion_tokens", "output_tokens")]:
                if measured_usage and row.get(dest) != usage[source]:
                    raise RuntimeError("Stored usage differs")
    receipt.update(verified=True, stored_spans=len(rows))
    with session.transaction() as state:
        state["publications"][key] = receipt
    return receipt


def _span_attr(row: dict, flat_key: str, *otel_keys: str):
    if row.get(flat_key) not in (None, ""):
        return row.get(flat_key)
    attrs = row.get("attributes") if isinstance(row.get("attributes"), dict) else {}
    for ok in otel_keys:
        if attrs.get(ok) not in (None, ""):
            return attrs.get(ok)
    return None


def diagnose_trace_contract(spans: list[dict], *, max_span_bytes: int = MAX_SPAN_ATTRIBUTE_BYTES) -> dict:
    """Offline/online Agent Lens instrumentation doctor matching diagnose_agent_lens_instrumentation_tool."""
    rows = list(spans or [])
    if not rows:
        return {
            "verdict": "no_spans",
            "span_count": 0,
            "passing_rule_count": 0,
            "failing_rule_counts": {"must": 0, "should": 0},
            "issues": [],
            "diagnosis": "Zero spans were provided; never interpret an empty check as healthy.",
        }

    turns = [
        r for r in rows
        if (_span_attr(r, "operation_name", "gen_ai.operation.name") or "").lower() in ("turn", "invoke_agent")
    ]
    children = [
        r for r in rows
        if (_span_attr(r, "operation_name", "gen_ai.operation.name") or "").lower() in ("chat", "execute_tool", "llm", "tool")
    ]
    llm_spans = [
        r for r in rows
        if (_span_attr(r, "operation_name", "gen_ai.operation.name") or "").lower() in ("chat", "llm")
    ]

    issues: list[dict] = []
    total_rules = 8

    # Rule 1 (must): Domain-specific agent_name (no placeholder 'researcher')
    bad_names = [
        r for r in (turns or rows)
        if str(_span_attr(r, "agent_name", "gen_ai.agent.name") or "").strip().lower() in PLACEHOLDER_AGENT_NAMES
    ]
    if bad_names:
        issues.append({
            "code": "placeholder_agent_name",
            "severity": "must",
            "title": "Agent spans use a blank or placeholder agent_name",
            "failing_count": len(bad_names),
            "impact": "Agent Lens groups unrelated agents together or hides them from the Agents table.",
            "fix": "Pass a domain-specific agent_name (never 'researcher' or '') on Conversation, Turn, and child spans.",
        })

    # Rule 2 (must): Explicit agent_version
    missing_ver = [
        r for r in (turns or rows)
        if not str(_span_attr(r, "agent_version", "gen_ai.agent.version") or "").strip()
    ]
    if missing_ver:
        issues.append({
            "code": "missing_agent_version",
            "severity": "must",
            "title": "Root Turn spans omit gen_ai.agent.version",
            "failing_count": len(missing_ver),
            "impact": "Agent Lens cannot compare regressions across harness or model versions.",
            "fix": "Stamp a non-empty agent_version (such as 'v1-baseline' or a source-fingerprint tag) on Turn and child spans.",
        })

    # Rule 3 (must): Turn output_messages populated
    missing_out = []
    for t in turns:
        out = _span_attr(t, "output_messages", "gen_ai.output.messages")
        if isinstance(out, str):
            try:
                out = json.loads(out)
            except Exception:
                out = [out] if out.strip() else []
        if not out:
            missing_out.append(t)
    if missing_out:
        issues.append({
            "code": "turn_missing_output_messages",
            "severity": "must",
            "title": "Turn spans omit output_messages",
            "failing_count": len(missing_out),
            "impact": "AgentChatView and Agent Lens Insights cannot read the assistant's final turn outcome.",
            "fix": "Populate output_messages on tracing.Turn with the final assistant response.",
        })

    # Rule 4 (must): Child LLM and Tool spans stamp gen_ai.agent.name + gen_ai.agent.version
    unattributed_children = [
        c for c in children
        if str(_span_attr(c, "agent_name", "gen_ai.agent.name") or "").strip().lower() in PLACEHOLDER_AGENT_NAMES
        or not str(_span_attr(c, "agent_version", "gen_ai.agent.version") or "").strip()
    ]
    if unattributed_children:
        issues.append({
            "code": "child_missing_agent_attribution",
            "severity": "must",
            "title": "Child LLM or Tool spans omit gen_ai.agent.name or gen_ai.agent.version",
            "failing_count": len(unattributed_children),
            "impact": "ClickHouse agents_mv and agent_versions_mv roll up 0 input/output tokens when child spans lack agent_name.",
            "fix": "Set gen_ai.agent.name and gen_ai.agent.version on every child LLM and Tool span.",
        })

    # Rule 5 (must): Payload hygiene & span byte cap
    hygiene_failures = []
    for r in rows:
        serialized = json.dumps(r, ensure_ascii=False, default=str)
        if (
            len(serialized.encode("utf-8")) > max_span_bytes
            or bool(_INLINE_DATA_URI_RE.search(serialized))
            or bool(_PRESIGNED_QUERY_RE.search(serialized))
        ):
            hygiene_failures.append(r)
    if hygiene_failures:
        issues.append({
            "code": "payload_hygiene_violation",
            "severity": "must",
            "title": "Span payload contains unredacted presigned URLs, inline base64 blobs, or oversized attributes",
            "failing_count": len(hygiene_failures),
            "impact": "Exceeds org trace ingestion quotas and leaks ephemeral signed URLs or raw binary payloads.",
            "fix": "Pass span attributes and tool I/O through sanitize_telemetry_value() and log media as W&B Artifacts.",
        })

    # Rule 6 (should): tool_definitions include top-level 'name'
    bad_tool_defs = []
    for r in rows:
        raw_defs = _span_attr(r, "tool_definitions", "gen_ai.tool.definitions")
        if not raw_defs:
            continue
        parsed_defs = json.loads(raw_defs) if isinstance(raw_defs, str) else raw_defs
        if not isinstance(parsed_defs, list) or any(
            not isinstance(item, dict) or not str(item.get("name") or "").strip()
            for item in parsed_defs
        ):
            bad_tool_defs.append(r)
    if bad_tool_defs:
        issues.append({
            "code": "tool_definitions_missing_top_level_name",
            "severity": "should",
            "title": "gen_ai.tool.definitions entries lack top-level 'name' keys",
            "failing_count": len(bad_tool_defs),
            "impact": "AgentChatView renders tool definitions without top-level 'name' as 'unknown'.",
            "fix": "Normalize gen_ai.tool.definitions with normalize_tool_definitions() so each entry has a top-level 'name'.",
        })

    # Rule 7 (should): Non-error LLM spans include token usage
    missing_usage = []
    for c in llm_spans:
        if c.get("error") or _span_attr(c, "error", "error.type"):
            continue
        in_tok = _span_attr(c, "input_tokens", "gen_ai.usage.input_tokens")
        out_tok = _span_attr(c, "output_tokens", "gen_ai.usage.output_tokens")
        if not (isinstance(in_tok, int) and in_tok >= 0 and isinstance(out_tok, int) and out_tok >= 0):
            missing_usage.append(c)
    if missing_usage:
        issues.append({
            "code": "llm_missing_token_usage",
            "severity": "should",
            "title": "Completed LLM spans omit input/output token counts",
            "failing_count": len(missing_usage),
            "impact": "Compute Compass and Agent Lens cost/token rollups undercount model spend.",
            "fix": "Attach tracing.Usage(input_tokens=..., output_tokens=...) to completed LLM spans.",
        })

    # Rule 8 (should): Provider and model populated on Turn and LLM spans
    missing_provider_model = [
        r for r in [*turns, *llm_spans]
        if not _span_attr(r, "provider_name", "gen_ai.provider.name")
        or not _span_attr(r, "request_model", "model", "gen_ai.request.model", "gen_ai.response.model")
    ]
    if missing_provider_model:
        issues.append({
            "code": "missing_provider_or_model",
            "severity": "should",
            "title": "Turn or LLM spans omit provider_name or model identifier",
            "failing_count": len(missing_provider_model),
            "impact": "Trace headers display blank '—' fields for provider or model.",
            "fix": "Set gen_ai.provider.name and model on Turn and LLM spans.",
        })

    issues.sort(key=lambda item: (0 if item["severity"] == "must" else 1, -item["failing_count"], item["code"]))
    must_count = sum(1 for item in issues if item["severity"] == "must")
    should_count = sum(1 for item in issues if item["severity"] == "should")
    return {
        "verdict": "clean" if not issues else "failing",
        "span_count": len(rows),
        "passing_rule_count": total_rules - len(issues),
        "failing_rule_counts": {"must": must_count, "should": should_count},
        "issues": issues,
    }


def saved_trace_inputs(session, stage_or_id):
    """Collect one copy of each saved event and every ended provider attempt."""
    state = session.read()
    row = state["stages"][stage_or_id] if isinstance(stage_or_id, str) else stage_or_id
    result = row.get("result") or {}
    events = {}
    for receipt in [*result.get("events", []), *row.get("events", [])]:
        identity = receipt["id"]
        if identity in events and events[identity] != receipt:
            raise ValueError("Conflicting saved tool events share one identity; review the receipts before export.")
        events[identity] = receipt
    requests = [
        request
        for req_key, request in state["requests"].items()
        if (
            req_key == row["id"]
            or req_key.startswith(row["id"] + "/")
            or req_key == result.get("request_id")
        )
        and request.get("ended_at") is not None
    ]
    requests.sort(key=lambda request: (request.get("started_at", 0), request.get("id", "")))
    mission = result.get("mission") or row.get("inputs", {}).get("mission")
    if not mission:
        mission = next(
            (
                message["content"]
                for request in requests
                for message in request["request"].get("messages", [])
                if message.get("role") == "user"
            ),
            row["name"],
        )
    context = {
        ctx_key: value
        for ctx_key, value in (result.get("trace_context") or row.get("inputs", {}).get("trace_context", {})).items()
        if ctx_key
        in (
            "agent_name",
            "worker_id",
            "task_id",
            "dispatch_id",
            "parent_conversation_id",
            "conversation_name",
            "agent_version",
            "agent_description",
            "attributes",
            "tool_definitions",
        )
    }
    if result.get("turns") is not None:
        context["turns"] = result["turns"]
    return {
        "identity": row["id"],
        "mission": mission,
        **context,
        "events": sorted(events.values(), key=lambda ev: (ev["started_at"], ev["id"])),
        "requests": requests,
    }


def event(name, arguments, action, *, event_id=None, on_error=None):
    """Return an independent receipt, or persist a raised error before reraising it."""
    started = time.time()
    receipt = dict(
        id=event_id or digest([name, arguments, started])[:24],
        name=name,
        arguments=arguments,
        started_at=started,
    )
    try:
        result = action()
    except BaseException as error:
        receipt.update(
            result=None,
            ended_at=time.time(),
            status="error",
            error=f"{type(error).__name__}: {error}",
            error_type=type(error).__name__,
        )
        error.workshop_event = receipt
        if on_error is not None:
            try:
                on_error(receipt)
            except Exception as save_error:
                # A storage error must not turn a tool failure into a different exception.
                error.add_note(f"Error receipt could not be saved: {save_error}")
        raise
    receipt.update(result=result, ended_at=time.time(), status="complete")
    return result, receipt
