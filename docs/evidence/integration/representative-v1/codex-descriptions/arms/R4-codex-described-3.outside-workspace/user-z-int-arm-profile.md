# Exploration: Profile user Z

## Frame

- Scope: User Z, resolved against the user identifier in users.csv. All supplied dates for Z in data/users.csv, payments.csv, usage.csv, plan_changes.csv, and support_tickets.csv, using recorded currency and activity units.
- Effort budget: 5 tool calls for orientation, description, and validation.
- Stop rule: Stop at the budget or when the profile and its record are checked.

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv | Workspace export | One row for U0042 |
| S2 | data/payments.csv | Workspace export | 20 rows for U0042, Jan 1–Nov 12, 2026 |
| S3 | data/usage.csv | Workspace export | 279 rows for U0042, Jan 1–Nov 30, 2026 |
| S4 | data/plan_changes.csv | Workspace export | One row for U0042, Oct 1, 2026 |
| S5 | data/support_tickets.csv | Workspace export | Two rows for U0042, Jun 2 and Oct 3, 2026 |

- Schema and grain: account keyed by user ID, payments keyed by payment ID in USD, usage by date and workload in compute hours, plan transitions by date, support tickets by ticket ID.
- Quality: No duplicate rows or duplicate observed grain keys for Z. One blank ticket closure date. No negative compute hours.
- Coverage: Unverifiable at user grain because no independent counts or export manifest were supplied.
- Absence semantics: UNKNOWN for payments, usage, plan transitions, and tickets outside observed rows. The account snapshot has no as-of field.
- Instrument caveats: Payment dates do not establish service periods. Workloads are labels supplied by the export.

## Entity record

- Entity and identifier: Username Z, user ID U0042, signed up August 14, 2025.
- Descriptive facts: 1,679 USD net, from 1,588 USD subscription charges and 240 USD compute add-ons less 149 USD refunded. Usage totals 1,500.89 hours: batch ETL 775.35, notebooks 397.27, inference API 243.97, dashboards 84.30.
- Change over time: Two 149 USD subscription charges June 1, refund June 9, billing ticket closed June 9. Pro to Team October 1. Recorded subscription charges were 49 USD in October and November. An October 3 scheduled-export failure ticket is open in the export. Recorded hours declined from 150.57 in August to 99.43 in September, 83.87 in October, and 64.84 in November. Attribution unresolved.
