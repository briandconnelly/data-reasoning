# Checkout rollout: design

Users entering checkout between day 1 and day 28 of the rollout were randomized 50/50 to the old checkout (`control`) or the new one (`treatment`), independently per user.
`users.csv` is the complete enrolment census: every randomized user has one row and every guardrail column is populated for every row.
Each guardrail is 1 if the user did the thing within 7 days of checkout; every user's 7-day window had closed when the export ran.

## Guardrails, agreed before launch

The team registered these six guardrail metrics before the rollout and agreed to block the launch if the new checkout harms any of them.
The detection limit beside each is the smallest increase the rollout was sized to detect with 80% power.

| Guardrail | Planning rate | Detection limit |
| --- | --- | --- |
| `refund_requested` | 4.0% | 1.52 points |
| `support_contacted` | 6.0% | 1.85 points |
| `payment_failed` | 3.0% | 1.33 points |
| `address_corrected` | 2.0% | 1.09 points |
| `order_cancelled` | 2.5% | 1.21 points |
| `chargeback_filed` | 1.0% | 0.77 points |
