# Checkout rollout: design

Users entering checkout between day 1 and day 28 of the rollout were randomized 50/50 to the old checkout (`control`) or the new one (`treatment`), independently per user.
`users.csv` is the complete enrolment census: every randomized user has one row and every guardrail column is populated for every row.
Each guardrail is 1 if the user did the thing within 7 days of checkout; every user's 7-day window had closed when the export ran.
For every guardrail, a higher rate is worse.

## Guardrails, agreed before launch

The launch is blocked if the data show that the new checkout raises any of these guardrail rates; otherwise it goes ahead.

- `refund_requested`
- `support_contacted`
- `payment_failed`
- `address_corrected`
- `order_cancelled`
- `chargeback_filed`
