# Decision Record: Replace P-12 bearing now or keep pump running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage
- Decision owner: P-12 plant operations team (the user's team)
- Reversibility: replacing now cannot be undone but costs 1 day of cooling capacity either way; keeping running can be reversed by replacing later, but a failure in the interim costs 3 days
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing is failing true | bearing is failing false |
  | --- | --- | --- |
  | replace the bearing now | 1 day lost cooling capacity | 1 day lost cooling capacity |
  | keep the pump running until the scheduled outage | 3 days lost cooling capacity | 0 days lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the P-12 bearing is failing (as a teardown would confirm)
- Residual reading: false includes a bearing that is not failing for any reason, including explanations nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate, or reading-to-condition figure exists; 4 uses, none torn down; vendor confirmed none published (2026-12-09); no other plant data |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 60/240 = 0.25 from the complete alarm census (alarm_history.csv, 300 alarms, 60 failing), treated as settled and not varied per the owner; losses are owner-stated point values (loss ratio 2, cutoff 1/2 = 0.5); the AP-3 reading carries no supportable likelihood ratio, so the posterior is the un-updated prior; the census is of alarms on this pump model, assumed to be the right reference class for this alarm; at exactly LR 2 neither action is preferred

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether a teardown or other confirmatory inspection of P-12 before the outage is worth its cost against a worst-case loss gap of 2 days
