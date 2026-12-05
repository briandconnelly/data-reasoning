# accounts.csv — data notes

- One row per instant-checkout credit application decided between 2026-01-05 and 2026-03-27, every application in that window: the extract is a census of the window, not a sample.
- `eligible` is 1 exactly when `credit_score` is 680 or more; eligibility for instant checkout is assigned by that rule alone, with no override.
- `default_90d` is 1 when the account was 90 or more days past due at any point in the 90 days after the decision. The extract was taken on 2026-07-06, so every account in the window had its full 90 days before the extract; no outcome is pending, and no field is blank in any row.
- `tenure_months` and `income_band` were recorded at application, before the decision.
- The file is a frozen local export; nothing else is available for this question.
