"""Publish rich CoreWeave Forge Evaluation Studio resources (CES) from workshop results.

Supports versioned Datasets, Case tags, Multi-Turn Agent Trajectories with nested
sub-agent runs, Named Scorers (`code` + `llm_judge` with immutable version history
and implementation provenance), Case & Trajectory Evaluations, standardized summary
metrics (`correct`, `safety`, `efficiency`, `latency`, `cost`), and direct
Agent Lens trace links (`attributes.source`).
"""
from __future__ import annotations

import base64
import hashlib
import json
import time
from collections.abc import Mapping, Sequence
from typing import Any, Self

import httpx

from .endpoints import evaluation_studio_url, evaluations_service_base_url
from .publication import credentials
from .session import digest

WANDB_CES_NAMESPACE = "wandb"
_RETRYABLE_STATUS_CODES = frozenset({429, 502, 503, 504})


class CesNotImplementedError(RuntimeError):
    """Raised when the deployed CES server returns HTTP 501 `not_implemented`."""

_PROJECT_SCOPE_QUERY = """
query EvaluationStudioProjectScope($entity: String!, $project: String!) {
  project(entityName: $entity, name: $project) {
    name
    internalId
  }
}
"""


def _idempotency_key(prefix: str, step: str) -> str:
    raw = f"{prefix}:{step}"
    if len(raw) <= 64 and raw.isascii():
        return raw
    return f"fws-{hashlib.sha256(raw.encode('utf-8')).hexdigest()[:48]}"


def resolve_ces_scope_id(project: str, *, api: Any = None) -> str:
    """Resolve the opaque W&B GraphQL `project.internalId` used as CES `scope_id`."""
    if "/" not in project:
        raise ValueError(f"Expected 'entity/project' path, got {project!r}.")
    entity, project_name = project.split("/", 1)
    if api is None:
        import wandb

        api = wandb.Api(api_key=credentials(), timeout=30)
    result = api._service_api.execute_graphql(
        _PROJECT_SCOPE_QUERY,
        {"entity": entity, "project": project_name},
    )
    proj = (result or {}).get("project")
    if not proj or not proj.get("internalId"):
        raise PermissionError(
            f"Project {project!r} does not exist or is unreadable. Create a baseline run or project first."
        )
    return str(proj["internalId"])


def ensure_forge_project(project: str) -> str:
    """Ensure `entity/project` exists in Gorilla and return its CES `scope_id`."""
    import wandb

    entity, project_name = project.split("/", 1)
    api = wandb.Api(api_key=credentials(), timeout=30)
    try:
        return resolve_ces_scope_id(project, api=api)
    except PermissionError:
        upsert = """
        mutation UpsertWorkshopProject($entity: String!, $project: String!) {
          upsertModel(input: {entityName: $entity, name: $project}) {
            model { name internalId }
          }
        }
        """
        created = api._service_api.execute_graphql(upsert, {"entity": entity, "project": project_name})
        internal_id = ((created or {}).get("upsertModel") or {}).get("model", {}).get("internalId")
        if not internal_id:
            return resolve_ces_scope_id(project, api=api)
        return str(internal_id)


class EvaluationStudioClient:
    """Dedicated-safe HTTP client for CoreWeave Evaluations Service (`/v1/namespaces/wandb/scopes/{scope_id}`)."""

    def __init__(
        self,
        project: str,
        *,
        scope_id: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        namespace: str = WANDB_CES_NAMESPACE,
        transport: httpx.BaseTransport | None = None,
        timeout: float = 60.0,
        sleeper=time.sleep,
    ) -> None:
        self.project = project
        self.namespace = namespace
        self.base_url = (base_url or evaluations_service_base_url()).rstrip("/")
        resolved_key = api_key or credentials()
        self.scope_id = scope_id or resolve_ces_scope_id(project)
        basic_token = base64.b64encode(f"api:{resolved_key}".encode()).decode("ascii")
        self._sleeper = sleeper
        self._http = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Basic {basic_token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            transport=transport,
            timeout=timeout,
        )

    @property
    def scope_prefix(self) -> str:
        # Preserve literal `=` padding in base64 GraphQL internal IDs so scope matches browser SDK.
        return f"/v1/namespaces/{self.namespace}/scopes/{self.scope_id}"

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def request(
        self,
        method: str,
        subpath: str,
        *,
        json_body: Any = None,
        params: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        headers: dict[str, str] = {}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        url = f"{self.scope_prefix}/{subpath.lstrip('/')}"
        for attempt in range(1, 5):
            response = self._http.request(
                method,
                url,
                json=json_body,
                params=params,
                headers=headers,
            )
            if response.status_code in _RETRYABLE_STATUS_CODES and attempt < 4:
                self._sleeper(0.5 * (2 ** (attempt - 1)))
                continue
            if response.status_code == 501:
                detail = response.text[:600]
                raise CesNotImplementedError(
                    f"CES {method} {url} returned HTTP 501 not_implemented: {detail}"
                )
            if response.status_code >= 400:
                detail = response.text[:600]
                raise RuntimeError(
                    f"CES {method} {url} failed with HTTP {response.status_code}: {detail}"
                )
            return response.json() if response.content else {}
        raise RuntimeError(f"CES {method} {url} exhausted retries.")


def agent_lens_case_source(project: str, conversation_id: str) -> dict[str, Any]:
    """Build the `attributes.source` envelope rendered as `Open trace` in Evaluation Studio."""
    if "/" not in project or not conversation_id:
        raise ValueError("Both 'entity/project' and a non-empty conversation_id are required.")
    return {
        "v": 1,
        "kind": "agent_lens.conversation",
        "project_id": project,
        "conversation_id": str(conversation_id),
    }


def wandb_image_ces_cell(
    *,
    uri: str,
    sha256: str,
    size: int,
    width: int = 640,
    height: int = 480,
    image_format: str = "png",
    caption: str | None = None,
) -> dict[str, Any]:
    """Construct a V1 `wandb-image` CES extension object."""
    payload: dict[str, Any] = {
        "extension_type": "wandb-image",
        "wb_media_type": "image-file",
        "schema_version": 1,
        "format": image_format,
        "uri": uri,
        "sha256": sha256,
        "size": int(size),
        "width": int(width),
        "height": int(height),
    }
    if caption:
        payload["caption"] = caption
    return payload


def chat_turn_payload(
    *,
    user_message: str | None = None,
    tool_results: Sequence[Mapping[str, Any]] = (),
    assistant_content: str = "",
    reasoning_content: str | None = None,
    tool_calls: Sequence[Mapping[str, Any]] = (),
    model: str = "Qwen3-235B",
) -> dict[str, Any]:
    """Format an OpenAI-compatible turn `{input, output}` recognized by Evaluation Studio's `turnFormats.ts`."""
    in_messages: list[dict[str, Any]] = []
    if user_message:
        in_messages.append({"role": "user", "content": user_message})
    for tr in tool_results:
        msg: dict[str, Any] = {
            "role": "tool",
            "tool_call_id": str(tr["tool_call_id"]),
            "content": tr["content"] if isinstance(tr["content"], str) else json.dumps(tr["content"]),
        }
        in_messages.append(msg)

    out_message: dict[str, Any] = {
        "role": "assistant",
        "content": assistant_content,
    }
    if reasoning_content:
        out_message["reasoning_content"] = reasoning_content
    if tool_calls:
        formatted_calls = []
        for idx, tc in enumerate(tool_calls):
            args = tc.get("arguments", {})
            formatted_calls.append(
                {
                    "id": str(tc.get("id") or f"call_{idx + 1}"),
                    "type": "function",
                    "function": {
                        "name": str(tc["name"]),
                        "arguments": args if isinstance(args, str) else json.dumps(args),
                    },
                }
            )
        out_message["tool_calls"] = formatted_calls

    return {
        "input": {"messages": in_messages} if in_messages else {"step": "continue"},
        "output": {
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": out_message,
                    "finish_reason": "tool_calls" if tool_calls else "stop",
                }
            ],
        },
    }


def _build_scorer_body(spec: Mapping[str, Any], *, fallback_name: str, fallback_allowed: Sequence[str], value_type: str) -> dict[str, Any]:
    body: dict[str, Any] = {
        "name": str(spec.get("name") or fallback_name),
        "value_type": value_type,
        "allowed_target_kinds": list(spec.get("allowed_target_kinds") or fallback_allowed),
    }
    if spec.get("description") is not None:
        body["description"] = str(spec["description"])
    if spec.get("higher_is_better") is not None:
        body["higher_is_better"] = bool(spec["higher_is_better"])
    if spec.get("implementation") is not None:
        impl = dict(spec["implementation"])
        prompt = impl.get("prompt")
        if isinstance(prompt, Mapping) and prompt.get("text") and "digest" not in prompt:
            prompt_copy = dict(prompt)
            prompt_copy["digest"] = hashlib.sha256(str(prompt["text"]).encode("utf-8")).hexdigest()
            impl["prompt"] = prompt_copy
        body["implementation"] = impl
    return body


def publish_studio_scorers(
    client: EvaluationStudioClient,
    scorer_specs: Sequence[Mapping[str, Any]],
    *,
    idempotency_prefix: str,
) -> dict[str, dict[str, Any]]:
    """Create Named Scorers (and optional extra versions) with implementation provenance."""
    registry: dict[str, dict[str, Any]] = {}
    for idx, spec in enumerate(scorer_specs):
        name = str(spec["name"])
        allowed = list(spec.get("allowed_target_kinds") or ["case"])
        value_type = str(spec["value_type"])
        v1_body = _build_scorer_body(spec, fallback_name=name, fallback_allowed=allowed, value_type=value_type)
        created = client.request(
            "POST",
            "scorers",
            json_body=v1_body,
            idempotency_key=_idempotency_key(idempotency_prefix, f"scorer-{idx}-v1"),
        )
        scorer_id = str(created["scorer_id"])
        version_ids = [str(created["version_id"])]
        for v_idx, v_spec in enumerate(spec.get("additional_versions") or (), start=2):
            merged = {**spec, **v_spec}
            vn_body = _build_scorer_body(merged, fallback_name=name, fallback_allowed=allowed, value_type=value_type)
            v_created = client.request(
                "POST",
                f"scorers/{scorer_id}/versions",
                json_body=vn_body,
                idempotency_key=_idempotency_key(idempotency_prefix, f"scorer-{idx}-v{v_idx}"),
            )
            version_ids.append(str(v_created["version_id"]))
        registry[name] = {
            "name": name,
            "scorer_id": scorer_id,
            "version_id": version_ids[-1],
            "version_ids": version_ids,
            "value_type": value_type,
        }
    return registry


def _create_trajectory_tree(
    client: EvaluationStudioClient,
    dataset_id: str,
    traj_spec: Mapping[str, Any],
    *,
    idempotency_prefix: str,
    path_prefix: str,
    parent_trajectory_id: str | None = None,
    root_case_id: str | None = None,
) -> dict[str, Any]:
    """Recursively create a top-level or nested sub-agent trajectory and its turn cases."""
    if root_case_id is None:
        root_attrs = dict(traj_spec.get("attributes") or {})
        if traj_spec.get("source"):
            root_attrs["source"] = traj_spec["source"]
        root_case_payload: dict[str, Any] = {
            "input": traj_spec["input"],
            "output": traj_spec.get("output"),
            "tags": list(traj_spec.get("tags") or ()),
            "attributes": root_attrs,
        }
        if traj_spec.get("example_key") is not None:
            root_case_payload["example_key"] = str(traj_spec["example_key"])
        if traj_spec.get("variant") is not None:
            root_case_payload["variant"] = str(traj_spec["variant"])
        added_root = client.request(
            "PATCH",
            f"datasets/{dataset_id}/cases",
            json_body={"cases": [root_case_payload]},
            idempotency_key=_idempotency_key(idempotency_prefix, f"{path_prefix}-root"),
        )
        root_case_id = str(added_root["case_ids"][0])

    traj_payload: dict[str, Any] = {
        "name": str(traj_spec["name"]),
        "root_case_id": root_case_id,
    }
    if parent_trajectory_id is not None:
        traj_payload["parent_trajectory_id"] = parent_trajectory_id
    if traj_spec.get("variant"):
        traj_payload["variant"] = str(traj_spec["variant"])

    created_traj = client.request(
        "POST",
        f"datasets/{dataset_id}/trajectories",
        json_body={"trajectories": [traj_payload]},
        idempotency_key=_idempotency_key(idempotency_prefix, f"{path_prefix}-traj"),
    )
    trajectory_id = str(created_traj["trajectory_ids"][0])

    turn_case_ids: list[str] = []
    child_trajectories: list[dict[str, Any]] = []
    for t_idx, turn in enumerate(traj_spec.get("turns") or ()):
        turn_payload: dict[str, Any] = {
            "trajectory_id": trajectory_id,
            "input": turn.get("input"),
            "output": turn.get("output"),
            "tags": list(turn.get("tags") or ()),
            "attributes": dict(turn.get("attributes") or {}),
        }
        variant = turn.get("variant") or traj_spec.get("variant")
        if variant is not None:
            turn_payload["variant"] = str(variant)
        turn_added = client.request(
            "PATCH",
            f"datasets/{dataset_id}/cases",
            json_body={"cases": [turn_payload]},
            idempotency_key=_idempotency_key(idempotency_prefix, f"{path_prefix}-t{t_idx}"),
        )
        t_case_id = str(turn_added["case_ids"][0])
        turn_case_ids.append(t_case_id)
        for s_idx, sub_spec in enumerate(turn.get("sub_agents") or ()):
            child_receipt = _create_trajectory_tree(
                client,
                dataset_id,
                sub_spec,
                idempotency_prefix=idempotency_prefix,
                path_prefix=f"{path_prefix}-t{t_idx}-sub{s_idx}",
                parent_trajectory_id=trajectory_id,
                root_case_id=t_case_id,
            )
            child_trajectories.append(child_receipt)

    return {
        "name": str(traj_spec["name"]),
        "trajectory_id": trajectory_id,
        "root_case_id": root_case_id,
        "turn_case_ids": turn_case_ids,
        "child_trajectories": child_trajectories,
        "scores": dict(traj_spec.get("scores") or {}),
    }


def publish_studio_dataset(
    client: EvaluationStudioClient,
    dataset_spec: Mapping[str, Any],
    *,
    idempotency_prefix: str,
) -> dict[str, Any]:
    """Create a Dataset with v1/v2 case batches, optional trajectories, and published versions."""
    attrs: dict[str, Any] = {}
    if dataset_spec.get("description"):
        attrs["description"] = str(dataset_spec["description"])
    if dataset_spec.get("tags"):
        attrs["tags"] = [str(t) for t in dataset_spec["tags"]]
    if dataset_spec.get("alias"):
        attrs["alias"] = str(dataset_spec["alias"])

    ds_body: dict[str, Any] = {"name": str(dataset_spec["name"]), "attributes": attrs}
    if dataset_spec.get("uri"):
        ds_body["uri"] = str(dataset_spec["uri"])

    dataset = client.request(
        "POST",
        "datasets",
        json_body=ds_body,
        idempotency_key=_idempotency_key(idempotency_prefix, "ds-create"),
    )
    dataset_id = str(dataset["dataset_id"])

    batches: list[Sequence[Mapping[str, Any]]] = list(dataset_spec.get("version_batches") or ())
    if not batches and dataset_spec.get("cases"):
        batches = [dataset_spec["cases"]]

    all_case_records: list[dict[str, Any]] = []
    version_ids: list[str] = []
    trajectory_receipts: list[dict[str, Any]] = []
    trajectories_supported = True

    for b_idx, batch in enumerate(batches):
        wire_cases = []
        for case in batch:
            case_attrs = dict(case.get("attributes") or {})
            if case.get("source"):
                case_attrs["source"] = case["source"]
            c_item: dict[str, Any] = {
                "input": case.get("input"),
                "output": case.get("output"),
                "tags": list(case.get("tags") or ()),
                "attributes": case_attrs,
            }
            if case.get("example_key") is not None:
                c_item["example_key"] = str(case["example_key"])
            if case.get("variant") is not None:
                c_item["variant"] = str(case["variant"])
            wire_cases.append(c_item)

        if wire_cases:
            added = client.request(
                "PATCH",
                f"datasets/{dataset_id}/cases",
                json_body={"cases": wire_cases},
                idempotency_key=_idempotency_key(idempotency_prefix, f"ds-cases-b{b_idx}"),
            )
            for case_spec, case_id in zip(batch, added["case_ids"], strict=True):
                all_case_records.append(
                    {
                        "case_id": str(case_id),
                        "example_key": case_spec.get("example_key"),
                        "scores": dict(case_spec.get("scores") or {}),
                    }
                )
        if b_idx == len(batches) - 1 and dataset_spec.get("trajectories"):
            by_example = {r["example_key"]: r["case_id"] for r in all_case_records if r.get("example_key")}
            for tr_idx, tr_spec in enumerate(dataset_spec["trajectories"]):
                reused_root = by_example.get(tr_spec.get("example_key"))
                try:
                    trajectory_receipts.append(
                        _create_trajectory_tree(
                            client,
                            dataset_id,
                            tr_spec,
                            idempotency_prefix=idempotency_prefix,
                            path_prefix=f"tr{tr_idx}",
                            root_case_id=reused_root,
                        )
                    )
                except CesNotImplementedError:
                    trajectories_supported = False
                    # If a standalone root case was created before the 501 response, score it as a case row.
                    if reused_root is None and tr_spec.get("scores"):
                        root_attrs = dict(tr_spec.get("attributes") or {})
                        if tr_spec.get("source"):
                            root_attrs["source"] = tr_spec["source"]
                        root_case_payload: dict[str, Any] = {
                            "input": tr_spec["input"],
                            "output": tr_spec.get("output"),
                            "tags": list(tr_spec.get("tags") or ()),
                            "attributes": root_attrs,
                        }
                        if tr_spec.get("example_key") is not None:
                            root_case_payload["example_key"] = str(tr_spec["example_key"])
                        if tr_spec.get("variant") is not None:
                            root_case_payload["variant"] = str(tr_spec["variant"])
                        replayed_root = client.request(
                            "PATCH",
                            f"datasets/{dataset_id}/cases",
                            json_body={"cases": [root_case_payload]},
                            idempotency_key=_idempotency_key(idempotency_prefix, f"tr{tr_idx}-root"),
                        )
                        all_case_records.append(
                            {
                                "case_id": str(replayed_root["case_ids"][0]),
                                "example_key": tr_spec.get("example_key"),
                                "scores": dict(tr_spec.get("scores") or {}),
                            }
                        )
                    break
        published_ver = client.request(
            "POST",
            f"datasets/{dataset_id}/versions",
            json_body={},
            idempotency_key=_idempotency_key(idempotency_prefix, f"ds-ver-{b_idx}"),
        )
        version_ids.append(str(published_ver["dataset_version_id"]))

    if not batches and dataset_spec.get("trajectories"):
        for tr_idx, tr_spec in enumerate(dataset_spec["trajectories"]):
            try:
                trajectory_receipts.append(
                    _create_trajectory_tree(
                        client,
                        dataset_id,
                        tr_spec,
                        idempotency_prefix=idempotency_prefix,
                        path_prefix=f"tr{tr_idx}",
                    )
                )
            except CesNotImplementedError:
                trajectories_supported = False
                break
        published_ver = client.request(
            "POST",
            f"datasets/{dataset_id}/versions",
            json_body={},
            idempotency_key=_idempotency_key(idempotency_prefix, "ds-ver-traj"),
        )
        version_ids.append(str(published_ver["dataset_version_id"]))

    return {
        "name": str(dataset_spec["name"]),
        "dataset_id": dataset_id,
        "dataset_version_id": version_ids[-1] if version_ids else str(dataset["head_version_id"]),
        "dataset_version_ids": version_ids,
        "cases": all_case_records,
        "trajectories": trajectory_receipts,
        "trajectories_supported": trajectories_supported,
    }


def publish_studio_evaluation(
    client: EvaluationStudioClient,
    eval_spec: Mapping[str, Any],
    dataset_receipt: Mapping[str, Any],
    scorer_registry: Mapping[str, Mapping[str, Any]],
    *,
    idempotency_prefix: str,
) -> dict[str, Any]:
    """Create a Case or Trajectory Evaluation, attach Named Scorers, log scores, freeze version, and report metrics."""
    target_kind = str(eval_spec.get("primary_target_kind") or "case")
    attrs: dict[str, Any] = {}
    if eval_spec.get("tags"):
        attrs["tags"] = [str(t) for t in eval_spec["tags"]]
    if eval_spec.get("alias"):
        attrs["alias"] = str(eval_spec["alias"])

    dataset_version_id = eval_spec.get("dataset_version_id") or dataset_receipt["dataset_version_id"]
    evaluation = client.request(
        "POST",
        "evaluations",
        json_body={
            "name": str(eval_spec["name"]),
            "primary_target_kind": target_kind,
            "source": {"kind": "fixed", "dataset_version_id": str(dataset_version_id)},
            "attributes": attrs,
        },
        idempotency_key=_idempotency_key(idempotency_prefix, "eval-create"),
    )
    evaluation_id = str(evaluation["evaluation_id"])

    targets = (
        dataset_receipt.get("trajectories", [])
        if target_kind == "trajectory"
        else dataset_receipt.get("cases", [])
    )
    id_field = "trajectory_id" if target_kind == "trajectory" else "case_id"

    used_scorer_names: list[str] = []
    score_entries: list[dict[str, Any]] = []
    scorer_version_overrides = dict(eval_spec.get("scorer_version_index") or {})

    for target_row in targets:
        row_scores = target_row.get("scores") or {}
        for scorer_name, score_val in row_scores.items():
            if score_val is None or scorer_name not in scorer_registry:
                continue
            s_info = scorer_registry[scorer_name]
            v_idx = scorer_version_overrides.get(scorer_name, -1)
            chosen_version_id = s_info["version_ids"][v_idx]
            if scorer_name not in used_scorer_names:
                used_scorer_names.append(scorer_name)
            score_entries.append(
                {
                    "scorer_id": s_info["scorer_id"],
                    "scorer_version_id": chosen_version_id,
                    "target": {"kind": target_kind, "id": target_row[id_field]},
                    "value": score_val,
                }
            )

    if used_scorer_names:
        attach_payload = []
        for s_name in used_scorer_names:
            s_info = scorer_registry[s_name]
            v_idx = scorer_version_overrides.get(s_name, -1)
            attach_payload.append(
                {
                    "scorer_id": s_info["scorer_id"],
                    "version_id": s_info["version_ids"][v_idx],
                }
            )
        client.request(
            "PATCH",
            f"evaluations/{evaluation_id}/scorers",
            json_body={"scorers": attach_payload},
            idempotency_key=_idempotency_key(idempotency_prefix, "eval-scorers"),
        )

    if score_entries:
        client.request(
            "POST",
            "scores",
            json_body={"scores": score_entries},
            idempotency_key=_idempotency_key(idempotency_prefix, "eval-scores"),
        )

    eval_ver = client.request(
        "POST",
        f"evaluations/{evaluation_id}/versions",
        json_body={},
        idempotency_key=_idempotency_key(idempotency_prefix, "eval-version"),
    )

    subject = eval_spec.get("model")
    metrics_map = dict(eval_spec.get("metrics") or {})
    if metrics_map:
        metric_items = [
            {"name": str(m_name), "subject": str(subject) if subject else None, "value": m_val}
            for m_name, m_val in metrics_map.items()
            if m_val is not None
        ]
        if metric_items:
            client.request(
                "POST",
                f"evaluations/{evaluation_id}/metrics",
                json_body={"metrics": metric_items},
                idempotency_key=_idempotency_key(idempotency_prefix, "eval-metrics"),
            )

    return {
        "name": str(eval_spec["name"]),
        "evaluation_id": evaluation_id,
        "evaluation_version_id": str(eval_ver["evaluation_version_id"]),
        "dataset_id": dataset_receipt["dataset_id"],
        "dataset_version_id": str(dataset_version_id),
        "primary_target_kind": target_kind,
        "model": subject,
        "metrics": metrics_map,
    }


def publish_evaluation_studio_suite(
    project: str,
    suite_spec: Mapping[str, Any],
    *,
    client: EvaluationStudioClient | None = None,
    scope_id: str | None = None,
    idempotency_seed: str | None = None,
) -> dict[str, Any]:
    """Publish a complete Evaluation Studio suite (Scorers, Datasets, Trajectories, Evaluations) idempotently."""
    owns_client = client is None
    if client is None:
        resolved_scope = scope_id or ensure_forge_project(project)
        client = EvaluationStudioClient(project, scope_id=resolved_scope)
    else:
        resolved_scope = client.scope_id

    seed = idempotency_seed or digest({"project": project, "suite": suite_spec.get("suite_id", "default")})[:16]
    try:
        scorers = publish_studio_scorers(
            client,
            suite_spec.get("scorers") or (),
            idempotency_prefix=f"{seed}-sc",
        )
        datasets: dict[str, dict[str, Any]] = {}
        for d_idx, ds_spec in enumerate(suite_spec.get("datasets") or ()):
            ds_key = str(ds_spec.get("key") or ds_spec["name"])
            datasets[ds_key] = publish_studio_dataset(
                client,
                ds_spec,
                idempotency_prefix=f"{seed}-ds{d_idx}",
            )
        evaluations: list[dict[str, Any]] = []
        skipped_evaluations: list[dict[str, Any]] = []
        for e_idx, ev_spec in enumerate(suite_spec.get("evaluations") or ()):
            ds_ref = datasets[str(ev_spec["dataset_key"])]
            if (
                str(ev_spec.get("primary_target_kind") or "case") == "trajectory"
                and not ds_ref.get("trajectories_supported", True)
            ):
                skipped_evaluations.append(
                    {
                        "name": str(ev_spec["name"]),
                        "primary_target_kind": "trajectory",
                        "reason": "CES backend returned HTTP 501 not_implemented for trajectories",
                    }
                )
                continue
            try:
                ev_receipt = publish_studio_evaluation(
                    client,
                    ev_spec,
                    ds_ref,
                    scorers,
                    idempotency_prefix=f"{seed}-ev{e_idx}",
                )
            except CesNotImplementedError as exc:
                skipped_evaluations.append(
                    {
                        "name": str(ev_spec["name"]),
                        "primary_target_kind": str(ev_spec.get("primary_target_kind") or "case"),
                        "reason": str(exc),
                    }
                )
                continue
            ev_receipt["url"] = evaluation_studio_url(project, "evaluations", ev_receipt["evaluation_id"])
            evaluations.append(ev_receipt)

        return {
            "project": project,
            "scope_id": resolved_scope,
            "urls": {
                "overview": evaluation_studio_url(project, "overview"),
                "evaluations": evaluation_studio_url(project, "evaluations"),
                "datasets": evaluation_studio_url(project, "datasets"),
                "scorers": evaluation_studio_url(project, "scorers"),
                "get_started": evaluation_studio_url(project, "get-started"),
            },
            "scorers": scorers,
            "datasets": {
                k: {
                    **v,
                    "url": evaluation_studio_url(project, "datasets", v["dataset_id"]),
                }
                for k, v in datasets.items()
            },
            "evaluations": evaluations,
            "skipped_evaluations": skipped_evaluations,
        }
    finally:
        if owns_client:
            client.close()


def publish_session_evaluation_studio(session: Any, suite_spec: Mapping[str, Any]) -> dict[str, Any]:
    """Session-backed idempotent wrapper storing Evaluation Studio receipts in the workspace journal."""
    receipt_key = "evaluation_studio/" + digest([session.project, suite_spec])[:24]
    existing = session.read().get("publications", {}).get(receipt_key)
    if existing and existing.get("status") == "published":
        return existing
    result = publish_evaluation_studio_suite(
        session.project,
        suite_spec,
        idempotency_seed=digest([session.workspace_id, receipt_key])[:16],
    )
    saved = {"status": "published", **result}
    with session.transaction() as state:
        state["publications"][receipt_key] = saved
    return saved


_LOWER_IS_BETTER_TOKENS = (
    "error",
    "latency",
    "cost",
    "duplicate",
    "collision",
    "crush",
    "seconds",
    "ms",
    "usd",
    "unrequested",
    "failed",
    "abstained",
)


def _ces_field_value(value: Any, *, project: str, run_id: str) -> Any:
    from .media import is_image

    if is_image(value):
        fmt = str(value.get("format") or "png")
        sha = str(value["sha256"])
        return wandb_image_ces_cell(
            uri=f"wandb-run-file://{project}/{run_id}/media/images/{sha[:16]}.{fmt}",
            sha256=sha,
            size=int(value["size"]),
            width=int(value.get("width") or 640),
            height=int(value.get("height") or 480),
            image_format=fmt,
            caption=str(value["caption"]) if value.get("caption") else None,
        )
    if isinstance(value, Mapping):
        return {str(k): _ces_field_value(v, project=project, run_id=run_id) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_ces_field_value(v, project=project, run_id=run_id) for v in value]
    return value


def _flatten_ces_map(value: Any, prefix: str, out: dict[str, Any], *, project: str, run_id: str) -> None:
    from .media import is_image

    if value is None:
        return
    if isinstance(value, Mapping) and value and not is_image(value):
        for k, child in value.items():
            _flatten_ces_map(child, f"{prefix}.{k}", out, project=project, run_id=run_id)
        return
    out[prefix] = _ces_field_value(value, project=project, run_id=run_id)


def _extract_agent_lens_source(project: str, row: Mapping[str, Any]) -> dict[str, Any] | None:
    from urllib.parse import unquote

    evidence = row.get("evidence")
    candidates = []
    if isinstance(evidence, Mapping):
        candidates.extend([evidence.get("agent_lens"), evidence.get("trace_url")])
    candidates.extend([row.get("agent_lens"), row.get("trace_url")])
    for raw in candidates:
        if not isinstance(raw, str) or "/conversations/" not in raw:
            continue
        conv_part = raw.split("/conversations/", 1)[1].split("/", 1)[0].split("?", 1)[0].strip()
        if conv_part:
            return agent_lens_case_source(project, unquote(conv_part))
    return None


def _infer_comparison_scorer_specs(versions: Mapping[str, Sequence[Mapping[str, Any]]]) -> list[dict[str, Any]]:
    observed: dict[str, list[Any]] = {}
    for rows in versions.values():
        for row in rows:
            merged = {"error": row.get("error"), **(row.get("scores") or {})}
            for key, val in merged.items():
                if val is not None:
                    observed.setdefault(str(key), []).append(val)
    specs: list[dict[str, Any]] = []
    for key in sorted(observed):
        vals = observed[key]
        lower_key = key.lower()
        higher_is_better = not any(tok in lower_key for tok in _LOWER_IS_BETTER_TOKENS)
        if all(isinstance(v, bool) for v in vals):
            specs.append(
                {
                    "name": key,
                    "value_type": "boolean",
                    "higher_is_better": higher_is_better,
                    "allowed_target_kinds": ["case"],
                }
            )
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            specs.append(
                {
                    "name": key,
                    "value_type": "number",
                    "higher_is_better": higher_is_better,
                    "allowed_target_kinds": ["case"],
                }
            )
        else:
            specs.append(
                {
                    "name": key,
                    "value_type": "string",
                    "allowed_target_kinds": ["case"],
                }
            )
    return specs


def _coerce_ces_score(value: Any, value_type: str) -> Any:
    if value is None:
        return None
    if value_type == "boolean":
        return bool(value)
    if value_type == "number":
        return float(value)
    return str(value)


def publish_comparison_to_studio(
    session: Any,
    name: str,
    versions: Mapping[str, Sequence[Mapping[str, Any]]],
    *,
    summaries: Mapping[str, Mapping[str, Any]] | None = None,
    records: Mapping[str, Mapping[str, Any]] | None = None,
    save_record: Any = None,
    labels: Mapping[str, str] | None = None,
    client: EvaluationStudioClient | None = None,
) -> dict[str, dict[str, Any]]:
    """Publish a `publish_comparison` version set into CoreWeave Evaluation Studio (CES) add-on mode."""
    from .media import bind_root
    from .publication import comparison_metrics
    from .session import safe_name

    current_records: dict[str, dict[str, Any]] = {
        label: dict((records or {}).get(label) or {}) for label in versions
    }
    pending_labels = [
        label
        for label in versions
        if current_records[label].get("ces_status") != "published"
        or not current_records[label].get("ces_url")
    ]
    if not pending_labels:
        return current_records

    owns_client = client is None
    if client is None:
        try:
            resolved_scope = ensure_forge_project(session.project)
            client = EvaluationStudioClient(session.project, scope_id=resolved_scope)
        except Exception as exc:  # noqa: BLE001 — isolate optional CES add-on failures from core exports.
            err_msg = str(exc)[:400]
            for label in pending_labels:
                current_records[label].update(ces_status="unavailable", ces_error=err_msg)
                if save_record is not None:
                    save_record(label, current_records[label])
            return current_records

    try:
        scorer_specs = _infer_comparison_scorer_specs(versions)
        scorer_store_key = "ces-scorers/" + safe_name(name)
        saved_scorers = dict(session.read().get("publications", {}).get(scorer_store_key) or {})
        missing_specs = [
            spec
            for spec in scorer_specs
            if spec["name"] not in saved_scorers
            or saved_scorers[spec["name"]].get("value_type") != spec["value_type"]
        ]
        if missing_specs:
            try:
                for spec in missing_specs:
                    created = publish_studio_scorers(
                        client,
                        [spec],
                        idempotency_prefix=digest(
                            [session.workspace_id, "ces-sc", name, spec["name"], spec["value_type"]]
                        )[:16],
                    )
                    saved_scorers.update(created)
                with session.transaction() as state:
                    state["publications"][scorer_store_key] = dict(saved_scorers)
            except Exception as exc:  # noqa: BLE001 — isolate optional CES add-on failures from core exports.
                err_msg = str(exc)[:400]
                for label in pending_labels:
                    current_records[label].update(ces_status="unavailable", ces_error=err_msg)
                    if save_record is not None:
                        save_record(label, current_records[label])
                return current_records

        overview_url = evaluation_studio_url(session.project, "evaluations")
        for label in pending_labels:
            record = current_records[label]
            raw_rows = list(versions[label])
            run_id = record.get("run_id") or digest([session.workspace_id, name, label, raw_rows])[:32]
            try:
                bound_rows = bind_root(raw_rows, session.root)
                ces_cases: list[dict[str, Any]] = []
                for row in bound_rows:
                    case_id = str(row["case_id"])
                    flat_in: dict[str, Any] = {"case_id": case_id}
                    _flatten_ces_map(
                        row.get("input"),
                        "input",
                        flat_in,
                        project=session.project,
                        run_id=run_id,
                    )
                    flat_out: dict[str, Any] = {}
                    _flatten_ces_map(
                        row.get("prediction"),
                        "prediction",
                        flat_out,
                        project=session.project,
                        run_id=run_id,
                    )
                    _flatten_ces_map(
                        row.get("target"),
                        "target",
                        flat_out,
                        project=session.project,
                        run_id=run_id,
                    )
                    if not flat_out:
                        flat_out = {"status": "recorded"}
                    raw_scores = {"error": row.get("error"), **(row.get("scores") or {})}
                    case_scores = {}
                    for sc_name, sc_info in saved_scorers.items():
                        coerced = _coerce_ces_score(raw_scores.get(sc_name), sc_info["value_type"])
                        if coerced is not None:
                            case_scores[sc_name] = coerced
                    case_entry: dict[str, Any] = {
                        "example_key": case_id,
                        "variant": str(label),
                        "input": flat_in,
                        "output": flat_out,
                        "tags": [safe_name(name), safe_name(label)],
                        "scores": case_scores,
                    }
                    source = _extract_agent_lens_source(session.project, row)
                    if source is not None:
                        case_entry["source"] = source
                    ces_cases.append(case_entry)

                idem_seed = digest([session.workspace_id, "ces-ver", name, label, run_id])[:16]
                ds_receipt = publish_studio_dataset(
                    client,
                    {
                        "name": safe_name(f"{name}-{label}-cases"),
                        "description": f"Workshop comparison cases for {name} ({label}).",
                        "tags": [safe_name(session.workshop), safe_name(name)],
                        "cases": ces_cases,
                    },
                    idempotency_prefix=f"{idem_seed}-ds",
                )
                summary_in = dict((summaries or {}).get(label) or {})
                merged_metrics: dict[str, Any] = {}
                for m_k, m_v in {
                    **comparison_metrics(session, name, raw_rows, summary_in),
                    **summary_in,
                }.items():
                    if isinstance(m_v, bool):
                        merged_metrics[str(m_k)] = m_v
                    elif isinstance(m_v, (int, float)):
                        merged_metrics[str(m_k)] = float(m_v)
                    elif isinstance(m_v, str):
                        merged_metrics[str(m_k)] = m_v

                display_label = (labels or {}).get(label, label)
                ev_receipt = publish_studio_evaluation(
                    client,
                    {
                        "name": f"{name} / {display_label}",
                        "primary_target_kind": "case",
                        "model": str(label),
                        "tags": [safe_name(session.workshop), safe_name(name)],
                        "metrics": merged_metrics,
                    },
                    ds_receipt,
                    saved_scorers,
                    idempotency_prefix=f"{idem_seed}-ev",
                )
                record.update(
                    ces_status="published",
                    ces_dataset_id=ds_receipt["dataset_id"],
                    ces_evaluation_id=ev_receipt["evaluation_id"],
                    ces_evaluation_version_id=ev_receipt["evaluation_version_id"],
                    ces_url=evaluation_studio_url(
                        session.project, "evaluations", ev_receipt["evaluation_id"]
                    ),
                    ces_overview_url=overview_url,
                )
                record.pop("ces_error", None)
            except Exception as exc:  # noqa: BLE001 — isolate optional CES add-on failures per version.
                record.update(ces_status="unavailable", ces_error=str(exc)[:400])
            if save_record is not None:
                save_record(label, record)
        return current_records
    finally:
        if owns_client:
            client.close()
