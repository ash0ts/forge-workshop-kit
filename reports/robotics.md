# Recover stalled robot picks and distill a 20 Hz edge policy

Worked example for the 6-DOF tabletop kitting workshop (`notebooks/robotics_workcell.py` and companion 55-minute mini lab `notebooks/robotics_rollout_mini.py`).

## Three-Stage Held-Out Shift Progression

| Controller | Safe Task Success | Zero Collision / Crush | Mean Decision Latency | 20 Hz (50 ms) Station Fit |
| --- | --- | --- | --- | --- |
| `v0-open-loop` | `17%` (`1 / 6`) | `17%` | `0.21 ms` | Fits 20 Hz, crashes bin wall & glass |
| `v1-vlm-planner` | `100%` (`6 / 6`) | `100%` | `8,415 ms` | Safe teacher, stalls arm ~168 ticks |
| `v2-distilled-controller` | `100%` (`6 / 6`) | `100%` | `0.59 ms` | **Edge ready (`1.2%` of one 50 ms tick, `0` tokens)** |
