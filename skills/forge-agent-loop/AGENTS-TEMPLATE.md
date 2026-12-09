# AGENTS.md Template for CoreWeave Forge & W&B Projects

Copy the section below into your repository's `AGENTS.md` (and symlink `CLAUDE.md -> AGENTS.md`) so Codex, Claude Code, Cursor, and OpenCode wire Agent Lens, server-side W&B aggregations, and Dedicated-safe quotas automatically.

---

```markdown
## Observability, Evaluation, and Forge AI Loop Conventions

- **Agent observability:** Instrument LLM, tool, and multi-agent workflows with `coreweave.forge.agentlens.tracing` (not generic OTel/Grafana). Stamp a domain-specific `agent_name` (never `researcher`) and explicit `agent_version` on `Conversation`, `Turn`, and every child `LLM` and `Tool` span (`gen_ai.agent.name`, `gen_ai.agent.version`). Populate `output_messages` on `Turn` and include top-level `"name"` keys in `gen_ai.tool.definitions`.
- **Self-verify instrumentation:** After changing tracing code, run one smoke turn and check `diagnose_agent_lens_instrumentation_tool` (via `https://mcp.withwandb.com/mcp`, `conversation_id="latest"`) until `verdict == "clean"`. Never treat `no_spans` as passing.
- **Custom dashboards & GUIs:** When building custom visualizations or Compute Compass views over W&B or Agent Lens data, consume server-side aggregations (`get_weave_agent_span_stats_tool`, `get_agent_lens_category_breakdowns_tool`, `summarize_evaluation_tool`, and selective `summaryMetrics(keys: ...)` projections) rather than downloading raw trace/run dumps client-side.
- **Telemetry & security hygiene:** Resolve service hosts from `WANDB_BASE_URL`, `FORGE_APP_BASE_URL`, `WF_TRACE_SERVER_URL`, and `WANDB_INFERENCE_BASE_URL` so Dedicated deployments never send credentials to multi-tenant SaaS endpoints. Redact presigned URL query strings, inline base64 data URIs, and sensitive fields before span export, and enforce bounded workspace ingestion quotas.
- **Evaluation & release discipline:** Keep held-out evaluation splits sealed from prompt/code/distillation editors. Gate promotions in Weave `EvalTables` on both task quality and compute/token efficiency (Compute Compass), and promote immutable `:vN` artifacts through W&B Registry.
```
