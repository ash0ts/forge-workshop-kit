# Robotics Workcell / Check our conclusion

**Recorded instructor investigation.** These are saved instructor records, not the outcome of an unexecuted participant edit.

Recorded: 2026-12-08T19:05:00+00:00

Context: Saved held-out 3-controller shift summary and public Forge evaluations link.

[ARIA conversation](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations)

[Offline source values](conclusion-source-records.html)

## Exact submitted prompt

```text
I am checking the final release conclusion for the robotics workcell workshop. My interpretation: On the 6 unseen tabletop shift episodes, v2-distilled-controller preserved 100% collision/crush safety in <1 ms on CPU (100% within 20 Hz, 0 runtime LLM tokens), matching v1-vlm-planner safety while eliminating its multi-second stall.
Check this conclusion against the saved final shift comparison below. Analysis only.
Records: [{"stage_id":"robotics-final-shift","stage_name":"robotics/final/shift-comparison","trace_url":"https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations"}]
Saved evidence excerpts: {"v0":{"safe_task_success_rate":0.1667,"zero_collision_rate":0.1667,"within_20hz_budget_rate":1.0,"avg_latency_ms":0.21},"v1":{"safe_task_success_rate":1.0,"zero_collision_rate":1.0,"within_20hz_budget_rate":0.0,"avg_latency_ms":8415.4},"v2":{"safe_task_success_rate":1.0,"zero_collision_rate":1.0,"within_20hz_budget_rate":1.0,"avg_latency_ms":0.59,"avg_tokens_per_episode":0.0}}
Give one checked claim, one scope boundary, and one physical hardware pre-deployment check under 200 words.
```

## Actual ARIA response

Reviewing the frozen held-out shift comparison:

- **Checked claim — supported:** Across the 6 unseen `heldout_shift` episodes, `v2` (`v2-distilled-controller`) recorded `safe_task_success_rate=1.0`, `zero_collision_rate=1.0`, `within_20hz_budget_rate=1.0`, `avg_latency_ms=0.59`, and `avg_tokens_per_episode=0.0`, matching `v1` safety (`1.0`) while improving over `v0` (`0.1667`) and satisfying the 50 ms loop budget.

- **Scope boundary:** These results come from a 6-episode kinematic and contact-force rollout verifier, not closed-loop camera-to-torque execution on unseen deformable parts.

- **Hardware pre-deployment check:** Keep `:vN` pinned as the rollback pointer in W&B Registry and run a guarded low-speed shadow shift on physical `so101_follower` hardware with hardware e-stop force limits active.

## Instructor citation check

Claim: v2-distilled-controller achieved 100% safe placement and 0.59 ms mean latency (100% <= 50 ms) on the 6 unseen shift episodes.

Assessment: supported

The saved shift comparison records v2 safe_task_success_rate=1.0, zero_collision_rate=1.0, within_20hz_budget_rate=1.0, avg_latency_ms=0.59, and avg_tokens_per_episode=0.0.

[Checked record](https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations)
