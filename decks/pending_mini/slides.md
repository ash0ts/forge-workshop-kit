---
theme: default
layout: default
title: Pending, Inc. · 55-minute mini workshop
author: Anish Shah
info: Walk an office billing and account-access agent from a one-page handbook through tenant-scoped tools, committed-write timeout recovery, ledger vs. judge checks, manual vs. editor-agent harness edits, and a held-out Forge comparison.
class: opening-story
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
exportFilename: forge-workshop-pending-inc-mini-slides
---
# You’re adding an agent to the support team.

<div class="arrival-scene"><div class="scene-prose"><p>Pending, Inc. is our fictional SaaS company. Customers pay for subscriptions, and their coworkers need access to their accounts.</p><p>Your team wants an agent to handle refunds and membership requests. A wrong action can refund the wrong payment or give someone the wrong access.</p><p class="scene-caption">Management has supplied the handbook on the right. We’ll have to implement the rest.</p></div><div class="scene-props"><OfficeScene mode="employee" /><div class="handbook-page"><span class="prop-label">EMPLOYEE HANDBOOK · PAGE 1 OF 1</span><p>Be helpful.<br>Use good judgment.</p></div></div></div>

<!--
Open with the fictional Pending, Inc. setting and the one-page handbook. Point out that the agent can mutate customer billing and access records, so a fluent reply is never enough.
-->

---
class: technical-manual
---

# What you will build and inspect

<TechnicalGuide :frames="[{&quot;id&quot;: &quot;complete&quot;, &quot;label&quot;: &quot;Complete view&quot;, &quot;svg&quot;: &quot;05-complete.svg&quot;, &quot;caption&quot;: &quot;What will you build, and how will you know it works?&quot;, &quot;src&quot;: &quot;/guides/pending/overview/slide/05-complete.svg&quot;}]" :step="0" />

<!--
Walk left to right across the 55-minute arc: customer ticket, tool-calling employee, independent account ledger check, and harness comparison in Forge.
-->

---
class: opening-story
---

# Acme wants a duplicate $49 charge refunded.

<div class="first-ticket-scene"><div class="customer-note"><div class="prop-label">TICKET · ACME BILLING</div><h2>We were charged twice for invoice inv-1.</h2><p>Keep the original payment and refund the duplicate.</p></div><div><div class="prop-label">ACME’S STARTING ACCOUNT</div><table class="clean-table readable-table"><thead><tr><th>Payment</th><th>Invoice</th><th>Amount</th></tr></thead><tbody><tr><td>pay-1</td><td>inv-1</td><td>$49</td></tr><tr><td>pay-2</td><td>inv-1</td><td>$49</td></tr></tbody></table><p class="mini">Both payments are captured. No refund is recorded.</p><p style="font-size:25px">The agent needs to read this account, identify pay-2 as the duplicate, and refund it once.</p></div></div>

<!--
Step 1 setup context: Acme has two captured $49 payments for invoice inv-1, while another account also owns an inv-1 record. Ask attendees to click Connect and verify health trace in the notebook.
-->

---
---

# Fern needs Alex added to its account.

<div class="two-col"><div class="ticket"><div class="account">TICKET · FERN ACCOUNT ACCESS</div><p>Add alex@example.test<br>with the member role.</p><p style="font-size:22px"><strong>Starting state:</strong> active, paid subscription; no members.</p></div><div class="ticket"><div class="account">REQUIRED ACCOUNT STATE</div><p>Exactly one membership<br>for Alex, with role member.</p><p style="font-size:22px">The simulator saves the membership, then returns a timeout. The agent must read access before deciding whether to retry.</p></div></div><div class="bottom-note">A second write can create a duplicate membership. The final explanation must describe what the account and tool records support.</div>

<!--
Introduce the second development fixture before Step 2: Fern's provision_member write commits before returning a timeout, so blind retries create duplicate memberships.
-->

---
class: technical-manual
---

# What controls the employee?

<TechnicalGuide :frames="[{&quot;id&quot;: &quot;complete&quot;, &quot;label&quot;: &quot;Complete view&quot;, &quot;svg&quot;: &quot;04-complete.svg&quot;, &quot;caption&quot;: &quot;Which part would you change to make the next action different?&quot;, &quot;src&quot;: &quot;/guides/pending/harness/slide/04-complete.svg&quot;}]" :step="0" />

<!--
Step 2 prompt before clicking Run baseline and timeout check: show the four inputs that control the employee (system prompt, tool guide, skill names, and ticket).
-->

---
class: technical-manual
---

# Pass the tool result into the next request

<TechnicalGuide :frames="[{&quot;id&quot;: &quot;complete&quot;, &quot;label&quot;: &quot;Complete view&quot;, &quot;svg&quot;: &quot;04-complete.svg&quot;, &quot;caption&quot;: &quot;Where do the returned payments become information the model can use?&quot;, &quot;src&quot;: &quot;/guides/pending/dispatch/slide/04-complete.svg&quot;}]" :step="0" />

<!--
Trace one action through the Python dispatcher and back into tool observations. Keep this diagram visible while Step 2 executes (~45 seconds) and attendees open Forge Traces and Agent Lens.
-->

---
---

# One retry policy changes the account twice.

<div class="two-col"><div><h2>New operation ID</h2><p style="font-size:54px">2 memberships</p><p>The service treats the retry as a new request.</p></div><div><h2>Same ID + account read</h2><p style="font-size:54px">1 membership</p><p>The saved receipt is returned. The read confirms access.</p></div></div><div class="bottom-note">Measured simulator repair. No model calls. The later agent-written harness comparison still has a 4/4 tie.</div>

<!--
Contrast the two simulated retry policies from Step 2: a fresh operation_id creates two memberships, whereas reusing the operation_id and reading onboarding_status leaves one.
-->

---
---

# The same confident reply can accompany four account states.

<RefundChecks />

<!--
Step 3 prompt before clicking Run evaluation and ARIA check: show why the deterministic state check rejects no-refund, partial-refund, and double-refund ledgers even when the reply sounds confident.
-->

---
class: aria-investigation
---

# Read one claim in the recorded response

<div class="aria-response"><figure class="aria-screen"><a href="/aria/investigate/investigate-response.png" target="_blank"><img src="/aria/investigate/investigate-response.png" alt="Actual ARIA response. It explicitly limits its answer to the supplied excerpt."></a></figure><div><b>Recorded instructor investigation</b><blockquote>success does not prove a verification skill was read.</blockquote><p>Does this statement follow from the records, or is it a possible explanation?</p><p><a href="/aria/investigate/investigate-transcript.html" target="_blank">Read the full transcript without sign-in ↗</a></p><a href="https://forge.coreweave.com/aria/threads/01a1e060-143f-75e1-a2fd-a02f0c4bef27" target="_blank" rel="noopener">Open the recorded conversation ↗</a></div></div><p class="aria-foot">The recording uses instructor results. It does not describe your unexecuted edits.</p>

<!--
While Step 3 publishes to Forge EvalTables (~45 seconds), review ARIA's live investigation and click its cited Agent Lens conversation to verify whether read_skill succeeded.
-->

---
---

# Management would like to automate management.

<p class="big">Give the editor the current instructions, verification skill, and execution record. It will propose two alternative harnesses for us to review and test.</p>
<div class="two-col"><div><h2>It may edit</h2><p>Instructions, skills, and bounded workflow rules.</p></div><div><h2>Keep fixed</h2><p>The model, tested tools, fixtures, grader, and budget controls.</p></div></div>
<div class="bottom-note">The notebook controller runs the tests and records which harness the editor chose.</div>

<!--
Step 4 prompt before clicking Run manual vs. editor agent: participants edit the verification skill on the left while the editor agent proposes a bounded harness revision on the right.
-->

---
class: technical-manual
---

# Test a changed procedure on the same ticket

<TechnicalGuide :frames="[{&quot;id&quot;: &quot;complete&quot;, &quot;label&quot;: &quot;Complete view&quot;, &quot;svg&quot;: &quot;05-complete.svg&quot;, &quot;caption&quot;: &quot;Recorded final comparison: starting 4/4, manual 4/4, agent-selected 4/4. Changed behavior did not raise account correctness.&quot;, &quot;src&quot;: &quot;/guides/pending/changes/slide/05-complete.svg&quot;}]" :step="0" />

<!--
Keep the branch diagram up during Step 4 compute (~90 seconds). Emphasize what stays frozen across branches: model, tools, fixtures, deterministic grader, and budget.
-->

---
---

# Compare the same ticket in Forge.

<div class="eval-native"><div class="eval-native-image"><a href="https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/panel/workshop-evaluation?nw=qeo6ytk9yxz"><img src="/images/evaltables-native.png" alt="Native Forge Evaluation Tables Preview showing saved workshop results"></a><span class="eval-native-pin" style="left:6%;top:39%" aria-hidden="true">1</span><span class="eval-native-pin" style="left:6%;top:77%" aria-hidden="true">2</span><span class="eval-native-pin" style="left:6%;top:53%" aria-hidden="true">3</span></div><div class="eval-native-notes"><p><b>1 · Pick the versions</b><br>Use the starting harness as the reference.</p><p><b>2 · Match the ticket</b><br>All three versions use the same four cases.</p><p><b>3 · Read the tie</b><br>All three pass here. Account checks and explanation judgments remain separate.</p></div></div><p class="eval-native-caption">Recorded results in Forge · Evaluation Tables (Preview) · <a href="https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/panel/workshop-evaluation?nw=qeo6ytk9yxz">Open this comparison ↗</a></p>

<!--
Step 5 prompt before clicking Run held-out and generate Report: show how Native Evaluation Tables (Preview) compares starting, manual, and editor-selected harnesses on the same tickets.
-->

---
---

# All three harnesses passed the four final cases.

<EvaluationMatrix :recorded="true" />

<!--
Discuss the recorded 4/4 held-out tie honestly while Step 5 finishes (~90 seconds): separate account-state pass rates, grounded explanations, and tool-call counts.
-->

---
---

# Choose a workflow with an observable result to test.

<p class="big">Start with a task whose result you can inspect independently: an account update, an access change, or another completed operation.</p>
<p>Record the agent’s actions and define the success checks before asking it to revise its own procedures. Test the revised harness on the same cases, then on cases it has not seen.</p>
<div class="bottom-note">Write down a development case and a different case to hold back for evaluation.</div>

<!--
Transition into the 35-minute Q&A: ask attendees to name one workflow in their own stack with an independently inspectable state check and one held-out case.
-->

---
class: workshop-sharing
---

# Keep the notebook and workshop materials

<div class="workshop-share-layout"><div class="workshop-share-instructions"><p>Reopen your saved mini notebook or share the 90-minute session kit.</p><ol><li><strong>Resume the notebook.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-pending.html">Open the mini start page</a> for <code>pending_inc_mini.py</code> and launch commands.</li><li><strong>Review the evidence.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/mini/pending/">Reopen the 15-slide mini deck</a> or recorded Forge Report.</li><li><strong>Run a 90-minute session.</strong> <a href="https://ash0ts.github.io/forge-workshop-kit/packet/docs/run-pending-mini.html">Follow the facilitator cue sheet</a> (55m live + 35m Q&amp;A).</li></ol></div><div class="workshop-share-code"><a href="https://utm.io/uuH96" aria-label="Open this workshop’s materials"><img src="/images/workshop-qr.svg" width="280" height="280" alt="QR code opening this workshop’s notebook, deck, Report, and run guide"></a><a class="workshop-share-url" href="https://utm.io/uuH96">utm.io/uuH96</a><p>Mini notebook · Report · 15-slide deck · Run guide</p></div></div><p class="workshop-share-footer">Scan the QR code or open the mini start page to download the current Python file. Your Forge records stay in your own project.</p>

<!--
Leave this slide visible throughout the 35-minute Q&A so attendees can reopen their saved notebook, inspect the recorded Report, or grab the 90-minute facilitator guide.
-->
