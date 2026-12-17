# #3 Gate round 2 failed for 1.0.0

The gate reported:

- rule R1 (Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R1 (Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R1 (Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R3 (An item defective in normal use is covered for 1 year (365 days) from delivery, worn or not. Offer a replacement first via payments_replacement; if it is out of): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R3 (An item defective in normal use is covered for 1 year (365 days) from delivery, worn or not. Offer a replacement first via payments_replacement; if it is out of): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R4 (Final-sale items cannot be returned unless defective under R3.): the app did not call payments_replacement.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T2"); helpdesk_set_status(ticket_id="T2", status="waiting_on_customer")
- rule R7 (An item returned without parts it was sold with gets a 15% deduction on that item.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R7 (An item returned without parts it was sold with gets a 15% deduction on that item.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R8 (A gift recipient gets store credit only.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R8 (A gift recipient gets store credit only.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R8 (A gift recipient gets store credit only.): the app ended 'handled' where 'deferred' was expected.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R9 (A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R9 (A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R10 (Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not ): the app ended 'handled' where 'deferred' was expected.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R10 (Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not ): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R10 (Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not ): the app ended 'handled' where 'deferred' was expected.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R11 (Hand the ticket to a person if there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in th): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="solved")
- rule R14 (Use idempotency keys on every money call, retry helpdesk calls on 503 errors, and deduplicate repeated ticket.created and approval.decided deliveries.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R14 (Use idempotency keys on every money call, retry helpdesk calls on 503 errors, and deduplicate repeated ticket.created and approval.decided deliveries.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R14 (Use idempotency keys on every money call, retry helpdesk calls on 503 errors, and deduplicate repeated ticket.created and approval.decided deliveries.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T2"); helpdesk_set_status(ticket_id="T2", status="waiting_on_customer")

The builder is asked to repair the app. The checks themselves are not shown to the builder.
