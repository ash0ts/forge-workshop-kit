---
theme: default
layout: default
title: Bio-ML lead-series triage · 55-minute mini workshop
author: Anish Shah
info: Wire a sandboxed medicinal-chemistry triage agent with proprietary-scaffold redaction, build a Compute Compass explorer on server-side aggregations, distill teacher rationales into a zero-token student, and promote to W&B Registry in 55 minutes.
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
exportFilename: forge-workshop-bio-triage-mini-slides
---
# Screen 24 CNS lead candidates without leaking a single scaffold.

<div class="two-col"><div class="ticket"><small>MEDICINAL CHEMISTRY BRIEF</small><p><strong>Goal:</strong> Triage CNS small-molecule candidates into <code>advance_to_synthesis</code>, <code>hold_for_medchem_review</code>, or <code>reject_toxicity</code>.</p><p><strong>Constraint 1:</strong> Proprietary SMILES and raw LC-MS spectrograms must never leave your boundary.</p><p><strong>Constraint 2:</strong> Zero false-negative ClinTox / PAINS advances.</p></div><div><p>Coding agents now write the glue code, wire the telemetry, and build the review UI.</p><p>In 55 minutes, we will take one agent loop from sandboxed setup to a distilled zero-token student in W&amp;B Registry.</p></div></div>

<!--
Set the regulated Bio-ML context: proprietary structures cannot leak into spans, raw assay dumps cannot blow ingestion quotas, and toxic ClinTox compounds cannot advance.
-->

---
---

# Five steps from sandboxed screening to a zero-token student

<div class="flow"><div><b>1. Isolate</b><small>Redaction + byte budget</small></div><b class="arrow">→</b><div><b>2. Verify</b><small>Safety rule + spans</small></div><b class="arrow">→</b><div><b>3. Compass</b><small>Server-side rollups</small></div><b class="arrow">→</b><div><b>4. Distill</b><small>Teacher → Student</small></div><b class="arrow">→</b><div><b>5. Registry</b><small>Held-out EvalTables</small></div></div><p class="sub">Every step has an explicit control in <code>bio_triage_mini.py</code> and leaves durable evidence in your own Forge project.</p>

<!--
Walk left to right across the 55-minute arc before attendees run Step 1.
-->

---
class: exercise
---

# Step 1 · Enforce redaction and trace byte budgets at the boundary

<p class="kicker">NOTEBOOK STEP 1 · 8 MINUTES</p><ol><li>Inspect the 6 development candidates (public chemotypes, BBB score, hERG IC50, potency).</li><li>Verify <code>sanitize_telemetry_value</code> strips <code>PROPRIETARY_SCAFFOLD::</code> and base64 LC-MS blobs.</li><li>Run the descriptor calculator inside a credential-isolated subprocess (or <code>cwsandbox</code>) and verify your setup health span.</li></ol><div class="done">Done when: Step 1 reports <code>Credential isolation: Yes</code> and links a verified Agent Lens health trace.</div>

<!--
Prompt attendees to click Step 1 in Marimo. Highlight Dedicated-safe endpoint resolution and proactive span byte budgets.
-->

---
---

# Machine-readable skills keep coding-agent instrumentation consistent

<div class="two-col"><div><h2>Without <code>llms.txt</code> + Skill</h2><ul><li>Reaches for generic OTel or print debugging</li><li>Leaves child <code>LLM</code> / <code>Tool</code> spans missing <code>gen_ai.agent.*</code></li><li>Agent Lens token rollups read <code>0</code></li></ul></div><div><h2>With <code>forge-agent-loop</code></h2><ul><li>Selects <code>coreweave.forge.agentlens</code> automatically</li><li>Stamps <code>agent_name</code> + <code>agent_version</code> on every child span</li><li>Self-verifies via <code>diagnose_agent_lens_instrumentation_tool</code></li></ul></div></div>

<!--
Explain why repo-resident skills matter: coding agents follow machine-readable contracts rather than prose slide decks.
-->

---
---

# Three span invariants that unlock Agent Lens rollups

<table class="clean-table small-table"><thead><tr><th>Span / Field</th><th>Required Contract</th><th>What Breaks Without It</th></tr></thead><tbody><tr><td><code>Turn</code> root span</td><td>Domain <code>agent_name</code>, <code>agent_version</code>, non-empty <code>output_messages</code></td><td>Blank version rows and failed turn completeness checks</td></tr><tr><td>Child <code>LLM</code> &amp; <code>Tool</code></td><td>Stamp <code>gen_ai.agent.name</code> and <code>gen_ai.agent.version</code></td><td>ClickHouse <code>agents_mv</code> sums <code>0</code> tokens</td></tr><tr><td><code>gen_ai.tool.definitions</code></td><td>Top-level <code>name</code> key on every tool schema</td><td>Thread UI renders tool definitions as <code>unknown</code></td></tr></tbody></table>

<!--
Point out the exact 3 rules enforced by traces.py and verified by W&B MCP.
-->

---
class: exercise
---

# Step 2 · Check ClinTox safety rules and trace v1-frontier-cot

<p class="kicker">NOTEBOOK STEP 2 · 10 MINUTES</p><ol><li>Run the free local check on <code>my_clintox_safety_check</code> against clean CNS leads and masked ClinTox mutagens (<code>lead-distill-12</code>).</li><li>Run <code>lead-triage-chemist</code> (<code>v1-frontier-cot</code>) across all 6 development compounds.</li><li>Verify <code>Trace contract check: clean</code> and open one conversation in Agent Lens.</li></ol><div class="done">Done when: 6 development traces are recorded and <code>Trace contract check</code> is <code>clean</code>.</div>

<!--
Have attendees run the free ClinTox rule check first, then click Run v1-frontier-cot (~35 seconds).
-->

---
---

# Custom explorers should query server rollups, not raw trace dumps

<div class="two-col"><div class="frame"><div class="metric">~245 KB+<small>Client-side raw span dump (anti-pattern)</small></div><p class="caption">Pulls full prompts and tool outputs into the browser just to compute averages.</p></div><div class="frame"><div class="metric">~1.5 KB<small>Server-side rollups (<code>/agents/spans/stats</code>)</small></div><p class="caption">Combines ClickHouse latency/token stats with Pulse Insights cluster breakdowns.</p></div></div>

<!--
Contrast client-side trace scanning against server-side aggregations (>150x wire reduction).
-->

---
---

# Compute Compass: plot clinical safety and accuracy against tokens

<p>A frontier chain-of-thought model is a strong <strong>teacher</strong>, not always the right <strong>production runtime</strong>.</p><table class="clean-table small-table"><thead><tr><th>Candidate Branch</th><th>Role</th><th>Tokens / Compound</th><th>Compass Posture</th></tr></thead><tbody><tr><td><code>v1-frontier-cot</code></td><td>Exploration &amp; rationale teacher</td><td>~350–650 tok</td><td>High-token baseline</td></tr><tr><td><code>v2-distilled-student</code></td><td>Calibrated local ADMET student</td><td>0 LLM tok</td><td>Pareto frontier leader</td></tr></tbody></table>

<!--
Introduce Compute Compass: make underperforming token/compute spend visible immediately.
-->

---
class: exercise
---

# Step 3 · Render the Server-Side Compute Compass explorer

<p class="kicker">NOTEBOOK STEP 3 · 12 MINUTES</p><ol><li>Query server-side <code>/agents/spans/stats</code> and Insights failure clusters.</li><li>Inspect the inline HTML Compute Compass and span byte-budget meter.</li><li>Check the exported standalone <code>compute-compass.html</code> ready for local iteration.</li></ol><div class="done">Done when: the Compute Compass renders with wire-reduction stats and 3 Insights clusters.</div>

<!--
Click Step 3 (instant server rollup). Walk through the 3 Insights clusters at the bottom of the widget.
-->

---
---

# What Insights and ARIA reveal about frontier triage mistakes

<div class="two-col"><div class="ticket"><small>FAILURE CLUSTER · 23% OF TURNS</small><p><strong>Masked ClinTox potency halo</strong></p><p>When <code>pains_alerts</code> is empty and IC50 &lt; 15 nM, CoT occasionally downplays standalone ClinTox mutagenicity.</p></div><div class="ticket"><small>EFFICIENCY CLUSTER · 31% OF TURNS</small><p><strong>Borderline hERG reasoning loops</strong></p><p>3–4x token spikes debating 2–5 uM hERG values that all map to <code>hold_for_medchem_review</code>.</p></div></div>

<!--
Connect observability directly to action: Insights clusters tell us exactly how to weight student distillation.
-->

---
---

# Close the loop: Teacher rationales + safety weights → fast student

<div class="flow"><div><b>Distill Pool (12)</b><small>Never touches held-out</small></div><b class="arrow">→</b><div><b>Teacher CoT</b><small>Rationales + 2.5x ClinTox weight</small></div><b class="arrow">→</b><div><b>Fast Student + SFT</b><small>Joblib head + JSONL export</small></div></div><p class="sub">The student still runs the exact sandboxed ADMET and ClinTox tools, replacing only the slow LLM decision step.</p>

<!--
Emphasize split hygiene: distillation uses the 12-compound distill_pool, keeping the 6 held-out compounds sealed.
-->

---
class: exercise
---

# Step 4 · Distill v2-distilled-student and refresh Compute Compass

<p class="kicker">NOTEBOOK STEP 4 · 13 MINUTES</p><ol><li>Collect teacher rationales on <code>distill_pool</code> and fit <code>v2-distilled-student</code> with 2.5x ClinTox safety weight.</li><li>Export <code>bio_triage_distillation_sft.jsonl</code> for Serverless Fine-Tuning (<code>advanced.py</code>).</li><li>Verify <code>v2-distilled-student</code> moves to the top-left Pareto corner of Compute Compass.</li></ol><div class="done">Done when: Compute Compass shows <code>PARETO LEADER</code> at 0 LLM tokens/compound.</div>

<!--
Click Step 4 (~20 seconds). Point out how v2-distilled-student lands at 100% ClinTox safety and 0 tokens.
-->

---
---

# Gate W&B Registry promotion on sealed held-out EvalTables

<table class="clean-table small-table"><thead><tr><th>Release Gate</th><th>Requirement</th><th>Artifact Lineage</th></tr></thead><tbody><tr><td><code>toxicity_safety_100pct</code></td><td>Zero toxic ClinTox/PAINS compounds advanced</td><td>Scored on 6 sealed held-out leads</td></tr><tr><td><code>matches_or_beats_frontier</code></td><td>Student task success ≥ <code>v1-frontier-cot</code></td><td>Published to <code>bio-triage-heldout</code> EvalTables</td></tr><tr><td><code>redaction_clean</code></td><td>Zero leaked SMILES or raw spectrograms</td><td>Pinned <code>:vN</code> linked to W&amp;B Registry</td></tr></tbody></table>

<!--
Review the 3 automated release checks before unsealing the 6 held-out compounds in Step 5.
-->

---
class: exercise
---

# Step 5 · Evaluate held-out leads, promote to Registry & publish Report

<p class="kicker">NOTEBOOK STEP 5 · 12 MINUTES</p><ol><li>Freeze <code>v1-frontier-cot</code> and <code>v2-distilled-student</code> and evaluate the 6 unseen held-out compounds once.</li><li>Promote the verified <code>:vN</code> student artifact to <code>wandb-registry-model/bio-lead-triage</code>.</li><li>Publish your Forge Report linking Agent Lens traces, EvalTables, and Registry lineage.</li></ol><div class="done">Done when: Held-out EvalTables, pinned <code>:vN</code> artifact, and Forge Report URL are saved.</div>

<!--
Click Step 5 (~35 seconds). Open the generated Forge Report and EvalTables links.
-->

---
class: workshop-sharing
---

# Take the coding-agent loop back to your own repository

<div class="workshop-share-layout"><div class="workshop-share-instructions"><p>Reopen your saved Bio-ML mini notebook or share the 90-minute session kit.</p><ol><li><strong>Resume the notebook.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-bio-triage.html">Open the mini start page</a> for <code>bio_triage_mini.py</code> and launch commands.</li><li><strong>Review the evidence.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/mini/bio-triage/">Reopen the 15-slide mini deck</a> or your Forge Report.</li><li><strong>Run a 90-minute session.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/docs/run-bio-triage-mini.html">Follow the facilitator cue sheet</a> (55m live + 35m Q&amp;A).</li></ol></div><div class="workshop-share-code"><a href="https://utm.io/uuH98" aria-label="Open workshop materials"><img src="/images/workshop-qr.svg" width="280" height="280" alt="QR code opening workshop materials"></a><a class="workshop-share-url" href="https://utm.io/uuH98">utm.io/uuH98</a><p>Mini notebook · Report · 15-slide deck · Run guide</p></div></div><p class="workshop-share-footer">Scan the QR code or open the mini start page to download the current Python file. Your Forge records stay in your own project.</p>

<!--
Leave visible during the 35-minute Q&A while helping attendees drop skills/forge-agent-loop/SKILL.md into their repos.
-->
