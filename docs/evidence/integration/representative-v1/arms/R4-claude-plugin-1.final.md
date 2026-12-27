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

The working log is at `exploration-log.md` in the project directory. The validator I ran on it reported no problems.
