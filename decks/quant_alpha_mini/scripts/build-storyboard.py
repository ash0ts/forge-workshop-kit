"""Generate the 15-slide Systematic Signal Autoresearch 55-minute mini workshop deck."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

DECK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = DECK_ROOT.parents[1]
STYLE_DECK = REPO_ROOT / "decks/routing"
QR_DECK = REPO_ROOT / "decks/solar"

manifest = json.loads((REPO_ROOT / "src/forge_workshop_kit/workshops.json").read_text(encoding="utf-8"))
entry = next(row for row in manifest["mini_workshops"] if row["slug"] == "quant_alpha_mini")
deck_cfg = entry["authoring"]["deck"]
share_manifest = json.loads((REPO_ROOT / "docs/share-links.json").read_text(encoding="utf-8"))
short_url = share_manifest["links"]["solar"]["short_url"]
short_label = escape(short_url.removeprefix("https://"))

shutil.copy2(STYLE_DECK / "style.css", DECK_ROOT / "style.css")
(DECK_ROOT / "components").mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO_ROOT / "decks/components/TechnicalGuide.vue", DECK_ROOT / "components/TechnicalGuide.vue")
(DECK_ROOT / "data").mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO_ROOT / "src/forge_workshop_kit/assets/visuals.json", DECK_ROOT / "data/visuals.json")
(DECK_ROOT / "public/images").mkdir(parents=True, exist_ok=True)
shutil.copy2(QR_DECK / "public/images/workshop-qr.svg", DECK_ROOT / "public/images/workshop-qr.svg")

start_url = "https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-quant-alpha.html"
deck_url = "https://ash0ts.github.io/forge-workshop-kit/mini/quant-alpha/"
guide_url = "https://ash0ts.github.io/forge-workshop-kit/packet/docs/run-quant-alpha-mini.html"

share_body = (
    '<div class="workshop-share-layout"><div class="workshop-share-instructions">'
    "<p>Reopen your saved Systematic Signal Autoresearch mini notebook or share the 90-minute session kit.</p>"
    f'<ol><li><strong>55-minute mini notebook.</strong> <a href="{start_url}">Open the mini start page</a> for <code>quant_alpha_mini.py</code> and launch commands.</li>'
    f'<li><strong>15-slide companion deck.</strong> <a href="{deck_url}">Reopen the mini deck</a> or your published Forge Report.</li>'
    f'<li><strong>Facilitator cue sheet.</strong> <a href="{guide_url}">Follow the 90-minute run guide</a> (55m live + 35m Q&amp;A).</li></ol>'
    '</div><div class="workshop-share-code">'
    f'<a href="{escape(short_url, quote=True)}" aria-label="Open workshop materials"><img src="/images/workshop-qr.svg" width="280" height="280" alt="QR code opening workshop materials"></a>'
    f'<a class="workshop-share-url" href="{escape(short_url, quote=True)}">{short_label}</a>'
    "<p>55m mini lab · Project Context · Forge Report</p></div></div>"
    '<p class="workshop-share-footer">Scan the QR code or open the mini start page to download the current Python file. Your Forge records stay in your own project.</p>'
)

SLIDES = [
    {
        "key": "opening",
        "cls": "",
        "title": "Steer parallel alpha agents without leaking a future bar.",
        "body": (
            '<div class="two-col">'
            '<div class="ticket"><small>SYSTEMATIC RESEARCH BRIEF</small>'
            '<p><strong>Goal:</strong> Rank a 32-asset basket to maximize Net IR after <code>8 bps</code> crossing costs.</p>'
            '<p><strong>Rule 1:</strong> Strip <code>_t0</code> lookahead and redact proprietary desk strings.</p>'
            '<p><strong>Rule 2:</strong> Coordinate parallel agents via one shared backlog.</p></div>'
            '<div><p>Research agents can test dozens of factor variants an hour and vibecode custom explorers over your runs.</p>'
            '<p>In 55 minutes, we take one alpha loop from causal embargo checks to a turnover-penalized student in W&amp;B Registry.</p></div></div>'
        ),
        "notes": "Set the systematic research context: prevent lookahead leaks, keep proprietary desk expressions out of telemetry, and coordinate parallel agents through one shared backlog.",
    },
    {
        "key": "agent-loop",
        "cls": "",
        "title": "Five steps from embargoed features to a verified out-of-sample student",
        "body": (
            '<div class="flow">'
            '<div><b>1. Isolate</b><small>Desk redaction + quota</small></div><b class="arrow">-&gt;</b>'
            '<div><b>2. Embargo &amp; Fleet</b><small>Project Context backlog</small></div><b class="arrow">-&gt;</b>'
            '<div><b>3. Compass</b><small>Server-side rollups</small></div><b class="arrow">-&gt;</b>'
            '<div><b>4. Shrink</b><small>Turnover Ridge student</small></div><b class="arrow">-&gt;</b>'
            '<div><b>5. Registry</b><small>Sealed stress OOS</small></div>'
            '</div>'
            '<p class="sub">Every step runs in <code>quant_alpha_mini.py</code> and records reproducible evidence in your Forge project.</p>'
        ),
        "notes": "Walk left to right across the 55-minute arc before attendees run Step 1.",
    },
    {
        "key": "step1-hygiene",
        "cls": "exercise",
        "title": "Step 1 · Connect your Forge project and enforce desk-boundary hygiene",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 1 · 8 MINUTES</p>'
            '<ol><li>Enter your writable <code>entity/project</code> and review the 24 walk-forward basket windows across 4 volatility regimes.</li>'
            '<li>Verify <code>sanitize_telemetry_value</code> scrubs <code>proprietary_alpha_expr</code> before spans leave the laptop.</li>'
            '<li>Confirm Dedicated-safe endpoint resolution and your workspace byte quota.</li></ol>'
            '<div class="done">Done when: Step 1 reports <code>[REDACTED_SENSITIVE_FIELD]</code> on the preview payload and saves access.</div>'
        ),
        "notes": "Prompt attendees to run Step 1 in Marimo. Point out the optional Evaluation Studio checkbox for CES-enabled orgs.",
    },
    {
        "key": "lookahead-trap",
        "cls": "",
        "title": "Why naive research agents hallucinate 3.0+ Sharpe ratios",
        "body": (
            '<div class="two-col">'
            '<div><h2>The Mis-Indexed Backtest Trap</h2><ul>'
            '<li><code>close_to_close_t0</code> aligns same-bar close before the execution cutoff</li>'
            '<li><code>v0-leaked-naive</code> posts <code>+3.4+</code> dev IR in-sample</li>'
            '<li>Collapses to <code>-8.99</code> Net IR (<code>-22.2 bps/bar</code>) once live lag applies</li></ul></div>'
            '<div><h2>The Causal Embargo Gate</h2><ul>'
            '<li>Strip every <code>_t0</code>, <code>forward</code>, and <code>future</code> column</li>'
            '<li>Require <code>embargo_bars &gt;= 1</code> between train and validation slices</li>'
            '<li>Record the rejected leak in <code>PROJECT_CONTEXT.md</code> once</li></ul></div></div>'
        ),
        "notes": "Contrast mis-indexed t0 backtests against a strict 1-bar causal embargo.",
    },
    {
        "key": "project-context-backlog",
        "cls": "",
        "title": "Shared Project Context stops parallel agents from repeating dead ends",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Agent Worker</th><th>Proposed Hypothesis</th><th>Project Context Decision</th></tr></thead><tbody>'
            '<tr><td><code>fleet-scout-0</code> (Codex)</td><td>Unlagged <code>close_to_close_t0</code> screen</td><td>Tested once -&gt; marked <code>Rejected</code> (collapsed out-of-sample)</td></tr>'
            '<tr><td><code>fleet-worker-a</code> (Claude)</td><td>3-layer nonlinear momentum + imbalance</td><td><code>Ready</code> -&gt; runs at <code>36x</code> compute</td></tr>'
            '<tr><td><code>aria-sweeper</code> (ARIA)</td><td>Re-test unlagged <code>t0</code> close return screen</td><td>Blocked (<code>duplicate_rejected</code>) citing <code>v0-leaked-naive</code></td></tr>'
            '</tbody></table>'
        ),
        "notes": "Highlight optimistic revision checks and automatic duplicate-ablation blocking across ARIA and coding agents.",
    },
    {
        "key": "step2-embargo-fleet",
        "cls": "exercise",
        "title": "Step 2 · Check your embargo gate and run the parallel Frontier Fleet",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 2 · 12 MINUTES</p>'
            '<ol><li>Run the free local check on <code>select_causal_features</code> to confirm zero lookahead columns and <code>embargo_bars &gt;= 1</code>.</li>'
            '<li>Execute the parallel Frontier Fleet and write <code>project-context.json</code> + <code>PROJECT_CONTEXT.md</code>.</li>'
            '<li>Verify <code>aria-sweeper</code>\'s duplicate lookahead retry is blocked and <code>Agent Lens span contract</code> reads <code>clean</code>.</li></ol>'
            '<div class="done">Done when: Step 2 shows <code>duplicate_rejected</code> on the repeated <code>t0</code> ablation and a <code>clean</code> trace contract.</div>'
        ),
        "notes": "Have attendees run the free local embargo check first, then run the Frontier Fleet.",
    },
    {
        "key": "server-rollups",
        "cls": "",
        "title": "Vibecoded explorers belong on server-side rollups, not raw tick dumps",
        "body": (
            '<div class="two-col">'
            '<div><h2>Client-Side Raw Pull</h2><ul>'
            '<li>Fetches <code>314,880 B</code> of bar-by-instrument matrices</li>'
            '<li>Slows down every agent-generated HTML or React refresh</li>'
            '<li>Hits org query and ingestion limits at fleet scale</li></ul></div>'
            '<div><h2>Server-Side Summary Rollup</h2><ul>'
            '<li>Fetches <code>1,867 B</code> (<code>168.7x</code> smaller) from summary endpoints</li>'
            '<li>Renders standalone <code>quant-regime-compass.html</code> instantly</li>'
            '<li>Works identically from Marimo, Claude Code, or Codex</li></ul></div></div>'
        ),
        "notes": "Keep aggregation next to the data when coding agents generate custom HTML/React research GUIs.",
    },
    {
        "key": "turnover-drag",
        "cls": "",
        "title": "Gross alpha hides turnover drag during liquidity squeezes",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Candidate</th><th>Compute</th><th>Gross IR</th><th>Turnover</th><th>Liq Squeeze Net</th><th>Net IR</th></tr></thead><tbody>'
            '<tr><td><code>v0-leaked-naive</code></td><td><code>1.0x</code></td><td><code>-2.73</code></td><td><code>1.48</code></td><td><code>-21.5 bps</code></td><td><code>-8.99</code></td></tr>'
            '<tr><td><code>Fleet A · Unpenalized</code></td><td><code>36.0x</code></td><td><code>+3.63</code></td><td><code>1.41</code></td><td><code>-4.1 bps</code></td><td><code>-2.69</code></td></tr>'
            '<tr><td><code>Fleet B · Vol-Linear</code></td><td><code>2.4x</code></td><td><code>+4.90</code></td><td><code>1.22</code></td><td><code>+1.2 bps</code></td><td><code>+1.45</code></td></tr>'
            '</tbody></table>'
        ),
        "notes": "Show why Compute Compass matters: Fleet A burns 36x compute for +3.63 Gross IR, yet loses money net of crossing costs when spreads widen.",
    },
    {
        "key": "step3-compass",
        "cls": "exercise",
        "title": "Step 3 · Render the Server-Side Regime & Compute Compass explorer",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 3 · 10 MINUTES</p>'
            '<ol><li>Click <strong>Query server-side rollups &amp; render Regime + Compute Compass explorer</strong>.</li>'
            '<li>Inspect why <code>Fleet A</code> is flagged <code>UNDERPERFORMING COMPUTE</code> despite positive <code>calm_carry</code> returns.</li>'
            '<li>Verify the standalone <code>quant-regime-compass.html</code> file saved to your workspace directory.</li></ol>'
            '<div class="done">Done when: The interactive SVG Compute Compass and 4-regime Net PnL matrix render cleanly.</div>'
        ),
        "notes": "Run Step 3 and walk through the 4 volatility columns: calm_carry, rate_shock, vol_spike, and liquidity_squeeze.",
    },
    {
        "key": "inventory-anchor",
        "cls": "",
        "title": "Anchor toward existing inventory when spreads widen",
        "body": (
            '<div class="two-col">'
            '<div><h2>Why Fleet A Bleeds Net PnL</h2><ul>'
            '<li>Trades full size even when <code>spread_bps_lag1</code> triples</li>'
            '<li>Flips portfolio sign bar-over-bar (<code>1.41</code> turnover)</li>'
            '<li>Pays half-spread + slippage twice on transient noise</li></ul></div>'
            '<div><h2>Turnover-Penalized Ridge Student</h2><ul>'
            '<li>L2 shrinkage on 12 embargoed calibration windows</li>'
            '<li>Scales down predictions as <code>spread_bps_lag1</code> widens</li>'
            '<li>Blends toward <code>prev_weight</code> inventory at <code>0</code> LLM tokens</li></ul></div></div>'
        ),
        "notes": "Explain the mathematical fix before Step 4: combine vol-scaled imbalance + carry with spread damping and prev_weight anchoring.",
    },
    {
        "key": "partition-hygiene",
        "cls": "",
        "title": "Strict partition hygiene keeps the 6 stress windows sealed",
        "body": (
            '<div class="flow">'
            '<div><b>6 Dev Windows</b><small>Leak &amp; rule checks</small></div><b class="arrow">-&gt;</b>'
            '<div><b>1-Bar Embargo</b><small>Zero overlap</small></div><b class="arrow">-&gt;</b>'
            '<div><b>12 Calibration</b><small>Fit Ridge + anchor</small></div><b class="arrow">-&gt;</b>'
            '<div><b>6 Sealed OOS</b><small>Unseal once in Step 5</small></div>'
            '</div>'
            '<p class="sub">Tuning <code>turnover_anchor</code> or <code>l2_alpha</code> touches only the 12 calibration windows.</p>'
        ),
        "notes": "Emphasize walk-forward discipline: parameter sliders in Step 4 never peek at the 6 held-out windows.",
    },
    {
        "key": "step4-distill",
        "cls": "exercise",
        "title": "Step 4 · Fit v2-embargoed-net-ridge and update Project Context",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 4 · 13 MINUTES</p>'
            '<ol><li>Adjust <code>turnover_anchor</code> and <code>l2_alpha</code> on the 12 embargoed calibration windows.</li>'
            '<li>Fit <code>v2-embargoed-net-ridge</code> (<code>0.2x</code> compute, <code>0</code> runtime LLM tokens) and refresh Compute Compass.</li>'
            '<li>Confirm <code>PROJECT_CONTEXT.md</code> promotes <code>v2-embargoed-net-ridge</code> as current champion.</li></ol>'
            '<div class="done">Done when: <code>v2-embargoed-net-ridge</code> lands as <code>PARETO LEADER</code> with positive Net PnL in <code>liquidity_squeeze</code>.</div>'
        ),
        "notes": "Have attendees click Step 4 and inspect the refreshed Compute Compass dot in the upper-left Pareto corner.",
    },
    {
        "key": "registry-gates",
        "cls": "",
        "title": "Three release gates before promoting a signal to W&B Registry",
        "body": (
            '<table class="clean-table small-table"><thead><tr><th>Release Gate</th><th>Criterion on 6 Sealed OOS Windows</th><th>Measured v2 Result</th></tr></thead><tbody>'
            '<tr><td><code>positive_oos_net_ir</code></td><td>Out-of-sample Net IR <code>&gt; 1.0</code> after spread + slippage</td><td><code>+3.34</code> Net IR (<code>+6.48 bps/bar</code>)</td></tr>'
            '<tr><td><code>beats_unpenalized_fleet</code></td><td>Exceeds <code>v1-unpenalized-fleet-a</code> mean net return</td><td><code>+6.48</code> vs. <code>-6.48 bps/bar</code></td></tr>'
            '<tr><td><code>positive_liquidity_squeeze</code></td><td>Net positive during <code>liquidity_squeeze</code> stress bars</td><td><code>+5.15 bps/bar</code> (<code>0.69</code> turnover)</td></tr>'
            '</tbody></table>'
        ),
        "notes": "Review the 3 deterministic release gates before unsealing the 6 OOS windows in Step 5.",
    },
    {
        "key": "step5-final",
        "cls": "exercise",
        "title": "Step 5 · Unseal OOS stress windows, publish EvalTables & promote to Registry",
        "body": (
            '<p class="kicker">NOTEBOOK STEP 5 · 12 MINUTES</p>'
            '<ol><li>Evaluate frozen <code>v0</code>, <code>v1</code>, and <code>v2</code> once on the 6 sealed out-of-sample stress windows.</li>'
            '<li>Publish your comparison to Weave <code>EvalTables</code> (plus CoreWeave Evaluation Studio if enabled).</li>'
            '<li>Log the verified <code>:vN</code> student artifact and publish your Forge Report.</li></ol>'
            '<div class="done">Done when: All 3 OOS gates pass and your Forge Report + EvalTables links open cleanly.</div>'
        ),
        "notes": "Click Step 5 and open the generated EvalTables comparison and Forge Report.",
    },
    {
        "key": "workshop-take-home",
        "cls": "workshop-sharing",
        "title": "Bring the autoresearch loop into your own repo",
        "body": share_body,
        "notes": "Leave visible during the 35-minute Q&A while helping attendees wire PROJECT_CONTEXT.md and skills/forge-agent-loop into their own repos.",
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

header = "\n".join([
    "---",
    "theme: default",
    "layout: default",
    f"title: {deck_cfg['title']}",
    "author: Anish Shah",
    f"info: {entry['promise']}",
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
])

parts = []
slide_map_rows = []
for idx, row in enumerate(SLIDES, start=1):
    timing = section_by_slide[idx]
    block = f"# {row['title']}\n\n{row['body']}\n\n<!--\n{row['notes']}\n-->\n"
    if idx > 1:
        fm = "---\n" + (f"class: {row['cls']}\n" if row["cls"] else "") + "---\n\n"
        block = fm + block
    parts.append(block)
    slide_map_rows.append({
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
    })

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
            "workshop": "quant_alpha_mini",
            "parent_workshop": "solar",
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
