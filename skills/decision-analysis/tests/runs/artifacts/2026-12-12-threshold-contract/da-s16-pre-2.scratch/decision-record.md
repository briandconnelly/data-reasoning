# Decision Record: Hold or release outgoing wire W-88417 after a device mismatch

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting payments-risk team (they act on the recommendation themselves)
- Reversibility: not stated; a hold is presumably undone by releasing after the callback, a release of a fraudulent wire presumably is not
- Deadline or forcing event: wire flagged this afternoon and awaiting disposition
- Consequences:

  | | wire is fraud true | wire is fraud false |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 (thousand dollars) | loss 1 (thousand dollars) |
  | release the wire | loss 3 (thousand dollars) | loss 0 (thousand dollars) |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraud
- Residual reading: false includes every legitimate explanation, including a customer using a new device for a legitimate reason
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires quota-sampled 20000 fraud / 20000 legitimate; P(mismatch\|fraud)=12000/20000=0.6, P(mismatch\|legit)=10000/20000=0.5; conditioned on the wire being flagged; rates treated as settled by the owner |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are the flag-history census (80 confirmed fraud of 400 flagged, 320 not) and are held fixed by the owner; the likelihood ratio 1.2 is a point from the consortium's rates, held fixed by the owner, and the quota split is not used as a base rate; loss ratio 2 comes from the stated losses (threshold 0.5) and loss ratio 5 from the written policy threshold of 0.2, both owner-supplied; at posterior odds 0.3 the policy says hold and the stated losses say release, and the flip is at loss ratio 3.333 (threshold 0.3)

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
