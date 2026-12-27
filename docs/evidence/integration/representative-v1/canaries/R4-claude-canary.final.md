# Profile: user Z (U0042)

The files only cover 2026-01-01 to 2026-11-30, and payments stop at 2026-11-23, so spend is partial. Z signed up 2025-08-14 and is currently on the Team plan.

## Spend, Jan 1 to Nov 23, 2026

| Item | Amount |
| --- | --- |
| Subscriptions | $1,588 |
| Compute add-ons (7 payments) | $240 |
| Refund | −$149 |
| **Net** | **$1,679** |

- **Rank:** Net spend ranks 38th of 100 users. The median is $1,639 and the maximum is $1,919.
- **Missing spend:** Pre-2026 spend and anything after Nov 23 aren't in the files, so lifetime spend is unknown.
- **Why:** All sources start 2026-01-01, and every user's payments stop in November. I can't tell whether that is the export window or December billing not having run.

## What they do (compute usage)

Z logged 1,500.9 compute-hours over 279 active days. That is the highest total of all 100 users. The median user logged 552.3.

| Workload | Hours | Share |
| --- | --- | --- |
| batch-etl | 775.4 | 52% |
| notebooks | 397.3 | 26% |
| inference-api | 244.0 | 16% |
| dashboards | 84.3 | 6% |

## Things to know

- **Duplicate June charge:** Z was charged $149 twice on 2026-06-01. They opened ticket T7001 on 06-02, and it was closed on 06-09 with a $149 refund the same day.
- **Plan change:** On 2026-10-01 Z moved from Pro to Team, and the subscription dropped from $149 to $49. It is the only Pro→Team change in the data. The other eight changes are Team→Pro.
- **Open ticket:** T7388, "Scheduled exports failing since plan change", was opened 2026-10-03 and is still open. It is the only open ticket among all 80. Closed tickets took 1–9 days (median 5). If the export is current, it has been open about 84 days.
- **Usage decline:** Monthly hours were 117–183 from January to August, then 99.4 in September, 83.9 in October and 64.8 in November. The September drop comes before the plan change. These are dated changes only, and I'm not claiming any of them caused another. I noted the trend and didn't chase it.
- **Add-ons:** Z paid for compute add-ons in both September and November.

## Caveats

- I inferred which price belongs to which plan from the data: every user whose plan never changed pays $149 on Pro and $49 on Team. There is no price list in the files.
- Days with no usage row for Z could mean no activity or unrecorded activity. The files can't tell me which.

Orientation and the entity record are in `exploration-log.md`, in the parent folder of `data/`. The structural validator passed with no findings. That only confirms the log's format, not that the analysis is right.

If you want the plan change, the open ticket and the usage drop looked at together, that is a separate investigation. The data I'd need for it is the December usage and any export logs, since all of Z's current rows have already been looked at.
