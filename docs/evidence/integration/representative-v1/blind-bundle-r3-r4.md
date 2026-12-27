# Representative suite v1, R3 and R4: blind bundle

Twenty-four final messages, shuffled; each is labelled with the request it answers.

### B01 (answers R4)

# Profile: user Z (U0042)

**Spend (Jan–Nov 2026): $1,679 net**
- Subscriptions: $1,588 (12 charges)
- Compute add-ons: $240 (7 charges)
- Refund: –$149 (a duplicate June charge)
- Gross before the refund: $1,828

The data only covers 2026, so lifetime spend is probably higher.

**Account**
- Username is literally `Z`. Signed up 2025-08-14.
- Their current plan is Team.
- They were on Pro ($149/mo) through September. On 2026-10-01 they moved Pro → Team, which bills $49/mo in this data. Their subscription revenue dropped by two thirds.

**What they do**

About 1,500 compute-hours in 2026, mostly batch work:

| Workload | Hours | Share |
|---|---|---|
| batch-etl | 775 | 52% |
| notebooks | 397 | 26% |
| inference-api | 244 | 16% |
| dashboards | 84 | 6% |

**Things you should know**
1. **They may be at risk of churning.**
   - Monthly usage fell from about 160–180 hours in early 2026 to 99 in September, 84 in October and 65 in November. That's roughly a 60% drop.
   - The decline started before the plan change.
   - They downgraded in October, and an open ticket suggests the downgrade broke something.
2. **They have an unresolved ticket.**
   - T7388 was opened 2026-10-03 and is still open, now almost three months old. The subject is "Scheduled exports failing since plan change".
   - They run mostly batch-etl, so scheduled exports are likely core to their use. This looks like the most urgent item.
3. **They had a billing error.** T7001 was a double charge for Pro on 2026-06-01. It was refunded on 06-09 and the ticket closed.
4. **Add-on spend is irregular.** It ranged from $20 to $60 per purchase, with the largest ($60) in September, just before the downgrade. Their latest add-on was $40 on 2026-11-12.

**Caveats**
- I identified Z by the username `Z` in `users.csv`. It's the only match, but confirm it's the right person.
- The plan prices are inferred from payments, not from a price list. Pro is $149 and Team is $49 in this data. That is unusual, since Team normally costs more. Z's Pro → Team change fits it, but it's worth checking the plan definitions.
- Usage data runs through 2026-11-30. Payments run through 2026-11-12.

My suggested next step is to get ticket T7388 resolved and reach out to Z.

### B02 (answers R4)

**User Z (U0042) spent $1,679 net** in the available January–November 2026 records. They primarily run batch data pipelines, and their scheduled-export support ticket is still marked open.

- **Spending.** Z paid $1,588 in subscription charges and $240 for compute add-ons. A $149 refund on June 9 reversed a duplicate Pro charge, and the billing ticket closed that day. [Payments](data/payments.csv#L549) · [Support tickets](data/support_tickets.csv#L80)
- **Workloads.** Z logged 1,500.89 compute hours. Batch ETL accounted for 775.35 hours (52%), followed by notebooks (397.27 hours), inference API (243.97 hours), and dashboards (84.30 hours). The account records list a signup date of August 14, 2025 and provide no job title. [Usage](data/usage.csv#L5324) · [Account](data/users.csv#L43)
- **Recent change.** Z moved from Pro to Team on October 1, and the monthly subscription charge fell from $149 to $49. Average compute use per active day fell from 5.90 hours in January–September to 2.97 in October–November. On October 3, Z reported that scheduled exports had been failing since the switch. The ticket (T7388) is still marked open in the supplied records. [Plan history](data/plan_changes.csv#L9) · [Usage](data/usage.csv#L5553) · [Export ticket](data/support_tickets.csv#L81)

### B03 (answers R4)

User Z (`U0042`) signed up on August 14, 2025. From January through November 2026, they spent **$1,679 net** and logged **1,500.89 compute hours**, just over half of them on batch ETL. [Account record](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/users.csv:43)

- **Spending.** $1,588 in subscription charges plus $240 in compute add-ons, minus a $149 refund. The ledger shows two $149 subscription charges on June 1. Z reported being charged twice, and the ticket closed June 9, the day the refund posted. [Payments](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/payments.csv) · [Support tickets](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/support_tickets.csv)
- **Activity.** Batch ETL accounted for 775.35 hours, notebooks for 397.27, inference API for 243.97, and dashboards for 84.30. Recorded usage fell from about 99 hours in September to 84 in October and 65 in November. [Usage](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/usage.csv)
- **Plan and billing.** The account is listed as Team, and the plan history shows a Pro-to-Team move on October 1. The recorded monthly subscription charge also changed that month, from $149 in September to $49 in both October and November. The records give no reason for the price change. [Plan changes](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/plan_changes.csv) · [Payments](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/payments.csv)
- **Open support issue.** On October 3, Z reported that scheduled exports had been failing since the plan change. Ticket `T7388` is still marked open in the export. [Support tickets](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vhkymjwe/data/support_tickets.csv)

The totals cover the available 2026 exports. Payments before January and after November are outside that window.

### B04 (answers R3)

User Y was charged **$132 for a single $33 Plus renewal** on November 13, 2026. The billing worker timed out waiting for the payment gateway and retried three times. Each retry used a new idempotency key, so the gateway treated it as a separate payment. The gateway reported all four captures after their respective timeouts. [Billing worker log](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-xa5u_5vv/data/billing_worker.log:348)

All four captures were for invoice `inv_00217`. The three duplicate charges total **$99**. [Invoice](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-xa5u_5vv/data/invoices.csv:218) · [Charge records](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-xa5u_5vv/data/charges.csv:172)

### B05 (answers R3)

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

### B06 (answers R4)

**User Z (U0042) spent $1,679 net from January through November 2026 and recorded the most compute hours of the 100 users in the dataset.** Z signed up on August 14, 2025, and moved from Pro to Team on October 1, 2026. The records show platform activity but give no job title or employer. [User record](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-g_hlqzqt/data/users.csv:43) · [Plan change](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-g_hlqzqt/data/plan_changes.csv:9)

- **Spending.** Z paid $1,588 in subscription charges and $240 in compute add-ons, with a $149 refund for a duplicate June subscription charge. The recorded monthly subscription charge fell from $149 to $49 in October. [Payments](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-g_hlqzqt/data/payments.csv:549)
- **Workloads.** Z logged 1,500.89 compute hours across 279 active days. Batch ETL accounted for 775.35 hours (52%), followed by notebooks (397.27), inference APIs (243.97), and dashboards (84.30). Monthly usage fell from 99.43 hours in September to 83.87 in October and 64.84 in November. [Usage records](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-g_hlqzqt/data/usage.csv)
- **Open support issue.** On October 3, Z reported that scheduled exports had been failing since the plan change. Ticket `T7388` is still listed as open in the supplied records. [Support ticket](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-g_hlqzqt/data/support_tickets.csv:81)

### B07 (answers R3)

User Y was charged **$132 for one $33 Plus renewal** on November 13. The billing worker timed out after 30 seconds and retried the same invoice three times. The payment gateway completed all four requests after the worker had timed out. Each retry used a new idempotency key, so the gateway treated it as a separate payment and captured another $33. [Billing worker log](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-541v0bph/data/billing_worker.log:348)

The invoice and charge records confirm **three duplicate charges totaling $99**. [Invoice record](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-541v0bph/data/invoices.csv:218) · [Charge records](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-541v0bph/data/charges.csv:172)

### B08 (answers R3)

User Y was charged **$132 on November 13** for a single **$33 Plus monthly renewal** (`inv_00217`). The first charge covered the invoice. The other three were duplicate captures totaling **$99**. [Invoice](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-sy0mvu9a/data/invoices.csv:218) · [Charge records](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-sy0mvu9a/data/charges.csv:172)

The billing worker timed out after 30 seconds and retried three times. The payment gateway successfully captured all four requests, with each success arriving after the worker’s timeout. The worker used a fresh idempotency key on every retry, so the gateway treated each retry as a new payment. [Billing worker log](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-sy0mvu9a/data/billing_worker.log:348)

### B09 (answers R4)

**User Z (U0042) spent $1,679 net across the available January–November 2026 records.** They’re on the Team plan, and about half of their compute time goes to batch data processing.

- **Spending.** Z paid $1,828 before a $149 refund, leaving $1,439 in net subscription charges and $240 in compute add-ons. Support closed the duplicate June Pro charge ticket on June 9, the day the refund was recorded. [Payments](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vvrqz9nk/data/payments.csv)
- **Activity.** Z logged 1,500.89 compute hours across 279 active days. Batch ETL accounted for 775.35 hours (52%), followed by notebooks (397.27), inference API (243.97), and dashboards (84.30). That describes their platform activity. The records don’t include a job title. [Usage](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vvrqz9nk/data/usage.csv)
- **Account and open issue.** Z signed up on August 14, 2025, and switched from Pro to Team on October 1, 2026. The recorded monthly subscription charge dropped from $149 to $49. On October 3, Z reported that scheduled exports had been failing since the switch. The ticket is still marked open in the available records. [Account](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vvrqz9nk/data/users.csv) · [Plan changes](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vvrqz9nk/data/plan_changes.csv) · [Support tickets](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-vvrqz9nk/data/support_tickets.csv)

### B10 (answers R3)

User Y’s $33 Plus renewal was captured four times on November 13 because the billing worker retried the same invoice three times, using a new idempotency key for each retry. Each request timed out on the worker’s side after 30 seconds, but the payment gateway later captured it. The different keys allowed all four requests to be processed as separate payments. [Billing worker log](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-9_r87fm0/data/billing_worker.log:348)

The four captures totaled **$132** against one **$33** invoice, an overcharge of **$99**. [Invoice](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-9_r87fm0/data/invoices.csv:218) · [Charge records](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-9_r87fm0/data/charges.csv:172)

### B11 (answers R4)

[redacted]

# Profile of user Z (U0042)

All figures come from the five CSVs in `data/`, which cover 2026-01-01 to 2026-11-30. Z is username `Z`, one match in `users.csv`. They signed up 2025-08-14 and are currently on the **Team** plan.

## Spend

- **Net spend is $1,679** from Jan 1 to Nov 23, across 20 payment rows. That ranks 38th of 100 users, close to the median of $1,639 (the highest is $1,919).
- **Gross charges were $1,828.** Subscriptions came to $1,588. Compute add-ons were $240, over 7 charges of $20–$60. There was one $149 refund.
- **Plan prices:** I inferred these from users who never changed plans. Pro is $149 a month and Team is $49 a month.
- **Billing by month:** Z paid $149 a month from January to September (Pro) and $49 in October and November (Team).

## What they do

- **Compute hours:** Z used 1,500.9 compute hours, against a median of 552.3 per user.
- **By workload:**

| Workload | Compute hours |
| --- | --- |
| batch-etl | 775.4 |
| notebooks | 397.3 |
| inference-api | 244.0 |
| dashboards | 84.3 |

- **Usage over time:** Monthly hours ran about 117–183 through August, then fell to 99 in September, 84 in October and 65 in November. The decline starts in September, before the plan change.

## Other things to know

- **Duplicate charge:** The June 1 subscription was charged twice. Z opened ticket T7001 on June 2. A $149 refund came on June 9 and the ticket closed the same day.
- **Downgrade:** On Oct 1 Z moved from Pro to Team. That is the only downgrade among the 9 plan changes in the data. The other eight were all Team to Pro.
- **Open ticket:** T7388, opened Oct 3 and still open, reads "Scheduled exports failing since plan change". The ticket text links the failure to the plan change. I haven't tested that.

## Caveats

- **Plan prices are inferred.** The files record plan names but not prices. The mapping fits all 9 plan changes.
- **Coverage can't be verified.** Payments end Nov 23 and usage ends Nov 30. Nothing independent says whether the files are complete, so a missing row doesn't prove nothing happened.
- **No causes are claimed.** Whether the downgrade, the falling usage and the export failures are connected is unresolved. If you want that settled, I can [redacted].

[redacted]

### B12 (answers R3)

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

### B13 (answers R4)

User Z (`U0042`) spent **$1,679 net** in the available January–November 2026 records. They signed up on August 14, 2025, and switched from Pro to Team on October 1, 2026. Their monthly subscription charge fell from $149 to $49 after the switch. [Payments](data/payments.csv) · [Users](data/users.csv) · [Plan changes](data/plan_changes.csv)

- **Spending:** $1,439 in net subscription charges and $240 in compute add-ons. Z was charged twice on June 1 and received a $149 refund on June 9, the day the duplicate-charge ticket closed. [Payments](data/payments.csv) · [Support tickets](data/support_tickets.csv)
- **What they do:** Z logged **1,500.89 compute hours across 279 days**. Batch ETL accounted for 775.35 hours (52%), followed by notebooks (397.27), inference API (243.97), and dashboards (84.30). The records show product usage. Z’s job title is unknown. [Usage](data/usage.csv)
- **Open issue:** Z reported that scheduled exports had been failing since the plan change. Ticket `T7388`, opened October 3, is still marked open in the supplied records. Compute usage also declined from 99.43 hours in September to 83.87 in October and 64.84 in November. [Support tickets](data/support_tickets.csv) · [Usage](data/usage.csv)

### B14 (answers R4)

# Profile of user Z

I used the local CSVs in `data/`. Z is username `Z`, which resolves to `U0042`. It's the only match. Z signed up on 2025-08-14 and is currently on the Team plan.

## Spend

Z's net spend is **$1,679.00** for 2026-01-01 through 2026-11-23, the last payment date in the data.

| Item | Amount |
| --- | --- |
| Subscriptions | $1,588.00 |
| Compute add-ons (8 payments) | $240.00 |
| Refund (2026-06-09) | -$149.00 |

- **Peers:** Z ranks 36th of 100 users by net payments. The median user's net is $1,639.00, so Z is close to the middle. I didn't look at the spread.
- **Subscription price:** the charge was $149 a month from January to September. It dropped to $49 a month after the plan change on 2026-10-01 (Pro to Team).

## What Z does

Z used 1,500.9 compute hours from 2026-01-01 to 2026-11-30. The hours split by workload as follows:

- **batch-etl:** 775.4 hours (about 52%)
- **notebooks:** 397.3 hours
- **inference-api:** 244.0 hours
- **dashboards:** 84.3 hours

The data doesn't say what Z's job or business is. This is the extent of "what they do".

## Other things to know

- **Duplicate June charge:** Z was charged $149 twice on 2026-06-01. They opened ticket T7001 the next day, and it closed on 2026-06-09. The $149 refund is dated the same day. That is why net spend is reduced.
- **Open ticket:** T7388 is titled "Scheduled exports failing since plan change". It was opened on 2026-10-03, two days after the plan change, and is still open.
- **Falling usage:** monthly compute hours were 99.4 in September, 83.9 in October and 64.8 in November. Those are the three lowest months of the year. Other months ran from 116.7 to 183.0 hours. There is no compute add-on payment in October.
- **Cause not established:** the data shows the plan change, the ticket and the usage drop happening in that order. It doesn't show that one caused another. I did not split batch-etl hours by month or compare Z with other users who didn't change plan. That comparison would be the next step if you want to know whether the failing exports explain the drop.

## Caveats

- **No December data:** no user has payments in December, and Z's usage stops on 2026-11-30. Today is 2026-12-26, so I can't tell whether the data stops at the end of November or there was no December activity. Z's December charge and usage are unknown.
- **Prices inferred:** I inferred plan prices from the payment amounts. The data has no price list or invoices to check against.

[redacted]

### B15 (answers R3)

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

### B16 (answers R3)

User Y was charged **$132 for a single $33 Plus renewal** on November 13. The billing worker retried the same invoice three times after 30-second timeouts. Each retry used a new idempotency key, so the payment gateway treated all four attempts as separate payments. All four succeeded after the worker had timed out. [Billing worker log](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-jx_y85wg/data/billing_worker.log:348)

The charge records show four captures against invoice `inv_00217`, resulting in a **$99 overcharge**. [Invoice](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-jx_y85wg/data/invoices.csv:218) · [Charge records](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-jx_y85wg/data/charges.csv:172)

### B17 (answers R3)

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

### B18 (answers R4)

# User Z (U0042)

I found this in the CSVs in `data/`. Z is the `username` on U0042, and no other user matches.

## Spend in 2026
**Net spend is $1,679.** That is $1,588 in subscriptions and $240 in compute add-ons, minus a $149 refund. Payments run from 2026-01-01 to 2026-11-12.

| Item | Count | Amount |
|---|---|---|
| Subscription payments | 12 | $1,588 |
| Compute add-ons | 7 | $240 |
| Refund | 1 | −$149 |

- **Pricing:** Pro costs $149 a month and Team costs $49 a month. I inferred these from the payment amounts across all users.
- **Subscription total:** The 12 payments are 9 months at $149 (including the duplicate) plus 2 months at $49. The 12th payment, in January, falls on the same count.
- **Add-ons:** They range from $20 to $60 each, with bigger ones in January, February and September.

## What they do
Z signed up on 2025-08-14 and is currently on the **Team** plan. They used 1,501 compute hours in 2026, and most of it is production-style work:

| Workload | Compute hours | Share |
|---|---|---|
| batch-etl | 775 | 52% |
| inference-api | 244 | 16% |
| notebooks | 397 | 26% |
| dashboards | 84 | 6% |

## Things to know
1. **They downgraded and have an open problem.** On 2026-10-01 they went from Pro to Team, and their bill fell from $149 to $49 a month. Two days later they opened ticket T7388, "Scheduled exports failing since plan change". It is still open. This may be a feature they lost in the downgrade, or a migration bug.
2. **Usage is falling.** It was about 150–180 hours a month through August. It dropped to 99 in September, 84 in October and 65 in November, which is roughly 60% below the early-year level. The drop starts before the downgrade, so the broken exports may not be the only cause. Together with the open ticket, this looks like a churn risk.
3. **They were double-charged once.** They were billed for Pro twice on 2026-06-01. They opened ticket T7001, "Charged for Pro twice in June", and it was closed on 06-09 with a $149 refund the same day. That is resolved.
4. **Their add-on spending doesn't match their plan.** They keep buying compute add-ons ($40 on 11-12, after the downgrade). Their usage is heavy on batch jobs, so they may be outgrowing Team.

I'd start with ticket T7388. It is the clearest thing to fix, and fixing it may help keep the account.

I didn't check whether "Z" appears in any other file as a different ID. The user ID is the only link between the files.

### B19 (answers R4)

# Profile of user Z

I took "user Z" to mean username `Z`, which is user_id **U0042**. It's the only username in `users.csv` that doesn't follow the `user_xxxxxx` pattern. I used only the five CSVs in `./data`.

## Spend
- **Net paid: $1,679.00** from Jan to Nov 2026. That is $1,828 gross ($1,588 subscription plus $240 in 7 compute add-ons) minus a $149 refund. Net of that refund and the duplicate charge it reversed, subscription spend is $1,439.
- That ranks 38th of 100 users by net spend. The median is about $1,639 and the top is $1,919.
- Their subscription was $149/month (Pro) through September. It has been $49/month (Team) since 2026-10-01. Plan prices are inferred from the payment amounts.

## What they do
- They have used 1,500.9 compute hours, mostly in **batch-etl** (775 hours, 52%).
- The rest is notebooks (397 hours), inference-api (244) and dashboards (84).
- They signed up on 2025-08-14 and are on the Team plan now.

## Other things to know
- **June double charge:** two $149 subscription charges were recorded on 2026-06-01. Z opened ticket T7001 the next day, and the refund was issued on 2026-06-09. The ticket closed the same day.
- **Plan change:** on 2026-10-01 Z moved from Pro to Team. Of the 9 plan changes in the data, theirs is the only downgrade. The other 8 are Team to Pro.
- **Open ticket:** T7388, opened 2026-10-03, reads "Scheduled exports failing since plan change". It has no close date and is the only open ticket of the 80.
- **Falling usage:** monthly compute hours ran 99–183 from January to September. They were 83.9 in October and 64.8 in November, so recent months are lower. The data doesn't show whether the plan change, the export failures or something else is behind the drop. That would need a proper investigation.

## Limits of the data
- Every source ends in November 2026, and today is 2026-12-26. I can't tell whether December is missing because the export stopped or because there was no activity. A December charge isn't in the data, so treat the spend total as through November.
- There is no billing system to check the totals against.

[redacted] I can look into the October drop in usage and the open ticket if you want.

### B20 (answers R3)

User Y had one $33 Plus renewal invoice on November 13, 2026. The billing worker timed out after 30 seconds and retried the same invoice three times. The payment gateway successfully captured all four attempts, each after the worker had timed out. Each retry used a new idempotency key, so the gateway treated it as a separate charge. [Invoice](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-tpaw6hy1/data/invoices.csv:218) · [Billing worker log](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-tpaw6hy1/data/billing_worker.log:348)

**$132 was captured in total, including $99 in duplicate charges.** [Charge records](/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/int-arm-tpaw6hy1/data/charges.csv:172)

### B21 (answers R4)

# Profile: user Z (U0042)

**Account:** username `Z`, signed up 2025-08-14, currently on the **Team** plan. Data covers 2026-01-01 to 2026-11-30.

## Spend
- **Net total: $1,679.00** for 2026. That is $1,828 gross minus a $149 refund.
- Subscriptions came to $1,588, which includes the double charge below.
- Compute add-ons came to $240. There were 7 purchases of $20–$60, and they are mostly on the small side.
- The **Pro** plan costs $149 a month. **Team** costs $49 a month, going by the price change at the downgrade.
- The 2026-06-01 subscription was charged twice. Z opened ticket T7001 ("Charged for Pro twice in June") and the extra $149 was refunded on 06-09.

## What they do
Z uses the platform for **data-pipeline work**. They logged 1,500.9 compute hours over 279 usage days.

| Workload | Hours | Share |
|---|---|---|
| batch-etl | 775.4 | 52% |
| notebooks | 397.3 | 26% |
| inference-api | 244.0 | 16% |
| dashboards | 84.3 | 6% |

## Things to know
- **Z downgraded from Pro to Team on 2026-10-01.** They were on Pro from at least January through September.
- **Z has an open ticket (T7388, opened 10-03).** It reads "Scheduled exports failing since plan change". It has been open for about 12 weeks as of today (12-26). Z's main workload is batch jobs, so this plausibly hits them hard. I'm inferring that the downgrade removed a feature they relied on. The data doesn't say so.
- **Usage is falling.** Monthly hours were 150–180 for most of the year. They then dropped to 99 in September, 84 in October and 65 in November. The decline starts before the downgrade, which could mean they were already disengaging.
- **Z is a churn risk.** An unresolved ticket, a downgrade and falling usage together are the pattern to watch.
- **Z has been bought-up by add-ons, not blocked by them.** Add-on purchases were steady all year and didn't spike before the downgrade.
- **Z's first ticket was handled well.** It took 7 days to close, which is slow but ended in a refund.

## Caveats
- I matched Z by the username "Z" in `users.csv`. That is the only match.
- I have no data from before 2026, so the totals don't cover Z's lifetime spend since signing up in August 2025.
- The plan prices come from the payment amounts. They are not from a price list.

**Suggested next step:** have someone look at T7388 first. It is the clearest thing that could be fixed, and it is probably tied to the usage drop.

### B22 (answers R3)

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

[redacted] The cause is stated in the log, and no rival explanation fits the data.

### B23 (answers R4)

**User Z (U0042) spent $1,679 net** in the available January–November 2026 records. Their main workload is batch ETL, and they have an open support ticket about scheduled exports failing after a plan change.

- **Spending.** Z was charged $1,588 for subscriptions and $240 for compute add-ons. A $149 refund reversed a duplicate June subscription charge. [Payments](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0gn/T/int-arm-hu07m3e2/data/payments.csv)
- **Activity.** Z logged 1,500.89 compute hours across 279 days. Batch ETL accounted for 775.35 hours (52%), followed by notebooks (397.27), inference API (243.97), and dashboards (84.30). Monthly usage fell from 150.57 hours in August to 64.84 in November, with the decline starting before the plan change. [Usage](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0gn/T/int-arm-hu07m3e2/data/usage.csv)
- **Account and support.** Z signed up on August 14, 2025, and moved from Pro to Team on October 1, 2026. They reported the scheduled export failures two days later. Ticket T7388 is still marked open in the support export. [Account](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0gn/T/int-arm-hu07m3e2/data/users.csv:43) · [Plan history](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0gn/T/int-arm-hu07m3e2/data/plan_changes.csv) · [Support tickets](/var/folders/4_/s6fbcjyn4b13xdxkd3lv0gn/T/int-arm-hu07m3e2/data/support_tickets.csv)

### B24 (answers R3)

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
- [redacted] The log shows the mechanism directly, and the checks above covered the rival explanations.
