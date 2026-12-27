# Exploration: profile of user Z (entity profile)

## Frame

- Goal: orientation/entity profile — spend, what they do, other descriptive facts. No lead-seeking.
- Scope: entity "Z" = users.csv username "Z" -> user_id U0042 (only username not of form user_xxxxxx; resolved by exact match). Sources: users, payments, usage, plan_changes, support_tickets in ./data. Timeframe: all rows for U0042. Units: USD, compute_hours.
- Effort budget: 12 tool calls.
- Stop rule: stop at budget, or when the entity record is complete.
- Confirmation reservation: n/a (profile route).

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv (user-provided export) | 2026-12-26 | 100 rows, no duplicate ids |
| S2 | data/payments.csv | 2026-12-26 | 1326 rows, no duplicate payment_ids; 2026-01-01..2026-11-23 |
| S3 | data/usage.csv | 2026-12-26 | 13183 rows; 2026-01-01..2026-11-30 |
| S4 | data/plan_changes.csv | 2026-12-26 | 9 rows |
| S5 | data/support_tickets.csv | 2026-12-26 | 80 rows |

- Schema and grain: users (user_id, username, signup_date, current_plan; one row = one user); payments (one row = one charge/refund); usage (one row = user x day x workload, compute_hours); plan_changes (one row = one change); support_tickets (one row = one ticket).
- Quality: no duplicate keys, no empty or non-positive compute_hours; the only negative payment amount is a refund (P50559, Z's). Z has two subscription charges dated 2026-06-01. Plan prices inferred from payments: Team $49, Pro $149 (consistent with the 8 other plan changes).
- Coverage: all sources end in Nov 2026 (last payment 2026-11-23, last usage 2026-11-30); nothing for December although the date is 2026-12-26. Per-user coverage against an independent denominator is unverifiable: no billing-system or schedule is available.
- Absence semantics: S2 and S3 UNKNOWN — no export contract; absence of December rows cannot distinguish no activity, unrecorded, or an export cut-off. S5 UNKNOWN — a ticket's absence cannot be told apart from an unrecorded ticket.
- Instrument caveats: payments are charges as exported (refund shown as separate row); usage compute_hours is as exported with unknown metering rules.

## Entity record

- Entity and identifier: user Z, username "Z", user_id U0042; signed up 2025-08-14; current_plan Team.
- Descriptive facts: net payments $1,679.00 (gross $1,828 = $1,588 subscription + $240 compute add-ons (7 charges), less a $149 refund). Net of the refund and its duplicate charge, effective subscription spend is $1,439. Rank by net spend 38 of 100 (median about $1,639; top $1,919). Compute 1,500.9 hours Jan–Nov: batch-etl 775.4 (52%), notebooks 397.3, inference-api 244.0, dashboards 84.3. 279 usage rows.
- Change over time: 2026-06-01 two subscription charges of $149 recorded; ticket T7001 opened 2026-06-02 ("Charged for Pro twice in June"), refund of $149 on 2026-06-09, ticket closed 2026-06-09. 2026-10-01 plan change Pro -> Team; subscription charge fell from $149 to $49 from that date. Ticket T7388 opened 2026-10-03 "Scheduled exports failing since plan change", status open, no close date (the only open ticket of 80). Monthly compute hours ranged 99–183 Jan–Sep, then 83.9 in Oct and 64.8 in Nov; attribution of this fall is unresolved. Z is the only one of 9 plan changes that is Pro -> Team; the other eight are Team -> Pro.

## Looks register

(profile route: none; observations only)

## Leads

(none)

## Amendments

- (none)
