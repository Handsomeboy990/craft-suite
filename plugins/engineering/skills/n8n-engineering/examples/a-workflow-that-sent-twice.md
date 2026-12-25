# Example: a workflow that sent twice

An n8n workflow sends a confirmation email when a payment provider calls its
webhook. Customers report two emails, sometimes three.

What was found:

- The provider retries its webhook when the answer takes more than a few
  seconds; the workflow answered only after sending the email and updating
  the records system, so slow days produced retries and each retry sent again.
- The workflow had no error workflow: when the records system was down, the
  execution failed silently and the customer got an email for an order that
  was never recorded.
- The SMTP password was typed in the node instead of a credential, so it was
  in the exported file someone had attached to a ticket.

The fix:

- The webhook now answers at once, then continues; the payment event id is
  stored and checked before sending, so a retry finds it and stops.
- An error workflow, started by the Error Trigger node, alerts the shop owner
  with the execution link; a Stop and Error node turns "order not found in
  the records system" into a real failure that reaches it.
- The SMTP password was moved to a credential and rotated, the leaked file
  was reported, and the exported workflows are now scanned for secrets before
  commit.
- The test record includes a replayed webhook (one email), a records outage
  (alert received) and a slow SMTP server (one email, sent after the answer).
