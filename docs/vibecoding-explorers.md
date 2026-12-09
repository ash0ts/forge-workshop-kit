# Vibecoding Custom Explorers on Forge Server-Side Rollups

ML researchers and AI engineers frequently ask Claude Code, Codex, Cursor, or OpenCode to build custom experiment and trace explorers tailored to their domain (`Compute Compass`, regime drawdown matrices, 6-DOF trajectory clearance views, or medicinal-chemistry Pareto plots).

The most common mistake coding agents make when building custom GUIs is pulling full raw run histories or thousands of raw trace spans into the browser and aggregating them client-side. That stalls the UI and burns org query quotas.

This guide gives you drop-in setup instructions and copy-paste prompts so your coding agent queries **server-side aggregations** next to where the data lives.

## 1. Install the Skill and W&B MCP in 30 Seconds

Copy [`skills/forge-agent-loop/SKILL.md`](../skills/forge-agent-loop/SKILL.md) into your repository (`.agents/skills/forge-agent-loop/SKILL.md` or `.claude/skills/forge-agent-loop/SKILL.md`) and point your agent's MCP config at [`skills/forge-agent-loop/mcp.json`](../skills/forge-agent-loop/mcp.json) (`https://mcp.withwandb.com/mcp` with `WANDB_API_KEY`).

You can also point any coding agent directly at [`llms.txt`](../llms.txt) for the full catalog of patterns and reference implementations.

## 2. Which Server-Side Endpoint to Use for Each View

| Custom GUI component | Server-side MCP tool / HTTP endpoint | Typical wire payload | Avoid doing this |
| --- | --- | --- | --- |
| **Compute Compass** (quality vs. compute/tokens) | `query_wandb_tool` projecting only `summaryMetrics(keys=[...])` + `config(keys=[...])` | `1 to 4 KB` for 50 runs | Fetching full `history` arrays across every step and run |
| **Agent latency, token & error scorecard** | `get_weave_agent_span_stats_tool` (`POST /agents/spans/stats`) | `~1.5 KB` (`p50`, `p95`, `p99`, token sums) | Calling `query_weave_traces_tool` for 5,000 raw spans |
| **Failure-mode treemap or triage queue** | `get_agent_lens_category_breakdowns_tool` + `list_agent_lens_category_example_turns_tool` | `~2 KB` + 3 linked example turns | Re-clustering raw assistant messages in browser JS |
| **Learning curve overlay** | `get_run_history_tool` with explicit `keys=[...]` and `samples=200` | `<15 KB` | Downloading multi-megabyte un-sampled `.wandb` logs |
| **Shared research backlog (`Frontier Fleet`)** | Read/write `project-context.json` (`PROJECT_CONTEXT.md`) artifact | `<8 KB` | Re-scanning 100+ historical runs every session to guess what was already tried |

## 3. Copy-Paste Prompts for Claude Code, Codex, Cursor, and OpenCode

### Prompt A: Standalone Compute Compass & Regime Explorer (Quant / ML Research)

```text
Read skills/forge-agent-loop/SKILL.md and PROJECT_CONTEXT.md first.
Build a self-contained single-file HTML explorer (`compute-compass.html`) for Forge project `<entity>/<project>`.
Query ONLY server-side summaries (`query_wandb_tool` with explicit `summaryMetrics` keys and `get_weave_agent_span_stats_tool`), never raw span dumps.
Plot primary validation quality on the Y-axis against log compute units / token cost on the X-axis, highlight the Pareto frontier, flag runs that spend >10x compute for <1% gain as `UNDERPERFORMING COMPUTE`, and link each point directly to its Forge run or Agent Lens conversation URL.
```

### Prompt B: Agent Failure Triage & Distillation Queue (AI Engineering)

```text
Read skills/forge-agent-loop/SKILL.md.
Using W&B MCP against `<entity>/<project>`, fetch server-side span stats (`get_weave_agent_span_stats_tool`) and Agent Lens Insights category breakdowns (`get_agent_lens_category_breakdowns_tool`).
Generate a clean local HTML triage dashboard listing the top failure categories by turn volume, p95 latency, and token spend, with direct deep links into the 3 representative `AgentChatView` conversations per cluster and a button to export reviewed turns as SFT/distillation JSONL.
```

### Prompt C: Parallel Research Loop with Shared Project Context (`Frontier Fleet`)

```text
Read skills/forge-agent-loop/SKILL.md and load `project-context.json` (`forge_workshop_kit.project_context`).
Before proposing or running any new experiment on `<entity>/<project>`, check `facts_agents_get_wrong`, `tried_experiments`, and `backlog` so you do not repeat any `Rejected` ablation.
Propose 2 non-overlapping hypotheses within `constraints.budget_usd` using `propose_hypothesis(..., expected_revision=...)`, execute them with parent run-fork tags, verify Agent Lens spans with `diagnose_agent_lens_instrumentation_tool` until `verdict == "clean"`, and record outcomes back to `PROJECT_CONTEXT.md`.
```

## 4. Reference Implementations in This Repository

- **Bio-ML Compute Compass (`~1.5 KB` vs `>245 KB` raw dump):** [`src/forge_workshop_kit/bio_triage/compass_ui.py`](../src/forge_workshop_kit/bio_triage/compass_ui.py)
- **Quant Regime & Compute Compass (`~1.9 KB` vs `>314 KB` raw dump):** [`src/forge_workshop_kit/quant_alpha/compass_ui.py`](../src/forge_workshop_kit/quant_alpha/compass_ui.py)
- **6-DOF Robotics X-Z Clearance & 20 Hz Latency Explorer:** [`src/forge_workshop_kit/robotics_rollout/explorer_ui.py`](../src/forge_workshop_kit/robotics_rollout/explorer_ui.py)
- **Cross-Product Project Context & Backlog (`PROJECT_CONTEXT.md`):** [`src/forge_workshop_kit/project_context.py`](../src/forge_workshop_kit/project_context.py)
