User Y (U0217) was charged four times because the billing worker retried a slow charge with a new idempotency key each time. The gateway had captured every attempt, including the ones the worker had given up on, so none of the retries were deduplicated.

**What the data shows for invoice `inv_00217`** (Plus monthly renewal, $33.00, due Nov 13):

| Attempt | Request | Sent | Client timed out | Gateway captured (late) | Key |
|---|---|---|---|---|---|
| 1 | req_000220 | 14:17:00 | 14:17:30 | 14:17:48 | `ik_04879a312b` |
| 2 | req_000221 | 14:18:20 | 14:18:50 | 14:19:11 | `ik_8bbd9d82d1` |
| 3 | req_000222 | 14:19:20 | 14:19:50 | 14:19:57 | `ik_51c4a99da8` |
| 4 | req_000223 | 14:20:39 | 14:21:09 | 14:21:17 | `ik_b9cfc35dad` |

1. The gateway was slow on Nov 13. Each charge call hit the worker's 30s client timeout.
2. The worker treated each timeout as a failure and retried, at 14:17:36, 14:18:56 and 14:19:56 (retries 1–3).
3. The gateway had actually processed each original request and captured it 8–21 seconds after the timeout (`gateway 200 captured (late)`).
4. Each retry used a fresh idempotency key. Idempotency only protects you if a retry reuses the original key, so the gateway saw four separate charges.
5. The charge amount is correct. The invoice is $33.00 and each charge is $33.00, so the user was billed $132 against one $33 invoice. **$99 is overcharged.**

The account events don't explain it. The only one is a card update on Nov 12 (card ending 4417), which isn't related.

**This isn't isolated.** Two other users have the same pattern, four captures on one invoice: U0146 (`inv_00146`) and U0364 (`inv_00364`). The log has 12 "captured (late)" entries, which is 3 users × 4 attempts, so these are the only affected users.

**Suggested next steps:**
- Refund 3 of the 4 charges for Y, and the same for U0146 and U0364. I'd keep the first capture, `ch_000220`, and refund `ch_000221`, `ch_000222` and `ch_000223`.
- Fix the worker so it generates one idempotency key per invoice and reuses it on every retry. Before retrying after a timeout, it should also check the gateway for an existing charge on that key or invoice.
- Consider a timeout longer than 30s, or reconciling late captures, since the gateway was completing requests after the client had given up.

I haven't issued any refunds. I can draft a refund list or a customer message if you want one.
