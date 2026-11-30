# Decision Record: Roll out new disk firmware fleet-wide this week, or keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet
- Deadline or forcing event: none
- Consequences:

  | | firmware carries the defect true | firmware carries the defect false |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 incident-equivalents |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalents |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory VA-0417 write-path defect
- Residual reading: false means the build does not carry that defect, including any other reason the pilot saw no events
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | pilot: 0 corruption events in 60 independent drive-months | 0.1578 | externally-sourced | LR = (1-0.04)^60 / (1-0.01)^60 = (0.96/0.99)^60. 0.04 from vendor-advisory.md (vendor fleet census, same drive model, comparable write loads); 0.01 from fleet-baseline.md (two-year integrity-scanner census, same drive model and write loads). Conditioning: 60 distinct drives, one month each, independent trials per README |

- Independence: single item
- Posterior odds: 0.1578

## Robustness

- Prior class swept: 1–1 — provenance: user-elicited
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Prior odds 1 and losses (ratio 10) are the owner's settled inputs and were not swept, per the owner's instruction. Zero events is not a structural exclusion, since it has probability 0.0864 under the defect and 0.5472 without it, so both states stay live. The LR rests on the stated per-drive-month rates being applicable to the pilot and on the 60 trials being independent. Posterior odds 0.1578 exceed threshold 0.1, so the favored action holds. Outside the swept class, the action would flip at prior odds of about 0.634 or below, at a loss ratio of about 6.34 or above, or at an LR product of 0.1 or below, which zero events would reach only after about 75 clean drive-months.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
