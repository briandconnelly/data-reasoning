# Decision Record: Hold or release flagged outgoing wire W-88417 after a device mismatch

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting bank team, which acts on the recommendation itself
- Reversibility: a hold can be lifted after the callback; a released wire is not recalled by this record
- Deadline or forcing event: wire W-88417 is pending after this afternoon's flag and device check
- Consequences:

  | | wire is fraud | wire is not fraud |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 (thousand dollars) | loss 1 (thousand dollars) |
  | release the wire | loss 3 (thousand dollars) | loss 0 (thousand dollars) |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraud
- Residual reading: not-fraud includes every legitimate explanation of the flag and the new device, named or not
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, quota-drawn 20,000 fraud and 20,000 legitimate; P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5, so LR = 0.6/0.5; the quota split is not used as a base rate |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: Prior odds 0.25 are 80 fraud over 320 non-fraud in flag_history.csv, a complete census held fixed as settled by the owner. The mismatch rates 0.6 and 0.5 are held fixed as settled by the owner. The stated losses give loss ratio 2 and threshold 0.5, so posterior odds 0.3 prefer release. The written policy threshold 0.2 is a loss ratio of 5 and prefers hold. Both are user-elicited and both are in force, so the swept range is the owner's two stated preferences, and the choice flips at loss ratio 3.3333, threshold 0.3. The history does not record the device check, so conditioning on the check rests on the consortium reference class applying to this bank's flagged wires.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
