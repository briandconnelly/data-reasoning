# Exploration: profile of user Z (entity profile)

## Frame

- Goal: entity profile of user Z: spend, what they do, other notable facts. Orientation, not lead-seeking.
- Scope: entity = user Z, resolved via users.csv (identifier to be confirmed in Orient). Sources: ./data/{users,payments,plan_changes,support_tickets,usage}.csv. Timeframe: all rows for this user. Units: as recorded (currency to be confirmed).
- Effort budget: 12 tool calls.
- Stop rule: stop at budget, or once the orientation and entity record are complete.
- Confirmation reservation: none (profile route takes none).

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv (local export) | 2026-12-26 | 100 users; one row = one user |
| S2 | data/payments.csv (local export) | 2026-12-26 | 1,326 rows; one row = one payment event |
| S3 | data/plan_changes.csv (local export) | 2026-12-26 | 9 rows; one row = one plan change |
| S4 | data/support_tickets.csv (local export) | 2026-12-26 | 80 rows; one row = one ticket |
| S5 | data/usage.csv (local export) | 2026-12-26 | 13,183 rows; one row = user-day-workload |

- Schema and grain: users(user_id, username, signup_date, current_plan); payments(payment_id, user_id, date, type, amount_usd); plan_changes(user_id, date, from_plan, to_plan); support_tickets(ticket_id, user_id, opened, closed, status, subject); usage(date, user_id, workload, compute_hours). Z resolves to U0042 (username "Z", exactly one match).
- Quality: no duplicate payment_ids; no duplicate (date, user, workload) in usage; no blank or negative compute_hours; amounts all parse. Payments contain one duplicate subscription charge for Z (2026-06-01 twice) and one refund row; both are Z's. Prices inferred from unchanged users: Pro 149 USD, Team 49 USD, consistent with all 9 plan changes.
- Coverage: payments end 2026-11-23, usage ends 2026-11-30, ticket dates run into October; no independent denominator or schedule exists, and Z has no December payment row. Coverage is unverifiable beyond each file's own date range.
- Absence semantics: S2, S5 UNKNOWN. A missing payment or usage day cannot be distinguished from event absent, event unrecorded, or export incomplete without evidence outside these files. Z has no dashboards rows in March or September; absence of rows is not shown to be absence of activity.
- Instrument caveats: plan names are recorded without prices; the price mapping is inferred. Tickets carry free-text subjects only.

## Entity record

- Entity and identifier: user Z = U0042 (username "Z"), signed up 2025-08-14, current plan Team (S1).
- Descriptive facts:
  - Net spend 2026-01-01..2026-11-23: 1,679.00 USD across 20 payment rows (S2). Gross charges 1,828 USD = 1,588 subscription (10 charges at 149 incl. the duplicate, 2 at 49) + 240 compute add-ons (7 charges, 20 to 60 each); one refund of 149 USD.
  - Subscription: 149 USD/month Jan to Sep (Pro), 49 USD/month Oct and Nov (Team). The 2026-06-01 charge appears twice; a 149 USD refund is dated 2026-06-09.
  - Rank: 38th of 100 users by net spend; median user net spend 1,639 USD, max 1,919 USD.
  - Usage 2026-01-01..2026-11-30: 279 user-day-workload rows, 1,500.9 compute hours total vs a median user of 552.3. By workload: batch-etl 775.4, notebooks 397.3, inference-api 244.0, dashboards 84.3.
  - Monthly compute hours: 183.0 (Jan), 142.2, 157.3, 177.5, 116.7, 164.6, 160.9, 150.6 (Aug), 99.4 (Sep), 83.9 (Oct), 64.8 (Nov).
  - Tickets: T7001 opened 2026-06-02, closed 2026-06-09, "Charged for Pro twice in June"; T7388 opened 2026-10-03, still open, "Scheduled exports failing since plan change".
- Change over time:
  - 2026-06-01: duplicate subscription charge. 2026-06-02: ticket T7001 opened. 2026-06-09: refund of 149 USD and T7001 closed.
  - 2026-10-01: plan changed Pro to Team (S3); subscription charge fell from 149 to 49 USD from that date.
  - 2026-10-03: ticket T7388 opened, open as of the data.
  - Monthly compute hours fell from 150.6 (Aug) to 99.4 (Sep) to 83.9 (Oct) to 64.8 (Nov); the decline begins in September, before the 2026-10-01 plan change. Attribution of any of these changes to one another is unresolved and not made here.

## Looks register

| id | Family | Examined | Comparisons exposed | Note |
| --- | --- | --- | --- | --- |
| (Orient examinations; not register looks) | | | | |

## Leads

(profile route: observations only, not chased)

- Observation: Z is the only one of 9 plan changes that moves to a cheaper plan.
- Observation: ticket T7388 is open and ties exports to the plan change by its own wording; not tested.

## Amendments

- (none)
