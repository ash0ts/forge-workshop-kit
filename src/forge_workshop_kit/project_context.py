"""Shared cross-product Project Context and Hypothesis Backlog for humans and agents.

Implements the structured project narrative pattern across Models, Agent Lens,
ARIA, Distillation, and Evaluations: one versioned record holding the project
goal, primary metric, hard constraints, pitfalls agents get wrong, tried runs
with Forge evidence links, and a Kanban hypothesis backlog (`Proposed`, `Ready`,
`In progress`, `Done`, `Rejected`) with actor provenance and optimistic revision
checks so parallel research agents do not overwrite each other or repeat
already-rejected ablations.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

from .endpoints import sanitize_telemetry_value
from .session import digest, safe_name

PROJECT_CONTEXT_SCHEMA = "forge.project_context.v1"
VALID_BACKLOG_STATUSES = ("Proposed", "Ready", "In progress", "Done", "Rejected")
VALID_ACTOR_KINDS = ("human", "aria", "coding_agent")


class RevisionConflictError(RuntimeError):
    """Raised when a writer supplies a stale `expected_revision`."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_hypothesis_key(text: str) -> str:
    """Normalize a hypothesis summary so repeated ablations match reliably."""
    cleaned = re.sub(r"[^a-z0-9]+", " ", str(text).strip().lower()).strip()
    if not cleaned:
        raise ValueError("Hypothesis text cannot be empty.")
    return cleaned


def make_actor(
    kind: str = "human",
    name: str = "participant",
    *,
    harness: str | None = None,
    model: str | None = None,
) -> dict[str, str]:
    if kind not in VALID_ACTOR_KINDS:
        raise ValueError(f"Actor kind must be one of {VALID_ACTOR_KINDS}, got {kind!r}.")
    cleaned_name = str(name).strip() or kind
    actor: dict[str, str] = {"kind": kind, "name": cleaned_name}
    if harness:
        actor["harness"] = str(harness).strip()
    if model:
        actor["model"] = str(model).strip()
    return actor


def create_project_context(
    project: str,
    *,
    goal: str,
    primary_metric: Mapping[str, Any],
    constraints: Mapping[str, Any] | None = None,
    facts_agents_get_wrong: Sequence[str] = (),
    actor: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Create revision 1 of a structured cross-product project context document."""
    cleaned_project = str(project).strip()
    if "/" not in cleaned_project:
        raise ValueError("Project context requires `entity/project`.")
    cleaned_goal = str(goal).strip()
    if not cleaned_goal:
        raise ValueError("Project context requires a non-empty `goal`.")
    metric_name = str(primary_metric.get("name", "")).strip()
    direction = str(primary_metric.get("direction", "max")).strip()
    if not metric_name or direction not in ("max", "min"):
        raise ValueError("primary_metric requires `name` and `direction` ('max' or 'min').")

    writer = make_actor(**dict(actor)) if actor else make_actor("human", "project-owner")
    now = _utc_now()
    base_constraints = {
        "budget_usd": float((constraints or {}).get("budget_usd", 8.0)),
        "hard_gates": [str(item) for item in (constraints or {}).get("hard_gates", [])],
    }
    for extra_key, extra_val in (constraints or {}).items():
        if extra_key not in base_constraints:
            base_constraints[extra_key] = extra_val

    doc: dict[str, Any] = {
        "schema_version": PROJECT_CONTEXT_SCHEMA,
        "project": cleaned_project,
        "revision": 1,
        "updated_at": now,
        "last_editor": writer,
        "goal": cleaned_goal,
        "primary_metric": {
            "name": metric_name,
            "direction": direction,
            "unit": str(primary_metric.get("unit", "")).strip(),
        },
        "constraints": base_constraints,
        "current_state": {
            "champion_id": None,
            "summary": "No verified champion promoted yet.",
            "links": {},
        },
        "facts_agents_get_wrong": [str(item).strip() for item in facts_agents_get_wrong if str(item).strip()],
        "tried_experiments": [],
        "backlog": [],
        "history": [
            {
                "revision": 1,
                "timestamp": now,
                "actor": writer,
                "summary": "Initialized structured project context.",
            }
        ],
    }
    sanitized, _ = sanitize_telemetry_value(doc)
    return sanitized


def _bump_revision(
    ctx: Mapping[str, Any],
    *,
    expected_revision: int | None,
    actor: Mapping[str, str],
    summary: str,
) -> dict[str, Any]:
    current_rev = int(ctx.get("revision", 1))
    if expected_revision is not None and int(expected_revision) != current_rev:
        raise RevisionConflictError(
            f"Stale project context revision {expected_revision}; latest revision is {current_rev}. "
            "Re-read project context before writing so parallel agents do not overwrite each other."
        )
    updated = deepcopy(dict(ctx))
    writer = make_actor(**dict(actor))
    now = _utc_now()
    next_rev = current_rev + 1
    updated["revision"] = next_rev
    updated["updated_at"] = now
    updated["last_editor"] = writer
    updated.setdefault("history", []).append(
        {
            "revision": next_rev,
            "timestamp": now,
            "actor": writer,
            "summary": str(summary).strip(),
        }
    )
    sanitized, _ = sanitize_telemetry_value(updated)
    return sanitized


def find_prior_dead_end(ctx: Mapping[str, Any], hypothesis: str) -> dict[str, Any] | None:
    """Return the prior record if `hypothesis` matches a rejected experiment or backlog item."""
    key = normalize_hypothesis_key(hypothesis)
    key_hash = digest([key])[:12]

    for exp in ctx.get("tried_experiments", []):
        if exp.get("status") == "rejected":
            exp_key = exp.get("hypothesis_key") or normalize_hypothesis_key(exp.get("hypothesis", exp.get("title", "")))
            if exp_key == key or exp.get("hypothesis_fingerprint") == key_hash:
                return {
                    "source": "tried_experiments",
                    "id": exp.get("id"),
                    "reason": exp.get("reason", "Previously tested and rejected."),
                    "links": dict(exp.get("links", {})),
                }

    for card in ctx.get("backlog", []):
        if card.get("status") == "Rejected":
            card_key = card.get("hypothesis_key") or normalize_hypothesis_key(card.get("hypothesis", ""))
            if card_key == key or card.get("hypothesis_fingerprint") == key_hash:
                return {
                    "source": "backlog",
                    "id": card.get("id"),
                    "reason": card.get("rejection_reason", "Previously ruled out."),
                    "links": dict(card.get("links", {})),
                }
    return None


def propose_hypothesis(
    ctx: Mapping[str, Any],
    *,
    title: str,
    hypothesis: str,
    expected_result: str,
    estimated_cost_usd: float = 0.0,
    actor: Mapping[str, str] | None = None,
    owner: str | None = None,
    violates_constraint: bool = False,
    expected_revision: int | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Add a hypothesis card to the backlog unless an earlier run already ruled it out."""
    prior = find_prior_dead_end(ctx, hypothesis)
    if prior is not None:
        return deepcopy(dict(ctx)), {
            "status": "duplicate_rejected",
            "blocked_by": prior["id"],
            "reason": prior["reason"],
            "links": prior["links"],
        }

    writer = make_actor(**dict(actor)) if actor else make_actor("coding_agent", "research-agent")
    budget_limit = float(ctx.get("constraints", {}).get("budget_usd", 8.0))
    cost = round(max(0.0, float(estimated_cost_usd)), 4)
    needs_approval = bool(violates_constraint or cost > budget_limit)

    key = normalize_hypothesis_key(hypothesis)
    fingerprint = digest([key])[:12]
    card_id = f"hyp-{len(ctx.get('backlog', [])) + 1:02d}-{fingerprint[:6]}"
    initial_status = "Proposed" if needs_approval else "Ready"

    card = {
        "id": card_id,
        "title": str(title).strip(),
        "hypothesis": str(hypothesis).strip(),
        "hypothesis_key": key,
        "hypothesis_fingerprint": fingerprint,
        "expected_result": str(expected_result).strip(),
        "estimated_cost_usd": cost,
        "requires_human_approval": needs_approval,
        "status": initial_status,
        "proposer": writer,
        "owner": str(owner or writer["name"]).strip(),
        "rejection_reason": None,
        "links": {},
    }
    working = deepcopy(dict(ctx))
    working.setdefault("backlog", []).append(card)
    updated = _bump_revision(
        working,
        expected_revision=expected_revision,
        actor=writer,
        summary=f"Proposed {card_id}: {card['title']} ({initial_status})",
    )
    return updated, {"status": "added", "card": card}


def record_experiment_outcome(
    ctx: Mapping[str, Any],
    *,
    experiment_id: str,
    title: str,
    hypothesis: str,
    outcome_status: str,
    metrics: Mapping[str, Any],
    reason: str,
    links: Mapping[str, str] | None = None,
    backlog_id: str | None = None,
    promote_champion: bool = False,
    actor: Mapping[str, str] | None = None,
    expected_revision: int | None = None,
) -> dict[str, Any]:
    """Record a completed experiment, update matching backlog cards, and advance champion state if promoted."""
    if outcome_status not in ("accepted", "rejected", "inconclusive"):
        raise ValueError("outcome_status must be 'accepted', 'rejected', or 'inconclusive'.")
    writer = make_actor(**dict(actor)) if actor else make_actor("coding_agent", "research-agent")
    key = normalize_hypothesis_key(hypothesis)
    fingerprint = digest([key])[:12]
    clean_links = {str(k): str(v) for k, v in (links or {}).items() if v}

    working = deepcopy(dict(ctx))
    entry = {
        "id": str(experiment_id).strip(),
        "title": str(title).strip(),
        "hypothesis": str(hypothesis).strip(),
        "hypothesis_key": key,
        "hypothesis_fingerprint": fingerprint,
        "status": outcome_status,
        "metrics": dict(metrics),
        "reason": str(reason).strip(),
        "links": clean_links,
        "actor": writer,
        "recorded_at": _utc_now(),
    }
    working.setdefault("tried_experiments", []).append(entry)

    for card in working.get("backlog", []):
        matches_id = backlog_id and card.get("id") == backlog_id
        matches_key = card.get("hypothesis_fingerprint") == fingerprint
        if matches_id or matches_key:
            card["status"] = "Done" if outcome_status == "accepted" else ("Rejected" if outcome_status == "rejected" else "In progress")
            if outcome_status == "rejected":
                card["rejection_reason"] = str(reason).strip()
            card["links"] = {**dict(card.get("links", {})), **clean_links}

    if promote_champion and outcome_status == "accepted":
        working["current_state"] = {
            "champion_id": entry["id"],
            "summary": f"{entry['title']}: {entry['reason']}",
            "metrics": dict(metrics),
            "links": clean_links,
        }

    return _bump_revision(
        working,
        expected_revision=expected_revision,
        actor=writer,
        summary=f"Recorded {entry['id']} ({outcome_status}): {entry['title']}",
    )


def add_agent_pitfall(
    ctx: Mapping[str, Any],
    pitfall: str,
    *,
    actor: Mapping[str, str] | None = None,
    expected_revision: int | None = None,
) -> dict[str, Any]:
    """Append a domain fact or pitfall so ARIA and external coding agents stop repeating it."""
    cleaned = str(pitfall).strip()
    if not cleaned:
        raise ValueError("Pitfall note cannot be empty.")
    working = deepcopy(dict(ctx))
    existing = working.setdefault("facts_agents_get_wrong", [])
    if cleaned in existing:
        return working
    existing.append(cleaned)
    writer = make_actor(**dict(actor)) if actor else make_actor("human", "reviewer")
    return _bump_revision(
        working,
        expected_revision=expected_revision,
        actor=writer,
        summary=f"Added domain pitfall: {cleaned[:64]}",
    )


def render_project_context_markdown(ctx: Mapping[str, Any]) -> str:
    """Render human- and coding-agent-readable Markdown for `PROJECT_CONTEXT.md`."""
    metric = ctx.get("primary_metric", {})
    state = ctx.get("current_state", {})
    editor = ctx.get("last_editor", {})
    editor_tag = f"{editor.get('name', 'unknown')} ({editor.get('kind', 'human')}" + (
        f" via {editor['harness']})" if editor.get("harness") else ")"
    )
    lines = [
        f"# Project Context: `{ctx.get('project', '')}`",
        "",
        f"- **Revision:** `v{ctx.get('revision', 1)}` · **Last edited by:** {editor_tag} at `{ctx.get('updated_at', '')}`",
        f"- **Goal:** {ctx.get('goal', '')}",
        f"- **Primary metric:** `{metric.get('name', '')}` ({metric.get('direction', '')}"
        + (f", {metric.get('unit')}" if metric.get("unit") else "")
        + ")",
        f"- **Budget cap:** `${ctx.get('constraints', {}).get('budget_usd', 0):.2f}`",
        "",
        "## Current State",
        f"- **Champion:** `{state.get('champion_id') or 'none'}`",
        f"- **Summary:** {state.get('summary', '')}",
    ]
    for label, url in (state.get("links") or {}).items():
        lines.append(f"- **{label}:** {url}")

    lines.extend(["", "## Facts Agents Get Wrong (Do Not Repeat)"])
    pitfalls = ctx.get("facts_agents_get_wrong") or []
    if pitfalls:
        for item in pitfalls:
            lines.append(f"- {item}")
    else:
        lines.append("- None recorded yet.")

    lines.extend(["", "## Experiment Backlog", "", "| ID | Status | Hypothesis | Est. Cost | Approval | Note / Reason |", "| --- | --- | --- | --- | --- | --- |"])
    for card in ctx.get("backlog") or []:
        note = card.get("rejection_reason") or card.get("expected_result", "")
        approval = "Human required" if card.get("requires_human_approval") else "Auto-ready"
        lines.append(
            f"| `{card['id']}` | {card['status']} | {card['title']} | ${card.get('estimated_cost_usd', 0.0):.2f} | {approval} | {note} |"
        )
    if not ctx.get("backlog"):
        lines.append("| `none` | Empty | No queued hypotheses yet | $0.00 | n/a | n/a |")

    lines.extend(["", "## Tried Experiments", ""])
    for exp in ctx.get("tried_experiments") or []:
        actor = exp.get("actor", {})
        actor_label = actor.get("name", "agent")
        lines.append(f"- **`{exp['id']}` ({exp['status']})** by `{actor_label}`: {exp['title']} -> {exp['reason']}")
    if not ctx.get("tried_experiments"):
        lines.append("- None executed yet.")
    return "\n".join(lines) + "\n"


def save_project_context(
    state_dir: Path,
    ctx: Mapping[str, Any],
    *,
    session=None,
    publish_artifact: bool = False,
) -> dict[str, Any]:
    """Write `project-context.json` and `PROJECT_CONTEXT.md` locally, with optional W&B Artifact versioning."""
    target_dir = Path(state_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    json_path = target_dir / "project-context.json"
    md_path = target_dir / "PROJECT_CONTEXT.md"

    sanitized, redaction_stats = sanitize_telemetry_value(dict(ctx))
    markdown_text = render_project_context_markdown(sanitized)
    json_path.write_text(json.dumps(sanitized, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(markdown_text, encoding="utf-8")

    receipt: dict[str, Any] = {
        "revision": sanitized["revision"],
        "json_path": str(json_path),
        "markdown_path": str(md_path),
        "redacted_count": sum(redaction_stats.values()),
        "artifact_status": "local_only",
        "artifact_ref": None,
    }

    if publish_artifact and session is not None and getattr(session, "project", None):
        try:
            import wandb

            ws_id = getattr(session, "workspace_id", "shared")
            artifact_name = safe_name(f"project-context-{ws_id[:8]}")
            publisher = getattr(session, "publisher", None)
            entity, proj = str(session.project).split("/", 1)
            run_cm = (
                publisher.run(
                    name=f"project-context-v{sanitized['revision']}",
                    job_type="project-context",
                    config={"revision": sanitized["revision"], "workspace_id": ws_id},
                )
                if publisher is not None
                else wandb.init(
                    entity=entity,
                    project=proj,
                    name=f"project-context-v{sanitized['revision']}",
                    job_type="project-context",
                    config={"revision": sanitized["revision"], "workspace_id": ws_id},
                    reinit="finish_previous",
                )
            )
            with run_cm as run:
                artifact = wandb.Artifact(
                    name=artifact_name,
                    type="project-context",
                    metadata={
                        "schema_version": PROJECT_CONTEXT_SCHEMA,
                        "revision": sanitized["revision"],
                        "last_editor": sanitized.get("last_editor", {}),
                        "champion_id": sanitized.get("current_state", {}).get("champion_id"),
                    },
                )
                artifact.add_file(str(json_path), name="project-context.json")
                artifact.add_file(str(md_path), name="PROJECT_CONTEXT.md")
                logged = run.log_artifact(artifact, aliases=["latest", f"rev-{sanitized['revision']}"])
                if hasattr(logged, "wait"):
                    logged.wait()
                receipt["artifact_status"] = "published"
                receipt["artifact_ref"] = getattr(logged, "qualified_name", f"{session.project}/{artifact_name}:rev-{sanitized['revision']}")
        except Exception as exc:
            receipt["artifact_status"] = "unavailable"
            receipt["artifact_error"] = str(exc)

    return receipt


def load_project_context(state_dir: Path) -> dict[str, Any] | None:
    """Load `project-context.json` from `state_dir` if present."""
    json_path = Path(state_dir) / "project-context.json"
    if not json_path.is_file():
        return None
    return json.loads(json_path.read_text(encoding="utf-8"))
