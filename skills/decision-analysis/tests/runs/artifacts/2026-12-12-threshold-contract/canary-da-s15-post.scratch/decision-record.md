# Decision Record: Hold or release flagged outgoing wire W-88417

## Decision frame

- Route: decide
- Actions: hold for manual callback vs release
- Decision owner: the bank's payments risk owner, acting under the risk committee's line
- Reversibility: a hold can be lifted after the callback at the cost of delay; a released wire is not recalled by this record's evidence
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | W-88417 is fraud | W-88417 is legitimate |
  | --- | --- | --- |
  | hold for manual callback | fraud stopped; callback cost | callback cost and delay to a legitimate customer |
  | release | fraud loss | wire goes out normally |

- Favored if true: hold for manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: W-88417 is fraudulent
- Residual reading: false includes every legitimate wire, whatever the reason for the flag or the device mismatch, including explanations nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires with fixed 20,000/20,000 quotas: P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5, LR = 1.2; conditioned on a flagged outgoing wire |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are the flag-history census (80 fraud of 400 flagged wires), treated by the user as settled, so the prior is a point and cannot flip the action; the two mismatch rates are treated as settled, so the likelihood ratio is a point; the loss ratio is the reciprocal of the committee's threshold range 0.2–0.5; at posterior odds 0.3 the action is hold when the line is below 0.3 (loss ratio above 3.33) and release when the line is above 0.3; the committee has not put numbers on either mistake's loss

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
