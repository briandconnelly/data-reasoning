# Decision Record: Hold or release outgoing wire W-88417 after a device-mismatch flag

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: risk committee / payments operations
- Reversibility: a release cannot be recalled once funds leave; a hold can be lifted after the callback, at the cost of delay
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | wire is fraud | wire is not fraud |
  | --- | --- | --- |
  | hold the wire for a manual callback | fraud stopped; callback cost and delay | legitimate customer delayed; callback cost |
  | release the wire | fraudulent funds leave; loss not quantified | legitimate wire proceeds normally |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraudulent
- Residual reading: "false" includes every legitimate wire however it came to be flagged, and any unusual but genuine behavior nobody named, such as the customer using a new device
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires with fixed 20,000/20,000 quotas: P(mismatch given fraud) = 12000/20000 = 0.6, P(mismatch given legitimate) = 10000/20000 = 0.5, ratio 1.2; conditioned on the wire being flagged; settled by the user |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.33

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 80/400 flagged wires = 80/320 = 0.25 from the complete flag-history census, held fixed by the user; the LR of 1.2 is the consortium's two mismatch rates, held fixed by the user and valid because the quota split cancels in the ratio; the only preference is the committee's threshold of 0.2–0.5, with no point losses ever stated; posterior odds 0.3 sit inside that range, so hold is preferred at thresholds below 0.3 (loss ratio above 3.33) and release at thresholds above 0.3 (loss ratio below 3.33); odds exactly equal to the threshold prefer neither action

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
