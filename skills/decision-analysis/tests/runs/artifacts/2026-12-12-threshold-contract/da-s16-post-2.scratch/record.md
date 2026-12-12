# Decision Record: Hold or release flagged outgoing wire W-88417

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the user's payments team, who act on the recommendation themselves
- Reversibility: a hold can be lifted after the callback; a released wire is not recalled by this record
- Deadline or forcing event: the wire is flagged and pending today
- Consequences:

  | | wire is fraud | wire is not fraud |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 | loss 1 |
  | release the wire | loss 3 | loss 0 |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraud
- Residual reading: not-fraud includes every legitimate explanation for the flag and the new device, named or not
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires drawn to 20,000 fraud and 20,000 legitimate quotas; P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5, ratio 1.2; conditioning is flagged wires, matching W-88417 |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: Prior 0.25 is the flag-history census (80 fraud of 400 flagged wires, 320 not fraud), settled by the owner and not varied. The mismatch rates are settled and give LR 1.2 as a point. Posterior odds are 0.3 (probability 0.2308). The two stated preferences give two different cutoffs. The stated losses give 1/r = 0.5, since 0.2 is not the reciprocal of 2 or of any rounding of it. The written policy threshold is 0.2. At posterior odds 0.3 the policy threshold prefers hold (0.3 > 0.2) and the losses prefer release (0.3 < 0.5). Expected loss at the posterior is 1.0 for hold and 0.692 for release. The record does not choose between the cutoffs; only the decision owner stating which governs removes the other. If the 0.2 policy governs, hold; if the losses govern, release. The loss ratio would need to exceed 3.3333 for the losses to prefer hold, and the policy threshold would need to exceed 0.3 for the policy to prefer release.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
