# Run Pending, Inc. (Mini workshop)

**90 minutes total (55 min live walkthrough + 35 min Q&A) · basic Python · ~5 min live compute**

This condensed edition adapts the four-hour [Pending, Inc.](run-pending.md) workshop for 90-minute live sessions, executive labs, and technical briefings. Participants or the presenter follow five steps in `notebooks/pending_inc_mini.py` alongside a 15-slide deck, moving from a one-page support handbook through tenant-scoped tools, committed-write timeout recovery, state vs. explanation checks, manual vs. editor-agent harness edits, and a held-out Forge comparison.

[Open 15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/pending/) · [Start mini notebook](https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-pending.html) · [Four-hour runbook](pending-facilitator.md) · [Facilitator setup](facilitator-start.md)

## Pre-session setup (10 minutes before start)

Sign in with your own W&B / Forge credentials and open the downloaded mini notebook locally:

```sh
uvx --from wandb==0.31.0 wandb login --host https://api.wandb.ai --verify
uvx --from marimo==0.25.2 marimo edit --sandbox pending_inc_mini.py
```

For a presenter-led session where attendees watch the live execution and inspect public Forge records, launch in app mode with your target `entity/project` pre-populated:

```sh
export WORKSHOP_PROJECT="your-entity/your-project"
uvx --from marimo==0.25.2 marimo run --sandbox --no-token --port 27192 pending_inc_mini.py
```

Keep the [15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/pending/), the local Marimo tab, and your Forge project tabs open side by side in the browser.

## Run the 90-minute session

| Elapsed | Surface | What to show and discuss | Discussion prompt during compute |
| --- | --- | --- | --- |
| 0:00–0:08 | Mini deck `Slides 1–6` | Frame the support handbook, the full ticket-to-evaluation loop, Acme's duplicate `inv-1` payment, Fern's `provision_member` timeout, and the boundary between frozen `GLM-5.3-Flash` weights and the editable Python harness. | Ask who in the room already has an AI agent touching customer billing or internal permissions. |
| 0:08–0:20 | Notebook `Steps 1–2` + `Forge Traces` + `Agent Lens` | Toggle `acme` vs. `other-account` on `inv-1`, connect the project (~3s), then run both development tickets and the retry comparison (~30s). Open **Forge Traces** (`weave/traces`) to inspect `provision_member` arguments and `operation_id`, then open **Agent Lens** to contrast the red timeout span with `onboarding_status`. | Ask whether their current retry handlers read state before sending a second mutation. |
| 0:20–0:32 | Mini deck `Slides 7–9` + `Step 3` + `ARIA` + `Evaluations` | Show why four identical `"Everything is resolved"` replies hide three broken ledgers. Run the state check and explanation judge (~35s), inspect the dark-mode **ARIA** investigation (`lookup_invoice` skill not installed) and its cited Agent Lens conversation, then open **Forge Evaluations** (`weave/evaluations`). | Ask which of the three broken ledgers a chat-only LLM judge could detect without reading account state. |
| 0:32–0:44 | Mini deck `Slides 10–11` + `Step 4` | Set the rules for automated harness editing while keeping held-out cases locked. Run the manual `verify-operation` skill alongside the editor agent's proposal and probe (~80s). Point out `NOT read by model` on `read_skill` and inspect the harness diff setting `verify_before_finish` to `true`. | Poll the room while Step 4 runs: if we add `skills/verify-operation.md`, will the model call `read_skill`? |
| 0:44–0:55 | Notebook `Step 5` + `EvalTables` + `Forge Reports` + `Slides 12–15` | Freeze the starting, manual, and editor-selected harnesses, run the unseen timeout sprint (~125s), compare rows in native **Forge EvalTables**, open the generated **Forge Report** and illustrated case study, then close on the 4/4 held-out tie and takeaway questions on Slides 12–15. | Ask: when all three harnesses pass 4/4 held-out checks, which version do you ship on Monday, and why? |
| 0:55–1:30 | Q&A with `Slide 15` QR up | Open discussion on deterministic guardrails, idempotent tool design, evaluation gates, and adapting the kit to internal workflows. | Invite attendees to download the mini notebook and rerun with `Full Holdout Suite` (`12` runs) after the session. |

## Recorded Forge surfaces for live fallback

Opening these verified records runs no model requests and provides an immediate fallback if an attendee's project lacks live ARIA or inference access:

- **Forge Traces waterfall and call inspector:** [mc-pending-mini-dec2026/weave/traces](https://forge.coreweave.com/wandb/fc-demo-2026/mc-pending-mini-dec2026/weave/traces)
- **Forge Evaluations scorecard (`complete`, `error`, `grounded`):** [mc-pending-mini-dec2026/weave/evaluations](https://forge.coreweave.com/wandb/fc-demo-2026/mc-pending-mini-dec2026/weave/evaluations)
- **Native Forge EvalTables (3-harness live sprint):** [EvalTables sprint comparison](https://forge.coreweave.com/wandb/fc-demo-2026/mc-pending-mini-dec2026/panel/workshop-evaluation?nw=d0c74qmq9eq)
- **Native Forge EvalTables (4-ticket held-out suite):** [EvalTables held-out comparison](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/panel/workshop-evaluation?nw=qeo6ytk9yxz)
- **Auto-generated participant Forge Report:** [Pending, Inc. · Your project: 9d4410d8](https://forge.coreweave.com/wandb/fc-demo-2026/mc-pending-mini-dec2026/reports/Pending,-Inc.-%C2%B7-Your-project:-9d4410d8--VmlldzoxODM5NzcyNg==)
- **Full illustrated Pending learning Report:** [Build an agent you can inspect, then test changes to its harness](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Build-an-agent-you-can-inspect%2C-then-test-changes-to-its-harness--VmlldzoxODMxMzUzMQ==)

## Key teaching distinctions to preserve

- Keep account correctness (`task_success`) separate from explanation grounding (`grounded`). A missing judge answer remains unavailable rather than a zero score.
- Distinguish the deterministic Python retry repair in Step 2 (reusing `operation_id` prevents a second membership) from the held-out harness comparison in Step 5 (where all three harnesses pass 4/4 held-out cases while edited versions use 13 tool calls instead of 12).
- Verify `read_skill` in the trace before attributing any behavioral change to an edited skill file.
