# Decision Record: Replace pump P-12 bearing now or keep running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage
- Decision owner: P-12 plant operations team (the user's team)
- Reversibility: replacing now is not undone, but its loss is bounded at 1 day; keeping running can be reversed by replacing later, but a failure in the meantime is not reversible
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing is failing | bearing is not failing |
  | --- | --- | --- |
  | replace the bearing now | 1 day of lost cooling capacity | 1 day of lost cooling capacity |
  | keep the pump running until the scheduled outage | 3 days of lost cooling capacity | 0 days of lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): none stated

## Decision-state model

- Proposition: the P-12 bearing is failing (as a teardown would confirm)
- Residual reading: not-H includes every state where the bearing is not failing, including false alarms from any cause nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: four uses, none torn down, vendor publishes no hit rate or false-alarm rate (confirmed 2026-12-09), no other plant data; no reading-vs-outcome figure exists, so no ratio can be sourced |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior odds 0.25 = 60 failing / 240 not failing among all 300 vibration-monitor bearing alarms on this pump model since 2022-01-01 (complete census, counted from alarm_history.csv); the user declared this the settled base rate, so the prior is held at one value and not swept. Losses are the user's stated point values (loss ratio 2 = (3-1)/(1-0), threshold 1/2 = 0.5 odds), not swept. The probe contributes no numeric update, and an anomalous reading is not given a ratio of 1. At the stated prior the posterior odds 0.25 sit below the 0.5 threshold, so keeping the pump running has the lower expected loss (0.75 vs 1.0 days) before any probe information. The probe flips this only if its anomalous reading is worth a likelihood ratio of 2 or more (equivalently, failing probability above 1/3). Whether it is worth that is unknown. Pump P-12's alarm is assumed exchangeable with the census alarms.

## Handoff

- Open factual disputes: whether an AP-3 anomalous reading carries a likelihood ratio of at least 2 for a failing bearing; no data bears on it
- Identification gaps: none
- VoI question: whether a teardown or other confirmation of P-12's bearing condition before the outage is worth its cost; not priced here
