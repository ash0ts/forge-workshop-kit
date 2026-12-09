# Platform Interoperability: Scored Quest Arenas & Evaluation Studio

Workshop Kit packages self-serve Marimo notebooks, companion decks, and deterministic local checks (`marimo edit --sandbox <notebook>.py`) with zero required event backend. When running a live competitive arena, executive cohort, or Evaluation Studio showcase, the same domain packages and `workshops.json` metadata map cleanly onto scored quest platforms and CoreWeave Evaluation Studio without maintaining separate implementations.

## 1. Bidirectional Export & Import with Scored Quest Platforms

Scored arena platforms (such as AI Side Quests) package each challenge as a self-contained bundle with a `quest.yaml` manifest, Marimo notebooks carrying `# QUEST_IMPORT_MARKER` and `# QUEST_SUBMISSION: <task_id>` cells, and detached Kubernetes validator scripts (`actions/validate_<task_id>.py`).

### Structural Mapping (`workshops.json` <-> `quest.yaml`)

| Workshop Kit Primitive | Scored Quest Primitive | Contract Rule |
| --- | --- | --- |
| `templates[].slug`, `title`, `summary`, `duration_hours` | `quest.yaml` top-level `id`, `name`, `description`, `estimated_time` | Keep `id` lowercase kebab-case; preserve prerequisite and GPU flags (`requires_gpu_notebook`). |
| `authoring.exercises[]` + `stage_steps` | `quest.yaml` `tasks[]` (`id`, `depends_on`, `points`, `points_policy`, `compute`) | Map stage prerequisites directly to `depends_on`; assign `cpu` queue for artifact/metric checks and `gpu.<sku>` only when re-evaluating weights. |
| `ui.result(...)` + `free_check` control | `# QUEST_SUBMISSION: <task_id>` cell calling `create_submission_widget(...)` | Keep the `0`-token local check inside the notebook so participants catch structural bugs before spending validator queue time. |
| Saved `.workshop/<slug>/journal.json` + W&B Artifacts | `serialize_context({...})` passed to `create_submission_widget` | Pass only qualified W&B Artifact/Registry refs (`entity/project/name:vN`), run IDs, and evaluation call IDs. Never serialize raw files, `latest` aliases, or secret keys. |
| `publication.py` + sealed `heldout` scorer | `actions/validate_<task_id>.py` (`validate(submission, context)`) | Participant notebook runs under participant `WANDB_API_KEY`; validator inspects participant `:vN` artifacts via `context["wandb_api_key"]` and runs sealed holdout splits under the platform service account (`os.environ["WANDB_API_KEY"]`). |

### Export Plan (`Workshop Kit -> Scored Quest Bundle`)

An exporter (`forge-workshop export-quest <slug> --out dist/quests/<quest-id>`) converts any flagship or mini workshop into a valid quest ZIP without forking domain code:

1. **Vendor or pin the workshop extra:** Include `forge-workshop-kit[<extra>]` in the notebook's PEP 723 script header (or bundle the pure-Python `src/forge_workshop_kit/<domain>/` package under `assets/`).
2. **Inject `# QUEST_IMPORT_MARKER` and `# QUEST_SUBMISSION: <task_id>` adapter cells:** After each scored stage checkpoint, read the immutable artifact URI (`entity/project/artifact:vN`) and evaluation call ID from the local `.workshop/` journal and pass them into `create_submission_widget(..., context={...})`.
3. **Generate ABI 2 detached validators (`actions/validate_<task_id>.py`):** Each validator fetches the participant's pinned `:vN` artifact via `wandb.Api(api_key=context["wandb_api_key"]).artifact(...)`, verifies lineage (confirming `heldout` was never included in training inputs), evaluates against a sealed arena shift split held only in the validator image, and returns `{valid, points_awarded, message, details}`.
4. **Run static bundle validation:** Validate `quest.yaml`, marker pairing, secret stripping, and offline AST execution before zipping.

### Import Plan (`Scored Quest Bundle -> Self-Serve Workshop Kit`)

An importer (`forge-workshop import-quest <quest-dir>`) turns a live event quest into an evergreen, zero-backend public workshop after the event closes:

1. **Replace `quest_widget` cells with local `free_check` + `publication` receipts:** Strip `# QUEST_IMPORT_MARKER` and convert each `create_submission_widget` block into a standalone `Check locally (0 tokens)` button paired with `ui.result(...)` and `publication.publish_comparison(...)`.
2. **Move non-secret validator checks into `free_check`:** Keep structural and public-dev split checks in the open package while replacing secret competition holdout splits with a deterministic public `heldout` bundle documented in `provenance.json`.
3. **Scaffold companion runbook and storyboard:** Register the imported notebook in [`workshops.json`](../src/forge_workshop_kit/workshops.json) so `build_decks.py` and `build_share_packet.py` generate standard QR start pages and learning Reports.

---

## 2. Adding a Cohort Leaderboard & Engineering Leadership Layer

 "Leadership" in live workshops spans two distinct needs: **competitive cohort rankings** for builders and **release-governance visibility** for engineering leads, directors, and technical decision-makers attending alongside their teams.

### Layer A: Multi-Metric Engineering Leaderboard (Builder Track)

Flat trivia-style leaderboards (`Rank`, `Player`, `Points`, `Timestamp`) hide the engineering tradeoffs that Forge teaches. Enriching validator `details` payloads upgrades the live leaderboard without changing core scoring tables:

- **Pareto Outcome Chips on Rankings:** Display domain gate metrics next to total points on `Podium` and `TeamTable` rows (for example, `100% Safe · 0.59 ms · $0.005` or `TPR 95% · FPR 0% · :v2`).
- **Three-Stage Progression Badges:** Show visual progression across `v0` (baseline reproduced) -> `v1` (teacher/trace diagnosed) -> `v2` (distilled/repaired release promoted) so facilitators can spot where the room is bottlenecked at a glance.
- **Efficiency Tie-Breakers:** Award base points for clearing safety/accuracy gates and bonus points along the Compute Compass frontier (lower p95 latency, fewer tokens, or cleaner calibration on shifted holdout cases).

### Layer B: Executive & Tech-Lead Command Track ("Release Board Mode")

When engineering leaders attend a workshop or customer bootcamp, forcing them through syntax edits creates drop-off, while giving them passive slides wastes the live cohort signal. A paired **Leadership / Release Board Track** runs on the same live cohort data:

1. **Live Cohort Readiness Funnel:** Aggregate anonymized stage completions, failure cluster distributions, and total cohort token/compute spend across active teams.
2. **Release-Gate Tabletop Exercises (`0` boilerplate code):** Leaders inspect real `:v0`, `:v1`, and `:v2` candidates in Forge **Evaluation Studio**, **Agent Lens**, and **Reports**, then submit structured governance decisions (`Promote :v2`, `Hold for calibration`, or `Roll back to :v1`) when the facilitator injects a live scenario shock (for example, a stricter `50 ms` control loop SLA, a regional privacy redaction audit, or a `5x` traffic spike).
3. **Shared Debrief Artifact:** Export a single Forge Report combining the top builder artifacts with the leadership cohort's release criteria so customer teams leave with a concrete production rubric.

---

## 3. Making the Notebook-to-Platform Tie-In Look Native

Today, embedding a scored quest widget inside Marimo exposes three visual and workflow seams:

1. **Widget styling clash inside Marimo:** Generic bordered form boxes (`#654ff0` buttons and plain text inputs) clash with Workshop Kit's domain explorers, SVG scene panels, and `#163c43` / `#237a6c` status cards.
2. **Split-brain navigation between the Arena shell and Marimo:** Participants toggle between an outer task drawer, an inner Marimo iframe, and separate Forge browser tabs (`Agent Lens`, `EvalTables`, `Registry`) without synchronized state.
3. **Opaque validator waits:** Clicking submit shows a plain text status banner while a Kubernetes job spins up, leaving attendees unsure whether their artifact is uploading, queued, or being scored.

### Concrete UI Upgrade Checklist

- **Shared CSS Token Bridge (`--forge-*` -> `--qw-*`):** Have `quest_widget.css` inherit `--forge-surface`, `--forge-border`, `--forge-accent`, and monospace/sans font stacks when present so the submission control renders as a native footer inside Workshop Kit's `ui.result(...)` card rather than a foreign form box.
- **Artifact Receipt Pill Instead of Raw Text Inputs:** Replace manual text/confirmation strings with a read-only **Bound Evidence Pill** displaying the verified W&B Artifact digest (`entity/project/policy:v2`), local `free_check` pass badge, and clickable Forge deep links (`Traces`, `EvalTables`, `Evaluation Studio`, `Registry`).
- **Stepwise Validator Progress Stepper:** Stream structured job phases (`1. Verifying :vN lineage` -> `2. Running sealed shift split` -> `3. Recording Evaluation Studio pass`) with elapsed time and per-metric score bars directly in the widget.
- **PostMessage Sidebar Sync:** Emit lightweight `window.parent.postMessage` events from `quest_widget.js` when a step completes or a task is selected in the outer shell so the Marimo notebook scrolls smoothly to the active exercise cell and updates a single compact progress header.

---

## 4. CoreWeave Evaluation Studio Integration (`backend="ces"` & `cwevals`)

CoreWeave Forge hosts **Evaluation Studio** at `/evaluation-studio/<entity>/<project>` (backed by the CoreWeave Evaluations Service and `coreweave_evaluations` / `wandb.EvalTable(backend="ces")`).

### Current Access Boundary vs Public Self-Serve Links

- **Anonymous public links (`EvalTables` + Reports):** Public W&B projects (`access="USER_READ"`) allow zero-cookie anonymous readers to open `/wandb/<entity>/<project>/panel/...`, saved comparison workspaces (`?nw=...`), `/weave/traces`, and `/reports/...`. Workshop Kit keeps `wandb.EvalTable(..., backend="weave")` as the default for public share packets and unauthenticated readers.
- **Authenticated Evaluation Studio (`/evaluation-studio/*`):** Evaluation Studio currently requires an authenticated Forge session with the `evaluation_studio` gate enabled. That makes **walkthrough recordings, live demos, customer bootcamps, and scored Side Quest arenas** (where every participant signs in with a Forge account) the ideal surfaces to showcase Evaluation Studio first.

### Dual-Target Publication Pattern

Because Workshop Kit already normalizes every evaluation row into `{case_id, input, prediction, target, scores, evidence}` (see [evaluations.md](evaluations.md)), enabling Evaluation Studio requires no changes to workshop domain logic:

1. **Dataset & Named Scorer Registration:** Register each workshop's frozen `Case` manifest (`v0` / `v1` / `v2` benchmark cases) and named scorers (`safety_gate`, `latency_budget_ok`, `task_accuracy`) in Evaluation Studio alongside the existing Weave `EvalTable`.
2. **Caller-Operated Scoring Passes:** Record `v0` (naive failure), `v1` (capable teacher), and `v2` (distilled/repaired candidate) as explicit scoring passes on the same frozen dataset so Evaluation Studio's side-by-side comparison and trajectory-to-Agent-Lens trace links light up immediately.
3. **Arena Validator Scoring Passes:** In scored quests, have `actions/validate_<task_id>.py` write the participant's official holdout result back as a named Evaluation Studio scoring pass in their project (or the event workspace), turning the arena's hidden grader into a durable Evaluation Studio scorecard the participant keeps after the event.
