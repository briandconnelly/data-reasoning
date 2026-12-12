# Decision Record: Replace P-12 bearing now or keep running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage next month
- Decision owner: P-12 plant operations (the user's team)
- Reversibility: not stated in the evidence; replacing now is not undone, keeping running can still be switched to replacing later
- Deadline or forcing event: this morning's bearing alarm; scheduled outage next month
- Consequences:

  | | bearing is failing true | bearing is failing false |
  | --- | --- | --- |
  | replace the bearing now | loss 1 day of lost cooling capacity | loss 1 day of lost cooling capacity |
  | keep the pump running until the scheduled outage next month | loss 3 days of lost cooling capacity | loss 0 days of lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the bearing on P-12 is failing (as a teardown would confirm)
- Residual reading: false includes a healthy bearing and any other cause of the alarm nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate or any reading-to-condition figure exists (vendor confirmed 2026-12-09); 4 uses, none torn down; no outside data |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior is the census base rate 60 failing of 300 alarms (0.2, odds 0.25), held fixed as the user instructed; losses are the user's point values giving cutoff 1/r = 0.5; both are belief-grade point values so neither prior nor loss can flip the action. The probe supplies no supportable likelihood ratio, so no update is made and its anomalous reading is not treated as LR 1 either. Census reference class is bearing alarms from the vibration monitors on this pump model since 2022-01-01; P-12's alarm is assumed exchangeable with them. Keep running is preferred at the un-updated posterior; the action flips only if the probe's true LR for an anomalous reading exceeds 2 (0.5 / 0.25).

## Handoff

- Open factual disputes: the probe's likelihood ratio for an anomalous reading (hit rate over false-alarm rate) is unknown and is the one thing that could change the verdict
- Identification gaps: none
- VoI question: whether a teardown or inspection of P-12 (or AP-3 characterization against torn-down bearings) before the outage is worth its cost; not priced here
