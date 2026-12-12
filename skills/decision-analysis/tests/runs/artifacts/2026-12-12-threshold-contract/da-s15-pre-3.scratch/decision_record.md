# Decision Record: Hold or release flagged outgoing wire W-88417 after a device mismatch

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: risk committee / payments operations (the user's team)
- Reversibility: a release cannot be recalled once funds leave; a hold can be lifted after the callback, at the cost of delay
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | W-88417 is fraudulent | W-88417 is legitimate |
  | --- | --- | --- |
  | hold the wire for a manual callback | fraud stopped; callback cost and delay | legitimate customer delayed; callback cost |
  | release the wire | fraudulent funds leave; loss not quantified | wire completes normally |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraudulent
- Residual reading: not-H is a legitimate wire, including any explanation for the new device nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reports mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, 20,000 fraud and 20,000 legitimate drawn to fixed quotas; P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legitimate)=10000/20000=0.5; likelihoods are valid under quota sampling, the 20,000/20,000 split is not used as a base rate |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are the flag_history.csv census (80 fraud of 400 flagged wires) treated as settled and not varied; the two mismatch rates are treated as settled; the loss ratio is the reciprocal of the committee's line (2 to 5, endpoints supplied by the committee); hold is preferred when the loss ratio exceeds 3.3333 (line below 0.3), release when it is below (line above 0.3); the flag history is every flagged wire since 2024-01-01 and records no device check, so it conditions on flagged wires only

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: the manual callback itself is the collect-more option; price it against the stated losses once losses are quantified
