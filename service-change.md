# Payment status and retry behaviour

Proposed change for a fictional mobile bank. These are acceptance criteria, not results from a live app.

## What needs investigation?

B033 asks whether money has left the account. B034 reports two transfers. B068 describes a failed payment with a lower balance. B071 reports unclear status. Match each report to the payment event log before attributing causes. No transaction log is available in this exercise.

**Current hypothesis:** Payment submitted, confirmation interrupted, outcome unknown, customer retries or contacts support.

**Proposed flow:** Submit once, show a persistent reference, check authoritative status, then show completed, pending or failed. Keep pending transactions visible. Permit a new attempt only after a definitive failure, with fresh confirmation. Offer an immediate route to report unauthorised activity at every step.

| ID | User need and requirement | Acceptance test | Evidence |
|---|---|---|---|
| P1 | As a payer I need a durable reference so I can check progress. | Interrupt confirmation and reopen history. Show the original reference and last verified status. Never label a timeout a failure. | B033, B071 |
| P2 | As a payer I need protection from accidental repeats. | Double tap Confirm or replay the same request. One instruction is recorded. A pending transaction shows Check status instead of Pay again. | B034, B073, B095 |
| P3 | As an adviser I need to investigate conflicting states. | Simulate a reported failure with a debit. Show an unresolved case with the reference, not a successful reversal. No automatic retry. | B068 |
| P4 | As a customer I need quick escalation for transactions I do not recognise. | Report a transaction from history. Create a restricted case and display a receipt. Do not expose a full account number in analytics. | B079, B094 |

## How to assess the pilot

- Confirm the event definitions with operations, engineering and support. Reconcile accepted instructions against the ledger before measuring outcomes.
- Compare the share of transfers that generate a repeat status contact within 24 hours per 1,000 initiated transfers. Count a transfer once and use complete follow up windows. Split by channel and compare with a concurrent control.
- Monitor confirmed duplicates per 10,000 transfers, successful completion, time pending and unresolved debit cases. Stop the pilot for a confirmed duplicate caused by the change or an incorrect success state.
- Separate service issues from suspected fraud. A qualified reviewer decides next steps. Do not use the automated sentiment score to close complaints.
