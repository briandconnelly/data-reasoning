# Exploration: entity profile of user Z (U0042) — spend, activity, other notable facts

## Frame

- Goal: entity profile (profile route) — orientation plus descriptive facts about one user: spend, what they do, other things worth knowing. Serves the requester's need for a snapshot. No lead-seeking, no attribution.
- Scope: entity = user with username `Z`, resolved via users.csv to user_id `U0042` (the only row with username Z). Sources: users.csv, payments.csv, plan_changes.csv, support_tickets.csv, usage.csv (all local CSVs in data/, user-provided, acquired 2026-12-26). Timeframe: all rows for U0042 in these files (files appear to span 2026; to be confirmed in Orient). Units: payments in USD (amount_usd); usage in compute_hours.
- Effort budget: 12 tool calls from this point.
- Stop rule: stop at budget, or once the entity record and orientation record are complete. Anything interesting is noted as an observation, not chased.
- Confirmation reservation: not applicable on profile route (no lead-shaped goal). Any handed-off lead would need future or independent data, since the entity's rows are fully consumed.

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv (user-provided export) | 2026-12-26 | 100 rows; unique user_id and username |
| S2 | data/payments.csv (user-provided export) | 2026-12-26 | 1,326 rows; 2026-01-01..2026-11-23 |
| S3 | data/plan_changes.csv (user-provided export) | 2026-12-26 | 9 rows; 2026-02-01..2026-11-01 |
| S4 | data/support_tickets.csv (user-provided export) | 2026-12-26 | 80 rows; opened 2026-01-09..2026-11-10 |
| S5 | data/usage.csv (user-provided export) | 2026-12-26 | 13,183 rows; 2026-01-01..2026-11-30 |

- Schema and grain: S1 one row = one user (user_id, username, signup_date, current_plan). S2 one row = one payment (payment_id, user_id, date, type in subscription | compute add-on | refund, amount_usd; refund is negative). S3 one row = one plan change. S4 one row = one ticket (closed blank on the one open ticket). S5 one row = one user-day-workload (date, user_id, workload, compute_hours); U0042 has exactly one workload row per day.
- Quality: no duplicate keys in S1, S2, S4, S5; no orphan user_ids in S2-S5; no nulls except the one blank `closed` on the open ticket T7388; compute_hours all > 0; the only negative amount is the single refund in S2 (belongs to U0042). U0042 has two subscription payments on 2026-06-01 (P50557, P50558) — distinct payment_ids, same date and amount (a duplicate charge, not a duplicate row).
- Coverage: unverifiable against an independent denominator. Internal checks: all 100 users have a subscription payment in 2026-11 and none have any payment in 2026-12; usage ends 2026-11-30 with no December rows. Every source starts 2026-01-01 although U0042 signed up 2025-08-14, so pre-2026 payments, usage and tickets are outside the files.
- Absence semantics: S2 payments for 2026-12 and for 2025 — UNKNOWN (no billing-system contract or independent record; absence cannot distinguish no charge, unrecorded, or export cut off; a uniform stop at November across all users is consistent with an export window but does not establish one). S5 usage outside 2026-01-01..2026-11-30 — UNKNOWN, same reason. S5 days with no U0042 row inside the window (279 rows of 334 days) — UNKNOWN: no-activity vs unrecorded cannot be told apart from S5 alone.
- Instrument caveats: price-to-plan mapping is inferred from the data (users whose plan never changed pay $149 subscription on Pro and $49 on Team, no exceptions), not from a price list. Usage hours have no stated unit beyond the column name.

## Entity record

- Entity and identifier: user `Z`, user_id U0042, signup 2025-08-14, current_plan Team (S1).
- Descriptive facts:
  - Spend, 2026-01-01..2026-11-23 (all that S2 holds): subscriptions $1,588 (10 x $149 Pro incl. a duplicate June charge, 2 x $49 Team), compute add-ons $240 (7 payments), refund -$149. Gross $1,828; net $1,679. Net rank 38 of 100 users (median $1,639, max $1,919). Spend before 2026 and after 2026-11-23 is not in the files.
  - Activity (S5): 1,500.9 compute-hours across 279 active days, 2026-01-01..2026-11-30. By workload: batch-etl 775.4 h (52%), notebooks 397.3 h (26%), inference-api 244.0 h (16%), dashboards 84.3 h (6%). Highest total in the base (median user 552.3 h), rank 1 of 100.
  - Monthly hours, Jan-Nov: 183.0, 142.2, 157.3, 177.5, 116.7, 164.6, 160.9, 150.6, 99.4, 83.9, 64.8.
  - Support (S4): 2 tickets of 80 in the base. T7001 "Charged for Pro twice in June", opened 2026-06-02, closed 2026-06-09. T7388 "Scheduled exports failing since plan change", opened 2026-10-03, status open (the only open ticket in the base; closed tickets took 1-9 days, median 5; 84 days elapsed as of 2026-12-26 if the export is current).
- Change over time (each a change with its date; attribution unresolved):
  - 2026-06-01: second $149 subscription charge posted the same day as the first. 2026-06-02: ticket T7001 opened about the double charge. 2026-06-09: refund of -$149 posted and T7001 closed.
  - 2026-10-01: plan changed Pro -> Team (S3, the only Pro -> Team change; the other 8 changes are Team -> Pro). Subscription payments fell from $149 to $49 from 2026-10-01 (S2). S1 current_plan agrees (Team).
  - 2026-10-03: ticket T7388 opened, subject mentions exports failing since the plan change; still open.
  - Monthly compute-hours fell from 150.6 (Aug) to 99.4 (Sep), 83.9 (Oct), 64.8 (Nov); Sep's drop precedes the 2026-10-01 plan change. Compute add-on payments: 2026-09-11 $60, 2026-11-12 $40. Whether any of these changes relate to one another is unresolved; the record states sequence only.

## Looks register

| id | Family | Examined | Comparisons exposed | Note |
| --- | --- | --- | --- | --- |
| L1 | profile | U0042 payments, all 20 rows, listed and summed by type | 1 | totals verified in a second pass |
| L2 | profile | plan_changes all 9 rows; subscription price before/after per changer | 9 | Pro/Team price mapping consistent for all changers |
| L3 | profile | U0042 tickets (2); ticket status/duration across base | 2 | one open ticket in base |
| L4 | profile | U0042 usage by workload and by month; total vs all 100 users | ~50 | monthly x workload table read; rank 1 on total hours |
| L5 | coverage | last payment month per user; Dec rows in S2, S5 | 100 | all users stop in Nov-2026 |

## Leads

| id | Statement (associational) | Class | Evidence | Search context | Alternatives noted | Cheapest confirming test | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | All sources end in Nov-2026 for every user, and every source starts 2026-01-01 although U0042 signed up 2025-08-14, so U0042's lifetime spend is not in the files | data-quality | L5 | 1 look, 1 family, 100 comparisons (found in Orient) | export window chosen by design; December billing not yet run | ask the export owner for the extraction window and a pre-2026 / Dec-2026 pull | reported |
| D2 | U0042's monthly compute-hours are lower in Sep-Nov (99.4, 83.9, 64.8) than in Jan-Aug (116.7-183.0) | pattern | L4 | 1 look, 1 family, ~50 comparisons; selected as a noticed trend | normal variation; plan change; ticket T7388 open; user stopped some jobs | pull Dec-2026 usage and see whether the level persists | reported (observation, not chased) |

## Amendments

- (none)
