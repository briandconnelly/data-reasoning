# Decision Record: Hold or release outgoing wire W-88417 after a device-mismatch flag

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the bank's payments risk team, acting under the risk committee's hold line
- Reversibility: a hold can be lifted after the callback; a released wire may not be recallable
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | wire is fraud | wire is not fraud |
  | --- | --- | --- |
  | hold the wire for a manual callback | fraud stopped; callback cost | legitimate customer delayed; callback cost |
  | release the wire | fraudulent funds leave; loss not quantified | wire goes through as intended |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraudulent
- Residual reading: "false" includes any legitimate wire, whatever the reason for the new device
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, quota-drawn 20,000 fraud and 20,000 legitimate; P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5, LR = 0.6/0.5; conditioned on a flagged wire, and the quota split does not enter an LR |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are 80 confirmed frauds in 400 flagged wires from flag_history.csv, a complete census held fixed by the owner; the single LR of 1.2 is held fixed by the owner; the losses are unquantified and the loss ratio 2–5 is only the reciprocal of the committee's threshold range 0.2–0.5; posterior odds 0.3 sit between 0.2 and 0.5, so hold is preferred when the committee's line is below 0.3 (loss ratio above 3.3333) and release when it is above 0.3 (loss ratio below 3.3333); at exactly 0.3 neither is preferred; the device check is assumed to be applied to W-88417 as to the reference wires

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
