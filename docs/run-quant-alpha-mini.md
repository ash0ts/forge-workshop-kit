# Run Systematic Signal Autoresearch (Mini · 90 Minutes)

Teach quantitative researchers and ML engineers how to run parallel research agents without leaking future prices, repeating dead-end ablations, or losing gross alpha to turnover slippage.

- **Format:** 55 minutes hands-on in `notebooks/quant_alpha_mini.py` + 35 minutes discussion and Q&A.
- **Dependencies:** `routing` extra (`numpy`, `scikit-learn`).
- **Evaluation mode:** Default (`WORKSHOP_ENABLE_CES=0`) publishes comparisons to Weave-backed `EvalTables` and Forge Reports. Check the Setup add-on box or export `WORKSHOP_ENABLE_CES=1` if the room's org has CoreWeave Evaluation Studio enabled.

## Launch locally

```sh
uv sync --frozen --extra routing
uv run --extra routing wandb login --host https://api.wandb.ai --verify
uv run --extra routing marimo edit notebooks/quant_alpha_mini.py
```

Or from a standalone downloaded `quant_alpha_mini.py`:

```sh
uvx marimo edit --sandbox quant_alpha_mini.py
```

## Five-step cue sheet (55 minutes)

| Minutes | Step | What participants do | What to check in Forge |
| --- | --- | --- | --- |
| 0 to 8 | **1. Connect & isolate** | Connect a writable `entity/project`, inspect the 24 walk-forward basket windows, and verify `proprietary_alpha_expr` redaction plus the workspace byte quota. | Project created cleanly; sensitive desk strings scrubbed to `[REDACTED_SENSITIVE_FIELD]`. |
| 8 to 20 | **2. Embargo gate & Frontier Fleet** | Check `select_causal_features` locally (`embargo_bars >= 1`, zero `_t0` or `forward` columns), then run the parallel Frontier Fleet coordinated by `project-context.json`. | `PROJECT_CONTEXT.md` blocks `Fleet C` (`duplicate_rejected`) from re-running the rejected `t0` lookahead screen; Agent Lens trace contract reads `clean`. |
| 20 to 30 | **3. Regime & Compute Compass** | Render the standalone `quant-regime-compass.html` explorer over compact server-side rollups (`~1.9 KB` vs `>314 KB` raw tick dump). | Show why `Fleet A` (`36x` compute) posts `+3.63` gross IR yet drops to `-2.69` Net IR due to `liquidity_squeeze` spread churn. |
| 30 to 43 | **4. Turnover-penalized student** | Fit `v2-embargoed-net-ridge` on the 12 embargoed calibration windows with L2 shrinkage and `prev_weight` anchoring; refresh Compute Compass. | `v2-embargoed-net-ridge` moves to `PARETO LEADER` at `0` runtime LLM tokens and updates `PROJECT_CONTEXT.md`. |
| 43 to 55 | **5. Sealed OOS & Registry** | Unseal the 6 out-of-sample stress windows once, publish `EvalTables` (plus optional Evaluation Studio), register `:vN`, and publish the Forge Report. | `v2-embargoed-net-ridge` stays net positive across all 4 regimes (`+3.34` OOS Net IR vs `-8.99` leaked `v0` and `-2.69` unpenalized `v1`). |

## Discussion prompts (35 minutes)

1. Why did `v0-leaked-naive` look like a `>3.0` Sharpe discovery on mis-indexed development bars and lose `-22.2 bps/bar` out-of-sample?
2. How does storing rejected hypotheses in `project-context.json` change compute spend when three coding agents propose follow-up ablations overnight?
3. When a researcher vibecodes a custom drawdown or exposure UI in Claude Code or Codex, which server-side endpoints keep browser queries under `2 KB` instead of pulling raw bar histories?

## Pre-seeded cold-start Forge surfaces

If an attendee's laptop setup or network stalls, open the pre-seeded public project `fc-demo-2026/quant-alpha-studio-v1`:

- [Public Forge Report](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/reports/Systematic-signal-autoresearch-%C2%B7-55-minute-mini-workshop:-e13485f4--VmlldzoxODQyNTMwMQ==) (opens in incognito without sign-in)
- [Public Weave Evaluations](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/evaluations) and [Public Weave Traces](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/traces) (opens in incognito without sign-in)
- [Evaluation Studio Overview](https://forge.coreweave.com/evaluation-studio/fc-demo-2026/quant-alpha-studio-v1/overview) (requires authenticated Forge session)

