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
