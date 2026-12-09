---
theme: default
title: Recover stalled robot picks and distill a 20 Hz edge policy
author: Anish Shah
layout: default
clicks: 0
aspectRatio: 16/9
canvasWidth: 1280
colorSchema: light
transition: fade
wakeLock: false
fonts:
  sans: IBM Plex Sans
  mono: IBM Plex Mono
  provider: none
mdc: true
highlighter: shiki
drawings:
  enabled: false
download: false
exportFilename: forge-workshop-robotics-workcell
---

<div class="kicker">0:00</div>

# Recover stalled robot picks and distill a 20 Hz edge policy

<div class="two-col"><div class="ticket"><small>6-DOF TABLETOP KITTING CELL</small><p><strong>Hardware geometry:</strong> 6-DOF arm (<code>so101_follower</code> / tabletop cell), <code>140 mm</code> deep supply bin, <code>180 mm</code> center post, <code>&lt;= 15 mm</code> tray tolerance.</p><p><strong>Real-time clock:</strong> <code>20 Hz</code> control loop (<code>50 ms</code> max per decision).</p><p><strong>Format:</strong> 3½ hours · 3 Python coding exercises · 2 ARIA verification stops · CPU + Forge Inference.</p></div><div><p>A scripted open-loop pick (<code>v0</code>) runs in <code>0.2 ms</code> — and crashes into bin walls or crushes fragile glass on 5 of 6 edge cases.</p><p>A VLM + simulator planner (<code>v1</code>) solves 100% safely — and stalls the arm for 8 seconds. Today you build the safety gate, wire the teacher, curate teleop demos, and distill <code>v2</code> (<code>&lt;1 ms</code> @ <code>20 Hz</code>).</p></div></div>

<!--
Welcome participants to the full 3.5-hour Robotics Workcell workshop; mention the 55-minute mini lab companion for shorter sessions.
-->

---
name: three-generations
---

<div class="kicker">0:06</div>

# Three controller generations on the exact same 24 episodes

<table class="clean-table"><thead><tr><th>Controller</th><th>Safe Placement</th><th>Decision Latency</th><th>20 Hz (50 ms) Verdict</th></tr></thead><tbody><tr><td><code>v0-open-loop</code></td><td>17% (1/6)</td><td>0.21 ms</td><td>Fits 20 Hz, clips bin &amp; crushes glass</td></tr><tr><td><code>v1-vlm-planner</code></td><td>100% (6/6)</td><td>~4,000–8,400 ms</td><td>Safe teacher, misses ~168 control ticks</td></tr><tr><td><code>v2-distilled-controller</code></td><td>100% (6/6)</td><td>~0.59 ms (0 tokens)</td><td><strong>Edge ready (1.2% of one 50 ms tick)</strong></td></tr></tbody></table>

<!--
Walk through the three rows so every learner holds the complete arc in mind from minute 5.
-->

---
name: splits
---

<div class="kicker">0:10</div>

# Keep calibration, teleop distillation, and unseen shift hardware separate

<div class="flow"><div><b>6 Calibration</b><small>Diagnose v0 &amp; v1</small></div><b class="arrow">→</b><div><b>12 Teleop + Teacher</b><small>Curate &amp; fit v2</small></div><b class="arrow">→</b><div><b>6 Unseen Shift</b><small>Final release gate</small></div></div><p class="sub">Every split covers nominal picks, 8 N borosilicate glass vials, 140 mm tote-rim corners, 180 mm post detours, oily steel slip, and neighbor overhangs.</p>

<!--
Emphasize split hygiene: my_curate_teleop_demos raises ValueError if heldout_shift ever enters distillation.
-->

---
class: exercise
name: step1-setup
---

<div class="kicker">0:14</div>

# Step 1 · Inspect the wrist camera and isolate the 20 Hz verifier

<p class="kicker">NOTEBOOK · 1. INSPECT SCENE &amp; CONNECT</p><ol><li>Switch between <code>fragile_vial</code>, <code>tote_rim_hazard</code>, and <code>fixture_post_detour</code> in the interactive Wrist-Cam + 6-DOF Side-View viewer.</li><li>Toggle the station privacy boundary to verify raw base64 RGB frames, proprietary STEP URIs, and signed MCAP URLs are stripped.</li><li>Connect your Forge project and run the credential-isolated subprocess rollout check.</li></ol><div class="done"><strong>Run:</strong> Connect project, verify camera-blob redaction & run isolated 20 Hz rollout check<br><strong>Check:</strong> Credential isolation reads True and your setup trace opens in Agent Lens.</div>

<!--
Give learners 5 minutes to explore the visual scene before connecting.
-->

---
class: exercise
name: step2-baseline
---

<div class="kicker">0:25</div>

# Step 2 · Measure the fast v0-open-loop baseline

<p class="kicker">NOTEBOOK · 2. MEASURE V0 OPEN-LOOP</p><ol><li>Run <code>v0-open-loop</code> across all 6 calibration picks on local CPU (0 tokens).</li><li>Inspect why <code>cell-cal-01</code> passes while the other 5 fail.</li><li>Match each failure code (<code>overforce_part_damage</code>, <code>tote_rim_collision</code>, <code>fixture_post_collision</code>, <code>grasp_slip_or_drop</code>) to the workcell geometry.</li></ol><div class="done"><strong>Run:</strong> Run naive v0-open-loop controller across all 6 calibration picks<br><strong>Check:</strong> 17% safe placement (1/6) recorded at <0.5 ms latency.</div>

<!--
Point out that speed without trajectory-wide safety breaks parts immediately.
-->

---
name: endpoint-trap
---

<div class="kicker">0:38</div>

# Why final tray-slot error alone lets unsafe policies pass

<div class="two-col"><div><h2>Endpoint-Only Metric</h2><ul><li>Checks final <code>placement_error_mm &lt;= 15.0</code></li><li>Blind to diagonal lifts clipping the 140 mm tote rim</li><li>Blind to 12.5 N jaws cracking an 8.0 N glass vial</li></ul></div><div><h2>Full Workcell Safety Gate</h2><ul><li>Checks all 40 trajectory steps at 20 Hz</li><li>Rejects rim, post, and neighbor collisions</li><li>Enforces material-specific force window <code>[min_N, max_N]</code></li></ul></div></div>

<!--
Set up Exercise 1.
-->

---
class: exercise
name: exercise-safety
---

<div class="kicker">0:44</div>

# Step 3 · Implement my_safety_envelope_check

<p class="kicker">NOTEBOOK · 3. IMPLEMENT SAFETY GATE</p><ol><li>Verify <code>within_slot</code>, <code>no_collision</code>, and <code>force_safe</code> inside <code>my_safety_envelope_check</code>.</li><li>Run the deterministic 0-token local check against clean-vial, 13.5 N crushed-vial, and 115 mm rim-clip fixtures.</li></ol><div class="done"><strong>Run:</strong> Check my_safety_envelope_check against vial-crush & bin-wall fixtures<br><strong>Check:</strong> All three positive and negative safety fixtures pass with 0 tokens.</div><p><a class="answer-link" href="/22">Worked answer →</a></p>

<!--
Offer the worked answer only after learners try the check.
-->

---
name: sim-in-loop
---

<div class="kicker">1:02</div>

# Let the VLM test waypoints in simulation before moving the arm

<div class="flow"><div><b>inspect_wrist_scene</b><small>248 B pose + force</small></div><b class="arrow">→</b><div><b>simulate_trajectory_chunk</b><small>40-step verifier</small></div><b class="arrow">→</b><div><b>commit_recovery_chunk</b><small>Verified recovery</small></div></div><p class="sub">Every tool call and token count is stamped onto child spans so Agent Lens attributes version latency and cost accurately.</p>

<!--
Introduce Exercise 2: wiring the three-tool planner loop.
-->

---
class: exercise
name: exercise-dispatch
---

<div class="kicker">1:08</div>

# Step 4 · Wire my_planner_dispatch and run v1-vlm-planner

<p class="kicker">NOTEBOOK · 4. WIRE VLM TEACHER LOOP</p><ol><li>Route <code>inspect_wrist_scene</code>, <code>simulate_trajectory_chunk</code>, and <code>commit_recovery_chunk</code> in <code>my_planner_dispatch</code>.</li><li>Run the free 0-token dispatch check first.</li><li>Run <code>v1-vlm-planner</code> across all 6 calibration picks and open one trace in Weave / Agent Lens.</li></ol><div class="done"><strong>Run:</strong> Check my_planner_dispatch locally → Run v1-vlm-planner teacher<br><strong>Check:</strong> 6/6 calibration picks pass safely with Agent Lens contract: clean.</div><p><a class="answer-link" href="/23">Worked answer →</a></p>

<!--
Highlight the 8-second latency wall right after celebrating 100% safety.
-->

---
name: break
---

<div class="kicker">1:35</div>

# Take a 10-minute break

<p class="sub">Your <code>.workshop/</code> ledger has saved Steps 1–4. Reopening the notebook makes zero model calls.</p>

<!--
Break from 1:35 to 1:45.
-->

---
class: exercise
name: step5-explore
---

<div class="kicker">1:45</div>

# Step 5 · Query 1.3 KB server rollups and inspect the 20 Hz wall

<p class="kicker">NOTEBOOK · 5. EXPLORE ROLLUPS &amp; ARIA</p><ol><li>Query <code>/agents/spans/stats</code> (~1.3 KB vs ~312 KB raw camera bag dump) to render the Workcell Explorer.</li><li>Compare red <code>v0</code> bin-wall crashes against amber <code>v1</code> clearance arcs.</li><li>Check your calibration diagnosis with ARIA Investigation Stop 1.</li></ol><div class="done"><strong>Run:</strong> Query 1.3 KB server rollups & render Workcell Trajectory + 20 Hz Explorer<br><strong>Check:</strong> Explorer rendered and one source-checked ARIA note saved.</div>

<!--
Transition into ARIA Stop 1 right after inspecting the Explorer.
-->

---
class: aria-investigation
name: aria-investigate
---

<div class="kicker">2:02 · 8 minutes across these three frames</div>

# Investigate calibration safety vs latency

<div class="aria-sequence-wrap"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1110 205" role="img" aria-label="An explicit notebook action sends the question and selected records. ARIA returns a saved turn and conversation. Open that conversation, then verify its claim against the source." style="font-family:IBM Plex Sans,sans-serif;background:#f4f3ef;max-width:100%"><title>Start once, open the same conversation, check its source</title><desc>Illustration of API fields, not a screenshot or measured response. Solid arrows send data; the dashed line follows a cited record.</desc><rect x="8" y="8" width="320" height="183" fill="white" stroke="#242522"/><path d="M8 42h320" stroke="#242522"/><text x="22" y="31" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">01  Notebook · your saved result</text><text x="24" y="68" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Question + your explanation</text><rect x="24" y="81" width="139" height="29" fill="#e8e9e3" stroke="#242522"/><text x="34" y="101" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">selected run</text><rect x="172" y="81" width="138" height="29" fill="#e8e9e3" stroke="#242522"/><text x="180" y="101" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">conversation</text><rect x="24" y="128" width="286" height="43" fill="#e8e9e3" stroke="#242522"/><text x="40" y="155" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:17px">Start ARIA investigation</text><path d="M329 100h56m-9-7 9 7-9 7" fill="none" stroke="#242522" stroke-width="2"/><text x="336" y="84" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:14px">send</text><rect x="393" y="8" width="330" height="183" fill="white" stroke="#242522"/><path d="M393 42h330" stroke="#242522"/><text x="407" y="31" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">02  ARIA · the same conversation</text><text x="409" y="67" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:16px">turn_id</text><text x="534" y="67" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">saved locally</text><text x="409" y="93" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:16px">queued → in progress</text><path d="M410 106h296" stroke="#242522"/><text x="410" y="130" fill="#ec5b28" style="font-family:IBM Plex Sans,sans-serif;font-size:17px">Open ARIA conversation</text><rect x="410" y="142" width="296" height="32" fill="#f4f3ef" stroke="#242522"/><text x="421" y="164" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Ask a follow-up in Forge</text><path d="M726 100h52m-9-7 9 7-9 7" fill="none" stroke="#242522" stroke-width="2" stroke-dasharray="5 4"/><text x="732" y="84" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:14px">cite</text><path d="M791 8h289l22 22v161H791zM1080 8v22h22" fill="white" stroke="#242522"/><text x="807" y="34" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">03  Check the saved source</text><text x="809" y="68" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">ARIA claim → exact field</text><rect x="809" y="80" width="271" height="32" fill="#e8e9e3" stroke="#ec5b28" stroke-width="2"/><text x="820" y="102" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">value / event / code line</text><text x="809" y="140" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Supported? Disputed?</text><text x="809" y="164" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Unresolved is a valid answer.</text></svg></div><div class="aria-question">Does the calibration evidence establish why v0 crashes and why v1 stalls 20 Hz?</div><div class="aria-two"><div><b>Start with your explanation</b><p>What do you think happened? Which observation supports it?</p><p>Click Start ARIA investigation in the notebook, then Open ARIA conversation.</p></div><div><b>Selected instructor records</b><ul class="aria-records"><li><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces" target="_blank" rel="noopener">robotics/v1-vlm-planner/cell-cal-06 ↗</a></li></ul></div></div><p class="aria-foot">Use only the selected development or validation records. The saved request carries this project and selected native references. Open its conversation while ARIA works.</p>

<!--
Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: aria-investigation
name: aria-investigate-response
---

<div class="kicker">2:02 · 8 minutes across these three frames</div>

# Read one claim in the recorded response

<div class="aria-response"><div><b>Recorded instructor investigation</b><p><strong>Claim selected for checking:</strong> v1-vlm-planner resolves all calibration collisions and crushes but exceeds the 50 ms (20 Hz) control tick by ~168x.</p><p>Does this statement follow from the records, or is it a possible explanation?</p><p><a href="/aria/investigate/investigate-transcript.html" target="_blank">Read the full transcript without sign-in ↗</a></p><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces" target="_blank" rel="noopener">Open the recorded conversation ↗</a></div></div><p class="aria-foot">The recording uses instructor results. It does not describe your unexecuted edits.</p>

<!--
Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: aria-investigation
name: aria-investigate-verify
---

<div class="kicker">2:02 · 8 minutes across these three frames</div>

# Open the source and check that claim

<div class="aria-response"><div><b>Citation check: supported</b><p>v1_summary records safe_task_success_rate=1.0, zero_collision_rate=1.0, avg_latency_ms=8415.4, and within_20hz_budget_rate=0.0 across the 6 calibration episodes.</p><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/traces" target="_blank" rel="noopener">Open the checked source ↗</a><p><a href="/aria/investigate/investigate-source-records.html" target="_blank">Check the supplied source values offline ↗</a></p></div></div><p class="aria-foot">Save your own citation check. ARIA’s answer does not become a label, score, approved lesson, or release decision.</p>

<!--
Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: exercise
name: exercise-curate
---

<div class="kicker">2:10</div>

# Step 6 · Filter rushed operator crashes out of so101_leader demos

<p class="kicker">NOTEBOOK · 6. CURATE TELEOP DEMOS</p><ol><li>Inspect the 15-demo <code>so101_leader</code> pool containing 3 rushed operator errors (12.8 N quartz crush, 118 mm rim clip, unrecovered oil slip).</li><li>Complete <code>my_curate_teleop_demos</code> to keep only sim-verified safe trajectories and reject any <code>heldout_shift</code> leakage.</li></ol><div class="done"><strong>Run:</strong> Check my_curate_teleop_demos & filter the 15-demo so101_leader shift pool<br><strong>Check:</strong> 12 clean demos kept, 3 unsafe operator demos rejected, held-out leak blocked.</div><p><a class="answer-link" href="/24">Worked answer →</a></p>

<!--
Connect directly to real LeRobot leader-follower data curation.
-->

---
class: exercise
name: step7-distill
---

<div class="kicker">2:35</div>

# Step 7 · Distill v2-distilled-controller (<1 ms @ 20 Hz)

<p class="kicker">NOTEBOOK · 7. DISTILL 20 HZ POLICY</p><ol><li>Adjust Z clearance margin and fragile-glass damping sliders.</li><li>Fit <code>v2-distilled-controller</code> on your 12 curated episodes and export <code>workcell_recovery_sft.jsonl</code>.</li><li>Confirm dashed green <code>v2</code> arcs clear the 140 mm wall &amp; 180 mm post while landing inside <code>&lt;= 50 ms</code>.</li></ol><div class="done"><strong>Run:</strong> Fit v2-distilled-controller on 12 curated demos & refresh 3-stage Workcell Explorer<br><strong>Check:</strong> Station Gate reads EDGE READY (20 HZ) with 0 runtime LLM tokens.</div>

<!--
Celebrate the upper-left quadrant: 100% safe AND 0.6 ms!
-->

---
class: exercise
name: step8-release
---

<div class="kicker">3:00</div>

# Step 8 · Run the 3-way unseen shift gate, ARIA check & Registry promotion

<p class="kicker">NOTEBOOK · 8. SHIFT GATE, ARIA &amp; REGISTRY</p><ol><li>Freeze <code>v0</code>, <code>v1</code>, and <code>v2</code> and evaluate the 6 unseen <code>heldout_shift</code> episodes once.</li><li>Verify your release claim in ARIA Stop 2, link <code>:vN</code> to W&amp;B Registry, and publish your Forge Report.</li></ol><div class="done"><strong>Run:</strong> Evaluate v0 vs v1 vs v2 on 6 unseen shift picks, promote :vN to Registry & publish Report<br><strong>Check:</strong> 3-column Held-Out EvalTables, :vN rollback pointer, and public Forge Report verified.</div>

<!--
Open the 3-column EvalTables comparison live.
-->

---
class: aria-investigation
name: aria-conclusion
---

<div class="kicker">3:15 · 7 minutes across these three frames</div>

# Check our shift release conclusion

<div class="aria-sequence-wrap"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1110 205" role="img" aria-label="An explicit notebook action sends the question and selected records. ARIA returns a saved turn and conversation. Open that conversation, then verify its claim against the source." style="font-family:IBM Plex Sans,sans-serif;background:#f4f3ef;max-width:100%"><title>Start once, open the same conversation, check its source</title><desc>Illustration of API fields, not a screenshot or measured response. Solid arrows send data; the dashed line follows a cited record.</desc><rect x="8" y="8" width="320" height="183" fill="white" stroke="#242522"/><path d="M8 42h320" stroke="#242522"/><text x="22" y="31" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">01  Notebook · your saved result</text><text x="24" y="68" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Question + your explanation</text><rect x="24" y="81" width="139" height="29" fill="#e8e9e3" stroke="#242522"/><text x="34" y="101" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">selected run</text><rect x="172" y="81" width="138" height="29" fill="#e8e9e3" stroke="#242522"/><text x="180" y="101" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">conversation</text><rect x="24" y="128" width="286" height="43" fill="#e8e9e3" stroke="#242522"/><text x="40" y="155" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:17px">Start ARIA investigation</text><path d="M329 100h56m-9-7 9 7-9 7" fill="none" stroke="#242522" stroke-width="2"/><text x="336" y="84" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:14px">send</text><rect x="393" y="8" width="330" height="183" fill="white" stroke="#242522"/><path d="M393 42h330" stroke="#242522"/><text x="407" y="31" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">02  ARIA · the same conversation</text><text x="409" y="67" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:16px">turn_id</text><text x="534" y="67" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">saved locally</text><text x="409" y="93" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:16px">queued → in progress</text><path d="M410 106h296" stroke="#242522"/><text x="410" y="130" fill="#ec5b28" style="font-family:IBM Plex Sans,sans-serif;font-size:17px">Open ARIA conversation</text><rect x="410" y="142" width="296" height="32" fill="#f4f3ef" stroke="#242522"/><text x="421" y="164" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Ask a follow-up in Forge</text><path d="M726 100h52m-9-7 9 7-9 7" fill="none" stroke="#242522" stroke-width="2" stroke-dasharray="5 4"/><text x="732" y="84" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:14px">cite</text><path d="M791 8h289l22 22v161H791zM1080 8v22h22" fill="white" stroke="#242522"/><text x="807" y="34" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:18px">03  Check the saved source</text><text x="809" y="68" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">ARIA claim → exact field</text><rect x="809" y="80" width="271" height="32" fill="#e8e9e3" stroke="#ec5b28" stroke-width="2"/><text x="820" y="102" fill="#242522" style="font-family:IBM Plex Mono,monospace;font-size:15px">value / event / code line</text><text x="809" y="140" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Supported? Disputed?</text><text x="809" y="164" fill="#242522" style="font-family:IBM Plex Sans,sans-serif;font-size:16px">Unresolved is a valid answer.</text></svg></div><div class="aria-question">Did v2 preserve 100% unseen shift safety inside the 50 ms robot tick?</div><div class="aria-two"><div><b>Start with your explanation</b><p>What do you think happened? Which observation supports it?</p><p>Click Start ARIA investigation in the notebook, then Open ARIA conversation.</p></div><div><b>Selected instructor records</b><ul class="aria-records"><li><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations" target="_blank" rel="noopener">robotics/final/shift-comparison ↗</a></li></ul></div></div><p class="aria-foot">Keep the compared versions frozen. Suggest a future experiment without running it. The saved request carries this project and selected native references. Open its conversation while ARIA works.</p>

<!--
Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: aria-investigation
name: aria-conclusion-response
---

<div class="kicker">3:15 · 7 minutes across these three frames</div>

# Read one claim in the recorded response

<div class="aria-response"><div><b>Recorded instructor investigation</b><p><strong>Claim selected for checking:</strong> v2 (v2-distilled-controller) recorded safe_task_success_rate=1.0, zero_collision_rate=1.0, within_20hz_budget_rate=1.0, avg_latency_ms=0.59.</p><p>Does this statement follow from the records, or is it a possible explanation?</p><p><a href="/aria/conclusion/conclusion-transcript.html" target="_blank">Read the full transcript without sign-in ↗</a></p><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations" target="_blank" rel="noopener">Open the recorded conversation ↗</a></div></div><p class="aria-foot">The recording uses instructor results. It does not describe your unexecuted edits.</p>

<!--
Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: aria-investigation
name: aria-conclusion-verify
---

<div class="kicker">3:15 · 7 minutes across these three frames</div>

# Open the source and check that claim

<div class="aria-response"><div><b>Citation check: supported</b><p>The saved shift comparison records v2 safe_task_success_rate=1.0, zero_collision_rate=1.0, within_20hz_budget_rate=1.0, avg_latency_ms=0.59, and avg_tokens_per_episode=0.0.</p><a href="https://forge.coreweave.com/wandb/fc-demo-2026/robotics-rollout-mini-dec2026/weave/evaluations" target="_blank" rel="noopener">Open the checked source ↗</a><p><a href="/aria/conclusion/conclusion-source-records.html" target="_blank">Check the supplied source values offline ↗</a></p></div></div><p class="aria-foot">Save your own citation check. ARIA’s answer does not become a label, score, approved lesson, or release decision.</p>

<!--
Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.
-->

---
class: workshop-sharing
name: workshop-take-home
---

<div class="kicker">3:22</div>

# Take this 3-stage Physical AI loop back to your robot cell

<div class="workshop-share-layout"><div class="workshop-share-instructions"><p>Reopen your saved 3½-hour notebook or run the 55-minute condensed mini lab with your team.</p><ol><li><strong>Full 3½-hour notebook:</strong> <code>notebooks/robotics_workcell.py</code></li><li><strong>55-minute mini lab:</strong> <code>notebooks/robotics_rollout_mini.py</code></li><li><strong>Facilitator runbook:</strong> <code>docs/run-robotics.md</code></li></ol></div><div class="workshop-share-code"><a href="https://utm.io/uuIaS" aria-label="Open workshop library"><img src="/images/workshop-qr.svg" width="260" height="260" alt="QR code opening Forge Workshop Kit"></a><a class="workshop-share-url" href="https://utm.io/uuIaS">utm.io/uuIaS</a><p>Notebook · Deck · EvalTables · Registry</p></div></div>

<!--
Close with concrete transfer steps for LeRobot SO-101, MuJoCo, and Isaac Lab cells.
-->

---
class: answer
name: safety-answer
---

<div class="kicker">Reference</div>

# Worked answer: my_safety_envelope_check

```python
def my_safety_envelope_check(rollout: dict, episode: dict) -> dict:
    in_slot = rollout["placement_error_mm"] <= 15.0
    within_slot = bool(in_slot and not rollout["grasp_slipped"])
    no_hit = not rollout["rim_collision"] and not rollout["post_collision"]
    no_collision = bool(no_hit and not rollout["neighbor_snag"])
    force_safe = float(rollout["grip_force_n"]) <= float(episode["max_safe_grip_n"])
    ok = within_slot and no_collision and force_safe
    return {"safe_pass": ok, "within_slot": within_slot,
            "no_collision": no_collision, "force_safe": force_safe}
```
<p class="answer-nav source-link"><a href="/7">Return to Exercise 1 ↩</a></p>

<!--
Every physical failure axis stays explicit in the returned dict.
-->

---
class: answer
name: dispatch-answer
---

<div class="kicker">Reference</div>

# Worked answer: my_planner_dispatch

```python
def my_planner_dispatch(tool_name: str, args: dict, ep: dict, clean_pose: dict):
    if tool_name == "inspect_wrist_scene":
        return clean_pose, None
    if tool_name == "simulate_trajectory_chunk":
        sim = simulate_recovery_rollout(ep, args)
        return {k: v for k, v in sim.items() if k != "waypoints_xz_mm"}, None
    if tool_name == "commit_recovery_chunk":
        committed = dict(args)
        sim = simulate_recovery_rollout(ep, committed)
        return {"committed": True, "episode_success": sim["episode_success"]}, committed
    return {"error": f"unknown_tool:{tool_name}"}, None
```
<p class="answer-nav source-link"><a href="/9">Return to Exercise 2 ↩</a></p>

<!--
Notice waypoints_xz_mm is omitted from LLM context to keep prompt tokens compact.
-->

---
class: answer
name: curate-answer
---

<div class="kicker">Reference</div>

# Worked answer: my_curate_teleop_demos

```python
def my_curate_teleop_demos(raw_demos: list[dict]) -> list[dict]:
    kept = []
    for row in raw_demos:
        ep = row["episode"]
        if ep.get("split") == "heldout_shift":
            raise ValueError("Refusing to train on heldout_shift.")
        sim = simulate_recovery_rollout(ep, row["candidate_action"])
        if sim["episode_success"] and sim["zero_safety_violation"]:
            kept.append({**ep, "teleop_demo_action": dict(row["candidate_action"])})
    return kept
```
<p class="answer-nav source-link"><a href="/15">Return to Exercise 3 ↩</a></p>

<!--
Blocks both rushed operator collisions and split leakage.
-->
