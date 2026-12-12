# Decision Record: Hold or release outgoing wire W-88417 after device mismatch

## Decision frame

- Route: decide
- Actions: hold for manual callback vs release
- Decision owner: risk committee
- Reversibility: a hold can be lifted after the callback; a released wire is not recalled by this analysis
- Deadline or forcing event: the wire has to go before the committee narrows its line
- Consequences:

  | | W-88417 is fraud | W-88417 is not fraud |
  | --- | --- | --- |
  | hold for manual callback | fraud stopped; callback cost | legitimate customer delayed; callback cost |
  | release | fraud loss | none; wire goes out |

- Favored if true: hold for manual callback
- Loss ratio: 2–5 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraudulent
- Residual reading: false includes every legitimate explanation for the flag and the new device, named or not
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, fixed 20,000/20,000 quotas; P(mismatch given fraud)=12000/20000=0.6 over P(mismatch given legit)=10000/20000=0.5 |

- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–5 — provenance: user-elicited
- Crossover: flips at loss ratio 3.33

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: prior is the census rate 80/400 (odds 0.25), settled by the user and held as a point; mismatch rates are settled consortium counts, so the ratio is a point 1.2; threshold range 0.2–0.5 is the committee's stated line, and 1/r gives the same range as loss ratio 2–5; posterior 0.3 lies inside that range, so hold at thresholds below 0.3 and release above 0.3; the prior is applied as the base rate for flagged wires, which assumes W-88417 resembles the flag history

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
