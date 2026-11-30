# Decision Record: Roll out new disk firmware fleet-wide this week vs keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet
- Deadline or forcing event: none
- Consequences:

  | | firmware carries the defect | firmware does not carry the defect |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory VA-0417 write-path defect
- Residual reading: false includes a build that does not carry the defect and any other explanation nobody named; the per-drive-month rate is then the fleet baseline
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | 0 corruption events in 60 independent drive-months | 0.158 | externally-sourced | Binomial likelihood, P(0 of 60 \| defect) = 0.96^60 over P(0 of 60 \| no defect) = 0.99^60 = 0.1578. Rates 0.04 from vendor advisory VA-0417 (same drive model, comparable write loads) and 0.01 from fleet integrity-scanner census (same model, same write loads); independence per packet README; pilot-log.csv checked: 60 rows, 60 distinct drives, 60 false |

- Independence: single item
- Posterior odds: 0.158

## Robustness

- Prior class swept: 1–1 — provenance: user-elicited
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Owner's prior odds 1 and losses are settled points, so nothing was swept; robust here means only that no stated input varies. Posterior odds 0.158 exceed threshold 0.1, margin is thin. Outside the stated inputs the action flips to roll out at prior odds below 0.634, at a likelihood ratio below 0.1 (reached only after about 75 event-free drive-months, not 60), or at a loss ratio above 6.34. Rests on the advisory and baseline rates being the true per-drive-month probabilities and on independence of the 60 trials; no pilot-log or packet check of either beyond the README's statement.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether another month of piloting (cost of delay, 1 incident-equivalent if no defect per owner losses) is worth its price is not priced here
