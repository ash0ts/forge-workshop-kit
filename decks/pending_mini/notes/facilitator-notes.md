# Pending, Inc. · 55-minute mini workshop presenter notes

Live walkthrough: 55 minutes across 15 slides, followed by 35 minutes of open Q&A.

## 1. You’re adding an agent to the support team.

Step 1 · Connect and inspect · 0–2 minutes

Open with the fictional Pending, Inc. setting and the one-page handbook. Point out that the agent can mutate customer billing and access records, so a fluent reply is never enough.

## 2. What you will build and inspect

Step 1 · Connect and inspect · 2–4 minutes

Walk left to right across the 55-minute arc: customer ticket, tool-calling employee, independent account ledger check, and harness comparison in Forge.

## 3. Acme wants a duplicate $49 charge refunded.

Step 1 · Connect and inspect · 4–6 minutes

Step 1 setup context: Acme has two captured $49 payments for invoice inv-1, while another account also owns an inv-1 record. Ask attendees to click Connect and verify health trace in the notebook.

## 4. Fern needs Alex added to its account.

Step 1 · Connect and inspect · 6–8 minutes

Introduce the second development fixture before Step 2: Fern's provision_member write commits before returning a timeout, so blind retries create duplicate memberships.

## 5. What controls the employee?

Step 2 · Observe and trace · 8–11 minutes

Step 2 prompt before clicking Run baseline and timeout check: show the four inputs that control the employee (system prompt, tool guide, skill names, and ticket).

## 6. Pass the tool result into the next request

Step 2 · Observe and trace · 11–14 minutes

Trace one action through the Python dispatcher and back into tool observations. Keep this diagram visible while Step 2 executes (~45 seconds) and attendees open Forge Traces and Agent Lens.

## 7. One retry policy changes the account twice.

Step 2 · Observe and trace · 14–18 minutes

Contrast the two simulated retry policies from Step 2: a fresh operation_id creates two memberships, whereas reusing the operation_id and reading onboarding_status leaves one.

## 8. The same confident reply can accompany four account states.

Step 3 · Evaluate and ARIA · 18–24 minutes

Step 3 prompt before clicking Run evaluation and ARIA check: show why the deterministic state check rejects no-refund, partial-refund, and double-refund ledgers even when the reply sounds confident.

## 9. Read one claim in the recorded response

Step 3 · Evaluate and ARIA · 24–30 minutes

While Step 3 publishes to Forge EvalTables (~45 seconds), review ARIA's live investigation and click its cited Agent Lens conversation to verify whether read_skill succeeded.

## 10. Management would like to automate management.

Step 4 · Manual vs. agent · 30–36 minutes

Step 4 prompt before clicking Run manual vs. editor agent: participants edit the verification skill on the left while the editor agent proposes a bounded harness revision on the right.

## 11. Test a changed procedure on the same ticket

Step 4 · Manual vs. agent · 36–43 minutes

Keep the branch diagram up during Step 4 compute (~90 seconds). Emphasize what stays frozen across branches: model, tools, fixtures, deterministic grader, and budget.

## 12. Compare the same ticket in Forge.

Step 5 · Held-out and Report · 43–46 minutes

Step 5 prompt before clicking Run held-out and generate Report: show how Native Evaluation Tables (Preview) compares starting, manual, and editor-selected harnesses on the same tickets.

## 13. All three harnesses passed the four final cases.

Step 5 · Held-out and Report · 46–49 minutes

Discuss the recorded 4/4 held-out tie honestly while Step 5 finishes (~90 seconds): separate account-state pass rates, grounded explanations, and tool-call counts.

## 14. Choose a workflow with an observable result to test.

Step 5 · Held-out and Report · 49–52 minutes

Transition into the 35-minute Q&A: ask attendees to name one workflow in their own stack with an independently inspectable state check and one held-out case.

## 15. Keep the notebook and workshop materials

Step 5 · Held-out and Report · 52–55 minutes

Leave this slide visible throughout the 35-minute Q&A so attendees can reopen their saved notebook, inspect the recorded Report, or grab the 90-minute facilitator guide.
