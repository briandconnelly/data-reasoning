# Decision Record: Roll out new disk firmware fleet-wide this week or keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet; the owner's losses are taken as the full cost of each action
- Deadline or forcing event: rollout proposed for this week
- Consequences:

  | | firmware carries the defect | firmware does not carry the defect |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 incident-equivalents |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory's write-path defect (VA-0417)
- Residual reading: false means the build does not carry the defect, including any unnamed reason the pilot shows no events; the rates for each state are the packet's stated applicable per-drive-month probabilities
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | 60 independent drive-months, 0 with a corruption event | 0.158 | externally-sourced | (0.96/0.99)^60 = 0.1578; P(no event) = 0.96 under defect (vendor-advisory.md, vendor fleet census, same drive model, comparable write loads) vs 0.99 without (fleet-baseline.md, own fleet census, same model and write loads); 60 distinct drives from separate hosts, racks, power feeds, batches (README.md) |

- Independence: single item
- Posterior odds: 0.158

## Robustness

- Prior class swept: 1–1 — provenance: user-elicited
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Prior odds 1 and losses are the owner's settled inputs, taken as points, so no prior or loss sweep exists. The two rates are the packet's stated per-drive-month probabilities, taken as exact, so the likelihood ratio is a point. Zero events does not eliminate the defect state: 0.96^60 = 0.085 is the chance of a clean pilot under the defect. Posterior odds 0.158 are only 1.58 times the 0.1 threshold. Holding everything else fixed, the action flips only if the likelihood ratio product falls to 0.1 or lower, which takes about 75 clean independent drive-months (0.96/0.99)^n at n = 75 (15 more than observed). If either rate carries real uncertainty, the verdict is not robust to it; the packet supplies no such range.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: whether additional clean drive-months, about 15 more under the same independence design, are worth the cost of delay; not priced here since no collection cost was stated
