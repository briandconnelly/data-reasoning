# Decision Record: Roll out new disk firmware fleet-wide this week, or keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet; rollout is assumed harder to undo than piloting, but no figure is given
- Deadline or forcing event: this week (rollout option); no other forcing event stated
- Consequences:

  | | firmware carries the defect | firmware does not carry the defect |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 incident-equivalents |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory VA-0417 write-path defect
- Residual reading: "false" means the build does not carry the defect, including any other reason it behaves like baseline firmware; the pilot rate and baseline are assumed to be the only two applicable per-drive-month rates
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | pilot: 0 corruption events in 60 independent drive-months | 0.1578 | externally-sourced | P(0 of 60 \| defect) = 0.96^60 using advisory VA-0417 rate 0.04; P(0 of 60 \| no defect) = 0.99^60 using fleet baseline rate 0.01; same drive model and comparable write loads; count from pilot-log.csv (60 rows, 60 distinct drives, all false); LR = (0.96/0.99)^60 |

- Independence: single item
- Posterior odds: 0.1578

## Robustness

- Prior class swept: 1–1 — provenance: user-elicited
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Holds at the owner's settled point inputs (prior odds 1, loss ratio 10, threshold 0.1); posterior odds 0.1578 exceed the threshold 0.1, so the favored action wins. Outside the swept point, the action flips to rollout if prior odds fall below 0.634 (0.1/0.1578), or if the loss ratio falls below 6.34 (1/0.1578); the owner declared both inputs settled, so no wider class was swept. Assumes the 60 drive-months are independent trials and that 0.04 and 0.01 are the true per-drive-month rates under each state; the advisory and baseline rates are point values with no stated uncertainty. The evidence is weak: 60 trials cannot separate 4% from 1% well (LR 0.158 is about 6.3:1 for no defect), and the zero-event result is what the no-defect state predicts about 55% of the time versus about 9% under the defect. The recommendation is not an authorization to act.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether another month of piloting is worth its cost relative to the 1-incident-equivalent loss it carries if the firmware is clean; not priced here because the packet states no collection cost or signal model

This block states facts, crossovers, and open questions only.
It does not recommend or prescribe which route a receiving skill takes.
