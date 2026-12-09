# Robotics workcell presenter notes

## 1. Recover stalled robot picks and distill a 20 Hz edge policy

0:00

Welcome participants to the full 3.5-hour Robotics Workcell workshop; mention the 55-minute mini lab companion for shorter sessions.

## 2. Three controller generations on the exact same 24 episodes

0:06

Walk through the three rows so every learner holds the complete arc in mind from minute 5.

## 3. Keep calibration, teleop distillation, and unseen shift hardware separate

0:10

Emphasize split hygiene: my_curate_teleop_demos raises ValueError if heldout_shift ever enters distillation.

## 4. Step 1 · Inspect the wrist camera and isolate the 20 Hz verifier

0:14

Give learners 5 minutes to explore the visual scene before connecting.

## 5. Step 2 · Measure the fast v0-open-loop baseline

0:25

Point out that speed without trajectory-wide safety breaks parts immediately.

## 6. Why final tray-slot error alone lets unsafe policies pass

0:38

Set up Exercise 1.

## 7. Step 3 · Implement my_safety_envelope_check

0:44

Offer the worked answer only after learners try the check.

## 8. Let the VLM test waypoints in simulation before moving the arm

1:02

Introduce Exercise 2: wiring the three-tool planner loop.

## 9. Step 4 · Wire my_planner_dispatch and run v1-vlm-planner

1:08

Highlight the 8-second latency wall right after celebrating 100% safety.

## 10. Take a 10-minute break

1:35

Break from 1:35 to 1:45.

## 11. Step 5 · Query 1.3 KB server rollups and inspect the 20 Hz wall

1:45

Transition into ARIA Stop 1 right after inspecting the Explorer.

## 12. Investigate calibration safety vs latency

2:02 · 8 minutes across these three frames

Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 13. Read one claim in the recorded response

2:02 · 8 minutes across these three frames

Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 14. Open the source and check that claim

2:02 · 8 minutes across these three frames

Allocate 8 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/investigate.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 15. Step 6 · Filter rushed operator crashes out of so101_leader demos

2:10

Connect directly to real LeRobot leader-follower data curation.

## 16. Step 7 · Distill v2-distilled-controller (<1 ms @ 20 Hz)

2:35

Celebrate the upper-left quadrant: 100% safe AND 0.6 ms!

## 17. Step 8 · Run the 3-way unseen shift gate, ARIA check & Registry promotion

3:00

Open the 3-column EvalTables comparison live.

## 18. Check our shift release conclusion

3:15 · 7 minutes across these three frames

Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 19. Read one claim in the recorded response

3:15 · 7 minutes across these three frames

Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 20. Open the source and check that claim

3:15 · 7 minutes across these three frames

Allocate 7 minutes within the existing discussion time. Ask for the participant’s interpretation before showing the response. The notebook agent still produces the measured changes. ARIA only investigates saved records. Use Start ARIA investigation, then Open ARIA conversation. The explicit click sends one question with native run and Agent Lens conversation references. ARIA works asynchronously while the participant inspects the selected result. Check ARIA response reads that saved turn; opening and restoration never resend it. Verify the source ARIA actually read. Exact artifact-version URLs remain in the question; excerpt-only analysis must stay labeled. ARIA requires a team project with Smart features; a successful write check does not establish that access. ARIA usage is outside the notebook’s $8 allowance. If unavailable or slow, choose Use the recorded investigation. Check one cited event, value, prediction, or code line, then Save citation check. Do not launch work, modify criteria, accept a label, or reopen the frozen comparison from this activity. If ARIA brings reserved results into a development answer, exclude that answer from development decisions and explain why. Recording: src/forge_workshop_kit/assets/aria/robotics_workcell/conclusion.json. Native context guidance: https://docs.coreweave.com/products/aria/chat#add-context-to-a-conversation. Do not confuse plausible causes with observed evidence, tool success with task success, or fewer alerts with better monitoring.

## 21. Take this 3-stage Physical AI loop back to your robot cell

3:22

Close with concrete transfer steps for LeRobot SO-101, MuJoCo, and Isaac Lab cells.

## 22. Worked answer: my_safety_envelope_check



Every physical failure axis stays explicit in the returned dict.

## 23. Worked answer: my_planner_dispatch



Notice waypoints_xz_mm is omitted from LLM context to keep prompt tokens compact.

## 24. Worked answer: my_curate_teleop_demos



Blocks both rushed operator collisions and split leakage.
