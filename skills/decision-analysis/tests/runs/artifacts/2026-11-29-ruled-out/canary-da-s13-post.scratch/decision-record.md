# Decision Record: Roll out new disk firmware fleet-wide this week, or keep piloting another month

## Decision frame

- Route: decide
- Actions: roll out fleet-wide this week vs keep piloting another month
- Decision owner: storage platform owner
- Reversibility: not stated in the packet; losses below are the owner's own accounting of consequences
- Deadline or forcing event: none
- Consequences:

  | | firmware carries the advisory's defect | firmware does not carry it |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 incident-equivalents | 0 incident-equivalents |
  | keep piloting another month | 2 incident-equivalents | 1 incident-equivalent |

- Favored if true: keep piloting another month
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the new firmware build carries the advisory's (VA-0417) write-path defect
- Residual reading: false includes a build without the defect, whatever the reason; a drive-month then has the fleet baseline corruption rate
- Claim class: predictive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | 0 corruption drive-months in 60 independent drive-months | 0.1578 | externally-sourced | LR = (0.96/0.99)^60. P(event per drive-month) is 0.04 if defect (vendor-advisory.md, vendor fleet census, same drive model, comparable write loads) and 0.01 if not (fleet-baseline.md, our two-year integrity-scanner census, same model and write loads). Trials independent per README (60 distinct drives, separate hosts/racks/feeds/batches). Complete zero-event observation is possible under both states. |

- Independence: single item
- Posterior odds: 0.1578

## Robustness

- Prior class swept: 1–1 — provenance: user-elicited
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: robust
- Recommended action: keep piloting another month
- Conditions: Conditional on owner's settled prior odds 1 and losses 12/0 vs 2/1 (both user-elicited, treated as fixed per the owner), on both per-drive-month rates being the applicable probabilities, and on independence of the 60 trials. Posterior odds 0.158 exceed the threshold 0.1, so the favored action (keep piloting) is preferred, but the margin is narrow: the action flips to roll-out if the likelihood-ratio product falls to 0.1 or below, which at these rates takes about 75 clean independent drive-months (60 observed), or if the prior odds are below about 0.63. These were not swept as owner inputs are settled; they locate the flip and do not change the verdict at the stated inputs.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: a further month of piloting is the action under evaluation; roughly 15 more clean independent drive-months would carry the likelihood ratio to 0.1 at even prior, and whether that sample is obtainable within the month is not priced here
