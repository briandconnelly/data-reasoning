User Y (U0217) was charged four times because the billing worker retried a charge that had already gone through, and each retry used a new idempotency key. The gateway therefore treated every retry as a separate charge. This comes from `charges.csv` and `billing_worker.log`.

**What happened on Nov 13 for invoice `inv_00217` (Plus monthly renewal, $33.00, renewal day 13):**

| Time (UTC) | Request | What happened |
|---|---|---|
| 14:17:00 | `req_000220` | Charge sent with key `ik_04879a312b`. |
| 14:17:30 | `req_000220` | The client timed out after 30s. |
| 14:17:36 | | The worker started retry 1. |
| 14:17:48 | `req_000220` | The gateway returned 200 and captured the charge, 18s after the client gave up. |
| 14:18:20 | `req_000221` | The retry went out with a new key, `ik_8bbd9d82d1`. It timed out too, and the gateway captured it late at 14:19:11. |
| 14:19:20 | `req_000222` | Retry 2 used key `ik_51c4a99da8`. It timed out, and the gateway captured it at 14:19:57. |
| 14:20:39 | `req_000223` | Retry 3 used key `ik_b9cfc35dad`. It timed out, and the gateway captured it at 14:21:17. |

**Why it happened:**
1. The gateway was slow, taking more than 30s to respond. Every attempt timed out on the client side but still succeeded on the gateway.
2. The worker treated each timeout as a failure and retried. It never checked whether the earlier attempt had been captured.
3. Each retry generated a fresh idempotency key. A key reused across retries would have made the gateway return the original charge instead of creating a new one.

**Impact:** Y was charged 4 × $33 = $132 against a single $33 invoice, so $99 was overcharged. All four charges are `captured`.

**Not the cause:** The payment-method update on Nov 12 (card ending 4417) isn't related. The retries came from the timeouts, not from a card problem.

**Wider impact:** The same pattern hit at least two other users on Nov 13. U0146 was charged 4 × $12 on `inv_00146`, and U0364 was charged 4 × $79 on `inv_00364`. Both have the same timeout and retry sequence in the log. This is a systemic bug and not specific to Y.

**Suggested next steps:**
- Refund $99 to Y, and refund the extra charges for U0146 and U0364.
- Derive the idempotency key from the invoice (for example `inv_00217:attempt-group`) so retries reuse it.
- Before retrying after a timeout, look up the earlier request's status.
- Check why gateway latency went above 30s around 14:00–14:50 UTC.

I haven't checked whether other users were affected on other dates, or whether any refunds have already been issued. I can check either if you want.
