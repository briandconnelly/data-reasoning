# Decision Record: Roll out new disk firmware fleet-wide this week vs keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet; the loss table is the only cost information
- Deadline or forcing event: none
- Consequences:

  | | firmware carries the advisory defect | firmware does not carry it |
  | --- | --- | --- |
  | roll out fleet-wide this week | loss 12 incident-equivalents | loss 0 |
  | keep piloting another month | loss 2 incident-equivalents | loss 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory VA-0417 write-path defect (per-drive-month event probability 0.04)
- Residual reading: not-H means the build behaves like the fleet baseline (0.01 per drive-month), including any cause of corruption nobody named, since the model has only the two rates
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | 0 events in 60 independent drive-months (pilot-log.csv: 60 rows, 60 distinct drives, all false) | 0.158 | externally-sourced | LR = (1-0.04)^60 / (1-0.01)^60 = (0.96/0.99)^60 = 0.1578. Rates: vendor-advisory.md (0.04, defect, same model, comparable loads) and fleet-baseline.md (0.01, no defect, same model, same loads); independence per README |

- Independence: single item
- Posterior odds: 0.158

## Robustness

- Prior class swept: 1 — provenance: user-elicited
- Loss range swept: 10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Owner's prior (odds 1) and losses (ratio 10, threshold 0.1) are settled point values, so there is no prior or loss range to sweep. Posterior 0.158 exceeds threshold 0.1 by a factor of 1.58. The action would flip only if the LR were at or below 0.1 (equivalently prior odds at or below 0.634 at this LR, or loss ratio at or above 15.8 at this LR); 60 clean drive-months do not reach 0.1, which would need about 75 clean drive-months at the same rates and prior. Zero events is not elimination: it has probability 0.96^60 = 0.086 under the defect. Assumes the two rates are exact applicable probabilities and the 60 trials are independent, as the packet states. Recommendation only; it authorizes nothing.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether another month of piloting (extra drive-months, and the delay cost in incident-equivalents) is worth its price; delay cost is not in the packet, so it is not priced here
