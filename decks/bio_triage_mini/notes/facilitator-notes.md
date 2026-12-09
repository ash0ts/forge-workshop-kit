# Bio-ML lead-series triage · 55-minute mini workshop presenter notes

Live walkthrough: 55 minutes across 15 slides, followed by 35 minutes of open Q&A.

## 1. Screen 24 CNS lead candidates without leaking a single scaffold.

Step 1 · Sandbox & Redaction · 0–3 minutes

Set the regulated Bio-ML context: proprietary structures cannot leak into spans, raw assay dumps cannot blow ingestion quotas, and toxic ClinTox compounds cannot advance.

## 2. Five steps from sandboxed screening to a zero-token student

Step 1 · Sandbox & Redaction · 3–6 minutes

Walk left to right across the 55-minute arc before attendees run Step 1.

## 3. Step 1 · Enforce redaction and trace byte budgets at the boundary

Step 1 · Sandbox & Redaction · 6–8 minutes

Prompt attendees to click Step 1 in Marimo. Highlight Dedicated-safe endpoint resolution and proactive span byte budgets.

## 4. Machine-readable skills keep coding-agent instrumentation consistent

Step 2 · Safety Rule & Trace Check · 8–11 minutes

Explain why repo-resident skills matter: coding agents follow machine-readable contracts rather than prose slide decks.

## 5. Three span invariants that unlock Agent Lens rollups

Step 2 · Safety Rule & Trace Check · 11–14 minutes

Point out the exact 3 rules enforced by traces.py and verified by W&B MCP.

## 6. Step 2 · Check ClinTox safety rules and trace v1-frontier-cot

Step 2 · Safety Rule & Trace Check · 14–18 minutes

Have attendees run the free ClinTox rule check first, then click Run v1-frontier-cot (~35 seconds).

## 7. Custom explorers should query server rollups, not raw trace dumps

Step 3 · Server-Side Compute Compass · 18–22 minutes

Contrast client-side trace scanning against server-side aggregations (>150x wire reduction).

## 8. Compute Compass: plot clinical safety and accuracy against tokens

Step 3 · Server-Side Compute Compass · 22–26 minutes

Introduce Compute Compass: make underperforming token/compute spend visible immediately.

## 9. Step 3 · Render the Server-Side Compute Compass explorer

Step 3 · Server-Side Compute Compass · 26–30 minutes

Click Step 3 (instant server rollup). Walk through the 3 Insights clusters at the bottom of the widget.

## 10. What Insights and ARIA reveal about frontier triage mistakes

Step 4 · Teacher-to-Student Distillation · 30–34 minutes

Connect observability directly to action: Insights clusters tell us exactly how to weight student distillation.

## 11. Close the loop: Teacher rationales + safety weights → fast student

Step 4 · Teacher-to-Student Distillation · 34–38 minutes

Emphasize split hygiene: distillation uses the 12-compound distill_pool, keeping the 6 held-out compounds sealed.

## 12. Step 4 · Distill v2-distilled-student and refresh Compute Compass

Step 4 · Teacher-to-Student Distillation · 38–43 minutes

Click Step 4 (~20 seconds). Point out how v2-distilled-student lands at 100% ClinTox safety and 0 tokens.

## 13. Gate W&B Registry promotion on sealed held-out EvalTables

Step 5 · Held-Out & Registry · 43–47 minutes

Review the 3 automated release checks before unsealing the 6 held-out compounds in Step 5.

## 14. Step 5 · Evaluate held-out leads, promote to Registry & publish Report

Step 5 · Held-Out & Registry · 47–51 minutes

Click Step 5 (~35 seconds). Open the generated Forge Report and EvalTables links.

## 15. Take the coding-agent loop back to your own repository

Step 5 · Held-Out & Registry · 51–55 minutes

Leave visible during the 35-minute Q&A while helping attendees drop skills/forge-agent-loop/SKILL.md into their repos.
