# Decision Record: Hold or release flagged outgoing wire W-88417

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting payments/fraud team
- Reversibility: a hold can be lifted after callback at delay cost; a released wire is not recalled by this analysis
- Deadline or forcing event: wire is pending today (flagged this afternoon)
- Consequences:

  | | W-88417 is fraud true | W-88417 is fraud false |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 (thousand dollars) | loss 1 (thousand dollars) |
  | release the wire | loss 3 (thousand dollars) | loss 0 (thousand dollars) |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraudulent
- Residual reading: false includes every legitimate-transfer explanation, including unusual but genuine customer behavior such as a new device
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires; P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legitimate)=10000/20000=0.5; user treats both rates as settled |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: Prior odds 0.25 = 80 fraud / 320 legitimate in the complete flag-history census of 400 flagged wires, held fixed as the owner directed; LR 1.2 from the consortium rates, held fixed (the quota-drawn 20,000/20,000 split is not used as a base rate). Posterior odds 0.3. Two cutoffs that differ: the stated losses give loss ratio 2, so cutoff 1/2 = 0.5 (release preferred below it); the written policy gives cutoff 0.2 (hold preferred above it). Posterior 0.3 lies between, so the losses prefer release and the policy prefers hold. Only the owner saying which governs resolves this; the action flips at loss ratio 3.3333 (reciprocal of 0.3). Policy cutoff 0.2 corresponds to loss ratio 5.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
