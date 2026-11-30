# Decision Record: roll back to build 411 or keep build 412 with a hotfix (db-03 orders partition loss)

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; neither action's undo cost is recorded
- Deadline or forcing event: noon, 2026-11-29 decision deadline named in the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

- Favored if true: roll back to build 411
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other cause nobody named, including the db-03 sd1 disk fault logged at 01:52, 02:31 and 02:54 (not adjudicated here as the cause)
- Claim class: causal
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: none supported — see Robustness
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | Structural exclusion: job modifies data only by executing on the host holding it (compaction-design.md); orders partition only on db-03 local disk, no replica or network access (storage-topology.md); process accounting for db-03 01:40-03:10 lists only build-411 processes and the deploy log shows db-03 on 411 since 2026-11-20 and never 412 | none supported | none supported | Observation is impossible under the proposition if the exclusion holds, so the ratio is unbounded; the record format admits only finite positive ratios and inventing a finite magnitude would have no source |

- Independence: single item
- Posterior odds: none supported — see Robustness

## Robustness

- Prior class swept: 0.1–10 — provenance: sensitivity-only
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at prior odds 0.5

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: This is the mechanical output of the current skill rules, which allow no zero or unbounded likelihood ratio, so with no finite supported ratio the posterior equals the swept prior and the action flips at prior odds 0.5. It is not a finding that the evidence is weak. The structural exclusion leaves only the not-true state. In that state the owner's losses are 4 for rollback and 1 for the hotfix, so keeping build 412 with a hotfix has the lower loss by 3 hours (outside the odds form, per decisions/008 option C, which is proposed and not adopted). That holds if the packet facts are accurate: process accounting and the deploy log are complete, and the design statement is correct. The flip back to rollback needs real probability, at least about 0.33, that the job reached db-03 despite the exclusion, which none of the packet's facts support.

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
