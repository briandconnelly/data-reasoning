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
