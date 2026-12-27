User Y (U0217, Plus monthly, renewal day 13) was charged four times because the billing worker retried a renewal that had already succeeded. Each retry used a new idempotency key, so the gateway had no way to treat the retries as duplicates.

Here is what happened to invoice `inv_00217` ($33.00, dated 2026-11-13), from `billing_worker.log` and `charges.csv`:

| Time (Nov 13, UTC) | Request | What happened |
|---|---|---|
| 14:17:00 | `req_000220` | Charge sent. The client timed out after 30s (14:17:30). |
| 14:17:36 | | Worker retry 1 |
| 14:17:48 | `req_000220` | The gateway returned 200 and captured the charge late. |
| 14:18:20 | `req_000221` | New request. It timed out, then was captured late at 14:19:11. |
| 14:19:20 | `req_000222` | Retry 2 (logged 14:18:56). Timed out, then captured late at 14:19:57. |
| 14:20:39 | `req_000223` | Retry 3 (logged 14:19:56). Timed out, then captured late at 14:21:17. |

- **Cause:** The gateway was slow. Each call took more than 30s, so the client gave up. Each charge was still captured about 7 to 40 seconds after the timeout.
- **Why it repeated:** The worker treated each timeout as a failure and retried. Each retry generated a fresh idempotency key (`ik_04879a312b`, `ik_8bbd9d82d1`, `ik_51c4a99da8`, `ik_b9cfc35dad`). With a stable key per invoice, the gateway would have returned the first result instead of charging again.
- **Result:** One invoice for $33 produced four captured charges, so $99 was overcharged.

I ruled out a few other explanations:
- **Payment method change:** U0217 updated their card on Nov 12 at 19:42, but all four charges are on one invoice, and there are no failed or declined charges.
- **Multiple invoices or a plan change:** There is only one invoice.

**This is not only U0217.** The same pattern hit two other users on Nov 13: U0146 (4 × $12.00) and U0364 (4 × $79.00). All 12 client timeouts in the log are on that one day, and all 12 are on those three invoices. That points to a gateway slowdown, or a bug in the retry path, on Nov 13. I haven't tested which. I also can't tell from this data why only these three invoices were affected.

**Next steps:**
- Refund 3 × $33 ($99) to U0217, and the matching duplicates for U0146 and U0364.
- Reuse one idempotency key per invoice across retries.
- Before retrying after a timeout, check whether the original request was captured.

I answered this directly from the records and did not build a full investigation ledger. The cause is stated in the log, and no rival explanation fits the data.
