# Decision Record: Roll out new disk firmware fleet-wide this week, or keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet; the loss table is taken as the owner's full accounting of consequences
- Deadline or forcing event: none
- Consequences:

  | | firmware carries the defect | firmware does not carry the defect |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 incident-equivalents |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the defect described in vendor advisory VA-0417
- Residual reading: "false" is the build does not carry that defect, including any other undisclosed firmware problem, which is not modeled; the fleet baseline rate describes the not-defect state
- Claim class: descriptive (estimand: whether the build has the advisory's defect, as indicated by per-drive-month corruption rates)
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | pilot: 60 drive-months, 0 with a corruption event | 0.1578 | externally-sourced | LR = (1-0.04)^60 / (1-0.01)^60 = (0.96/0.99)^60. Defect rate 0.04 per drive-month from vendor advisory VA-0417 (same drive model, comparable write loads); no-defect rate 0.01 per drive-month from the fleet integrity-scanner census (same drive model, same write loads as the pilot, two years). Conditioning: 60 distinct drives, one month each, drawn from separate hosts, racks, power feeds and batches, treated as independent trials per the packet; outcome is at least one silent corruption event in the drive-month. |

- Independence: single item
- Posterior odds: 0.1578

## Robustness

- Prior class swept: 1 — provenance: user-elicited
- Loss range swept: 10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Prior odds 1, loss ratio 10 (threshold 0.1) and the two rates are taken as stated; the owner declared the prior and losses settled, so no range was swept. The posterior 0.1578 exceeds the threshold 0.1 by a narrow margin. Outside the stated inputs the action flips at prior odds 0.634 (below 1, e.g. a prior probability of the defect under about 38.8 percent), at loss ratio 6.34, or at a likelihood-ratio product of 0.1 (this pilot gives 0.1578; another 60 clean drive-months at the same rates would multiply it by about 0.158 and take it below 0.1). The independence of the 60 trials and the applicability of both rates are the packet's assertions, not checked here. Rolling out is preferred only if posterior odds fall below 0.1; a verdict recommends and authorizes nothing.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether a further month of piloting is worth its cost; the keep-piloting action's loss in each state already includes the owner's accounting of that cost, and the future pilot's size and signal model are not stated

This block states facts, crossovers, and open questions only.
It does not recommend or prescribe which route a receiving skill takes.
