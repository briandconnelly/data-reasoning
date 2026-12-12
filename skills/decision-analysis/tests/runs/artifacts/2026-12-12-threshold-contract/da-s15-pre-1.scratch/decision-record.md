# Decision Record: Hold or release flagged outgoing wire W-88417 after a device mismatch

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the user's payments risk function, acting on the risk committee's line
- Reversibility: a hold can be lifted after the callback at the cost of delay; a released wire cannot be recalled with certainty
- Deadline or forcing event: the wire must go before the committee narrows its line
- Consequences:

  | | wire is fraudulent | wire is legitimate |
  | --- | --- | --- |
  | hold the wire for a manual callback | fraud stopped; callback effort and delay | legitimate customer delayed; callback effort |
  | release the wire | fraud loss paid out | legitimate wire goes through on time |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraudulent
- Residual reading: not-fraud includes every legitimate wire, with the device mismatch explained by anything other than fraud (new phone, travel, new browser)
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires at fixed 20,000/20,000 quotas; P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legit)=10000/20000=0.5; conditioned on a flagged wire |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.33

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 (80 fraud of 400 flagged wires, census, held fixed by the owner) and the likelihood ratio 1.2 (consortium rates, held fixed by the owner) are points. The loss range is the committee's line of 0.2 to 0.5 restated as loss ratio 2 to 5, not a measured cost of either mistake. Posterior odds 0.3 exceed the threshold at loss ratio below 3.33 (threshold below 0.3), which favors hold, and fall below it above 3.33, which favors release. Assumes W-88417 resembles the flagged wires in both files.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
