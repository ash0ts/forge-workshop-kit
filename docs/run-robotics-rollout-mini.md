# Run Guide: Robotics Workcell Recovery (90-Minute Mini Workshop)

**Format:** 55-minute live hands-on lab + 35-minute open Q&A and hardware/simulator integration clinic
**Notebook:** `notebooks/robotics_rollout_mini.py`
**Companion full 3½-hour flagship workshop:** `notebooks/robotics_workcell.py` (`docs/run-robotics.md`)
**Slide deck:** `decks/robotics_rollout_mini/` (`/mini/robotics-rollout/` on the static site)

## Audience and Use Case

Built for robotics, Physical AI, and embodied-manipulation engineers working with tabletop arms (`LeRobot SO-101`, `Franka`, or simulated cells) picking parts out of a `140 mm` deep supply bin, clearing a `180 mm` center calibration post, and placing parts within `15 mm` into an indexed assembly tray on a **`20 Hz` (`50 ms` / tick)** station control loop.

Participants experience the complete **3-stage Physical AI controller progression**:

1. **`v0-open-loop` (`0.2 ms`, `17%` safe — Fast but Blind):** Fits inside `20 Hz` easily, yet fails `5 / 6` edge cases by clipping the `140 mm` bin wall, hitting the `180 mm` center post, snags overhanging neighbors, slips on oily gears, and **crushes `8.0 N` borosilicate glass vials** with a fixed `12.5 N` clamp.
2. **`v1-vlm-planner` (`~4–8.4 s`, `100%` safe — Smart Teacher, Stalls Loop):** Uses `zai-org/GLM-5.3-Flash` + sandbox kinematic simulation (`inspect_wrist_scene` -> `simulate_trajectory_chunk` -> `commit_recovery_chunk`) to solve `6 / 6` picks safely, but misses `~160+` real-time `50 ms` robot ticks per pick.
3. **`v2-distilled-controller` (`~0.6 ms`, `100%` safe — `20 Hz` Edge Ready):** Distills `so101_leader` human teleop corrections + verified teacher recoveries into a sub-millisecond local CPU policy (`1.2%` of one `50 ms` tick, `0` runtime LLM tokens).

## Launch Commands

```sh
uv sync --frozen --extra routing
uv run --extra routing wandb login --host https://api.wandb.ai --verify
uv run --extra routing marimo edit notebooks/robotics_rollout_mini.py
```

For single-tenant or Dedicated clusters, set `WANDB_BASE_URL`, `FORGE_APP_BASE_URL`, `WF_TRACE_SERVER_URL`, and `WANDB_INFERENCE_BASE_URL` before launching Marimo.

## Minute-by-Minute Facilitator Pacing (55m + 35m Q&A)

| Window | Step | Slides | Participant Action | Key Forge Check |
| --- | --- | --- | --- | --- |
| `00-08m` | `1. Inspect scene & connect` | `1-3` | Switch episodes in the interactive Wrist-Cam + 6-DOF Workcell viewer, toggle the station camera/CAD sanitizer, and connect Forge. | Open setup trace in Agent Lens; confirm `Credential isolation: True` and zero leaked camera blobs. |
| `08-18m` | `2. v0 crash vs v1 VLM` | `4-6` | Check `my_safety_envelope_check` (`0` tokens), then run both `v0-open-loop` (`17%` safe, `0.2 ms`) and `v1-vlm-planner` (`100%` safe, `~8 s`). | Open Weave / Agent Lens trace for `workcell-recovery-planner`; verify `clean` trace contract. |
| `18-30m` | `3. 3-stage trajectory & 20Hz` | `7-9` | Query `/agents/spans/stats` (`~1.3 KB` vs `~312 KB` raw dump) and inspect red `v0` wall crashes vs amber `v1` arcs. | Point out the empty upper-left green `<= 50 ms` real-time quadrant before distillation. |
| `30-43m` | `4. Distill v2 (<1ms @ 20Hz)` | `10-12` | Tune Z clearance margin + fragile-glass damping, fit `v2-distilled-controller` on the 12-episode `teleop_distill` pool, and export `workcell_recovery_sft.jsonl`. | Watch `v2-distilled-controller` land inside `EDGE READY (20 HZ)` (`~0.6 ms` CPU, `0` tokens). |
| `43-55m` | `5. Unseen shift & Registry` | `13-15` | Evaluate `v0`, `v1`, and `v2` once on the 6 unseen `heldout_shift` picks, promote `:vN` to W&B Registry, and publish a Forge Report. | Open the 3-column Held-Out `EvalTables` comparison and public Forge Report. |
| `55-90m` | `Open Q&A and clinic` | `15` | Point teams wanting deeper hands-on coding (planner tool dispatch + noisy teleop curation + ARIA checks) to `notebooks/robotics_workcell.py`. | Verify `diagnose_agent_lens_instrumentation_tool` returns `clean` on participant traces. |
