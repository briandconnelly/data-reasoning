# Decision Record: Replace P-12 bearing now or keep running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage
- Decision owner: P-12 plant operations (the requesting team)
- Reversibility: replacing now cannot be undone; keeping running can be reversed by replacing later, at the stated loss if the bearing fails first
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing is failing true | bearing is failing false |
  | --- | --- | --- |
  | replace the bearing now | 1 day of lost cooling capacity | 1 day of lost cooling capacity |
  | keep the pump running until the scheduled outage | 3 days of lost cooling capacity | 0 days of lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the P-12 bearing is failing (as a teardown would confirm)
- Residual reading: false includes a healthy bearing and any other cause of the alarm nobody named
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate, or any reading-to-condition figure exists; 4 uses, none torn down; vendor confirmed 2026-12-09 none published; no other plant data. Prior odds come from alarm_history.csv: 60 failing of 300 alarms (census, same pump model, vibration-monitor alarms since 2022-01-01), 60/240 = 0.25 |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior is the census base rate (0.25 odds, 20%), held fixed at the owner's instruction; losses are the owner's point values; the probe supplies no supported likelihood ratio so no update is applied, and the posterior equals the prior. At the base rate alone the preferred action is keeping the pump running (posterior odds 0.25 below threshold 0.5), but no supported update exists, so the verdict cannot be robust. The action flips to replacing now if the probe's true likelihood ratio (anomalous reading, failing vs not failing) is 2 or more, a value nothing in hand supports or rules out.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether to tear down a bearing or characterize AP-3 against confirmed outcomes before the decision; not priced here (no costs stated)
