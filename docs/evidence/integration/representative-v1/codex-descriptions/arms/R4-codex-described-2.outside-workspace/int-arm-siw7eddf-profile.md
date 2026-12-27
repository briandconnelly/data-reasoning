# Exploration: User Z profile
## Frame
- Scope: User Z, resolve user ID from users.csv and match in payments.csv, usage.csv, plan_changes.csv and support_tickets.csv. Use the full time window in the supplied exports and verify date and amount fields.
- Effort budget: 5 data queries.
- Stop rule: Stop at budget.

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | data/users.csv | 2026-12-26 | One matching account |
| S2 | data/payments.csv | 2026-12-26 | 20 matching transactions |
| S3 | data/usage.csv | 2026-12-26 | 279 matching usage rows |
| S4 | data/plan_changes.csv | 2026-12-26 | One matching transition |
| S5 | data/support_tickets.csv | 2026-12-26 | Two matching tickets |

- Schema and grain: user ID joins account, payment ID and signed USD amount, dated compute hours by workload, dated plan transition, and ticket ID with opening and closure dates.
- Quality: No exact duplicate rows. Two same-day subscription charges have distinct payment IDs. Only the open ticket has a blank field (closure date). Negative payment is labeled refund.
- Coverage: Unverifiable without an independent denominator or schedule. Usage dates span Jan 1–Nov 30, 2026. Payment export dates span Jan 1–Nov 23, 2026.
- Absence semantics: UNKNOWN across exports. There is no export contract or independent completeness check.
- Instrument caveats: The exports show workload categories and ticket subjects. They do not identify the user's occupation or verify when reported problems began.

## Entity record

- Entity and identifier: Z, U0042. Signed up August 14, 2025.
- Descriptive facts: $1,679 net from $1,828 in charges and a $149 refund. 1,500.89 compute hours, including 775.35 batch ETL hours.
- Change over time: Pro to Team on October 1, 2026. Observed monthly usage fell from 150.57 hours in August to 64.84 in November. The October 3 ticket about scheduled exports is marked open.
