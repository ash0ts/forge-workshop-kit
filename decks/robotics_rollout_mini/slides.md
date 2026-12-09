---
theme: default
layout: default
title: "Robotics workcell recovery \u00b7 55-minute mini workshop"
author: Anish Shah
info: "Recover stalled 6-DOF tabletop kitting picks without tote-rim collisions or fragile-vial crushes, inspect X-Z trajectories over server-side rollups, distill teleop and VLM recovery turns into a sub-2 ms 20 Hz controller, and promote :vN to W&B Registry."
clicks: 0
aspectRatio: 16/9
canvasWidth: 1280
colorSchema: light
transition: fade
fonts:
  sans: IBM Plex Sans
  mono: IBM Plex Mono
  provider: none
mdc: true
highlighter: shiki
lineNumbers: false
drawings:
  enabled: false
exportFilename: forge-workshop-robotics-rollout-mini-slides
---
# Why fast robot picks crash — and why smart VLM picks stall the line.

<div class="two-col"><div class="ticket"><small>6-DOF TABLETOP KITTING CELL</small><p><strong>Task:</strong> Pick parts out of a <code>140 mm</code> deep bin, clear a <code>180 mm</code> center post, and seat them within <code>15 mm</code> in an assembly tray.</p><p><strong>v0 (Scripted Pick):</strong> <code>0.2 ms</code> — fits <code>20 Hz</code>, but clips the bin wall and crushes <code>8 N</code> glass vials (<code>17%</code> safe).</p><p><strong>v1 (Cloud VLM + Sim):</strong> <code>100%</code> safe, but takes <code>~8 s</code> (misses <code>160+</code> control ticks).</p></div><div><p>In 55 minutes, you inspect the wrist-camera scene, watch <code>v0</code> fail and <code>v1</code> recover in Agent Lens, then distill <code>so101_leader</code> teleop demos + <code>v1</code> trajectories into <code>v2-distilled-controller</code>: <strong>100% safe in &lt;1 ms at 20 Hz</strong>.</p></div></div>

<!--
Set up the crystal-clear 3-stage tension immediately: v0 is fast but blind (17% safe), v1 is smart (100% safe) but 160x too slow for 20 Hz, and v2 is both safe and <1 ms.
-->

---
---

# Five steps from crashing picks (v0) to a 20 Hz distilled policy (v2)

<div class="flow"><div><b>1. Scene</b><small>Wrist cam + redaction</small></div><b class="arrow">→</b><div><b>2. Compare</b><small>v0 crash vs v1 VLM</small></div><b class="arrow">→</b><div><b>3. Explore</b><small>X-Z paths + 50ms tick</small></div><b class="arrow">→</b><div><b>4. Distill</b><small>Teleop + v1 → v2 (&lt;1ms)</small></div><b class="arrow">→</b><div><b>5. Promote</b><small>3-way EvalTables + :vN</small></div></div><p class="sub">Companion to the full 3½-hour <code>robotics_workcell.py</code> flagship workshop — runs on any laptop CPU + Forge Inference.</p>

<!--
Point out both formats: this 55m walkthrough and the full 3.5h 8-step hands-on workshop.
-->

---
class: exercise
---

# Step 1 · Inspect the wrist-camera view and station privacy boundary

<p class="kicker">NOTEBOOK STEP 1 · 8 MINUTES</p><ol><li>Switch episodes in the interactive viewer (<code>fragile_vial</code>, <code>tote_rim_hazard</code>, <code>fixture_post_detour</code>, <code>oily_slip_recovery</code>).</li><li>Toggle the station sanitizer overlay to see raw RGB base64 frames, CAD URIs, and signed MCAP URLs stripped before export.</li><li>Connect your Forge project and verify isolated subprocess kinematic execution.</li></ol><div class="done">Done when: Step 1 reports <code>Credential isolation: True</code> and links a setup trace.</div>

<!--
Have participants switch between the glass vial and bin-wall corner pick in Step 1 before clicking Connect.
-->

---
---

# Why endpoint-only accuracy lets broken robot policies ship

<div class="two-col"><div><h2>Endpoint-Only Check</h2><ul><li>Measures final <code>(x, y)</code> within <code>15 mm</code> of tray slot</li><li>Misses diagonal lifts clipping the <code>140 mm</code> bin wall</li><li>Misses <code>12.5 N</code> jaws cracking an <code>8.0 N</code> glass vial</li></ul></div><div><h2>Full Workcell Safety Gate</h2><ul><li>Checks all 40 trajectory steps against bin wall &amp; <code>180 mm</code> post</li><li>Enforces material-specific force window <code>[min_N, max_N]</code></li><li>Enforces real-time decision latency <code>&lt;= 50 ms</code> (<code>20 Hz</code>)</li></ul></div></div>

<!--
Explain why robotics evals must score the entire physical trajectory and contact force, never just final pose.
-->

---
---

# What Weave & Agent Lens record on every robot pick

<table class="clean-table small-table"><thead><tr><th>Span Layer</th><th>Recorded Evidence</th><th>Engineering Question Answered</th></tr></thead><tbody><tr><td><code>Turn</code> root</td><td><code>workcell-recovery-planner</code> · <code>v0</code> / <code>v1</code> / <code>v2</code></td><td>Which version is safe AND fast enough for 20 Hz?</td></tr><tr><td><code>Tool</code> spans</td><td><code>inspect_wrist_scene</code> → <code>simulate_trajectory_chunk</code> → <code>commit</code></td><td>Did the planner verify wall clearance in sim before moving?</td></tr><tr><td>Redacted frame</td><td><code>248 B</code> 3D pose &amp; force bounds (zero raw camera blobs)</td><td>Did customer CAD or camera bytes stay inside the cell?</td></tr></tbody></table>

<!--
Show how v0, v1, and v2 emit identical Turn + Tool schemas so Forge compares all three side-by-side.
-->

---
class: exercise
---

# Step 2 · Watch v0 crash (17% safe) and v1 VLM recover (100% safe, 8s)

<p class="kicker">NOTEBOOK STEP 2 · 10 MINUTES</p><ol><li>Run the free local check on <code>my_safety_envelope_check</code> (0 tokens).</li><li>Run both <code>v0-open-loop</code> and <code>v1-vlm-planner</code> across all 6 calibration picks.</li><li>Compare the table: <code>v0</code> fails 5/6 picks in 0.2 ms; <code>v1</code> passes 6/6 safely via sandbox simulation in ~4–8 s.</li></ol><div class="done">Done when: <code>v0</code> (17%) and <code>v1</code> (100%) are recorded with <code>Trace contract: clean</code>.</div>

<!--
Point out the exact row-by-row contrast in Step 2's output table.
-->

---
---

# Query 1.3 KB server rollups instead of 312 KB camera bag dumps

<div class="two-col"><div class="frame"><div class="metric">~312 KB+<small>Raw wrist RGB + 40-step bag per batch</small></div><p class="caption">Too heavy to stream into live fleet notebooks across shifts.</p></div><div class="frame"><div class="metric">~1.3 KB<small>Server-side span stats + failure clusters</small></div><p class="caption">Drives custom X-Z workcell diagrams and 20 Hz budget gates cleanly.</p></div></div>

<!--
Connect server-side /agents/spans/stats directly to fleet scalability.
-->

---
---

# The 3-stage robotics progression: v0 → v1 → v2

<table class="clean-table small-table"><thead><tr><th>Controller</th><th>Safe Placement</th><th>Decision Latency</th><th>20 Hz (50 ms) Verdict</th></tr></thead><tbody><tr><td><code>v0-open-loop</code></td><td>17% (1/6)</td><td>0.2 ms</td><td>Fits loop, crashes bin &amp; glass</td></tr><tr><td><code>v1-vlm-planner</code></td><td>100% (6/6)</td><td>~4,000–8,400 ms</td><td>Safe teacher, stalls arm ~168 ticks</td></tr><tr><td><code>v2-distilled-controller</code></td><td>100% (6/6)</td><td>~0.6 ms (0 tokens)</td><td><strong>EDGE READY (1.2% of 1 tick)</strong></td></tr></tbody></table>

<!--
This table is the mental model of the entire workshop.
-->

---
class: exercise
---

# Step 3 · Inspect red v0 collisions vs amber v1 arcs in the Explorer

<p class="kicker">NOTEBOOK STEP 3 · 12 MINUTES</p><ol><li>Click <strong>Query server-side span stats &amp; render Workcell Trajectory + 20 Hz Explorer</strong>.</li><li>Left panel: inspect the 6-DOF arm, red <code>v0</code> wall/post crashes, and amber <code>v1</code> clearance arcs.</li><li>Right panel: see <code>v0</code> at the bottom-left (unsafe) and <code>v1</code> at the top-right (safe but stalled outside 50 ms).</li></ol><div class="done">Done when: the Workcell Explorer renders both panels and saves <code>workcell-explorer.html</code>.</div>

<!--
Show how the upper-left green quadrant (100% safe AND <=50 ms) is currently empty until Step 4!
-->

---
---

# Distill leader-arm teleop demos + VLM teacher trajectories

<div class="flow"><div><b>so101_leader (12)</b><small>Non-heldout teleop pool</small></div><b class="arrow">→</b><div><b>Safety Calibration</b><small>+18 mm Z · 0.88x glass cap</small></div><b class="arrow">→</b><div><b>v2 Edge Policy + SFT</b><small>0.6 ms CPU + JSONL export</small></div></div><p class="sub">Zero held-out leakage: the 6 unseen <code>heldout_shift</code> parts remain sealed until Step 5.</p>

<!--
Explain how human teleop corrections + sim-verified VLM trajectories combine cleanly.
-->

---
---

# How the two Step 4 sliders shape physical recovery behavior

<div class="two-col"><div class="ticket"><small>CLEARANCE MARGIN (MM)</small><p><strong>Clears 140 mm tote wall &amp; 180 mm post</strong></p><p>Raises apex <code>lift_z</code> to <code>190–214 mm</code> and adds lateral <code>via_y</code> clearance around the center post.</p></div><div class="ticket"><small>FRAGILE GRIP GUARD</small><p><strong>Protects glass without dropping oily steel</strong></p><p>Clamps glass vials gently at <code>~6.1 N</code> while maintaining <code>~11.5 N</code> + <code>-8.5 mm</code> re-seat on oily gears.</p></div></div>

<!--
Connect the two interactive sliders directly to physical geometry and contact mechanics.
-->

---
class: exercise
---

# Step 4 · Distill v2-distilled-controller into the upper-left 20 Hz zone

<p class="kicker">NOTEBOOK STEP 4 · 13 MINUTES</p><ol><li>Tune clearance margin and fragile-glass damping, then click <strong>Distill 12 teleop + teacher demos</strong>.</li><li>Watch the dashed green <code>v2</code> trajectories match safe clearance on the left diagram.</li><li>Confirm <code>v2-distilled-controller</code> lands in the upper-left green <code>&lt;= 50 ms</code> real-time zone (<code>0.6 ms</code>).</li></ol><div class="done">Done when: 20 Hz Station Gate reads <code>EDGE READY (20 HZ)</code>.</div>

<!--
Point out the 3-dot triangle in the right chart: v0 (bottom-left) -> v1 (top-right) -> v2 (top-left winner!).
-->

---
---

# Three-way shift gate in Forge EvalTables + W&B Registry

<table class="clean-table small-table"><thead><tr><th>Release Check</th><th>Gate Criterion</th><th>Where Verified</th></tr></thead><tbody><tr><td><code>zero_collision_rate</code></td><td>100% safe across 6 unseen shift parts (vs 17% on <code>v0</code>)</td><td>3-column Forge <code>EvalTables</code></td></tr><tr><td><code>within_20hz_budget</code></td><td>100% decisions <code>&lt;= 50 ms</code> (vs 0% on <code>v1</code>)</td><td>Weave Traces &amp; EvalTables</td></tr><tr><td><code>rollback_pointer</code></td><td>Immutable <code>:vN</code> artifact linked before <code>:edge-station</code></td><td>W&amp;B Registry &amp; Forge Report</td></tr></tbody></table>

<!--
Show why comparing all 3 versions on unseen hardware shift picks makes the promotion case airtight.
-->

---
class: exercise
---

# Step 5 · Evaluate v0 vs v1 vs v2 on unseen shift picks & promote

<p class="kicker">NOTEBOOK STEP 5 · 12 MINUTES</p><ol><li>Evaluate all three controllers once on the 6 unseen <code>heldout_shift</code> episodes.</li><li>Open the 3-column <code>EvalTables</code> view to inspect quartz cuvette, wet spool, and wedged heatsink picks.</li><li>Verify the <code>:vN</code> W&amp;B Registry rollback pointer and shareable Forge Report.</li></ol><div class="done">Done when: Shift gate passes and your 3-way EvalTables and Report links open cleanly.</div>

<!--
Open EvalTables and the published Report live on screen.
-->

---
class: workshop-sharing
---

# Take home the 55m mini lab or run the full 3½-hour flagship workshop

<div class="workshop-share-layout"><div class="workshop-share-instructions"><p>Run the 55-minute mini lab or dive into the full 3½-hour flagship Robotics Workcell workshop.</p><ol><li><strong>55-minute mini notebook.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-robotics-rollout.html">Open the mini start page</a> for <code>robotics_rollout_mini.py</code>.</li><li><strong>3½-hour flagship workshop.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/start/robotics.html">Open the full Robotics Workcell workshop</a> (<code>robotics_workcell.py</code>) with planner-dispatch and teleop-curation exercises.</li><li><strong>Facilitator cue sheet.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/docs/run-robotics-rollout-mini.html">Follow the 90-minute run guide</a> (55m live + 35m Q&amp;A).</li></ol></div><div class="workshop-share-code"><a href="https://utm.io/uuIaS" aria-label="Open workshop materials"><img src="/images/workshop-qr.svg" width="280" height="280" alt="QR code opening workshop materials"></a><a class="workshop-share-url" href="https://utm.io/uuIaS">utm.io/uuIaS</a><p>55m mini lab · 3½h full workshop · Forge Report</p></div></div><p class="workshop-share-footer">Scan the QR code or open the start page to download the current Python file. Your Forge records stay in your own project.</p>

<!--
Point attendees to both robotics_rollout_mini.py (55m) and robotics_workcell.py (full 3.5h 8-step workshop).
-->
