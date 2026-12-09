# Robotics workcell recovery · 55-minute mini workshop presenter notes

Live walkthrough: 55 minutes across 15 slides, followed by 35 minutes of open Q&A.

## 1. Why fast robot picks crash — and why smart VLM picks stall the line.

Step 1 · Cell & Simulator Isolation · 0-3 minutes

Set up the crystal-clear 3-stage tension immediately: v0 is fast but blind (17% safe), v1 is smart (100% safe) but 160x too slow for 20 Hz, and v2 is both safe and <1 ms.

## 2. Five steps from crashing picks (v0) to a 20 Hz distilled policy (v2)

Step 1 · Cell & Simulator Isolation · 3-6 minutes

Point out both formats: this 55m walkthrough and the full 3.5h 8-step hands-on workshop.

## 3. Step 1 · Inspect the wrist-camera view and station privacy boundary

Step 1 · Cell & Simulator Isolation · 6-8 minutes

Have participants switch between the glass vial and bin-wall corner pick in Step 1 before clicking Connect.

## 4. Why endpoint-only accuracy lets broken robot policies ship

Step 2 · Safety Envelope & VLM Trace · 8-11 minutes

Explain why robotics evals must score the entire physical trajectory and contact force, never just final pose.

## 5. What Weave & Agent Lens record on every robot pick

Step 2 · Safety Envelope & VLM Trace · 11-14 minutes

Show how v0, v1, and v2 emit identical Turn + Tool schemas so Forge compares all three side-by-side.

## 6. Step 2 · Watch v0 crash (17% safe) and v1 VLM recover (100% safe, 8s)

Step 2 · Safety Envelope & VLM Trace · 14-18 minutes

Point out the exact row-by-row contrast in Step 2's output table.

## 7. Query 1.3 KB server rollups instead of 312 KB camera bag dumps

Step 3 · Trajectory & 20 Hz Explorer · 18-22 minutes

Connect server-side /agents/spans/stats directly to fleet scalability.

## 8. The 3-stage robotics progression: v0 → v1 → v2

Step 3 · Trajectory & 20 Hz Explorer · 22-26 minutes

This table is the mental model of the entire workshop.

## 9. Step 3 · Inspect red v0 collisions vs amber v1 arcs in the Explorer

Step 3 · Trajectory & 20 Hz Explorer · 26-30 minutes

Show how the upper-left green quadrant (100% safe AND <=50 ms) is currently empty until Step 4!

## 10. Distill leader-arm teleop demos + VLM teacher trajectories

Step 4 · Teleop + Teacher Distillation · 30-34 minutes

Explain how human teleop corrections + sim-verified VLM trajectories combine cleanly.

## 11. How the two Step 4 sliders shape physical recovery behavior

Step 4 · Teleop + Teacher Distillation · 34-38 minutes

Connect the two interactive sliders directly to physical geometry and contact mechanics.

## 12. Step 4 · Distill v2-distilled-controller into the upper-left 20 Hz zone

Step 4 · Teleop + Teacher Distillation · 38-43 minutes

Point out the 3-dot triangle in the right chart: v0 (bottom-left) -> v1 (top-right) -> v2 (top-left winner!).

## 13. Three-way shift gate in Forge EvalTables + W&B Registry

Step 5 · Shift Gate & Registry · 43-47 minutes

Show why comparing all 3 versions on unseen hardware shift picks makes the promotion case airtight.

## 14. Step 5 · Evaluate v0 vs v1 vs v2 on unseen shift picks & promote

Step 5 · Shift Gate & Registry · 47-51 minutes

Open EvalTables and the published Report live on screen.

## 15. Take home the 55m mini lab or run the full 3½-hour flagship workshop

Step 5 · Shift Gate & Registry · 51-55 minutes

Point attendees to both robotics_rollout_mini.py (55m) and robotics_workcell.py (full 3.5h 8-step workshop).
