# Run Guide: Recover Stalled Robot Picks & Distill a 20 Hz Edge Policy (3½-Hour Flagship Workshop)

**Format:** 3½-hour (210-minute) hands-on engineering workshop with 3 Python coding exercises + 2 ARIA source-verification stops
**Notebook:** `notebooks/robotics_workcell.py`
**Companion 90-minute mini workshop:** `notebooks/robotics_rollout_mini.py` (`docs/run-robotics-rollout-mini.md`)
**Slide deck:** `decks/robotics/` (`/robotics/` on the static site)

## Problem & Physical Workcell Setting

A 6-DOF tabletop kitting arm (`LeRobot SO-101` / `Franka` geometry) picks mechanical and optical parts out of a `140 mm` deep supply tote, clears a `180 mm` center calibration post, and places them into an indexed assembly tray (`<= 15 mm` slot tolerance) on a **`20 Hz` (`50 ms` / tick)** real-time station loop.

Across 8 guided steps, participants write and test three core robotics components and evaluate three controller generations on identical episodes:

- **`v0-open-loop` (`~0.2 ms`, `17%` safe):** Fast enough for `20 Hz`, yet fails `5 / 6` scenarios by clipping the `140 mm` tote wall, hitting the `180 mm` post, snagging neighbors, slipping on oily gears, and crushing `<8 N` borosilicate glass vials at `12.5 N`.
- **`v1-vlm-planner` (`~4–8.4 s`, `100%` safe):** Uses `zai-org/GLM-5.3-Flash` + sandbox kinematic simulation to solve `6 / 6` picks safely, but misses `~160+` real-time `50 ms` ticks per pick.
- **`v2-distilled-controller` (`~0.6 ms`, `100%` safe, `0` runtime tokens):** Distills curated `so101_leader` human teleop demos + verified teacher recoveries into a sub-millisecond local CPU policy.

## Launch Commands

```sh
uv sync --frozen --extra routing
uv run --extra routing wandb login --host https://api.wandb.ai --verify
uv run --extra routing marimo edit notebooks/robotics_workcell.py
```

## 210-Minute Facilitator Schedule

| Time | Step | Participant Exercise / Activity | Key Verification |
| --- | --- | --- | --- |
| `0:00–0:20` | `1. Inspect scene & connect` | Switch episodes in the Wrist-Camera + 6-DOF Side-View viewer, toggle camera/CAD redaction, and connect Forge. | `Credential isolation: True` + setup trace in Agent Lens. |
| `0:20–0:40` | `2. Measure v0 open-loop` | Run `v0-open-loop` across all 6 calibration picks (`0` tokens) and inspect the 5 physical failure modes. | `17%` safe (`1/6`), `0.2 ms` latency. |
| `0:40–1:05` | `3. Implement safety gate` | **Exercise 1:** Implement & test `my_safety_envelope_check(rollout, episode)` (`0` tokens). | Rejects `13.5 N` glass crush and `115 mm` tote-rim clip. |
| `1:05–1:35` | `4. Wire VLM teacher loop` | **Exercise 2:** Implement `my_planner_dispatch` (`inspect -> simulate -> commit`), check locally, then run `v1-vlm-planner`. | `100%` safe (`6/6`), `clean` Agent Lens trace contract. |
| `1:35–1:45` | *Break (10 minutes)* | Saved `.workshop/` journal preserves all completed stages; reopening triggers zero model calls. | — |
| `1:45–2:10` | `5. Explore rollups & ARIA` | Render `/agents/spans/stats` (`~1.3 KB`) Workcell Explorer + run **ARIA Stop 1 (`investigate`)** (8m). | Source-checked citation note saved locally. |
| `2:10–2:35` | `6. Curate teleop demos` | **Exercise 3:** Implement `my_curate_teleop_demos` to filter 3 rushed operator crashes out of 15 `so101_leader` demos. | `12` clean demos kept, `3` noisy crashes rejected, `heldout_shift` blocked. |
| `2:35–3:00` | `7. Distill 20 Hz policy` | Tune clearance & fragile-glass guards, fit `v2-distilled-controller`, export `workcell_recovery_sft.jsonl`, and refresh the 3-stage Explorer. | `v2` lands inside `EDGE READY (20 HZ)` (`~0.6 ms` CPU). |
| `3:00–3:30` | `8. Shift gate, ARIA & Registry` | Evaluate `v0`, `v1`, and `v2` on the 6 unseen `heldout_shift` picks, run **ARIA Stop 2 (`conclusion`)** (7m), promote `:vN` to W&B Registry, and publish a Forge Report. | 3-column `EvalTables`, `:vN` rollback pointer, and public Forge Report. |
