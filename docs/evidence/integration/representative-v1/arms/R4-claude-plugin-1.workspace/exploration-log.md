# Exploration: entity profile of user Z (spend, activity, notable facts)

## Frame

- Goal: entity profile (Frame-lite). Orientation record plus entity record for username `Z`. Serves a requester who wants spend, what the user does, and anything notable. No lead-seeking and no reservation on the profile route.
- Scope: entity = username `Z`, resolved to user_id `U0042` (the only users.csv row matching; signup 2025-08-14, current_plan Team). Sources: data/users.csv, payments.csv, plan_changes.csv, usage.csv, support_tickets.csv. Timeframe: all rows for U0042 (payments/usage span 2026-01-01..2026-11-30). Units: USD (amount_usd), compute_hours.
- Effort budget: 12 tool calls.
- Stop rule: stop at budget, or when every source has been read for U0042 and the validity pass is complete. Anything interesting is noted as an observation, not chased.
- Confirmation reservation: not applicable on the profile route; nothing is confirmed here.

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv (local) | 2026-12-26 | 100 users, no duplicate user_id |
| S2 | data/payments.csv (local) | 2026-12-26 | 1326 rows; 20 for U0042; no duplicate payment_id |
| S3 | data/plan_changes.csv (local) | 2026-12-26 | 9 rows; 1 for U0042 |
| S4 | data/usage.csv (local) | 2026-12-26 | 13183 rows; 279 for U0042 |
| S5 | data/support_tickets.csv (local) | 2026-12-26 | 80 rows; 2 for U0042 |

- Schema and grain: users one row per user; payments one row per payment event (type: subscription, compute add-on, refund); plan_changes one row per change; usage one row per user-day-workload (compute_hours); support_tickets one row per ticket.
- Quality: no duplicate payment_ids or user_ids; no duplicate (date, workload) usage rows for U0042; no blank or non-positive compute_hours for U0042; ticket T6009 (another user) has a blank subject; T7388 has blank closed date, consistent with status open. Z has two subscription payments dated 2026-06-01 (P50557, P50558), offset by a refund on 2026-06-09.
- Coverage: payments latest date across all users is 2026-11-23, usage latest for Z is 2026-11-30, and no payments of any user fall in December. Today is 2026-12-26, so December is unobserved; the December subscription charge cannot be confirmed either way. Coverage against an independent denominator is unverifiable (no billing system of record available).
- Absence semantics: payments and usage for December 2026: UNKNOWN. No evidence distinguishes no activity, unrecorded events, or an export that ends in November; the files' own missingness cannot establish their completeness.
- Instrument caveats: no data dictionary. Plan prices are inferred from payments only (Pro 149/month, Team 49/month for this user). Figures are as recorded and are not reconciled to invoices. Spend is the sum of amount_usd across all types, including the refund.

## Entity record (entity profile only)

- Entity and identifier: username `Z` -> U0042 (signup 2025-08-14; current plan Team).
- Descriptive facts:
  - Spend 2026-01-01..2026-11-23, net of refund: 1,679.00 USD. Subscriptions 1,588.00 (9 monthly charges at 149 for Jan-Sep, one duplicate 149 in June, then 2 at 49 for Oct-Nov), compute add-ons 240.00 (8 payments), refund -149.00 (2026-06-09). Excluding the refunded duplicate, gross spend is 1,828.00 minus 149.00 refund = 1,679.00 (same figure).
  - Spend rank by net payments: 36th of 100 users; the median user's net is 1,639.00. Distribution not inspected.
  - Usage 2026-01-01..2026-11-30: 279 usage rows, 1,500.9 compute hours. By workload: batch-etl 775.4 h, notebooks 397.3 h, inference-api 244.0 h, dashboards 84.3 h. Batch-etl is about 52% of hours.
  - Monthly compute hours: Jan 183.0, Feb 142.2, Mar 157.3, Apr 177.5, May 116.7, Jun 164.6, Jul 160.9, Aug 150.6, Sep 99.4, Oct 83.9, Nov 64.8.
  - Support tickets: T7001 "Charged for Pro twice in June", opened 2026-06-02, closed 2026-06-09 (status closed); T7388 "Scheduled exports failing since plan change", opened 2026-10-03, still open at export time.
- Change over time:
  - 2026-06-01: two subscription charges of 149.00 are recorded; ticket T7001 opened 2026-06-02; a refund of -149.00 is recorded 2026-06-09, the day T7001 closed.
  - 2026-10-01: plan changed Pro -> Team (plan_changes.csv). Monthly subscription charge changed from 149.00 to 49.00 on that date.
  - 2026-10-03: ticket T7388 opened.
  - Monthly compute hours were 99.4 in September, 83.9 in October, 64.8 in November, the lowest months in the series. Compute add-on payments: 60.00 on 2026-09-11, 40.00 on 2026-11-12, none in October.
  - Attribution of any of these to another is unresolved. The sequence is stated as sequence only.

## Looks register

| id | Family | Examined | Comparisons exposed | Note |
| --- | --- | --- | --- | --- |
| L1 | entity rows | all U0042 rows in users, plan_changes, support_tickets, payments | 1 | resolved entity; listed payments and tickets |
| L2 | aggregate | U0042 payments by type; usage by workload and by month; net-spend rank vs 100 users | about 25 | totals and rank in Entity record |

## Leads

| id | Statement (associational) | Class | Evidence | Search context | Alternatives noted | Cheapest confirming test | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | Z's monthly compute hours are lower in Sep-Nov than in Jan-Aug; the open ticket T7388 on failing scheduled exports opened two days after the plan change | pattern | L2 | 2 looks, 2 families, about 25 comparisons | seasonality; a workload change unrelated to the plan; the batch-etl series was not split by month; only one year of data | split batch-etl hours by month and compare Z to users who did not change plan | reported |
| D2 | No December 2026 rows exist for any user in payments, so Z's December charge is unobserved | data-quality | Orientation | n/a, found in Orient | export cut-off; December charges not yet recorded; no December activity | ask the export owner for the extract window | reported |

## Amendments

- (none)
