# Bio-ML Lead-Series Triage · 90-Minute Facilitator Runbook

**Format:** 55-minute guided live walkthrough + 35-minute Q&A (`90 minutes` total)  
**Notebook:** `notebooks/bio_triage_mini.py`  
**Deck:** `decks/bio_triage_mini/` (`/mini/bio-triage/`)  
**Live Runtime & Budget:** ~4 minutes total compute · <$0.08 inference spend · <150 KiB trace ingestion

---

## Audience and Problem

Life-sciences and regulated R&D teams adopting coding agents (`Codex`, `Claude Code`, `Cursor`, `OpenCode`) hit five practical bottlenecks on day one:
1. **Proprietary data and raw payload leaks:** Proprietary SMILES structures, presigned URLs, or base64 assay spectrograms accidentally land in span attributes and exhaust team trace-ingestion budgets.
2. **Broken child-span attribution:** Coding agents wire generic OTel spans without stamping `gen_ai.agent.name` and `gen_ai.agent.version` on child `LLM` and `Tool` spans, leaving Agent Lens token rollups at `0`.
3. **Client-side trace-dump bottlenecks:** Custom dashboards pull megabytes of raw trace rows into the browser instead of querying server-side `/agents/spans/stats` and Pulse Insights breakdowns.
4. **Frontier reasoning latency in production:** Frontier CoT models burn hundreds of tokens per candidate when a calibrated distilled student can execute the same sandboxed assay tools in `<5 ms` at zero LLM token cost.
5. **Unverified model handoffs:** Winning policies sit in scratch notebooks instead of pinned `:vN` W&B Registry artifacts backed by sealed held-out `EvalTables`.

---

## 55-Minute Podium Pacing

| Minutes | Slides | Notebook Step | Key Live Checkpoint |
| --- | --- | --- | --- |
| `00-08` | `1-3` | **Step 1 · Connect & Isolate** | Inspect candidate `lead-dev-04` and redacted `PROPRIETARY_SCAFFOLD::` + base64 LC-MS preview, run credential-isolated descriptor check, verify setup trace in Agent Lens. |
| `08-18` | `4-6` | **Step 2 · Safety Rule & Trace Check** | Run the free check on `my_clintox_safety_check`, run `v1-frontier-cot` on 6 dev compounds, confirm `diagnose_trace_contract` returns `verdict: "clean"`. |
| `18-30` | `7-9` | **Step 3 · Server-Side Compute Compass** | Query `/agents/spans/stats` + Insights clusters (~1.5 KB vs >245 KB raw dump), inspect the rendered Compute Compass explorer and span byte-budget meter. |
| `30-43` | `10-12` | **Step 4 · Teacher-to-Student Distillation** | Inspect `masked_clintox_potency_halo` failure cluster, distill teacher rationales + 2.5x ClinTox weight into `v2-distilled-student` + SFT JSONL, refresh Pareto chart. |
| `43-55` | `13-15` | **Step 5 · Held-Out, Registry & Report** | Evaluate 6 sealed held-out compounds once, verify 100% ClinTox safety in `EvalTables`, promote `:vN` to W&B Registry, publish Forge Report. |
| `55-90` | `15` | **Open Q&A & Coding-Agent Clinic** | Connect `https://mcp.withwandb.com/mcp` in attendees' own editors and adapt `skills/forge-agent-loop/SKILL.md` to their internal agents. |

---

## Local & Dedicated-Cluster Launch Commands

```bash
uvx --from wandb==0.31.0 wandb login --host "${WANDB_BASE_URL:-https://api.wandb.ai}" --verify
uvx --from marimo==0.25.2 marimo edit --sandbox notebooks/bio_triage_mini.py
```

For clean podium presentation view:

```bash
uvx --from marimo==0.25.2 marimo run --sandbox notebooks/bio_triage_mini.py
```
