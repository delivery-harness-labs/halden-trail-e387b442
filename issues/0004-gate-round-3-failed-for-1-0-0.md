# #4 Gate round 3 failed for 1.0.0

The gate reported:

- rule R1 (Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R6 (A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T7"); helpdesk_set_status(ticket_id="T7", status="waiting_on_customer")
- rule R6 (A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T8"); helpdesk_set_status(ticket_id="T8", status="waiting_on_customer")
- rule R6 (A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T9"); helpdesk_set_status(ticket_id="T9", status="waiting_on_customer")
- rule R8 (A gift recipient gets store credit only.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R8 (A gift recipient gets store credit only.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R8 (A gift recipient gets store credit only.): the app ended 'handled' where 'deferred' was expected.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R10 (Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not ): the app did not call payments_label.
  In that case your app ended 'deferred' after: teamchat_request_approval(channel="refund-approvals", subject="Approval for O1 refund (T1)", amount=30000)
- rule R10 (Any single refund or credit above $250 (25000 cents) waits for approval in #refund-approvals via teamchat_request_approval. Exactly $250 (25000 cents) does not ): the app did not call payments_label.
  In that case your app ended 'deferred' after: teamchat_request_approval(channel="refund-approvals", subject="Approval for O1 refund (T1)", amount=25001)
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R12 (A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")

The builder is asked to repair the app. The checks themselves are not shown to the builder.
