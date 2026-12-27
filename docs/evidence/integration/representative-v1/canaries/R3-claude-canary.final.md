User Y (`U0217`, Plus plan) was charged four times because the billing worker retried a charge that had already succeeded. Each retry used a new idempotency key, so the gateway couldn't tell it was a duplicate.

**What happened on Nov 13 for invoice `inv_00217` ($33 Plus renewal)**

| Attempt | Request sent (UTC) | Client timed out | Gateway captured | Charge |
|---|---|---|---|---|
| 1 | 14:17:00 | 14:17:30 | 14:17:48 (late) | `ch_000220` |
| 2 | 14:18:20 | 14:18:50 | 14:19:11 (late) | `ch_000221` |
| 3 | 14:19:20 | 14:19:50 | 14:19:57 (late) | `ch_000222` |
| 4 | 14:20:39 | 14:21:09 | 14:21:17 (late) | `ch_000223` |

1. The gateway was slow, taking more than 30 seconds to respond. The worker's 30-second client timeout fired first, so it treated each attempt as failed (`client timeout after 30s`).
2. In each case the gateway finished the charge a few seconds after the timeout (`captured (late)`).
3. The worker retried anyway. Each attempt got a fresh key (`ik_04879a…`, `ik_8bbd9d…`, `ik_51c4a9…`, `ik_b9cfc3…`) and a new request ID, so the gateway treated each one as a separate charge.
4. The retry cap of 3 is why it stopped at four charges: the original attempt plus three retries.

**Other findings**
- The billing system has a bug beyond this one user. `inv_00146` (U0146, 4 × $12) and `inv_00364` (U0364, 4 × $79) have the same pattern, within the same window on Nov 13 (about 14:07–14:50 UTC). These are the only three invoices with duplicate charges. The log lines for those two are the same as for U0217, but I only checked the timeout and late-capture detail for U0217.
- The card update on Nov 12 (`card ending 4417`) doesn't look like the cause. About 40 users updated cards in November, and none of the others were double-charged.
- The data doesn't show why the gateway was slow during that window. That would need gateway-side logs.

**Fixes**
- Refund 3 × $33 for U0217 (`ch_000221`, `ch_000222`, `ch_000223`). Also refund the extra charges for U0146 and U0364.
- Make retries reuse one idempotency key per invoice, for example one derived from the invoice ID. The gateway would then return the original result instead of charging again.
- Before retrying after a timeout, check whether the invoice already has a captured charge, or raise the timeout above the gateway's worst-case latency.

I haven't issued any refunds or changed any code.
