# Decision Record: Replace P-12 bearing now or keep pump running until next month's outage

## Decision frame

- Route: decide
- Actions: replace the bearing now vs keep the pump running until the scheduled outage
- Decision owner: P-12 plant operations team (they act on the recommendation)
- Reversibility: replacing now cannot be undone, but costs 1 day of lost cooling capacity whatever the bearing's state; keeping running can be revised any day before the outage by replacing then
- Deadline or forcing event: scheduled outage next month
- Consequences:

  | | bearing failing | bearing not failing |
  | --- | --- | --- |
  | replace the bearing now | 1 day lost cooling capacity | 1 day lost cooling capacity |
  | keep the pump running until the scheduled outage | 3 days lost cooling capacity | 0 days lost cooling capacity |

- Favored if true: replace the bearing now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the P-12 bearing is failing
- Residual reading: "not failing" includes a healthy bearing and any cause of the alarm other than a failing bearing, named or not
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | AP-3 acoustic probe read anomalous | none supported | none supported | probe-note.md: no hit rate, false-alarm rate or any reading-to-condition figure exists; 4 uses with no teardowns; vendor confirmed on 2026-12-09 that none is published; no other plant data. Not given LR 1. |

- Independence: single item
- Posterior odds: 0.25

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior is the census base rate, 60 failing of 300 alarms (0.2, odds 0.25), settled by the owner and held as a point, so no prior sweep. Losses are the owner's stated point values (1, 1, 3, 0), giving loss ratio 2 and threshold 0.5. The posterior odds 0.25 is the prior carried forward with no update, since no supported likelihood ratio exists for the probe. On the base rate alone, keeping the pump running is preferred (0.25 < 0.5). It flips to replacing now if the probe's anomalous reading carries a likelihood ratio of at least 2; at exactly 2 neither action is preferred. The probe's real likelihood ratio is unknown, so the data do not show whether it clears 2. This is a recommendation only and authorizes nothing.

## Handoff

- Open factual disputes: how informative an anomalous AP-3 reading is (its likelihood ratio, at least 2 needed to flip); no characterization exists until the vendor's field study next year
- Identification gaps: none
- VoI question: whether tearing down or independently inspecting this bearing, or a teardown of the four earlier AP-3-read bearings, is worth its cost against the 1-to-3 day losses
