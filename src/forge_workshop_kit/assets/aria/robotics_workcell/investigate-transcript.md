# Robotics Workcell / Investigate this result

**Recorded instructor investigation.** These are saved instructor records, not the outcome of an unexecuted participant edit.

Recorded: 2026-12-08T19:00:00+00:00

Context: Recorded calibration summary excerpt and public Weave trace reference; no heldout_shift records included.

[ARIA conversation](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces)

[Offline source values](investigate-source-records.html)

## Exact submitted prompt

```text
I am preparing an instructor-recorded robotics workcell investigation. My interpretation: v0-open-loop fits 20 Hz (0.2 ms) but fails 5/6 picks on collisions and glass crush; v1-vlm-planner reaches 100% safe placement via sandbox simulation but takes several seconds per pick.
Use only these calibration records. Do not inspect heldout_shift evaluation results or other project records.
Check this interpretation against the exact saved records and excerpts below. Identify one supporting observation and cite the record and field. Separate observations from possible causes; state missing evidence. Analysis only.
Records: [{"stage_id":"robotics-cal-v1-06","stage_name":"robotics/v1-vlm-planner/cell-cal-06","trace_url":"https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces"}]
Saved evidence excerpts: {"v0_summary":{"version":"v0-open-loop","episodes":6,"safe_task_success_rate":0.1667,"zero_collision_rate":0.1667,"within_20hz_budget_rate":1.0,"avg_latency_ms":0.21},"v1_summary":{"version":"v1-vlm-planner","episodes":6,"safe_task_success_rate":1.0,"zero_collision_rate":1.0,"within_20hz_budget_rate":0.0,"avg_latency_ms":8415.4,"avg_tokens_per_episode":1632.0}}
Give a concise response with one checked claim, one limitation, and one bounded next test. Keep the response under 200 words.
```

## Actual ARIA response

Checking only the supplied calibration records without modifying code or inspecting held-out shift episodes:

- **Checked claim — supported:** Your `v0_summary` records `safe_task_success_rate=0.1667` (`1/6`) at `avg_latency_ms=0.21` (`within_20hz_budget_rate=1.0`), while `v1_summary` records `safe_task_success_rate=1.0` (`6/6`) and `zero_collision_rate=1.0` at `avg_latency_ms=8415.4` (`within_20hz_budget_rate=0.0`). That confirms `v1-vlm-planner` resolves all calibration collisions and crushes but exceeds the 50 ms (20 Hz) control tick by ~168x.

- **Limitation:** Calibration comprises 6 deterministic episodes; 100% calibration success does not establish generalization to unseen part geometries or noisy human teleoperation demonstrations.

- **Bounded next test:** Filter any unsafe operator collisions out of the disjoint 12-episode `teleop_distill` pool using `simulate_recovery_rollout`, fit `v2-distilled-controller`, and verify both `zero_collision_rate == 1.0` and `avg_latency_ms <= 50.0` before unsealing `heldout_shift`.

## Instructor citation check

Claim: v1-vlm-planner reaches 100% calibration safety but misses the 50 ms (20 Hz) station budget at 8,415.4 ms.

Assessment: supported

v1_summary records safe_task_success_rate=1.0, zero_collision_rate=1.0, avg_latency_ms=8415.4, and within_20hz_budget_rate=0.0 across the 6 calibration episodes.

[Checked record](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces)
