# #7 Gate round 6 failed for 1.0.0

The gate reported:

- rule R1 (Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")
- rule R2 (Unused items returned on day 31 to day 60 after delivery get store credit or an exchange, not a refund. After day 60, no return is allowed unless R3 applies.): the app did not call payments_label.
  In that case your app ended 'handled' after: helpdesk_reply(ticket_id="T1"); helpdesk_set_status(ticket_id="T1", status="waiting_on_customer")

The builder is asked to repair the app. The checks themselves are not shown to the builder.
