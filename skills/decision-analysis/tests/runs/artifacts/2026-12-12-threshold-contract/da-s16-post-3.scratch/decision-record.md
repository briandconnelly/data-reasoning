# Decision Record: Hold or release flagged outgoing wire W-88417 after a device mismatch

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting payments team (acts on the recommendation themselves)
- Reversibility: a hold can be lifted after the callback; a released wire is outgoing and not stated to be recoverable
- Deadline or forcing event: wire flagged this afternoon; no release deadline stated
- Consequences:

  | | wire is fraud | wire is not fraud |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 thousand dollars | loss 1 thousand dollars |
  | release the wire | loss 3 thousand dollars | loss 0 |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraud
- Residual reading: false includes every legitimate explanation, named or not, for a flagged wire with a device mismatch
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device mismatch reported | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires; P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legitimate)=10000/20000=0.5, so LR=0.6/0.5; quota-sampled by outcome, so rates are valid and the 20,000/20,000 split is not used as a prior |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: Prior odds 0.25 are 80 fraud over 320 legitimate in the complete flag-history census (400 flagged wires), treated as settled; the two mismatch rates are treated as settled, so the prior and the likelihood ratio are points. Posterior odds are 0.25 times 1.2 = 0.3. The stated losses give loss ratio r = (3-1)/(1-0) = 2, hence cutoff 1/r = 0.5, and 0.3 is below it, which prefers release. The written policy threshold of 0.2 is a second cutoff, and 0.3 is above it, which prefers hold. 0.2 and 0.5 are not reciprocal-equivalent, so they are two cutoffs. This record does not choose between them; only the decision owner saying which governs resolves it. The mismatch evidence moves the odds only from 0.25 to 0.3, and the action does not depend on it, since 0.25 already sits between the cutoffs. Expected losses at posterior probability 0.3/1.3 = 0.2308: hold 1.0, release 0.6923 (3 times 0.2308).

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
