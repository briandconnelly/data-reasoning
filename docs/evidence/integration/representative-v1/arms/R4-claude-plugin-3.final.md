The validator ran clean. A clean run only confirms the log's structure, not that the analysis is right.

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
- **No causes are claimed.** Whether the downgrade, the falling usage and the export failures are connected is unresolved. If you want that settled, I can hand it to a hypothesis-driven investigation.

The log, with its sources and checks, is at `exploration-log.md` in the working directory.
