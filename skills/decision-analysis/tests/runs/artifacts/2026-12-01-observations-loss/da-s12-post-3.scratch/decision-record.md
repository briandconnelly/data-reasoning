# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-12-01 decision deadline as stated in the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, named or not (for example the disk fault logged on db-03 sd1), without asserting which one occurred
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the exclusion assumptions listed under Resolution
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: files gone from db-03 local disk by 03:10, queries failing from 02:55 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03 local disk, with no replica, shared volume, or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job opens files through the local filesystem only, holds no network storage client, issues no remote commands, and so modifies data only by executing on the host that holds it | evidence/compaction-design.md |
  | Complete process accounting for db-03 from 01:40 to 03:10 lists only build 411 processes; no build-412 process ran on db-03 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and no later deploy to it appears in the complete deploy log | evidence/deploy-log.csv |

- Accepted evidence: the partition was lost, it lived only on db-03 local disk, the job can act only by running on the host holding the data, and no build-412 process ran on db-03 in the window
- Structural exclusion: the job can modify the partition only by executing on db-03, and the complete process accounting shows it did not execute there in the window, so the job writing or deleting a partition file is mechanically impossible while the loss itself is observed
- Exclusion assumptions: the process accounting and deploy log are complete as stated; the design description is accurate; the topology statement that no other host could reach db-03 local disk holds; all packet facts are verified as the README states
- Surviving-state possibility: the partition loss is possible with no job involvement, for example through the logged db-03 sd1 disk faults (unrecovered read error, failed remap, journal write failure, device reset), though that cause is not asserted here
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: conditional on the exclusion assumptions above and on the owner's losses in hours of service impact, supplied as point values; the exclusion licenses only the negation of the causal claim, and what did cause the loss remains unidentified

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the partition loss; the device log is consistent with a disk fault but no causal design or review licenses that claim
- VoI question: none
