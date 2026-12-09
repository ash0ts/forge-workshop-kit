"""Generate the 15-slide Robotics Workcell Recovery 55-minute mini workshop deck."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

DECK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = DECK_ROOT.parents[1]
STYLE_DECK = REPO_ROOT / "decks/routing"

manifest = json.loads((REPO_ROOT / "src/forge_workshop_kit/workshops.json").read_text(encoding="utf-8"))
entry = next(row for row in manifest["mini_workshops"] if row["slug"] == "robotics_rollout_mini")
deck_cfg = entry["authoring"]["deck"]
share_manifest = json.loads((REPO_ROOT / "docs/share-links.json").read_text(encoding="utf-8"))
short_url = share_manifest["links"]["packet"]["short_url"]
short_label = escape(short_url.removeprefix("https://"))

shutil.copy2(STYLE_DECK / "style.css", DECK_ROOT / "style.css")
(DECK_ROOT / "components").mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO_ROOT / "decks/components/TechnicalGuide.vue", DECK_ROOT / "components/TechnicalGuide.vue")
(DECK_ROOT / "data").mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO_ROOT / "src/forge_workshop_kit/assets/visuals.json", DECK_ROOT / "data/visuals.json")
(DECK_ROOT / "public/images").mkdir(parents=True, exist_ok=True)
shutil.copy2(STYLE_DECK / "public/images/workshop-qr.svg", DECK_ROOT / "public/images/workshop-qr.svg")

start_url = "https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-robotics-rollout.html"
full_start_url = "https://ash0ts.github.io/forge-workshop-kit/packet/start/robotics.html"
deck_url = "https://ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/"
guide_url = "https://ash0ts.github.io/forge-workshop-kit/packet/docs/run-robotics-rollout-mini.html"

share_body = (
    '<div class="workshop-share-layout"><div class="workshop-share-instructions">'
    "<p>Run the 55-minute mini lab or dive into the full 3½-hour flagship Robotics Workcell workshop.</p>"
    f'<ol><li><strong>55-minute mini notebook.</strong> <a href="{start_url}">Open the mini start page</a> for <code>robotics_rollout_mini.py</code>.</li>'
    f'<li><strong>3½-hour flagship workshop.</strong> <a href="{full_start_url}">Open the full Robotics Workcell workshop</a> (<code>robotics_workcell.py</code>) with planner-dispatch and teleop-curation exercises.</li>'
    f'<li><strong>Facilitator cue sheet.</strong> <a href="{guide_url}">Follow the 90-minute run guide</a> (55m live + 35m Q&amp;A).</li></ol>'
    '</div><div class="workshop-share-code">'
    f'<a href="{escape(short_url, quote=True)}" aria-label="Open workshop materials"><img src="/images/workshop-qr.svg" width="280" height="280" alt="QR code opening workshop materials"></a>'
    f'<a class="workshop-share-url" href="{escape(short_url, quote=True)}">{short_label}</a>'
    "<p>55m mini lab · 3½h full workshop · Forge Report</p></div></div>"
    '<p class="workshop-share-footer">Scan the QR code or open the start page to download the current Python file. Your Forge records stay in your own project.</p>'
)

SLIDES = [
    {
        "key": "opening",
        "cls": "",
        "title": "Why fast robot picks crash — and why smart VLM picks stall the line.",
        "body": (
            '<div class="two-col">'
            '<div class="ticket"><small>6-DOF TABLETOP KITTING CELL</small>'
            '<p><strong>Task:</strong> Pick parts out of a <code>140 mm</code> deep bin, clear a <code>180 mm</code> center post, and seat them within <code>15 mm</code> in an assembly tray.</p>'
            '<p><strong>v0 (Scripted Pick):</strong> <code>0.2 ms</code> — fits <code>20 Hz</code>, but clips the bin wall and crushes <code>8 N</code> glass vials (<code>17%</code> safe).</p>'
            '<p><strong>v1 (Cloud VLM + Sim):</strong> <code>100%</code> safe, but takes <code>~8 s</code> (misses <code>160+</code> control ticks).</p></div>'
            '<div><p>In 55 minutes, you inspect the wrist-camera scene, watch <code>v0</code> fail and <code>v1</code> recover in Agent Lens, then distill <code>so101_leader</code> teleop demos + <code>v1</code> trajectories into <code>v2-distilled-controller</code>: <strong>100% safe in &lt;1 ms at 20 Hz</strong>.</p></div></div>'
        ),
        "notes": "Set up the crystal-clear 3-stage tension immediately: v0 is fast but blind (17% safe), v1 is smart (100% safe) but 160x too slow for 20 Hz, and v2 is both safe and <1 ms.",
    },
    {
        "key": "five-step-arc",
        "cls": "",
        "title": "Five steps from crashing picks (v0) to a 20 Hz distilled policy (v2)",
        "body": (
            '<div class="flow">'
            '<div><b>1. Scene</b><small>Wrist cam + redaction</small></div><b class="arrow">→</b>'
            '<div><b>2. Compare</b><small>v0 crash vs v1 VLM</small></div><b class="arrow">→</b>'
            '<div><b>3. Explore</b><small>X-Z paths + 50ms tick</small></div><b class="arrow">→</b>'
            '<div><b>4. Distill</b><small>Teleop + v1 → v2 (&lt;1ms)</small></div><b class="arrow">→</b>'
            '<div><b>5. Promote</b><small>3-way EvalTables + :vN</small></div>'
            '</div>'
            '<p class="sub">Companion to the full 3½-hour <code>robotics_workcell.py</code> flagship workshop — runs on any laptop CPU + Forge Inference.</p>'
        ),
        "notes": "Point out both formats: this 55m walkthrough and the full 3.5h 8-step hands-on workshop.",
    },
    {
        "key": "step1-workcell",
        "cls": "exercise",
        "title": "Step 1 · Inspect the wrist-camera view and station privacy boundary",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 1 · 8 MINUTES</p>'
            '<ol><li>Switch episodes in the interactive viewer (<code>fragile_vial</code>, <code>tote_rim_hazard</code>, <code>fixture_post_detour</code>, <code>oily_slip_recovery</code>).</li>'
            '<li>Toggle the station sanitizer overlay to see raw RGB base64 frames, CAD URIs, and signed MCAP URLs stripped before export.</li>'
            '<li>Connect your Forge project and verify isolated subprocess kinematic execution.</li></ol>'
            '<div class="done">Done when: Step 1 reports <code>Credential isolation: True</code> and links a setup trace.</div>'
        ),
        "notes": "Have participants switch between the glass vial and bin-wall corner pick in Step 1 before clicking Connect.",
    },
    {
        "key": "safety-vs-placement",
        "cls": "",
        "title": "Why endpoint-only accuracy lets broken robot policies ship",
        "body": (
            '<div class="two-col">'
            '<div><h2>Endpoint-Only Check</h2><ul>'
            '<li>Measures final <code>(x, y)</code> within <code>15 mm</code> of tray slot</li>'
            '<li>Misses diagonal lifts clipping the <code>140 mm</code> bin wall</li>'
            '<li>Misses <code>12.5 N</code> jaws cracking an <code>8.0 N</code> glass vial</li></ul></div>'
            '<div><h2>Full Workcell Safety Gate</h2><ul>'
            '<li>Checks all 40 trajectory steps against bin wall &amp; <code>180 mm</code> post</li>'
            '<li>Enforces material-specific force window <code>[min_N, max_N]</code></li>'
            '<li>Enforces real-time decision latency <code>&lt;= 50 ms</code> (<code>20 Hz</code>)</li></ul></div></div>'
        ),
        "notes": "Explain why robotics evals must score the entire physical trajectory and contact force, never just final pose.",
    },
    {
        "key": "agent-lens-spans",
        "cls": "",
        "title": "What Weave & Agent Lens record on every robot pick",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Span Layer</th><th>Recorded Evidence</th><th>Engineering Question Answered</th></tr></thead><tbody>'
            '<tr><td><code>Turn</code> root</td><td><code>workcell-recovery-planner</code> · <code>v0</code> / <code>v1</code> / <code>v2</code></td><td>Which version is safe AND fast enough for 20 Hz?</td></tr>'
            '<tr><td><code>Tool</code> spans</td><td><code>inspect_wrist_scene</code> → <code>simulate_trajectory_chunk</code> → <code>commit</code></td><td>Did the planner verify wall clearance in sim before moving?</td></tr>'
            '<tr><td>Redacted frame</td><td><code>248 B</code> 3D pose &amp; force bounds (zero raw camera blobs)</td><td>Did customer CAD or camera bytes stay inside the cell?</td></tr>'
            '</tbody></table>'
        ),
        "notes": "Show how v0, v1, and v2 emit identical Turn + Tool schemas so Forge compares all three side-by-side.",
    },
    {
        "key": "step2-observe",
        "cls": "exercise",
        "title": "Step 2 · Watch v0 crash (17% safe) and v1 VLM recover (100% safe, 8s)",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 2 · 10 MINUTES</p>'
            '<ol><li>Run the free local check on <code>my_safety_envelope_check</code> (0 tokens).</li>'
            '<li>Run both <code>v0-open-loop</code> and <code>v1-vlm-planner</code> across all 6 calibration picks.</li>'
            '<li>Compare the table: <code>v0</code> fails 5/6 picks in 0.2 ms; <code>v1</code> passes 6/6 safely via sandbox simulation in ~4–8 s.</li></ol>'
            '<div class="done">Done when: <code>v0</code> (17%) and <code>v1</code> (100%) are recorded with <code>Trace contract: clean</code>.</div>'
        ),
        "notes": "Point out the exact row-by-row contrast in Step 2's output table.",
    },
    {
        "key": "server-rollups",
        "cls": "",
        "title": "Query 1.3 KB server rollups instead of 312 KB camera bag dumps",
        "body": (
            '<div class="two-col">'
            '<div class="frame"><div class="metric">~312 KB+<small>Raw wrist RGB + 40-step bag per batch</small></div>'
            '<p class="caption">Too heavy to stream into live fleet notebooks across shifts.</p></div>'
            '<div class="frame"><div class="metric">~1.3 KB<small>Server-side span stats + failure clusters</small></div>'
            '<p class="caption">Drives custom X-Z workcell diagrams and 20 Hz budget gates cleanly.</p></div></div>'
        ),
        "notes": "Connect server-side /agents/spans/stats directly to fleet scalability.",
    },
    {
        "key": "latency-wall",
        "cls": "",
        "title": "The 3-stage robotics progression: v0 → v1 → v2",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Controller</th><th>Safe Placement</th><th>Decision Latency</th><th>20 Hz (50 ms) Verdict</th></tr></thead><tbody>'
            '<tr><td><code>v0-open-loop</code></td><td>17% (1/6)</td><td>0.2 ms</td><td>Fits loop, crashes bin &amp; glass</td></tr>'
            '<tr><td><code>v1-vlm-planner</code></td><td>100% (6/6)</td><td>~4,000–8,400 ms</td><td>Safe teacher, stalls arm ~168 ticks</td></tr>'
            '<tr><td><code>v2-distilled-controller</code></td><td>100% (6/6)</td><td>~0.6 ms (0 tokens)</td><td><strong>EDGE READY (1.2% of 1 tick)</strong></td></tr>'
            '</tbody></table>'
        ),
        "notes": "This table is the mental model of the entire workshop.",
    },
    {
        "key": "step3-explorer",
        "cls": "exercise",
        "title": "Step 3 · Inspect red v0 collisions vs amber v1 arcs in the Explorer",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 3 · 12 MINUTES</p>'
            '<ol><li>Click <strong>Query server-side span stats &amp; render Workcell Trajectory + 20 Hz Explorer</strong>.</li>'
            '<li>Left panel: inspect the 6-DOF arm, red <code>v0</code> wall/post crashes, and amber <code>v1</code> clearance arcs.</li>'
            '<li>Right panel: see <code>v0</code> at the bottom-left (unsafe) and <code>v1</code> at the top-right (safe but stalled outside 50 ms).</li></ol>'
            '<div class="done">Done when: the Workcell Explorer renders both panels and saves <code>workcell-explorer.html</code>.</div>'
        ),
        "notes": "Show how the upper-left green quadrant (100% safe AND <=50 ms) is currently empty until Step 4!",
    },
    {
        "key": "teleop-distillation",
        "cls": "",
        "title": "Distill leader-arm teleop demos + VLM teacher trajectories",
        "body": (
            '<div class="flow">'
            '<div><b>so101_leader (12)</b><small>Non-heldout teleop pool</small></div><b class="arrow">→</b>'
            '<div><b>Safety Calibration</b><small>+18 mm Z · 0.88x glass cap</small></div><b class="arrow">→</b>'
            '<div><b>v2 Edge Policy + SFT</b><small>0.6 ms CPU + JSONL export</small></div>'
            '</div>'
            '<p class="sub">Zero held-out leakage: the 6 unseen <code>heldout_shift</code> parts remain sealed until Step 5.</p>'
        ),
        "notes": "Explain how human teleop corrections + sim-verified VLM trajectories combine cleanly.",
    },
    {
        "key": "failure-clusters",
        "cls": "",
        "title": "How the two Step 4 sliders shape physical recovery behavior",
        "body": (
            '<div class="two-col">'
            '<div class="ticket"><small>CLEARANCE MARGIN (MM)</small>'
            '<p><strong>Clears 140 mm tote wall &amp; 180 mm post</strong></p>'
            '<p>Raises apex <code>lift_z</code> to <code>190–214 mm</code> and adds lateral <code>via_y</code> clearance around the center post.</p></div>'
            '<div class="ticket"><small>FRAGILE GRIP GUARD</small>'
            '<p><strong>Protects glass without dropping oily steel</strong></p>'
            '<p>Clamps glass vials gently at <code>~6.1 N</code> while maintaining <code>~11.5 N</code> + <code>-8.5 mm</code> re-seat on oily gears.</p></div></div>'
        ),
        "notes": "Connect the two interactive sliders directly to physical geometry and contact mechanics.",
    },
    {
        "key": "step4-distill",
        "cls": "exercise",
        "title": "Step 4 · Distill v2-distilled-controller into the upper-left 20 Hz zone",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 4 · 13 MINUTES</p>'
            '<ol><li>Tune clearance margin and fragile-glass damping, then click <strong>Distill 12 teleop + teacher demos</strong>.</li>'
            '<li>Watch the dashed green <code>v2</code> trajectories match safe clearance on the left diagram.</li>'
            '<li>Confirm <code>v2-distilled-controller</code> lands in the upper-left green <code>&lt;= 50 ms</code> real-time zone (<code>0.6 ms</code>).</li></ol>'
            '<div class="done">Done when: 20 Hz Station Gate reads <code>EDGE READY (20 HZ)</code>.</div>'
        ),
        "notes": "Point out the 3-dot triangle in the right chart: v0 (bottom-left) -> v1 (top-right) -> v2 (top-left winner!).",
    },
    {
        "key": "shift-release-gate",
        "cls": "",
        "title": "Three-way shift gate in Forge EvalTables + W&B Registry",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Release Check</th><th>Gate Criterion</th><th>Where Verified</th></tr></thead><tbody>'
            '<tr><td><code>zero_collision_rate</code></td><td>100% safe across 6 unseen shift parts (vs 17% on <code>v0</code>)</td><td>3-column Forge <code>EvalTables</code></td></tr>'
            '<tr><td><code>within_20hz_budget</code></td><td>100% decisions <code>&lt;= 50 ms</code> (vs 0% on <code>v1</code>)</td><td>Weave Traces &amp; EvalTables</td></tr>'
            '<tr><td><code>rollback_pointer</code></td><td>Immutable <code>:vN</code> artifact linked before <code>:edge-station</code></td><td>W&amp;B Registry &amp; Forge Report</td></tr>'
            '</tbody></table>'
        ),
        "notes": "Show why comparing all 3 versions on unseen hardware shift picks makes the promotion case airtight.",
    },
    {
        "key": "step5-release",
        "cls": "exercise",
        "title": "Step 5 · Evaluate v0 vs v1 vs v2 on unseen shift picks & promote",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 5 · 12 MINUTES</p>'
            '<ol><li>Evaluate all three controllers once on the 6 unseen <code>heldout_shift</code> episodes.</li>'
            '<li>Open the 3-column <code>EvalTables</code> view to inspect quartz cuvette, wet spool, and wedged heatsink picks.</li>'
            '<li>Verify the <code>:vN</code> W&amp;B Registry rollback pointer and shareable Forge Report.</li></ol>'
            '<div class="done">Done when: Shift gate passes and your 3-way EvalTables and Report links open cleanly.</div>'
        ),
        "notes": "Open EvalTables and the published Report live on screen.",
    },
    {
        "key": "workshop-take-home",
        "cls": "workshop-sharing",
        "title": "Take home the 55m mini lab or run the full 3½-hour flagship workshop",
        "body": share_body,
        "notes": "Point attendees to both robotics_rollout_mini.py (55m) and robotics_workcell.py (full 3.5h 8-step workshop).",
    },
]

sections = deck_cfg["sections"]
section_by_slide = {}
for sec in sections:
    per = max(1, round(sec["duration_minutes"] / max(1, len(sec["slides"]))))
    cur = sec["start_minute"]
    for idx, s_num in enumerate(sec["slides"]):
        dur = max(1, sec["start_minute"] + sec["duration_minutes"] - cur) if idx == len(sec["slides"]) - 1 else per
        section_by_slide[s_num] = {
            "section": sec["anchor"],
            "section_title": sec["title"],
            "start_minute": cur,
            "duration_minutes": dur,
        }
        cur += dur

header = "\n".join(
    [
        "---",
        "theme: default",
        "layout: default",
        f"title: {json.dumps(deck_cfg['title'])}",
        "author: Anish Shah",
        f"info: {json.dumps(entry['promise'])}",
        "clicks: 0",
        "aspectRatio: 16/9",
        "canvasWidth: 1280",
        "colorSchema: light",
        "transition: fade",
        "fonts:",
        "  sans: IBM Plex Sans",
        "  mono: IBM Plex Mono",
        "  provider: none",
        "mdc: true",
        "highlighter: shiki",
        "lineNumbers: false",
        "drawings:",
        "  enabled: false",
        f"exportFilename: {deck_cfg['file_stem']}",
        "---",
    ]
)

parts = []
slide_map_rows = []
for idx, row in enumerate(SLIDES, start=1):
    timing = section_by_slide[idx]
    block = f"# {row['title']}\n\n{row['body']}\n\n<!--\n{row['notes']}\n-->\n"
    if idx > 1:
        fm = "---\n" + (f"class: {row['cls']}\n" if row["cls"] else "") + "---\n\n"
        block = fm + block
    parts.append(block)
    slide_map_rows.append(
        {
            "number": idx,
            "key": row["key"],
            "title": row["title"],
            "kind": row["cls"] or "explanation",
            "notes": row["notes"],
            "clicks": 0,
            "technical_guide": None,
            "concept": row["key"],
            "exercise": None,
            "source": None,
            "evidence": None,
            "timing": {
                "section": timing["section"],
                "start_minute": timing["start_minute"],
                "duration_minutes": timing["duration_minutes"],
            },
            "answer": None,
        }
    )

(DECK_ROOT / "slides.md").write_text(header + "\n" + "\n".join(parts), encoding="utf-8")

notes_dir = DECK_ROOT / "notes"
notes_dir.mkdir(parents=True, exist_ok=True)
(notes_dir / "facilitator-notes.md").write_text(
    f"# {deck_cfg['title']} presenter notes\n\n"
    "Live walkthrough: 55 minutes across 15 slides, followed by 35 minutes of open Q&A.\n\n"
    + "\n\n".join(
        f"## {r['number']}. {r['title']}\n\n"
        f"{section_by_slide[r['number']]['section_title']} · {r['timing']['start_minute']}-"
        f"{r['timing']['start_minute'] + r['timing']['duration_minutes']} minutes\n\n{r['notes']}"
        for r in slide_map_rows
    )
    + "\n",
    encoding="utf-8",
)
(notes_dir / "slide-map.json").write_text(
    json.dumps(
        {
            "duration_minutes": 55,
            "qa_minutes": 35,
            "total_slides": len(SLIDES),
            "main_slides": len(SLIDES),
            "sections": sections,
            "slides": slide_map_rows,
        },
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
(notes_dir / "share-links.json").write_text(
    json.dumps(
        {
            "workshop": "robotics_rollout_mini",
            "parent_workshop": "robotics",
            "short_url": short_url,
            "destination": start_url,
            "closing_key": "workshop-take-home",
            "qr_asset": "public/images/workshop-qr.svg",
        },
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
print(f"Wrote {len(SLIDES)} mini-workshop slides to {DECK_ROOT / 'slides.md'}")
