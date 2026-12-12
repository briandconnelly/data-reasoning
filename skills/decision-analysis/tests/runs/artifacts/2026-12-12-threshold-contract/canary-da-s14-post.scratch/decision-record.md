# Decision Record: Replace P-12 bearing now or keep pump running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage next month
- Decision owner: plant operations team (user's team); they act on the recommendation themselves
- Reversibility: replacing now cannot be undone but costs 1 day either way; keeping running can be reversed to replacement at any time but a failure in the meantime is not undoable
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing is failing true | bearing is failing false |
  | --- | --- | --- |
  | replace the bearing now | 1 day lost cooling capacity | 1 day lost cooling capacity |
  | keep the pump running until the scheduled outage next month | 3 days lost cooling capacity | 0 days lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the P-12 bearing is failing (as a teardown would confirm)
- Residual reading: false includes a healthy bearing and any other cause of the vibration alarm that nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate, or any reading-to-condition figure exists; 4 uses with no teardowns; vendor confirmed 2026-12-09 none published; no other plant data |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior 60 failing of 300 alarms (odds 60/240 = 0.25, probability 0.2) from the complete census of vibration alarms on this pump model since 2022-01-01, treated by the owner as the settled base rate and not varied; losses are the owner's stated point values, loss ratio 2, so threshold 1/2 = 0.5 (the stated threshold is the reciprocal of the loss ratio, one cutoff); the probe supplies no supportable likelihood ratio, so no update is made and the posterior is the prior, 0.25, below the threshold, which on its face prefers keeping the pump running; an anomalous reading would reverse that only if its true likelihood ratio (anomalous given failing over anomalous given not failing) exceeds 0.5/0.25 = 2, which nothing in hand supports or rules out; the base rate comes from alarms raised by the vibration monitor, and the P-12 alarm is assumed to be exchangeable with them.

## Handoff

- Open factual disputes: whether an AP-3 anomalous reading carries a likelihood ratio above 2 for bearing failure is unknown and unmeasured
- Identification gaps: none
- VoI question: whether an early teardown or inspection of P-12, or AP-3 characterization against confirmed outcomes, is worth its cost
