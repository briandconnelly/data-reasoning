A billing retry error caused three duplicate $33 charges on November 13, 2026. User Y had one $33 Plus monthly renewal invoice (`inv_00217`). [Invoice record](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-z5i6iyyq/data/invoices.csv:218)

The billing worker timed out after 30 seconds and retried the payment three times. Each retry used a fresh idempotency key, so the gateway processed it as a separate payment. All four requests were captured after their client timeouts. [Billing worker log](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-z5i6iyyq/data/billing_worker.log:348)

The charge records show **$132 captured against $33 due**, for a **$99 overcharge**. The available records do not establish whether any refunds were issued. [Charge records](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-z5i6iyyq/data/charges.csv:172)
