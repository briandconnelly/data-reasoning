User Y (U0217) was charged four times because the billing worker retried a slow payment request with a new idempotency key each time. The gateway then captured every attempt.

**What happened on Nov 13** (from `billing_worker.log` and `charges.csv`)
There is one invoice, `inv_00217`, for the Plus monthly renewal at $33.00. It was charged four times.

| Request | Sent | Client timeout (30s) | Gateway captured ("late") |
|---|---|---|---|
| req_000220 | 14:17:00 | 14:17:30 | 14:17:48 |
| req_000221 | 14:18:20 | 14:18:50 | 14:19:11 |
| req_000222 | 14:19:20 | 14:19:50 | 14:19:57 |
| req_000223 | 14:20:39 | 14:21:09 | 14:21:17 |

**Why it happened**
1. The gateway was responding slowly. Each request timed out on our side after 30s, but the gateway still processed it and captured the charge a few seconds later.
2. The worker treated each timeout as a failure and retried the same invoice. It logged "worker retry 1/2/3 for invoice=inv_00217".
3. Each retry used a new idempotency key (`ik_04879a…`, `ik_8bbd9d…`, `ik_51c4a9…`, `ik_b9cfc3…`). The gateway therefore saw four separate charges instead of recognizing duplicates. If the worker had reused one key for the invoice, the retries would have returned the original charge.
4. The worker also never checked whether the invoice was already paid before retrying.

The Nov 12 card update on this account (`card ending 4417`) doesn't look related. The charges succeeded, so the card wasn't the problem.

**Remedy**
- Refund three of the four charges, which is $99.00 and leaves one $33.00 payment.
- Fix the worker to derive the idempotency key from the invoice, for example `inv_00217:attempt-cycle`. It should also check or reconcile the charge status before retrying after a timeout.

**Other users may be affected**
The log shows other timeouts in the same window, such as req_000370–373 at 14:07–14:11. I haven't checked them. If you want, I can scan `charges.csv` for every invoice with more than one captured charge. That would give you the full refund list.
