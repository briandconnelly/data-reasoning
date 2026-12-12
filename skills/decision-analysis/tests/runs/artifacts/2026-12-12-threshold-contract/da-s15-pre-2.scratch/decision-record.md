# Decision Record: Hold or release outgoing wire W-88417 after a device-mismatch report

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the bank's payments risk function, acting on the risk committee's line
- Reversibility: a hold can be lifted after the callback, at a delay cost; a released wire is not recalled by us if it is fraud
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | W-88417 is fraud true | W-88417 is fraud false |
  | --- | --- | --- |
  | hold the wire for a manual callback | fraud stopped; callback effort spent | legitimate customer delayed; callback effort spent |
  | release the wire | fraud loss paid out | legitimate wire completes with no delay |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraudulent
- Residual reading: "false" is a flagged wire the investigation would confirm legitimate, including any explanation for the flag and device change nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, fixed 20,000 fraud / 20,000 legitimate quotas; P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5; LR = 0.6/0.5 |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior is the flag-history census rate, 80 fraud of 400 flagged wires (odds 80/320 = 0.25), held fixed as settled and not swept; the two mismatch rates are held fixed as settled, so the LR is the point 1.2; the loss ratio is not known and only the committee's threshold range 0.2–0.5 (loss ratio 1/threshold, 2–5) is available; the posterior 0.3 lies inside that range; hold is preferred when the committee line is below 0.3 (loss ratio above 3.3333) and release when the line is above 0.3 (loss ratio below 3.3333); a line of exactly 0.3 prefers neither; the census base rate applies to flagged wires and W-88417 is assumed exchangeable with them

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
