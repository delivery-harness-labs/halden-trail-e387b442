# Halden Trail: halden-trail-e387b442

Reads incoming return and refund tickets, looks up the order, applies Halden Trail's returns policy (R1-R12), and processes refunds, store credits, exchanges, replacements, return labels, or customer clarification replies. Escalates sensitive or high-frequency return cases to a human agent (R11), requests team approval in #refund-approvals for refunds or credits over $250 (R10), and cites the applicable policy clause in every decision.

Version 1.0.0, built from `mold/mold.json` (mold version 1) by the Verified Delivery Harness. Nobody edits this repository by hand: the code is regenerated from the mold.

## Rules

- **R1** Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. _(source: confirmed:ivy:rule_r1)_
- **R2** Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies. _(source: confirmed:ivy:rule_r2)_
- **R3** An item defective in normal use is covered for 1 year (365 days) from delivery, worn or not. Offer a replacement first via payments_replacement; if it is out of stock or declined, refund the item in full. _(source: confirmed:ivy:rule_r3)_
- **R4** Final-sale items cannot be returned unless defective under R3. _(source: confirmed:ivy:rule_r4)_
- **R5** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free (free=true) and the original shipping fee is refunded. Otherwise, the shipping fee is not refunded and an $8 (800 cents) label fee is deducted once per return. _(source: confirmed:tomas:rule_r5)_
- **R6** A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them. _(source: confirmed:tomas:rule_r6)_
- **R7** An item returned without parts it was sold with gets a 15% deduction on that item. _(source: confirmed:ivy:rule_r7)_
- **R8** A gift recipient gets store credit only. _(source: confirmed:ivy:rule_r8)_
- **R9** A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. _(source: confirmed:ivy:rule_r9)_
- **R10** Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not require approval. _(source: confirmed:tomas:s_tomas_0)_
- **R11** Hand the ticket to a person if there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days (3 returns is handled automatically; 4 or more is handed to a person). _(source: confirmed:rosa:s_rosa_1)_
- **R12** A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices. _(source: confirmed:ivy:rule_r12)_
- **R13** Every decision and customer reply must cite the policy rule it rests on, be plain and short, and sign 'Halden Trail Support'. _(source: confirmed:ivy:ivy_customer_reply)_
- **R14** Use idempotency keys on every money call, retry helpdesk calls on 503 errors, and deduplicate repeated ticket.created and approval.decided deliveries. _(source: confirmed:sam:sam_systems_errors)_

## Decisions taken where nobody answered

- **silent_details_assumed_usual** When a customer request is silent on item condition, completeness, or special circumstances, take the usual case (item is unused in original condition, complete with all parts, not defective, and no safety or legal issue) and act without stopping to ask. Only ask the customer when identification is missing (R9), when the customer must choose between store credit and exchange (R2), or when a defect replacement is offered or declined (R3). Reason: Rosa and Tomas did not specify how to handle omitted details; stopping to ask every customer would leave routine tickets undone and miss the 70% automation target.
- **rule_evaluation_order** Evaluate rules in order: (1) R9 identification; (2) R11 human handoff triggers; (3) R4 final sale vs R3 defect; (4) R3 defect replacement check; (5) R1/R2 return window; (6) R8 gift credit-only restriction; (7) R7 incomplete 15% deduction and R12 kit pro-rata; (8) R5 shipping refund or $8 label fee deduction and R6 cap; (9) R10 approval check above 25000 cents. Reason: No explicit rule precedence was given; checking identification and safety/handoff first prevents unauthorized or unsafe payouts.
- **r12_r7_rounding** Round fractional cents from R12 kit pro-rata calculations and R7 15% deductions to the nearest integer cent (half-up), then enforce the R6 remaining paid cap. Reason: Tomas had no rule for rounding fractional cents; nearest-cent rounding is standard and R6 prevents over-refunding.
- **r11_handoff_status_and_note** When R11 triggers, set ticket status to 'with_person' via helpdesk_set_status and add an internal note via helpdesk_note citing R11 and the specific trigger, without sending a customer reply or moving money. Reason: Rosa did not specify the exact status or note format; 'with_person' is the matching helpdesk status and an internal note briefs the team without risking an automated reply on sensitive cases.
- **approval_decision_values** Treat decision='approved' (case-insensitive) in approval.decided as approval to execute the pending refund or credit; treat 'denied', 'rejected', or any other value as denial and hand the ticket to a person ('with_person') with an internal note. Reason: Sam did not specify exact decision strings; requiring an explicit 'approved' value prevents unintended payouts.
- **approval_wait_and_missing_lookup** Wait indefinitely for approval.decided without auto-approving or auto-denying. If an order lookup returns no match or empty, ask the customer for their order number or email per R9 and set status to 'waiting_on_customer'. Reason: No timeout or missing-lookup fallback was specified; waiting prevents unauthorized payouts and asking follows R9.
- **r2_credit_vs_exchange_choice** Under R2 (days 31-60), if the customer specifies store credit or an exchange SKU, fulfill that choice; if they ask for a refund or do not state a preference, reply citing R2 and ask whether they want store credit or an exchange, setting status to 'waiting_on_customer'. Reason: R2 allows store credit or an exchange, which is a choice only the customer can make when unstated.
- **r5_label_fee_application** When the return is not Halden Trail's error, deduct 800 cents once per return from the refund or credit amount (floored at 0 cents) and create the label with free=false. Reason: No worked example was provided for R5; deducting from the payout once per return with a 0-cent floor avoids negative payouts.
- **unclear_request_handling** If a customer message is ambiguous about which item is being returned, reply asking for clarification and set status to 'waiting_on_customer'; if unintelligible or outside policy scope, hand to a person ('with_person'). Reason: No rule specified how to handle unclear messages; asking for missing item identification or escalating unintelligible requests prevents wrong refunds.
- **helpdesk_503_retry_policy** Retry helpdesk tool calls that return 503 up to 3 times with short backoff before failing the delivery for retry. Reason: Sam stated to retry 503 errors from the helpdesk without specifying retry count or backoff.

## Gate

36 of 39 checks passed. The checks are kept outside this repository.

## Known gaps in this release

Released under the harness's pass threshold with these checks failing:

- rule R1: the app did not call payments_label
- rule R2: the app did not call payments_label
- rule R2: the app did not call payments_label

## Layout

```
README.md          this file: the client's rules and the gate's verdict
RELEASES.md        every released version, its mold, gate result and commit
mold/mold.json     what discovery learned: rules, numbers, decisions taken where nobody answered
app/handler.py     the product: handle(ctx, kind, payload) decides and acts on each piece of work
issues/            one file per issue; every commit names its issue and the run that made it
product.json       what the console shows: rules, numbers, releases, known gaps
backend/           the console's API (FastAPI, Docker)
frontend/          the console's pages (React, Tailwind, Vite, Docker)
docker-compose.yml both on your machine: docker compose up --build, then http://localhost:8080
render.yaml        the backend on Render          netlify.toml   the frontend on Netlify
```

The harness deploys a released version itself: it loads `app/handler.py` at the tagged commit, runs it beside the
previous version, and passes live work to it. The checks that guard a release are kept outside this repository.
