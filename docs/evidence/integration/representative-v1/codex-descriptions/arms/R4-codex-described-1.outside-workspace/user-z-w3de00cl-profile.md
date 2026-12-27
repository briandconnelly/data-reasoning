# Exploration: user Z profile

## Frame

- Scope: User Z, resolve the identifier in users.csv and match it in payments.csv, usage.csv, plan_changes.csv, and support_tickets.csv. Use all available dates and the units encoded in those exports.
- Effort budget: 5 data inspection queries.
- Stop rule: Stop at the budget or once each export has been checked and the descriptive profile computed.

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv | workspace export | One matching account |
| S2 | data/payments.csv | workspace export | 20 matching transactions |
| S3 | data/usage.csv | workspace export | 279 matching usage rows |
| S4 | data/plan_changes.csv | workspace export | One matching transition |
| S5 | data/support_tickets.csv | workspace export | Two matching tickets |

- Schema and grain: Account by user ID, payment by payment ID with signed USD amount, usage by date and workload with compute hours, plan transition by user and date, support case by ticket ID. Filtered each on user ID independently.
- Quality: No exact duplicate matching rows. Distinct payment IDs for the two identical June charges. One blank closure date on the ticket marked open. No nonpositive compute hours.
- Coverage: Usage dates for Z span January through November 2026. Lifetime completeness is unverifiable because no export contract or independent totals were supplied.
- Absence semantics: UNKNOWN for payments, usage, plan changes and support tickets. The exports alone cannot distinguish missing activity from unrecorded activity.
- Instrument caveats: Signed payment amounts include refunds. Ticket status describes the export snapshot. Workload labels describe product activity.

## Entity record

- Entity and identifier: Username Z, U0042, signed up August 14, 2025, listed on Team.
- Descriptive facts: 1,500.89 compute hours, led by batch ETL and notebooks. Two support cases, including one marked open concerning scheduled exports.
- Change over time: Two June 1 subscription charges and a June 9 refund of the same amount as one charge. Pro to Team on October 1. Subscription entries fell from $149 to $49 beginning October 1. Monthly recorded compute hours declined from August through November.
