# Sales, Product, and Marketing Field Script and Walkthrough Guide

This guide gives Solutions Engineers, Account Executives, Product Managers, and Product Marketers a shared script and screen-by-screen click path for the Forge Workshop Kit. Every module answers six practical questions: when to show it, where it lives, why buyers care, how to walk the screens, how it is implemented under the hood, and what concrete outcome creates the wow moment.

Watch the full recorded walkthrough on the public site at [ash0ts.github.io/forge-workshop-kit/field-tour/](https://ash0ts.github.io/forge-workshop-kit/field-tour/).

## Quick routing by audience and meeting length

| Audience or meeting | Recommended format | Primary screens to open | Time needed |
| --- | --- | --- | --- |
| Cold discovery or executive briefing | Zero-code live Forge tour | Evaluation Studio Compare, Agent Lens trace view, and one public Forge Report | 5 to 12 minutes |
| Product Manager, analyst, or domain reviewer | Browser-only evaluation review | [Domain expert UI walkthrough](domain-expert-ui-walkthrough.md), Case Drawer, and `PROJECT_CONTEXT.md` artifact | 20 to 25 minutes |
| Meetup, customer lunch-and-learn, or SE proof-of-concept | 90-minute mini workshop (`55m` marimo lab + `35m` Q&A) | One industry mini deck (`15` slides), saved `.py` marimo notebook, and live Evaluation Studio | 90 minutes (`~5m` model runtime) |
| Applied AI engineering pilot | Full workshop (`3.5h` to `6h`) | Full Slidev deck, multi-stage notebook, server-side explorer, and W&B Registry promotion | Half day |
| Async developer or coding-agent user | Drop-in skill and MCP bundle | `skills/forge-agent-loop/`, `llms.txt`, and [Vibecoding custom explorers](vibecoding-explorers.md) | 5 minutes to install |

## Public versus signed-in link rules before you share

Always match the link you send to the viewer's session state:

1. Public zero-cookie links (`/wandb/fc-demo-2026/<project>/reports/...`, `/weave/traces`, and `/weave/evaluations`) open in an incognito browser with no login. Use these on slides, QR codes, social posts, and follow-up emails.
2. Signed-in CoreWeave Forge product routes (`/evaluation-studio/...`, `/agent-lens/...`, and `/aria/...`) require an authenticated Forge account. Drive these live on screen share or inside a workshop where participants have signed in.

---

## Module 1: Public Workshop Hub, Coding-Agent Plugin, and Shared Project Context

### When to use it
Open here during the first 60 seconds of a platform overview, DevRel talk, or engineering architecture call when a team asks: "How do our engineers, PMs, and coding agents adopt CoreWeave Forge without rewriting our repo or blowing up our context window?"

### Where it lives
- Public library: [ash0ts.github.io/forge-workshop-kit/](https://ash0ts.github.io/forge-workshop-kit/)
- 90-minute mini workshop hub: [ash0ts.github.io/forge-workshop-kit/mini/](https://ash0ts.github.io/forge-workshop-kit/mini/)
- Coding-agent plugin and MCP config: `skills/forge-agent-loop/SKILL.md`, `skills/forge-agent-loop/mcp.json`, and `skills/forge-agent-loop/.claude-plugin/plugin.json`
- Shared cross-agent memory module: `src/forge_workshop_kit/project_context.py`

### Why buyers care
Most teams now run three tools at once: a coding agent in the terminal (Claude Code, Cursor, or Codex), ARIA inside the Forge web UI, and human reviewers in Evaluation Studio. Without shared state and server-side aggregation, coding agents pull megabytes of raw trace JSON into context and repeat failed experiments that another teammate or ARIA sweep already ruled out.

### How the walkthrough flows (spoken script)
> "Everything in the Forge Workshop Kit starts from one public hub. If we have 90 minutes with a customer team, we pick one of four industry mini labs: B2B SaaS refunds, drug discovery lead triage, 6-DOF robotics, or systematic quant research. Each runs in about five minutes of live compute inside a single sandboxed marimo file.
>
> Notice the Agent Loop plugin at the bottom of the hub. Engineers drop `skills/forge-agent-loop` into Claude Code or Cursor, and it connects straight to the hosted W&B MCP server. Even better, every workshop writes a versioned `PROJECT_CONTEXT.md` artifact. When our coding agent rejects a leaked feature or an unsafe threshold, ARIA and our teammates' agents see that rejection immediately instead of burning GPU budget repeating the same mistake."

### Implementation details
- `mcp.json` points coding agents to `https://mcp.withwandb.com/mcp` using `WANDB_API_KEY` header authentication.
- `project_context.py` stores `.workshop/project-context.json` alongside a human-readable `PROJECT_CONTEXT.md` and versions both as a `wandb.Artifact(type="project-context")`.
- Optimistic `expected_revision` checks raise `RevisionConflictError` on stale concurrent edits, secret patterns (`sk_live_...`, API keys, raw desk expressions) are scrubbed before persistence, and `propose_ablation()` blocks duplicate rejected hypotheses or over-budget sweeps (`requires_human_approval`).

### Measured outcome and wow factor
- **Context payload reduction:** Server-side `CallsFilter` and ClickHouse rollups shrink multi-hundred-kilobyte trace dumps (`245 KB` to `315 KB`) down to `1.3 KB` to `1.9 KB` (`150x` to `185x` smaller) before a coding agent or custom HTML explorer ever reads a row.
- **Zero wasted re-runs:** Duplicate ablations proposed by a second agent (`aria-sweeper`) are deterministically blocked (`duplicate_rejected`) against the prior recorded rejection (`claude-code`).

---

## Module 2: Enterprise Agent Ops (`Pending, Inc.` Billing and Refunds)

### When to use it
Use this track for SaaS, FinTech support, marketplace operations, and any enterprise team building tool-calling customer or back-office agents. It lands hardest when a prospect says: "We want to move off an expensive frontier model, or our LLM-as-a-judge says our agent is 95% accurate while customers still complain."

### Where it lives
- Live Evaluation Studio: `https://forge.coreweave.com/evaluation-studio/fc-demo-2026/pending-saas-studio-v2/overview`
- Live Agent Lens: `https://forge.coreweave.com/wandb/fc-demo-2026/pending-saas-studio-v2/weave/agents`
- Public zero-cookie Forge Report: [Pending, Inc. mini workshop Report](https://forge.coreweave.com/wandb/fc-demo-2026/pending-mini-dec2026/reports/Pending-Inc.-%C2%B7-55-minute-mini-workshop:-9115808b--VmlldzoxODQxMTcwOA==)
- 15-slide deck and notebook: [ash0ts.github.io/forge-workshop-kit/mini/pending/](https://ash0ts.github.io/forge-workshop-kit/mini/pending/) and `notebooks/pending_mini.py`

### Why buyers care
Teams routinely score agents on polite prose instead of verifying database side effects. When a payment gateway returns `HTTP 504` after committing a refund, an unguarded retry double-refunds the customer while apologizing politely. Teams also assume they must pay frontier-model latency and token prices to follow multi-rule billing policies.

### How the walkthrough flows (spoken script)
> "Here is Pending, Inc. inside Evaluation Studio. We evaluate six realistic billing tickets, including duplicate charges, late cancellations, and a transient HTTP 504 gateway timeout.
>
> Look at what happens if you only use a naive tone judge: the baseline `Llama-3.1-8B` prompt scores `0.95` on tone, yet actual ledger accuracy is `25%`. Let's click into the failing `HTTP 504` row in the Case Drawer and hit `Open trace` to jump straight into Agent Lens. Inside the `AgentChatView` span tree, we see the exact root cause: `refund_payment` timed out on the wire after mutating the account, and the agent called `refund_payment` a second time without checking the invoice state or passing an idempotency key.
>
> Now switch to the Compare tab across all three candidates. Moving from `Llama-3.1-8B` to `GLM-5.3` improves policy reading, yet still leaves retry bugs exposed at higher latency. Adding a structured Billing Policy Skill and idempotent tool guardrails to `Llama-3.1-8B` lifts verified ledger accuracy from `25%` to `100%` across all held-out tickets at small-model speed."

### Implementation details
- Runs live against CoreWeave Inference (`meta-llama/Meta-Llama-3.1-8B-Instruct` vs `zai-org/GLM-5.3` / `DeepSeek-V3.1`) inside a deterministic SQLite-style billing ledger harness.
- Every turn stamps OpenTelemetry GenAI attributes (`gen_ai.agent.name`, `gen_ai.agent.version`, `gen_ai.provider.name`, top-level `name` keys on `gen_ai.tool.definitions`, and `output_messages`) on root and child spans so ClickHouse `agent_versions_mv` token rollups and `diagnose_agent_lens_instrumentation_tool` pass with zero warnings.
- Deterministic scorers inspect the post-turn account ledger (`refunds`, `credits`, `escalations`) rather than trusting assistant text.

### Measured outcome and wow factor
- **Tone trap exposed:** Naive polite-reply judge scores `0.95` while actual financial ledger accuracy sits at `25%` (`1` of `4` dev scenarios; `33%` on `6` held-out studio scenarios).
- **Small model beats unguarded frontier:** `Llama-3.1-8B` + Policy Skill + Idempotent Harness reaches `100%` (`6/6`) ledger accuracy and `0` double-refunds without frontier-model token cost.

---

## Module 3: Regulated Discovery and Teacher-Student Distillation (`Bio-ML MoleculeNet`)

### When to use it
Use this track for pharma, biotech, materials science, healthcare, and regulated R&D teams. Use it when a buyer says: "Frontier reasoning models give great scientific explanations, but we cannot run a 4-second cloud LLM across 500,000 compounds or risk a toxic false-advance."

### Where it lives
- Live Evaluation Studio: `https://forge.coreweave.com/evaluation-studio/fc-demo-2026/bio-moleculenet-studio-v2/overview`
- Live Agent Lens: `https://forge.coreweave.com/wandb/fc-demo-2026/bio-moleculenet-studio-v2/weave/agents`
- Standalone Compute Compass Explorer: [ash0ts.github.io/forge-workshop-kit/explorers/bio-compute-compass.html](https://ash0ts.github.io/forge-workshop-kit/explorers/bio-compute-compass.html)
- Public zero-cookie Forge Report: [Bio-ML lead triage Report](https://forge.coreweave.com/wandb/fc-demo-2026/bio-triage-mini-dec2026/reports/Bio-ML-lead-triage-%C2%B7-55-minute-mini-workshop:-9c3f3d32--VmlldzoxODQyMzk0NQ==)
- 15-slide deck and notebook: [ash0ts.github.io/forge-workshop-kit/mini/bio-triage/](https://ash0ts.github.io/forge-workshop-kit/mini/bio-triage/) and `notebooks/bio_triage_mini.py`

### Why buyers care
Simple Lipinski rule-of-five heuristics wave through ClinTox-positive and PAINS-reactive assay hitters (wasting wet-lab synthesis slots) and miss quaternary-charged CNS edge cases like `Glycopyrrolate`. Conversely, a tool-calling `GLM-5.3` Chemist + RDKit agent catches those traps cleanly, yet takes `4.36 seconds` and ~`1,180 tokens` per molecule.

### How the walkthrough flows (spoken script)
> "In pharma lead triage, advancing one toxic or pan-assay-interfering compound into wet-lab synthesis costs weeks of bench time. Here in Evaluation Studio on `bio-moleculenet-studio-v2`, our naive Lipinski baseline (`v0-lipinski-naive`) hits only `33%` ClinTox safety because it advances `KIN-408`, a ClinTox-flagged compound, and misclassifies quaternary-charged `Glycopyrrolate`.
>
> Clicking into Agent Lens shows how our `v1-glm5-chemist-teacher` fixes both errors: it calls `compute_rdkit_descriptors`, checks PAINS structural alerts, and writes an auditable medicinal-chemistry rationale. That lifts safety to `100%`, at `4,360 milliseconds` per molecule.
>
> Next, we open our standalone Compute Compass explorer, vibecoded on top of a `1.5 KB` server-side rollup instead of `245 KB` of raw SMILES traces. Using the teacher's curated labels on `12` distillation compounds, we fit a local `256-bit` ECFP4 Morgan fingerprint + RDKit ADMET student (`v2-distilled-ecfp4-rf`) and promote it to W&B Registry. Back in Evaluation Studio Compare, `v2` preserves `100%` triage accuracy and `100%` ClinTox safety on unseen molecules in `0.8 milliseconds` on CPU with zero LLM tokens."

### Implementation details
- Real RDKit (`rdkit>=2024.3.5`) computes MW, cLogP, TPSA, HBD/HBA, rotatable bonds, formal charge, PAINS alerts, and `256`-bit radius-2 Morgan fingerprints locally.
- Raw proprietary assay attachments and dense fingerprint arrays stay local; Weave traces log compact structural metadata and scalar descriptors.
- `compass_ui.py` queries Weave server-side summaries to render the standalone Compute Compass HTML card comparing safety, p50 latency, and token cost across versions.

### Measured outcome and wow factor
- **Safety jump:** Held-out ClinTox safety rises from `33%` (`v0` Lipinski rules) to `100%` (`v1` teacher and `v2` student).
- **Speed and cost win:** Inference latency drops from `4,360 ms` (`v1` `GLM-5.3` teacher) to `0.8 ms` (`v2` distilled ECFP4+ADMET student), a **`5,400x` speedup** running locally on CPU at **`0` LLM tokens** per compound, backed by a `163x` smaller (`1.5 KB` vs `245 KB`) server-side rollup.

---

## Module 4: Embodied Physical AI and 20 Hz Edge Control (`6-DOF Robotics Workcell`)

### When to use it
Use this track for robotics, autonomous systems, industrial automation, semiconductor/electronics assembly, and edge AI prospects. Pull it up whenever a customer asks: "How does W&B fit physical AI when our robot control loop runs at `20 Hz` (`50 ms` budget) and we cannot put a cloud VLM in the real-time loop or ship gigabytes of wrist-camera video to the cloud?"

### Where it lives
- Live Evaluation Studio: `https://forge.coreweave.com/evaluation-studio/fc-demo-2026/robotics-rollout-mini-dec2026/overview`
- Live Agent Lens: `https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/agents`
- Standalone X-Z Clearance & 20 Hz Explorer: [ash0ts.github.io/forge-workshop-kit/explorers/robotics-20hz-explorer.html](https://ash0ts.github.io/forge-workshop-kit/explorers/robotics-20hz-explorer.html)
- Public zero-cookie Forge Report: [Robotics workcell recovery Report](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/reports/Robotics-workcell-recovery-%C2%B7-55-minute-mini-workshop:-243f48ab--VmlldzoxODQyMzk0Nw==)
- Full deck, mini deck, and notebooks: [ash0ts.github.io/forge-workshop-kit/robotics/](https://ash0ts.github.io/forge-workshop-kit/robotics/), [ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/](https://ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/), `notebooks/robotics_workcell.py`, and `notebooks/robotics_rollout_mini.py`

### Why buyers care
Open-loop pick waypoints (`z=110 mm`, `14.2 N` grip) clip `140 mm` bin walls and crush `8 N` borosilicate glass vials. Cloud VLM planners (`inspect_workcell_scene` -> `simulate_waypoint_plan`) recover from occluded picks safely in simulation, yet take `8.1 seconds` per decision, stalling a `20 Hz` (`50 ms`) robot control loop. Meanwhile, raw human `so101_leader` teleoperation demos include noisy rim-clipping episodes that poison naive behavior cloning if left uncurated.

### How the walkthrough flows (spoken script)
> "Physical AI teams have a hard `50-millisecond` clock at `20 Hz`. Here in Evaluation Studio on `robotics-rollout-mini-dec2026`, we evaluate six unseen kitting shift picks on a 6-DOF tabletop arm. Our fixed open-loop controller (`v0-openloop-crash`) succeeds on only `17%` of picks: it clips the `140-millimeter` supply-bin rim and crushes fragile `8-Newton` glass vials with `14.2 Newtons` of force.
>
> Clicking `Open trace` into Agent Lens shows our `v1-vlm-sim-teacher`. Before moving hardware, the VLM inspects structured scene metadata, proposes a raised clearance arc, tests it inside `simulate_waypoint_plan`, and rejects a `125 mm` rim clip before committing `z=245 mm` at `5.4 N`. Notice zero raw wrist-camera RGB frames or proprietary CAD meshes leave the cell.
>
> Next, we open our X-Z Trajectory and `20 Hz` Latency Explorer. We filter out `2` bad `so101_leader` teleop demos that clipped the bin wall, combine the clean teleop episodes with teacher recoveries, and distill a local Ridge-kinematic edge policy (`v2-distilled-edge-policy`). In Evaluation Studio Compare, `v2` hits `100%` collision-free, vial-safe task success in `0.7 milliseconds` on CPU, leaving `98.6%` of the `50 ms` control tick free."

### Implementation details
- Deterministic 6-DOF kinematics + grasp-slip + material crush physics engine (`workcell.py`) checks full-trajectory bin-rim clearance, lateral slip under payload mass/friction, and fragile force caps.
- Payload-hygiene assertion strips `raw_rgb_bytes` and `cad_mesh_bytes` before Weave trace emission, keeping server-side telemetry rollups at `1.3 KB` (`185x` smaller than `240 KB` raw episodes).
- `distill.py` gates W&B Registry artifact promotion (`robotics-20hz-policy`) on `0` collisions, `0` crushed vials, and `latency_ms < 50.0`.

### Measured outcome and wow factor
- **Hardware safety:** Unseen shift-pick success and safety jump from `17%` (`1/6`, `5` collisions/crushes in `v0`) to `100%` (`6/6`, `0` collisions, `0` crushed vials in `v1` and `v2`).
- **Real-time `20 Hz` unlock:** Controller latency drops from `8,120 ms` (`v1` cloud VLM + simulator) to `0.7 ms` (`v2` local edge policy), an **`11,000x` speedup** that fits comfortably inside a `50 ms` real-time robot tick.

---

## Module 5: Systematic Signal Autoresearch and Parallel `Frontier Fleet` (`Quant Alpha`)

### When to use it
Use this track for quantitative hedge funds, prop trading desks, market makers, crypto/DeFi liquidity teams, and any high-concurrency ML research group running parallel agent fleets. Use it when a buyer asks: "How do we stop autonomous research agents from overfitting on leaked future timestamps or burning 35x our compute budget on transaction-cost churn?"

### Where it lives
- Live Evaluation Studio: `https://forge.coreweave.com/evaluation-studio/fc-demo-2026/quant-alpha-studio-v1/overview`
- Live Agent Lens: `https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/agents`
- Standalone Regime & Compute Compass + `PROJECT_CONTEXT.md`: [ash0ts.github.io/forge-workshop-kit/explorers/quant-regime-compass.html](https://ash0ts.github.io/forge-workshop-kit/explorers/quant-regime-compass.html)
- Public zero-cookie Forge Report: [Systematic signal autoresearch Report](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/reports/Systematic-signal-autoresearch-%C2%B7-55-minute-mini-workshop:-e13485f4--VmlldzoxODQyNTMwMQ==)
- Public zero-cookie Evaluations & Traces: [Weave Evaluations](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/evaluations) and [Weave Traces](https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/traces)
- Published `project-context` Artifact: `fc-demo-2026/quant-alpha-studio-v1/project-context-274e609f:v0`
- 15-slide deck and notebook: [ash0ts.github.io/forge-workshop-kit/mini/quant-alpha/](https://ash0ts.github.io/forge-workshop-kit/mini/quant-alpha/) and `notebooks/quant_alpha_mini.py`

### Why buyers care
Two classic bugs wreck autonomous quant research:
1. **Timestamp lookahead:** Using same-bar `close_to_close_t0` features without a purge/embargo gap looks like `+3.4` Information Ratio on development bars and collapses out of sample once live execution pays spread and impact.
2. **Unbounded parallel agent churn:** Launching an unconstrained `Frontier Fleet` (`Fleet A`, `36` sweeps) without turnover penalties maximizes gross IC on calm bars while churning `58%` of the book per bar and blowing through tail drawdown limits during `liquidity_squeeze`.

### How the walkthrough flows (spoken script)
> "Quant desks care about two things: strict out-of-sample hygiene and compute-adjusted net alpha after transaction costs. Here in Evaluation Studio on `quant-alpha-studio-v1`, we score `780` bar-symbol predictions across `60` out-of-sample intraday bars and `13` liquid US equities, segmented across `calm_trend`, `vol_shock`, `earnings_dispersion`, and `liquidity_squeeze`.
>
> Look at `v0-leaked-naive`: it looked great in an unembargoed dev notebook, yet collapses to `-8.99` annualized Net IR out of sample once the `2-bar` purge/embargo and spread + square-root impact model are enforced. Even better, our agent records that `close_to_close_t0` rejection into `PROJECT_CONTEXT.md`. When a second parallel `aria-sweeper` agent tries to re-test `close_to_close_t0`, `propose_ablation()` blocks it immediately as `duplicate_rejected`.
>
> Next, compare two parallel research fleets in our Regime and Compute Compass explorer, powered by a `1,867-byte` server-side rollup instead of `314,912` raw trace bytes. `Fleet A` (`v1-unpenalized-fleet-a`) burns `36` sweeps (`10.8 GPU-minutes`) optimizing gross IC, churning `58%` turnover per bar and finishing at `-2.69` Net IR. `Fleet B` (`v2-embargoed-net-ridge`) spends just `6` embargoed sweeps (`1.6 GPU-minutes`) optimizing net-of-cost IC with a `0.35x` turnover penalty, then distills a `0`-token Ridge student that hits `+3.34` out-of-sample Net IR and `+5.15 bps/bar` during `liquidity_squeeze`."

### Implementation details
- `panels.py` generates a deterministic `180`-bar (`60` train, `60` embargoed dev, `60` held-out OOS) x `13`-equity microstructure panel with realistic half-spread (`bps`), ADV, realized volatility, and deliberately planted `close_to_close_t0` lookahead traps.
- `scrub_proprietary_alpha()` redacts `alpha_expr` formulas and desk secrets before any Weave span or `PROJECT_CONTEXT.md` artifact leaves the research machine.
- `distill.py` fits an L2 Ridge + exponential position-smoothing (`0.35` carry-weight) linear signal model on CPU (`0.08 ms` inference, `0` live LLM tokens) and blocks Registry promotion unless `embargo_verified=True`, `oos_net_ir > 1.0`, and worst tail bar beats `-45 bps`.

### Measured outcome and wow factor
- **Net alpha turnaround:** Out-of-sample annualized Net IR moves from `-8.99` (`v0` leaked naive) and `-2.69` (`v1` `36`-sweep unpenalized Fleet A) to **`+3.34` Net IR** (`v2` `6`-sweep embargoed Ridge student), earning **`+5.15 bps/bar`** inside `liquidity_squeeze`.
- **Compute and context efficiency:** `Fleet B` uses **`6x` fewer sweeps** (`6` vs `36`) and **`6.75x` fewer GPU-minutes** (`1.6` vs `10.8`), while server-side Regime Compass rollups shrink wire bytes **`168.7x`** (`1,867 B` vs `314,912 B`).

---

## Module 6: Five Additional Full-Length Workshops for Deep Technical Pilots

When an engineering team wants a half-day (`3.5h` to `6h`) hands-on session matched to another domain, route them to these five full workshops on the public hub:

| Workshop | When to pitch it | Where it lives | Core failure mode ("Why") | Implementation & Wow outcome |
| --- | --- | --- | --- | --- |
| **Solar Autoresearch (`solar`)** | Time-series, energy, demand forecasting, or tabular ML teams (`4h`) | [Deck](https://ash0ts.github.io/forge-workshop-kit/solar/) · [Public Report](https://forge.coreweave.com/wandb/fc-demo-2026/forge-ws-20260403-1739-db501c/reports/Solar-forecasting-autoresearch-worked-example:-1739-db501c--VmlldzoxNjU5NzMyNw==) | Random row splits leak storm autocorrelation; global RMSE hides storm-onset misses | Chronological split + per-regime evaluation on `3,288` real NOAA SWPC windows; candidate reduces storm errors while preserving calm-window calibration |
| **Request Routing (`routing`)** | High-volume NLP classification, LoRA fine-tuning, and cost-reduction deals (`4h`) | [Deck](https://ash0ts.github.io/forge-workshop-kit/routing/) · [Public Report](https://forge.coreweave.com/wandb/fc-demo-2026/forge-ws-20260403-1739-db501c/reports/Banking77-request-routing-worked-example:-1739-db501c--VmlldzoxNjU5NzMyOQ==) | Prompting a frontier LLM on every support message is slow and expensive; unlabeled LoRA drift breaks downstream queues | Fine-tunes `Qwen2.5-0.5B` LoRA adapter on `Banking77` with frozen evaluation slices and bundles the exact `77`-class label map into W&B Registry |
| **Visual Inspection (`inspection`)** | Manufacturing QA, medical imaging, satellite/drone vision, and human-in-the-loop labeling (`4.5h`) | [Deck](https://ash0ts.github.io/forge-workshop-kit/inspection/) · [Public Report](https://forge.coreweave.com/wandb/fc-demo-2026/forge-ws-20260403-1739-db501c/reports/Visual-inspection-worked-example:-1739-db501c--VmlldzoxNjU5NzMzMQ==) | Lowering an anomaly threshold recovers one missed defect (`board 048`) while silently introducing a new miss or false-alarm flood (`board 015`) | Embeds `VisA` PCB macro photography, captures blind human reviewer assessments before label reveal, and aligns per-case regression tables in Forge |
| **Transit Multi-Agent Factory (`transit`)** | Software engineering leaders evaluating parallel coding agents and multi-worker orchestration (`6h`) | [Deck](https://ash0ts.github.io/forge-workshop-kit/transit/) · [Public Report](https://forge.coreweave.com/wandb/fc-demo-2026/forge-ws-20260403-1739-db501c/reports/Transit-software-factory-worked-example:-1739-db501c--VmlldzoxNjU5NzMzMw==) | Adding parallel coding agents without file ownership and test contracts increases merge conflicts and shared-lock wait time | Measures `1`-agent vs `2`-agent vs `4`-agent coordination traces on a real GTFS post-midnight departure board and saves verified coordination lessons |
| **Airline Booking Monitoring (`airline_monitoring`)** | Production AI reliability, SRE, and post-deployment online evaluation teams (`3.5h`) | [Deck](https://ash0ts.github.io/forge-workshop-kit/airline_monitoring/) · [Public Report](https://forge.coreweave.com/wandb/fc-demo-2026/forge-ws-20260405-1940-a04a1c/reports/Airline-monitoring-worked-example:-1940-a04a1c--VmlldzoxNjYwNDIxMg==) | Teams conflate three distinct numbers: tool HTTP success, booking policy correctness, and online monitor recall | Separates tool health, round-trip itinerary invariants, and monitor precision/recall with explicit denominators, turning live incidents into replayable regression rows |

---

## Pre-call checklist for Sales, Product, and Marketing

1. **Confirm your target persona's vertical** (`Pending` for SaaS/agents, `Bio-ML` for life sciences, `Robotics` for physical/edge AI, `Quant Alpha` for finance/autonomous sweeps) and open its Evaluation Studio `overview` tab plus its public Forge Report before joining the call.
2. **Keep one browser window signed in and one incognito window ready** if you plan to show what the customer's executives will see when they click the follow-up Report link without an account.
3. **Send three links in your follow-up note:**
   - The public [Field Tour video and chapter breakdown](https://ash0ts.github.io/forge-workshop-kit/field-tour/)
   - The vertical's zero-cookie public Forge Report from the sections above
   - The vertical's 90-minute mini workshop start page on [ash0ts.github.io/forge-workshop-kit/mini/](https://ash0ts.github.io/forge-workshop-kit/mini/) so their engineers can run it in five minutes with `uvx marimo edit --sandbox`.
