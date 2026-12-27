User Y (U0217) was charged four times because the billing worker retried a charge that had already succeeded, and each retry used a new idempotency key.

**What happened on Nov 13**
- User Y is on the Plus monthly plan, which renews on the 13th. There is one invoice, `inv_00217`, for $33.00.
- At 14:17:00Z the worker sent the first charge request (`req_000220`). The gateway didn't respond within the worker's 30s client timeout, so the worker logged a timeout.
- The worker treated the timeout as a failure and retried. The gateway had not failed, though. It captured the first charge late, at 14:17:48Z.
- The same thing happened on the next two attempts. Each request timed out at 30s, and the gateway captured it late (14:19:11Z and 14:19:57Z). A fourth attempt (`req_000223`) also timed out and was captured late at 14:21:17Z.
- That gives four captures of $33 against one $33 invoice, so $99 was charged in excess.

**Why the gateway didn't block the duplicates**

Each retry went out with a new idempotency key (`ik_04879a…`, `ik_8bbd9d…`, `ik_51c4a9…`, `ik_b9cfc3…`). The gateway's duplicate protection depends on the same key being reused for the same invoice. With a fresh key each time, it saw four separate charge requests and captured each one.

**Likely trigger**

User Y updated their card (ending 4417) at 2026-11-12T19:42Z, the evening before renewal. I can't confirm from this data that the card change caused the gateway slowness.

**Wider impact**
- Two other invoices show the same pattern of four charges: `inv_00146` and `inv_00364`. The log has 12 timeouts and 9 retries in total, so this is a systemic bug and not a one-off.
- I only checked the charge counts for those two invoices and haven't looked at their details.

**Suggested actions**
1. Refund three of the four charges for `inv_00217` ($99). The extra ones are `ch_000221`, `ch_000222` and `ch_000223`. Do the same for the other two affected invoices.
2. Derive the idempotency key from the invoice (for example, invoice ID plus billing period) and reuse it on retries.
3. Before retrying after a timeout, check the gateway for a charge already made against that invoice. Also consider a longer client timeout.

I haven't changed or refunded anything. I can pull the full details for the other two affected invoices if you want them.
