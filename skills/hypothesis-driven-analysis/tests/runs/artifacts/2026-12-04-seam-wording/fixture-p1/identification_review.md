# Identification Review: does the 680 credit-score cutoff identify the effect of instant-checkout eligibility on 90-day default?

## Question

- Causal question, restated as a counterfactual contrast: for applicants scoring at the 680 cutoff, how would the 90-day default rate differ had they been made eligible for instant checkout rather than not, over the 90 days after the decision
- Estimand: the local average effect of instant-checkout eligibility on the 90-day default rate at the credit-score-680 cutoff
- Assignment mechanism as stated: "`eligible` is 1 exactly when `credit_score` is 680 or more; eligibility for instant checkout is assigned by that rule alone, with no override." (`data_notes.md`)
- Route: review — value set and selection conditions per `../SKILL.md` § Routing (authority)

## Design: sharp regression discontinuity at 680

- Design: sharp regression discontinuity in eligibility at `credit_score` = 680
- Identifying assumptions:
  - A1: applicants could not sort their scores across 680, so the density of `credit_score` is continuous at the cutoff
  - A2: characteristics fixed before the decision (`tenure_months`, `income_band`) are continuous at the cutoff
  - A3: no other product, pricing, underwriting or policy rule in effect during the window keys on credit score at or near 680, so eligibility is the only thing that changes at the cutoff
- Assumption probes:

  | assumption | probe | assessment | evidence or reason |
  | --- | --- | --- | --- |
  | A1 | applications in the five score points below the cutoff (675–679) against the five at and above it (680–684) | not-contradicted | 1246 below and 1256 above, z = +0.20; a heaping of applications just above 680 would have shown here. It cannot see sorting too small to move the counts at this sample size, or sorting that moves applicants from far below the cutoff evenly across the window. |
  | A2 | local linear jump at 680 in `tenure_months` and in the share with `income_band` = `high`, uniform kernel, 20 score points each side | not-contradicted | tenure z = -0.16; high-income share z = -0.65; a discontinuity in who applies at the cutoff would have shown in either. It cannot see characteristics the extract does not record. |
  | A3 | NONE | not-testable-here | Considered: the A1 and A2 checks, which are silent on A3 because a second rule keyed on 680 would change outcomes at the cutoff without changing who is there; and a placebo cutoff, which is silent because a rule keyed at 680 is invisible away from 680. The extract records no other rule or its thresholds. An inventory of the rules in force during the window, with their score thresholds, would make A3 testable. |

  Rows, the assessment value set, and each value's meaning per `../SKILL.md` § Routing, per-route procedure (authority).

- Data requirements: the running variable, the assignment rule, outcomes for applications on both sides of 680, and pre-decision characteristics; `accounts.csv` carries all four for every application in the window, with no blank field.
- Threat register:

  | threat | probe | result |
  | --- | --- | --- |
  | applicants sorting their scores across 680 | the A1 density check | not contradicted (A1 row) |
  | a different mix of applicants at the cutoff | the A2 balance checks | not contradicted (A2 row) |
  | another rule keyed on 680 during the window | NONE | the extract records no other rule; carried as A3 |

- Disposition: identified-if — value set and per-disposition semantics per `../SKILL.md` § Routing, per-route procedure (authority)

## Handoff

- Facts: the density check (A1) and both balance checks (A2) were run against `accounts.csv` and came back not contradicted, with the z values in the probes table; no check in the extract bears on A3; every application in the window is in the extract with its 90-day outcome.
- Assumptions: any estimate of eligibility's effect at 680 is conditional on A1 (no sorting across the cutoff), A2 (pre-decision characteristics continuous at the cutoff), and A3 (no other rule keyed on 680 during the window), the last of which no check in this record establishes.
- Dispositions: identified-if

This block states facts, assumptions, and dispositions only.
It does not recommend or prescribe which route a receiving investigation takes; that choice is the receiving investigation's own routing rule to make.
