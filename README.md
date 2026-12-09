# Forge Workshop Kit

Seven hands-on Python workshops (plus four 90-minute mini editions) that follow a customer or engineering problem through code, a result, and a tested change. Handle a refund, forecast solar observations, route a support request, inspect a circuit board, coordinate coding agents, investigate a booking agent, recover a 6-DOF robotics workcell, or stress-test systematic trading signals.

Getting a first output is the beginning of the exercise. Participants then inspect a mistake or unexpected result, change the relevant code, and test it on the same cases. Each workshop includes an illustrated Report, an editable notebook, a deck, free code checks, and recorded outcomes you can inspect before running anything.

Participants run an editable notebook and save results to their own Forge project. The facilitator can read published progress and help requests. There is no workshop gateway or shared account.

**These are technical previews.** The notebooks and decks are published, but external-account checks and participant rehearsals are still outstanding. See [current status and next steps](next-up.md) before scheduling a class.

The [2027 full product and industry walkthrough](https://ash0ts.github.io/forge-workshop-kit/field-tour/) walks live CoreWeave Forge Evaluation Studio, Agent Lens, server-side custom explorers, and public Reports across SaaS Agent Ops, Bio-ML, 6-DOF Robotics, and Quant Alpha, paired with the [Sales, Product, and Marketing field script](docs/sales-product-marketing-script.md). The [ten-minute narrated tour](https://ash0ts.github.io/forge-workshop-kit/walkthrough/) follows the six foundational problems through their diagrams and saved Forge records, with captions and a chapter transcript. The [media sources](media/walkthrough/README.md) include the silent edit, selected audio, subtitles, and narration script. To make another workshop video, follow [video production](docs/video-production.md); it covers the selected ElevenLabs voice, aligned captions, sound cues, and publication checks.

Start with the [workshop overview](docs/workshop-overview.md), then choose a [package for reading, demonstrating, running, or adapting a workshop](docs/use-the-workshops.md). The [public library](https://ash0ts.github.io/forge-workshop-kit/) links each example, notebook start page, deck, and download.

Download the [QR codes and tracked sharing links](https://ash0ts.github.io/forge-workshop-kit/share/) for invitations, slides, and handouts. The [sharing guide](docs/share-links.md) explains placement and tracking.

## Choose your workshop

The durations include coding, discussion, and breaks. Participants should be comfortable reading basic Python.

| Workshop | Problem and workflow | Time | Deck | Report |
| --- | --- | --- | --- | --- |
| [Pending, Inc.](https://ash0ts.github.io/forge-workshop-kit/packet/start/pending.html) | **Agent development:** give an office agent tools for refunds and account access; trace its actions and test changes to its harness. | 4 h | [Slides](https://ash0ts.github.io/forge-workshop-kit/pending/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Build-an-agent-you-can-inspect%2C-then-test-changes-to-its-harness--VmlldzoxODMxMzUzMQ==) |
| [Solar Autoresearch](https://ash0ts.github.io/forge-workshop-kit/packet/start/solar.html) | **Agent-assisted research:** train on real satellite observations, compare experiments, and test a research agent’s code edits. | 6 h | [Slides](https://ash0ts.github.io/forge-workshop-kit/solar/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Test-research-agent-changes-against-real-solar-observations--VmlldzoxODMxMzUzMg==) |
| [Customer request routing](https://ash0ts.github.io/forge-workshop-kit/packet/start/routing.html) | **Model improvement and release:** route banking requests, review mistakes, then reproduce, repair, and roll back a batch predictor. | 5½ h | [Slides](https://ash0ts.github.io/forge-workshop-kit/routing/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Train-a-support-router%2C-then-check-what-you-released--VmlldzoxODMxMzUzNw==) |
| [Circuit-board inspection](https://ash0ts.github.io/forge-workshop-kit/packet/start/inspection.html) | **Visual inspection and data selection:** compare features on real board photographs, choose what to label, and reproduce a detector. | 4 h | [Slides](https://ash0ts.github.io/forge-workshop-kit/inspection/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Find-a-missed-defect%2C-then-test-the-change--VmlldzoxODMxMzUzOA==) |
| [Transit software factory](https://ash0ts.github.io/forge-workshop-kit/packet/start/transit.html) | **Multi-agent software delivery:** coordinate builders of a departure board, integrate their patches, and test a shared lesson. | 6 h | [Slides](https://ash0ts.github.io/forge-workshop-kit/transit/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Coordinate-coding-agents%2C-then-test-the-app-they-built--VmlldzoxODMxMzUzOQ==) |
| [Airline monitoring](https://ash0ts.github.io/forge-workshop-kit/packet/start/airline_monitoring.html) | **Monitoring and evaluation improvement:** inspect simulated booking changes, review a monitoring rule, curate regression cases, and test a repair. | 6 h | [Slides](https://ash0ts.github.io/forge-workshop-kit/airline_monitoring/) | [Read](https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/Turn-an-airline-agent%27s-behavior-into-monitoring-rules-and-regression-tests--VmlldzoxODMxMzU0MA==) |
| [Robotics workcell](https://ash0ts.github.io/forge-workshop-kit/packet/start/robotics.html) | **Embodied manipulation and distillation:** enforce physical collision and force gates on 6-DOF tabletop picks, inspect VLM planner rollouts, and distill a sub-2 ms 20 Hz controller. | 3½ h | [Slides](https://ash0ts.github.io/forge-workshop-kit/robotics/) | [Read](reports/robotics.md) |

The [deck library](https://ash0ts.github.io/forge-workshop-kit/) includes PDFs and editable slide sources. For a short demonstration rather than a full class, use the [demo guide](docs/current-demo-guide.md).

### Mini workshops (90-minute live format)

Mini workshops condense a full workshop into a 55-minute live walkthrough plus 35 minutes of discussion and Q&A, keeping total live model and evaluation compute around five minutes while visiting the same Forge records. Additional mini workshops register in [`workshops.json`](src/forge_workshop_kit/workshops.json) (`mini_workshops`) and appear in the [mini workshop library](https://ash0ts.github.io/forge-workshop-kit/mini/).

| Mini workshop | Condensed 5-step flow | Time | Mini deck | Run guide |
| --- | --- | --- | --- | --- |
| [Pending, Inc. (Mini)](https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-pending.html) | Connect and verify Agent Lens, run the timeout trap, score ledgers vs. replies with ARIA, test a manual skill against the editor agent, and publish a held-out EvalTables comparison and Forge Report. | 55m + 35m Q&A | [15 slides](https://ash0ts.github.io/forge-workshop-kit/mini/pending/) | [Runbook](docs/run-pending-mini.md) |
| [Bio-ML Lead-Series Triage (Mini)](https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-bio-triage.html) | Enforce proprietary SMILES redaction and trace byte budgets, check ClinTox safety rules, render a Compute Compass explorer on server-side aggregations, distill teacher rationales into a zero-token student, and promote `:vN` to W&B Registry. | 55m + 35m Q&A | [15 slides](https://ash0ts.github.io/forge-workshop-kit/mini/bio-triage/) | [Runbook](docs/run-bio-triage-mini.md) |
| [Robotics Workcell Recovery (Mini)](https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-robotics-rollout.html) | Recover stalled 6-DOF tabletop kitting picks without tote-rim collisions or fragile-vial crushes, inspect X-Z trajectories over server-side rollups, distill teleop and VLM turns into a sub-2 ms 20 Hz controller, and promote `:vN` to W&B Registry. | 55m + 35m Q&A | [15 slides](https://ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/) | [Runbook](docs/run-robotics-rollout-mini.md) |
| [Systematic Signal Autoresearch (Mini)](https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-quant-alpha.html) | Strip `t0` lookahead leaks with a 1-bar causal embargo, coordinate parallel `Frontier Fleet` sweeps via shared `PROJECT_CONTEXT.md`, inspect a server-side Regime & Compute Compass explorer, distill a turnover-penalized Ridge policy, and promote `:vN` to W&B Registry. | 55m + 35m Q&A | [15 slides](https://ash0ts.github.io/forge-workshop-kit/mini/quant-alpha/) | [Runbook](docs/run-quant-alpha-mini.md) |

Using a coding agent (`Codex`, `Claude Code`, `Cursor`, `OpenCode`)? Point it at [`llms.txt`](llms.txt), drop [`skills/forge-agent-loop/SKILL.md`](skills/forge-agent-loop/SKILL.md) + [`mcp.json`](skills/forge-agent-loop/mcp.json) into your repository, and see [Vibecoding Custom Explorers](docs/vibecoding-explorers.md). Leading a mixed audience with PMs or domain specialists? Use the [25-minute no-code Forge UI walkthrough](docs/domain-expert-ui-walkthrough.md).

Each workshop also has a [one-page poster](https://ash0ts.github.io/forge-workshop-kit/) and step-by-step diagrams shared by its notebook and deck. The [visual guide gallery](https://ash0ts.github.io/forge-workshop-kit/visual-language/) contains 36 step-by-step explanations from the six workshops. To use them in another project, install the standalone [teenage-engineering-visualizations skill](docs/technical-visuals.md). It includes its own fonts, renderer, examples, and export checks.

## Follow the work through Forge

In Pending, open the refund's tool call in Agent Lens and check which payment it changed. In Solar, compare a forecast with the observed value, then open the training run and recover its code and weights from an Artifact. In Inspection, use EvalTables to see which board a changed detector now catches and which one it still misses.

The notebook gives you the code to change and a check to run. The linked Forge record helps you explain what happened. The [workshop guide](docs/use-the-workshops.md#follow-the-ai-work-through-forge) suggests a specific investigation for each session.

## Start a workshop

Open a workshop's start page from the table above. Download its current `.py` notebook into a folder you will keep, then follow the page's login and launch commands. You need [uv](https://docs.astral.sh/uv/getting-started/installation/); the launch command installs the notebook's pinned dependencies and opens an editable local notebook.

Sign in to [Forge](https://forge.coreweave.com) and create a project where you can write. Initialize the notebook’s controls with **Run all stale cells**, enter that `entity/project`, and inspect the opening example. Follow the access check and first tracing exercise. Training and model calls have their own explicit run buttons.

Your notebook runs locally and publishes results to that Forge project. Share the project link with the facilitator if you want progress monitoring; they do not need your API key. Use the supplied workshop data in public projects. See [setup and recovery](docs/setup.md) for the exact commands and access checks.

**Hosted templates:** each start page also links its Forge notebook and explains **Copy to project**. The hosted templates retain their last verified v0.11.1 source. Current signed-in and anonymous access checks returned “Marimo notebook management is not enabled,” so copying has not been verified. Use the website downloads for the revised exercises and direct ARIA controls; they retain the v0.12.0 runtime pins. [See the access check](docs/notebook-copy-check-v0120.json).

## Work from the repository

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). For Solar:

```sh
git clone https://github.com/ash0ts/forge-workshop-kit.git
cd forge-workshop-kit
uv sync --frozen --extra solar
uv run --extra solar wandb login --host https://api.wandb.ai --verify
uv run --extra solar marimo edit notebooks/solar_autoresearch.py
```

Enter your writable `entity/project` in the notebook. Use the [dependency table](docs/setup.md#work-from-the-repository) for the other workshops. Tools and training run in the notebook’s Python runtime; inference and publication use your Forge account. You do not need Docker or a local service.

## While you work

Each step puts the task, editable code, local check, run control, result, and Forge links together. Browsing or editing does not execute an experiment. A disabled run control names the prerequisite you need to complete.

Drafts and completed results save locally. Uploaded W&B checkpoint artifacts let you restore them after replacing a runtime. Keep `.workshop/` on a laptop and confirm the checkpoint upload before discarding a hosted runtime. [Resume and recovery instructions](docs/setup.md#resume-or-recover) explain how to retry an upload without repeating an experiment.

The default **$8 inference allowance** is adjustable per workspace. It is not an account-wide billing limit. Local training uses your laptop CPU. ARIA, native Agent Lens tag judging, and any hosted notebook compute have separate billing. In Airline, disable **Apply with AI** when you finish; closing the notebook does not disable the tag.

Each workshop pauses twice to [investigate a result with ARIA](docs/aria-investigations.md). Write what you think happened, click **Start ARIA investigation**, and open the returned conversation. Ask ARIA to check your explanation against the selected records, then open one citation yourself. For example, did the extra tool call improve the account outcome, or did both versions already finish correctly? Live access needs a supported team project and Smart features; use the bundled recorded investigation if those aren't available.

## What happened in the recorded rehearsal

The recordings include improvements, ties, and regressions. The classifiers improved in their qualified comparisons; Pending’s harnesses tied; one Solar image seed regressed; the Transit team did worse on two checks; both Airline versions passed. See [recorded results and limitations](docs/recorded-results.md) for the numbers, protocols, and source records.

Weave-backed native EvalTables comparisons are available. Airline’s last AI Alignment tests returned HTTP 500, and its prepared Insights workflow remains unqualified. [Release checks](docs/release-checks.md) distinguish working paths from outstanding access and rehearsal checks.

## Facilitate or contribute

Start with [Run a Forge workshop](docs/facilitator-start.md) to prepare the materials, set up the progress monitor, and handle access or publication failures. Each deck has a short running guide: [Pending](docs/run-pending.md), [Solar](docs/run-solar.md), [Routing](docs/run-routing.md), [Inspection](docs/run-inspection.md), [Transit](docs/run-transit.md), [Airline](docs/run-airline_monitoring.md), and [Robotics](docs/run-robotics.md).

The [facilitator notebook](notebooks/facilitator.py) reads the project links you supply; follow the [monitor setup instructions](docs/setup.md#read-participant-progress) to run it locally. Missing updates mean “unknown,” not “failed.” The [documentation index](docs/README.md) links each workshop’s schedule and evidence.

For changes to the kit, start with [CONTRIBUTING.md](CONTRIBUTING.md). The [technical specification](techspec.md) explains how notebooks, saving, accounting, tracing, and publication fit together. [Next steps](next-up.md) separates completed work from what still needs qualification.

To add a workshop, use the [starter notebook](notebooks/starter.py), [authoring guide](docs/authoring.md), and repository-local [forge-workshops skill](.agents/skills/forge-workshops/SKILL.md). Participants do not need the skill. Earlier releases and gateway-era materials are preserved in the [archive](docs/archive.md).
