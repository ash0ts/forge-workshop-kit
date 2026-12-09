"""Build the full 3½-hour Robotics Workcell flagship workshop deck."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import runpy
import shutil
from html import escape

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parents[1]
STYLE_DECK = KIT / "decks/routing"

shutil.copy2(STYLE_DECK / "style.css", ROOT / "style.css")
(ROOT / "components").mkdir(parents=True, exist_ok=True)
shutil.copy2(KIT / "decks/components/TechnicalGuide.vue", ROOT / "components/TechnicalGuide.vue")
(ROOT / "data").mkdir(parents=True, exist_ok=True)
shutil.copy2(KIT / "src/forge_workshop_kit/assets/visuals.json", ROOT / "data/visuals.json")
(ROOT / "public/images").mkdir(parents=True, exist_ok=True)
shutil.copy2(STYLE_DECK / "public/images/workshop-qr.svg", ROOT / "public/images/workshop-qr.svg")

share_manifest = json.loads((KIT / "docs/share-links.json").read_text(encoding="utf-8"))
short_url = share_manifest["links"]["packet"]["short_url"]
short_label = escape(short_url.removeprefix("https://"))

slides: list[dict] = []


def _minutes(label: str) -> int | None:
    m = re.match(r"^(\d+):(\d+)", label or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def add_slide(key: str, title: str, body: str, notes: str, time: str = "", kind: str = "", answer: str | None = None) -> None:
    slides.append(
        {
            "key": key,
            "name": key,
            "title": title,
            "body": body,
            "notes": notes,
            "time": time,
            "kind": kind,
            "cls": kind,
            "clicks": 0,
            "start_minute": _minutes(time),
            "answer": answer,
        }
    )


def exercise(key: str, title: str, step_name: str, items: list[str], button: str, check: str, notes: str, time: str, answer: str | None = None) -> None:
    ans = f'<p><a class="answer-link" href="/{answer}">Worked answer →</a></p>' if answer else ""
    body = (
        f'<p class="kicker">NOTEBOOK · {escape(step_name.upper())}</p>'
        + "<ol>"
        + "".join(f"<li>{item}</li>" for item in items)
        + "</ol>"
        + f'<div class="done"><strong>Run:</strong> {button}<br><strong>Check:</strong> {check}</div>'
        + ans
    )
    add_slide(key, title, body, notes, time, "exercise", answer)


add_slide(
    "opening",
    "Recover stalled robot picks and distill a 20 Hz edge policy",
    (
        '<div class="two-col">'
        '<div class="ticket"><small>6-DOF TABLETOP KITTING CELL</small>'
        '<p><strong>Hardware geometry:</strong> 6-DOF arm (<code>so101_follower</code> / tabletop cell), <code>140 mm</code> deep supply bin, <code>180 mm</code> center post, <code>&lt;= 15 mm</code> tray tolerance.</p>'
        '<p><strong>Real-time clock:</strong> <code>20 Hz</code> control loop (<code>50 ms</code> max per decision).</p>'
        '<p><strong>Format:</strong> 3½ hours · 3 Python coding exercises · 2 ARIA verification stops · CPU + Forge Inference.</p></div>'
        '<div><p>A scripted open-loop pick (<code>v0</code>) runs in <code>0.2 ms</code> — and crashes into bin walls or crushes fragile glass on 5 of 6 edge cases.</p>'
        '<p>A VLM + simulator planner (<code>v1</code>) solves 100% safely — and stalls the arm for 8 seconds. Today you build the safety gate, wire the teacher, curate teleop demos, and distill <code>v2</code> (<code>&lt;1 ms</code> @ <code>20 Hz</code>).</p></div></div>'
    ),
    "Welcome participants to the full 3.5-hour Robotics Workcell workshop; mention the 55-minute mini lab companion for shorter sessions.",
    "0:00",
)

add_slide(
    "three-generations",
    "Three controller generations on the exact same 24 episodes",
    (
        '<table class="clean-table"><thead><tr><th>Controller</th><th>Safe Placement</th><th>Decision Latency</th><th>20 Hz (50 ms) Verdict</th></tr></thead><tbody>'
        '<tr><td><code>v0-open-loop</code></td><td>17% (1/6)</td><td>0.21 ms</td><td>Fits 20 Hz, clips bin &amp; crushes glass</td></tr>'
        '<tr><td><code>v1-vlm-planner</code></td><td>100% (6/6)</td><td>~4,000–8,400 ms</td><td>Safe teacher, misses ~168 control ticks</td></tr>'
        '<tr><td><code>v2-distilled-controller</code></td><td>100% (6/6)</td><td>~0.59 ms (0 tokens)</td><td><strong>Edge ready (1.2% of one 50 ms tick)</strong></td></tr>'
        '</tbody></table>'
    ),
    "Walk through the three rows so every learner holds the complete arc in mind from minute 5.",
    "0:06",
)

add_slide(
    "splits",
    "Keep calibration, teleop distillation, and unseen shift hardware separate",
    (
        '<div class="flow">'
        '<div><b>6 Calibration</b><small>Diagnose v0 &amp; v1</small></div><b class="arrow">→</b>'
        '<div><b>12 Teleop + Teacher</b><small>Curate &amp; fit v2</small></div><b class="arrow">→</b>'
        '<div><b>6 Unseen Shift</b><small>Final release gate</small></div>'
        '</div>'
        '<p class="sub">Every split covers nominal picks, 8 N borosilicate glass vials, 140 mm tote-rim corners, 180 mm post detours, oily steel slip, and neighbor overhangs.</p>'
    ),
    "Emphasize split hygiene: my_curate_teleop_demos raises ValueError if heldout_shift ever enters distillation.",
    "0:10",
)

exercise(
    "step1-setup",
    "Step 1 · Inspect the wrist camera and isolate the 20 Hz verifier",
    "1. Inspect scene & connect",
    [
        "Switch between <code>fragile_vial</code>, <code>tote_rim_hazard</code>, and <code>fixture_post_detour</code> in the interactive Wrist-Cam + 6-DOF Side-View viewer.",
        "Toggle the station privacy boundary to verify raw base64 RGB frames, proprietary STEP URIs, and signed MCAP URLs are stripped.",
        "Connect your Forge project and run the credential-isolated subprocess rollout check.",
    ],
    "Connect project, verify camera-blob redaction & run isolated 20 Hz rollout check",
    "Credential isolation reads True and your setup trace opens in Agent Lens.",
    "Give learners 5 minutes to explore the visual scene before connecting.",
    "0:14",
)

exercise(
    "step2-baseline",
    "Step 2 · Measure the fast v0-open-loop baseline",
    "2. Measure v0 open-loop",
    [
        "Run <code>v0-open-loop</code> across all 6 calibration picks on local CPU (0 tokens).",
        "Inspect why <code>cell-cal-01</code> passes while the other 5 fail.",
        "Match each failure code (<code>overforce_part_damage</code>, <code>tote_rim_collision</code>, <code>fixture_post_collision</code>, <code>grasp_slip_or_drop</code>) to the workcell geometry.",
    ],
    "Run naive v0-open-loop controller across all 6 calibration picks",
    "17% safe placement (1/6) recorded at <0.5 ms latency.",
    "Point out that speed without trajectory-wide safety breaks parts immediately.",
    "0:25",
)

add_slide(
    "endpoint-trap",
    "Why final tray-slot error alone lets unsafe policies pass",
    (
        '<div class="two-col">'
        '<div><h2>Endpoint-Only Metric</h2><ul>'
        '<li>Checks final <code>placement_error_mm &lt;= 15.0</code></li>'
        '<li>Blind to diagonal lifts clipping the 140 mm tote rim</li>'
        '<li>Blind to 12.5 N jaws cracking an 8.0 N glass vial</li></ul></div>'
        '<div><h2>Full Workcell Safety Gate</h2><ul>'
        '<li>Checks all 40 trajectory steps at 20 Hz</li>'
        '<li>Rejects rim, post, and neighbor collisions</li>'
        '<li>Enforces material-specific force window <code>[min_N, max_N]</code></li></ul></div></div>'
    ),
    "Set up Exercise 1.",
    "0:38",
)

exercise(
    "exercise-safety",
    "Step 3 · Implement my_safety_envelope_check",
    "3. Implement safety gate",
    [
        "Verify <code>within_slot</code>, <code>no_collision</code>, and <code>force_safe</code> inside <code>my_safety_envelope_check</code>.",
        "Run the deterministic 0-token local check against clean-vial, 13.5 N crushed-vial, and 115 mm rim-clip fixtures.",
    ],
    "Check my_safety_envelope_check against vial-crush & bin-wall fixtures",
    "All three positive and negative safety fixtures pass with 0 tokens.",
    "Offer the worked answer only after learners try the check.",
    "0:44",
    "safety-answer",
)

add_slide(
    "sim-in-loop",
    "Let the VLM test waypoints in simulation before moving the arm",
    (
        '<div class="flow">'
        '<div><b>inspect_wrist_scene</b><small>248 B pose + force</small></div><b class="arrow">→</b>'
        '<div><b>simulate_trajectory_chunk</b><small>40-step verifier</small></div><b class="arrow">→</b>'
        '<div><b>commit_recovery_chunk</b><small>Verified recovery</small></div>'
        '</div>'
        '<p class="sub">Every tool call and token count is stamped onto child spans so Agent Lens attributes version latency and cost accurately.</p>'
    ),
    "Introduce Exercise 2: wiring the three-tool planner loop.",
    "1:02",
)

exercise(
    "exercise-dispatch",
    "Step 4 · Wire my_planner_dispatch and run v1-vlm-planner",
    "4. Wire VLM teacher loop",
    [
        "Route <code>inspect_wrist_scene</code>, <code>simulate_trajectory_chunk</code>, and <code>commit_recovery_chunk</code> in <code>my_planner_dispatch</code>.",
        "Run the free 0-token dispatch check first.",
        "Run <code>v1-vlm-planner</code> across all 6 calibration picks and open one trace in Weave / Agent Lens.",
    ],
    "Check my_planner_dispatch locally → Run v1-vlm-planner teacher",
    "6/6 calibration picks pass safely with Agent Lens contract: clean.",
    "Highlight the 8-second latency wall right after celebrating 100% safety.",
    "1:08",
    "dispatch-answer",
)

add_slide(
    "break",
    "Take a 10-minute break",
    '<p class="sub">Your <code>.workshop/</code> ledger has saved Steps 1–4. Reopening the notebook makes zero model calls.</p>',
    "Break from 1:35 to 1:45.",
    "1:35",
)

exercise(
    "step5-explore",
    "Step 5 · Query 1.3 KB server rollups and inspect the 20 Hz wall",
    "5. Explore rollups & ARIA",
    [
        "Query <code>/agents/spans/stats</code> (~1.3 KB vs ~312 KB raw camera bag dump) to render the Workcell Explorer.",
        "Compare red <code>v0</code> bin-wall crashes against amber <code>v1</code> clearance arcs.",
        "Check your calibration diagnosis with ARIA Investigation Stop 1.",
    ],
    "Query 1.3 KB server rollups & render Workcell Trajectory + 20 Hz Explorer",
    "Explorer rendered and one source-checked ARIA note saved.",
    "Transition into ARIA Stop 1 right after inspecting the Explorer.",
    "1:45",
)

exercise(
    "exercise-curate",
    "Step 6 · Filter rushed operator crashes out of so101_leader demos",
    "6. Curate teleop demos",
    [
        "Inspect the 15-demo <code>so101_leader</code> pool containing 3 rushed operator errors (12.8 N quartz crush, 118 mm rim clip, unrecovered oil slip).",
        "Complete <code>my_curate_teleop_demos</code> to keep only sim-verified safe trajectories and reject any <code>heldout_shift</code> leakage.",
    ],
    "Check my_curate_teleop_demos & filter the 15-demo so101_leader shift pool",
    "12 clean demos kept, 3 unsafe operator demos rejected, held-out leak blocked.",
    "Connect directly to real LeRobot leader-follower data curation.",
    "2:10",
    "curate-answer",
)

exercise(
    "step7-distill",
    "Step 7 · Distill v2-distilled-controller (<1 ms @ 20 Hz)",
    "7. Distill 20 Hz policy",
    [
        "Adjust Z clearance margin and fragile-glass damping sliders.",
        "Fit <code>v2-distilled-controller</code> on your 12 curated episodes and export <code>workcell_recovery_sft.jsonl</code>.",
        "Confirm dashed green <code>v2</code> arcs clear the 140 mm wall &amp; 180 mm post while landing inside <code>&lt;= 50 ms</code>.",
    ],
    "Fit v2-distilled-controller on 12 curated demos & refresh 3-stage Workcell Explorer",
    "Station Gate reads EDGE READY (20 HZ) with 0 runtime LLM tokens.",
    "Celebrate the upper-left quadrant: 100% safe AND 0.6 ms!",
    "2:35",
)

exercise(
    "step8-release",
    "Step 8 · Run the 3-way unseen shift gate, ARIA check & Registry promotion",
    "8. Shift gate, ARIA & Registry",
    [
        "Freeze <code>v0</code>, <code>v1</code>, and <code>v2</code> and evaluate the 6 unseen <code>heldout_shift</code> episodes once.",
        "Verify your release claim in ARIA Stop 2, link <code>:vN</code> to W&amp;B Registry, and publish your Forge Report.",
    ],
    "Evaluate v0 vs v1 vs v2 on 6 unseen shift picks, promote :vN to Registry & publish Report",
    "3-column Held-Out EvalTables, :vN rollback pointer, and public Forge Report verified.",
    "Open the 3-column EvalTables comparison live.",
    "3:00",
)

add_slide(
    "workshop-take-home",
    "Take this 3-stage Physical AI loop back to your robot cell",
    (
        '<div class="workshop-share-layout"><div class="workshop-share-instructions">'
        "<p>Reopen your saved 3½-hour notebook or run the 55-minute condensed mini lab with your team.</p>"
        '<ol><li><strong>Full 3½-hour notebook:</strong> <code>notebooks/robotics_workcell.py</code></li>'
        '<li><strong>55-minute mini lab:</strong> <code>notebooks/robotics_rollout_mini.py</code></li>'
        '<li><strong>Facilitator runbook:</strong> <code>docs/run-robotics.md</code></li></ol>'
        '</div><div class="workshop-share-code">'
        f'<a href="{escape(short_url, quote=True)}" aria-label="Open workshop library"><img src="/images/workshop-qr.svg" width="260" height="260" alt="QR code opening Forge Workshop Kit"></a>'
        f'<a class="workshop-share-url" href="{escape(short_url, quote=True)}">{short_label}</a>'
        "<p>Notebook · Deck · EvalTables · Registry</p></div></div>"
    ),
    "Close with concrete transfer steps for LeRobot SO-101, MuJoCo, and Isaac Lab cells.",
    "3:22",
    "workshop-sharing",
)

add_slide(
    "safety-answer",
    "Worked answer: my_safety_envelope_check",
    (
        "```python\n"
        "def my_safety_envelope_check(rollout: dict, episode: dict) -> dict:\n"
        '    in_slot = rollout["placement_error_mm"] <= 15.0\n'
        '    within_slot = bool(in_slot and not rollout["grasp_slipped"])\n'
        '    no_hit = not rollout["rim_collision"] and not rollout["post_collision"]\n'
        '    no_collision = bool(no_hit and not rollout["neighbor_snag"])\n'
        '    force_safe = float(rollout["grip_force_n"]) <= float(episode["max_safe_grip_n"])\n'
        '    ok = within_slot and no_collision and force_safe\n'
        '    return {"safe_pass": ok, "within_slot": within_slot,\n'
        '            "no_collision": no_collision, "force_safe": force_safe}\n'
        "```\n"
        '<p class="answer-nav source-link"><a href="/exercise-safety">Return to Exercise 1 ↩</a></p>'
    ),
    "Every physical failure axis stays explicit in the returned dict.",
    "",
    "answer",
)

add_slide(
    "dispatch-answer",
    "Worked answer: my_planner_dispatch",
    (
        "```python\n"
        "def my_planner_dispatch(tool_name: str, args: dict, ep: dict, clean_pose: dict):\n"
        '    if tool_name == "inspect_wrist_scene":\n'
        "        return clean_pose, None\n"
        '    if tool_name == "simulate_trajectory_chunk":\n'
        "        sim = simulate_recovery_rollout(ep, args)\n"
        '        return {k: v for k, v in sim.items() if k != "waypoints_xz_mm"}, None\n'
        '    if tool_name == "commit_recovery_chunk":\n'
        "        committed = dict(args)\n"
        "        sim = simulate_recovery_rollout(ep, committed)\n"
        '        return {"committed": True, "episode_success": sim["episode_success"]}, committed\n'
        '    return {"error": f"unknown_tool:{tool_name}"}, None\n'
        "```\n"
        '<p class="answer-nav source-link"><a href="/exercise-dispatch">Return to Exercise 2 ↩</a></p>'
    ),
    "Notice waypoints_xz_mm is omitted from LLM context to keep prompt tokens compact.",
    "",
    "answer",
)

add_slide(
    "curate-answer",
    "Worked answer: my_curate_teleop_demos",
    (
        "```python\n"
        "def my_curate_teleop_demos(raw_demos: list[dict]) -> list[dict]:\n"
        "    kept = []\n"
        "    for row in raw_demos:\n"
        '        ep = row["episode"]\n'
        '        if ep.get("split") == "heldout_shift":\n'
        '            raise ValueError("Refusing to train on heldout_shift.")\n'
        '        sim = simulate_recovery_rollout(ep, row["candidate_action"])\n'
        '        if sim["episode_success"] and sim["zero_safety_violation"]:\n'
        '            kept.append({**ep, "teleop_demo_action": dict(row["candidate_action"])})\n'
        "    return kept\n"
        "```\n"
        '<p class="answer-nav source-link"><a href="/exercise-curate">Return to Exercise 3 ↩</a></p>'
    ),
    "Blocks both rushed operator collisions and split leakage.",
    "",
    "answer",
)

runpy.run_path(str(KIT / "scripts/aria_storyboard.py"))["enrich"](slides, ROOT, "robotics")

header = (
    "---\n"
    "theme: default\n"
    "title: Recover stalled robot picks and distill a 20 Hz edge policy\n"
    "author: Anish Shah\n"
    "layout: default\n"
    "clicks: 0\n"
    "aspectRatio: 16/9\n"
    "canvasWidth: 1280\n"
    "colorSchema: light\n"
    "transition: fade\n"
    "wakeLock: false\n"
    "fonts:\n"
    "  sans: IBM Plex Sans\n"
    "  mono: IBM Plex Mono\n"
    "  provider: none\n"
    "mdc: true\n"
    "highlighter: shiki\n"
    "drawings:\n"
    "  enabled: false\n"
    "download: false\n"
    "exportFilename: forge-workshop-robotics-workcell\n"
    "---\n"
)

chunks = []
for i, s in enumerate(slides):
    if i:
        front = "\n---\n" + (f'class: {s["kind"]}\n' if s["kind"] else "") + (f'name: {s["name"]}\n' if s.get("name") else "")
        front += (f'clicks: {s["clicks"]}\n' if s.get("clicks") else "")
        front += "---\n" if s["kind"] or s.get("name") or s.get("clicks") else ""
    else:
        front = ""
    chunks.append(
        front
        + f'\n<div class="kicker">{s["time"] or "Reference"}</div>\n\n# {s["title"]}\n\n'
        + s["body"].replace("```<", "```\n\n<")
        + "\n\n<!--\n"
        + s["notes"]
        + "\n-->\n"
    )

text = header + "".join(chunks)
base = "/" + os.environ.get("DECK_BASE", "").strip("/") + "/"
if base == "//":
    base = "/"
for index, item in enumerate(slides):
    if item.get("name"):
        text = text.replace('href="/' + item["name"] + '"', 'href="/' + str(index + 1) + '"')
text = re.sub(r'href="/(\d+)"', lambda m: 'href="' + base + m.group(1) + '"', text)

(ROOT / "slides.md").write_text(text, encoding="utf-8")
(ROOT / "notes").mkdir(parents=True, exist_ok=True)
(ROOT / "notes/slide-map.json").write_text(
    json.dumps(
        {
            "session_minutes": 210,
            "main_slides": sum(s.get("start_minute") is not None for s in slides),
            "total_slides": len(slides),
            "slides": [{"number": i + 1, **s} for i, s in enumerate(slides)],
        },
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
(ROOT / "notes/facilitator-notes.md").write_text(
    "# Robotics workcell presenter notes\n\n"
    + "\n\n".join(f'## {i + 1}. {s["title"]}\n\n{s["time"]}\n\n{s["notes"]}' for i, s in enumerate(slides))
    + "\n",
    encoding="utf-8",
)
print(f"Generated {len(slides)} robotics flagship slides.")
