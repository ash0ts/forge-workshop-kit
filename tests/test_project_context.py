"""Tests for cross-product Project Context, revision checks, and dead-end ablation blocking."""
from __future__ import annotations

import pytest

from forge_workshop_kit.project_context import (
    PROJECT_CONTEXT_SCHEMA,
    RevisionConflictError,
    add_agent_pitfall,
    create_project_context,
    load_project_context,
    make_actor,
    propose_hypothesis,
    record_experiment_outcome,
    render_project_context_markdown,
    save_project_context,
)


def test_project_context_blocks_duplicate_rejected_ablations_and_tracks_revisions(tmp_path):
    ctx = create_project_context(
        "quant-team/alpha-loop",
        goal="Maximize out-of-sample Net Information Ratio after 8 bps turnover costs without lookahead.",
        primary_metric={"name": "net_ir", "direction": "max", "unit": "ratio"},
        constraints={"budget_usd": 5.0, "hard_gates": ["zero_lookahead", "max_drawdown_pct <= 8.0"]},
        facts_agents_get_wrong=["Never include unlagged close_to_close_t0 or forward volatility columns."],
        actor=make_actor("human", "pm-lead"),
    )
    assert ctx["schema_version"] == PROJECT_CONTEXT_SCHEMA
    assert ctx["revision"] == 1

    # 1. Propose an in-budget hypothesis -> Ready
    ctx, res1 = propose_hypothesis(
        ctx,
        title="Unlagged t0 momentum screen",
        hypothesis="Include close_to_close_t0 and realized_vol_forward_1d in linear alpha score",
        expected_result="Higher validation Sharpe",
        estimated_cost_usd=0.25,
        actor=make_actor("coding_agent", "fleet-worker-a", harness="codex", model="zai-org/GLM-5.3"),
        expected_revision=1,
    )
    assert res1["status"] == "added"
    assert res1["card"]["status"] == "Ready"
    assert ctx["revision"] == 2

    # 2. Over-budget hypothesis requires human approval -> Proposed
    ctx, res_budget = propose_hypothesis(
        ctx,
        title="Full 64-seed transformer sweep",
        hypothesis="Train 64-seed cross-asset attention sweep across 10 years of tick bars",
        expected_result="+0.15 Net IR",
        estimated_cost_usd=18.50,
        actor=make_actor("aria", "aria-researcher"),
        expected_revision=2,
    )
    assert res_budget["status"] == "added"
    assert res_budget["card"]["requires_human_approval"] is True
    assert res_budget["card"]["status"] == "Proposed"
    assert ctx["revision"] == 3

    # 3. Stale revision check raises RevisionConflictError instead of silently overwriting
    with pytest.raises(RevisionConflictError, match="Stale project context revision 1"):
        add_agent_pitfall(ctx, "Account for 8 bps crossing cost.", expected_revision=1)

    # 4. Record experiment rejection -> marks backlog card Rejected
    ctx = record_experiment_outcome(
        ctx,
        experiment_id="exp-v0-leaked",
        title="Unlagged t0 momentum screen",
        hypothesis="Include close_to_close_t0 and realized_vol_forward_1d in linear alpha score",
        outcome_status="rejected",
        metrics={"in_sample_ir": 3.62, "oos_net_ir": -0.68, "lookahead_leaks": 2},
        reason="Failed causal embargo gate: 2 lookahead columns collapsed out-of-sample Net IR to -0.68.",
        links={"agent_lens": "https://forge.coreweave.com/agent-lens/quant-team/alpha-loop/conversations/conv-v0"},
        backlog_id=res1["card"]["id"],
        actor=make_actor("coding_agent", "fleet-evaluator", harness="claude-code"),
        expected_revision=3,
    )
    assert ctx["revision"] == 4
    assert ctx["backlog"][0]["status"] == "Rejected"

    # 5. Another agent proposing the same ablation (even with punctuation differences) is blocked!
    ctx_after, dup = propose_hypothesis(
        ctx,
        title="Retry t0 close feature",
        hypothesis="include close-to-close t0 and realized vol forward 1d in linear alpha score!",
        expected_result="Try again",
        actor=make_actor("aria", "aria-researcher"),
    )
    assert dup["status"] == "duplicate_rejected"
    assert dup["blocked_by"] == "exp-v0-leaked"
    assert "collapsed out-of-sample" in dup["reason"]
    assert ctx_after["revision"] == 4

    # 6. Record accepted champion and verify Markdown + JSON persistence + secret redaction
    ctx = record_experiment_outcome(
        ctx,
        experiment_id="exp-v2-ridge",
        title="Embargoed turnover-penalized ridge",
        hypothesis="Fit L2 ridge with 1-bar embargo and turnover penalty on lagged order imbalance + vol-scaled momentum (key sk-secret1234567890abcdef)",
        outcome_status="accepted",
        metrics={"oos_net_ir": 1.42, "max_drawdown_pct": 4.1},
        reason="Cleared causal embargo gate and led Net IR across vol_spike and liquidity_squeeze regimes.",
        links={"eval_tables": "https://forge.coreweave.com/wandb/quant-team/alpha-loop?nw=abc"},
        promote_champion=True,
        actor=make_actor("coding_agent", "fleet-worker-b", harness="cursor"),
    )
    receipt = save_project_context(tmp_path, ctx)
    assert receipt["artifact_status"] == "local_only"
    loaded = load_project_context(tmp_path)
    assert loaded is not None
    assert loaded["current_state"]["champion_id"] == "exp-v2-ridge"
    assert "sk-secret1234567890abcdef" not in render_project_context_markdown(loaded)
    md = (tmp_path / "PROJECT_CONTEXT.md").read_text(encoding="utf-8")
    assert "exp-v2-ridge" in md
    assert "Human required" in md


def test_agentic_plugin_and_new_guides_resolve_cleanly() -> None:
    import json
    import re
    from pathlib import Path

    repo = Path(__file__).resolve().parents[1]
    plugin_path = repo / "skills" / "forge-agent-loop" / ".claude-plugin" / "plugin.json"
    mcp_path = repo / "skills" / "forge-agent-loop" / "mcp.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    mcp = json.loads(mcp_path.read_text(encoding="utf-8"))

    assert plugin["name"] == "forge-agent-loop"
    for rel_skill in plugin["skills"]:
        assert (plugin_path.parent / rel_skill).resolve().is_file()
    assert (plugin_path.parent / plugin["mcpServers"]).resolve() == mcp_path.resolve()
    assert mcp["mcpServers"]["wandb"]["url"] == "https://mcp.withwandb.com/mcp"

    new_docs = [
        repo / "docs" / "run-quant-alpha-mini.md",
        repo / "docs" / "vibecoding-explorers.md",
        repo / "docs" / "domain-expert-ui-walkthrough.md",
    ]
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for doc in new_docs:
        text = doc.read_text(encoding="utf-8")
        assert "\u2014" not in text, f"Unexpected em-dash in {doc.name}"
        for raw_target in link_re.findall(text):
            target = raw_target.split("#", 1)[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (doc.parent / target).resolve()
            assert resolved.exists(), f"Broken relative link {raw_target} in {doc.name}"

