# Decision Record: Hold or release flagged outgoing wire W-88417

## Decision frame

- Route: decide
- Actions: hold the wire for a manual callback vs release the wire
- Decision owner: the requesting payments/fraud-operations team, which acts on the recommendation
- Reversibility: not stated by the owner; a released wire's loss is carried in the loss table
- Deadline or forcing event: wire is flagged and pending this afternoon's decision
- Consequences:

  | | wire is fraud true | wire is fraud false |
  | --- | --- | --- |
  | hold the wire for a manual callback | loss 1 (thousand $) | loss 1 (thousand $) |
  | release the wire | loss 3 (thousand $) | loss 0 (thousand $) |

- Favored if true: hold the wire for a manual callback
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.2 — provenance: user-elicited

## Decision-state model

- Proposition: wire W-88417 is fraudulent
- Residual reading: false includes every legitimate explanation, including unusual but genuine customer behavior nobody named
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | device check reported a mismatch | 1.2 | externally-sourced | device_reference.csv, consortium census of flagged wires, fixed 20,000/20,000 quotas: P(mismatch given fraud)=12000/20000=0.6, P(mismatch given legit)=10000/20000=0.5; LR=0.6/0.5; quota split is not used as a base rate; conditioning on flagged wires |
  
- Independence: single item
- Posterior odds: 0.3

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at loss ratio 3.3333

## Verdict

- Verdict: loss-sensitive
- Recommended action: returned to owner
- Conditions: Prior odds 0.25 from flag_history.csv census (80 fraud of 400 flagged wires, 80/320), treated by the owner as settled and not varied; LR 1.2 from the consortium reference rates 0.6 and 0.5, treated by the owner as settled and not varied. The two stated preferences are two different cutoffs: the loss ratio 2 gives cutoff 1/2 = 0.5 (release preferred below it) and the written policy threshold 0.2 (hold preferred above it); they are not reciprocals. Posterior odds 0.3 lie between them, so the losses prefer release and the policy prefers hold. Only the decision owner saying which governs resolves it; the record does not choose. If the loss ratio governs, release; if the policy threshold governs, hold. Loss ratio would have to exceed 3.3333 (loss of release-if-fraud net of hold, over the hold-if-legit cost) to agree with the policy at these odds.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
