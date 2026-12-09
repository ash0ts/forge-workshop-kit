# No-Code PM & Domain Specialist Forge UI Walkthrough (25 Minutes)

Not everyone improving an AI system writes Python. Product managers, medicinal chemists, support leads, and risk officers regularly inspect failures, label domain mistakes, author monitoring rules, and steer what the engineering team or coding agent tests next. This guide also gives Solutions Engineers a cold-start live demo sequence using pre-seeded projects when an account starts empty.

You need only a browser signed in to [Forge](https://forge.coreweave.com). No local terminal, `uv`, or notebook setup is required.

## Pre-Seeded Projects for Immediate Cold-Start Walkthroughs

| Audience | Pre-seeded project / public surface | What is already populated |
| --- | --- | --- |
| **Product, Support & AI Ops** | `fc-demo-2026/pending-saas-studio-v2` · [Public Pending Report](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Build-an-agent-you-can-inspect%2C-then-test-changes-to-its-harness--VmlldzoxODMxMzUzMQ==) | Three agent generations (`v0` naive, `v1` baseline harness, `v2` timeout-safe harness), `AgentChatView` tool turns, `EvalTables`, and Evaluation Studio comparisons |
| **Pharma, Biotech & Applied ML** | `fc-demo-2026/bio-moleculenet-studio-v2` · [Bio Triage Runbook](run-bio-triage-mini.md) | Redacted MoleculeNet ClinTox triage spans, frontier teacher vs. distilled student runs, Compute Compass metrics, and Registry lineage |
| **Physical AI & Embodied Robotics** | `fc-demo-2026/robotics-rollout-mini-dec2026` · [Public Robotics Report](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/reports/Robotics-workcell-recovery-%C2%B7-55-minute-mini-workshop:-2aa780f4--VmlldzoxODQyNDM4Mw==) | 6-DOF tabletop kitting rollouts (`v0` bin crash vs. `v1` VLM teacher vs. `v2` sub-1 ms `20 Hz` controller), Agent Lens spans, and `EvalTables` |
| **Quantitative Trading & Systematic Research** | `fc-demo-2026/quant-alpha-studio-v1` · [Public Quant Report](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/reports/Systematic-signal-autoresearch-%C2%B7-55-minute-mini-workshop:-e13485f4--VmlldzoxODQyNTMwMQ==) | Walk-forward `t0` lookahead vs. embargoed `Frontier Fleet` runs, versioned `PROJECT_CONTEXT.md` artifact, turnover-penalized Ridge student (`+3.34` OOS Net IR), `EvalTables`, and Evaluation Studio |
| **Airline & Regulated Ops** | [Public Airline Report](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Turn-an-airline-agent%27s-behavior-into-monitoring-rules-and-regression-tests--VmlldzoxODMxMzU0MA==) | Omitted-return-leg booking incidents, natural-language tag criteria, and curated regression cases |

> **Incognito vs. signed-in access:** Public `/wandb/<entity>/<project>/reports/*` and `/panel/*` (`EvalTables`) routes load without signing in. Opening `/agent-lens/*`, `/aria/*`, and `/evaluation-studio/*` requires an authenticated Forge session.

---

## 25-Minute Browser Track

### Step 1: Spot the Real Domain Regression in Comparisons (6 min)

1. Open **Evaluations** (`EvalTables` or **Evaluation Studio** when enabled for the org) on `fc-demo-2026/pending-saas-studio-v2`.
2. Filter to rows where two versions disagree on the **account ledger outcome** rather than surface tone.
3. Point out why domain specialists belong here: an LLM judge can score a polite apology at `0.95` while the customer's duplicate refund or dropped return flight remains broken in the underlying state.

### Step 2: Inspect the Exact Turn in Agent Lens (7 min)

1. Click a disagreed evaluation row to open its linked **Agent Lens** conversation (`AgentChatView`).
2. Read the user request, the tool arguments the agent sent, and the tool response side by side.
3. Check the header metadata (`agent_name`, `agent_version`, latency, token count) so you know which deployed harness produced the mistake without reading source code.

### Step 3: Add a Domain Tag or Guideline Without Writing Code (6 min)

1. Inside **Agent Lens**, apply a structured review tag (for example `duplicate_refund_after_timeout` or `omitted_return_segment`) or draft a plain-English **Guideline** stating the business invariant in your own domain terms.
2. Keep automatic LLM tag judging (**Apply with AI**) off until a human reviews 5 to 10 calibration examples so ambiguous wording does not create noisy alerts or extra judging spend.

### Step 4: Steer ARIA and the Shared Project Backlog (6 min)

1. Open **ARIA** from the conversation or comparison view and ask:
   - *"Across the saved runs in this project, did v2 fix the duplicate refund ledger state or only reduce assistant verbosity? Cite one trace ID."*
2. Open one cited trace link yourself to verify ARIA's claim.
3. Record the decision in the team's shared `PROJECT_CONTEXT.md` (`Done`, `Rejected`, or `Ready` next hypothesis with a hard budget cap) so engineers and coding agents (`Claude Code`, `Codex`, `Cursor`) pick up the approved domain priority instead of repeating rejected ideas.
