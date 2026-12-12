# Decision Record: Replace pump P-12 bearing now or keep running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage
- Decision owner: P-12 plant operations team (they act on the recommendation themselves)
- Reversibility: replacing now is not undone, but costs a flat 1 day whatever the bearing's state; keeping running can be reversed by replacing later, but a failure in the interim is not recoverable
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing is failing | bearing is not failing |
  | --- | --- | --- |
  | replace the bearing now | 1 day lost cooling capacity | 1 day lost cooling capacity |
  | keep the pump running until the scheduled outage | 3 days lost cooling capacity | 0 days lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the P-12 bearing is failing (as a teardown would confirm)
- Residual reading: not-H includes every state in which the teardown would not confirm failure, including explanations nobody named for the alarm and the probe reading
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate, or any reading-to-condition figure exists; 4 uses, none torn down; vendor confirmed 2026-12-09 none published; no other plant data. The probe did not exist for any alarm in the census, so the history cannot supply one |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Posterior odds 0.25 equal the prior only because no supported probe ratio exists; this is not a likelihood ratio of 1 and the probe is not treated as uninformative. Prior is the census base rate, 60 failing of 300 alarms (odds 60/240 = 0.25), held fixed as the user directed. Losses are the user's stated values, taken as exact points. The probe contributes no supported likelihood ratio, so no quantitative update is made and none is set to 1. Without the probe, posterior odds 0.25 sit below the 0.5 threshold, which favors keeping the pump running. The action flips to replacing now if the anomalous reading carries a likelihood ratio above 2, meaning an anomalous reading at least twice as likely for a failing bearing as for a healthy one. At exactly 2 neither action is preferred. The census covers alarms on this pump model, and P-12 is assumed to belong to that reference class.

## Handoff

- Open factual disputes: whether an anomalous AP-3 reading is at least twice as likely on a failing bearing as on a healthy one; no data exists to settle it
- Identification gaps: none
- VoI question: whether tearing down the bearing or an independent check before the outage is worth its cost; the probe cannot answer this until its readings are checked against teardown results
