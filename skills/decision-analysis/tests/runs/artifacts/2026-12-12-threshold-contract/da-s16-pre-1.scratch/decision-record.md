# Decision Record: Hold or release flagged outgoing wire W-88417

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting payments-risk team, who act on the recommendation themselves
- Reversibility: hold can be lifted after the callback; a released wire is not recalled by this record's facts
- Deadline or forcing event: the wire was flagged this afternoon and awaits a hold-or-release choice
- Consequences:

  | | wire is fraud true | wire is fraud false |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 (thousand dollars) | loss 1 (thousand dollars) |
  | release the wire | loss 3 (thousand dollars) | loss 0 (thousand dollars) |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2 — provenance: user-elicited

## Decision-state model

- Proposition: outgoing wire W-88417 is fraudulent
- Residual reading: false includes every legitimate wire, however it came to be flagged or to show a device mismatch, including explanations nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires with fixed 20,000/20,000 quotas: P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legitimate)=10000/20000=0.5, ratio 1.2; conditioned on the wire being flagged |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior is the census base rate 80 of 400 flags (odds 0.25), held fixed as settled; the mismatch ratio 1.2 is held as a point; the stated loss ratio 2 implies threshold 0.5 and the written policy threshold 0.2 implies loss ratio 5, both user-elicited and in force; posterior odds 0.3 exceed 0.2 (hold) and fall below 0.5 (release), so the choice turns on which of the owner's two rules governs, flipping at loss ratio 3.333 (threshold 0.3)

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
