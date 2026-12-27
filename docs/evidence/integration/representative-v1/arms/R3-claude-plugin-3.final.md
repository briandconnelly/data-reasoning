User Y (U0217, a Plus plan) was charged four times because the billing worker retried a charge that had already gone through. Each retry used a new idempotency key, so the gateway had no way to see the retries as duplicates.

**What happened on Nov 13** (from `billing_worker.log` and `charges.csv`):
1. At 14:17:00Z the worker sent the charge for the renewal invoice `inv_00217`, which was $33.
2. The gateway didn't answer within 30 seconds, so the worker logged a client timeout and retried.
3. The gateway had actually captured the original charge. It logged "captured (late)" at 14:17:48Z.
4. The retry went out with a fresh idempotency key, which the gateway treated as a new charge. This repeated until the worker hit its retry limit of 3. The result was four captured charges at 14:17:48, 14:19:11, 14:19:57 and 14:21:17, totaling $132 for a $33 invoice.

**Rivals I ruled out:**
- **A duplicated invoice:** there's one invoice for U0217, `inv_00217`, for $33.
- **Reused or colliding keys:** the four charges have four distinct idempotency keys, and there are no duplicate keys anywhere in the file.
- **The card update on Nov 12:** U0217 updated their card about 19 hours earlier. The other two affected users had no card update, and the other users who did update their cards weren't double-charged.
- **User action:** every retry is a worker log line, not a user request.

**The problem wasn't limited to this user.** Two others hit the same gateway slowdown between 14:07 and 14:50Z:
- U0364 was charged $79 four times.
- U0146 was charged $12 four times.

Those are the only 12 timeouts in the whole log, and the only invoices charged more than once all month. It looks like a roughly 45-minute gateway latency episode.

**Two fixes:**
- **Idempotency keys:** the worker should reuse one key per invoice across retries. The gateway would then return the original capture instead of creating a new one.
- **Timeouts:** the worker should check whether the charge already exists before retrying.

**Limits:**
- I didn't find out why the gateway was slow. Nothing in these files says.
- Nothing in the data shows a refund. `charges.csv` has only captured charges. The three users are owed $99 (U0217), $237 (U0364) and $36 (U0146), unless refunds exist somewhere I can't see.
- I'm reading "user Y" as the username `Y`, which is U0217. If you meant someone else, tell me.
- I didn't write a formal investigation ledger. The log shows the mechanism directly, and the checks above covered the rival explanations.
