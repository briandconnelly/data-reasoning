# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-11-29 decision deadline set in the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation nobody named for the loss, including the sd1 disk fault logged on db-03
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the compaction job can modify data only by executing on the host that holds it; the process accounting and deploy log are complete; the orders partition existed only on db-03's local disk
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The compaction job opens partition files through the local filesystem only, holds no network storage client, issues no remote commands, so it modifies data only by executing on the host that holds that data | evidence/compaction-design.md |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume, or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | db-03 was deployed with build 411 on 2026-11-20 and never redeployed; every other host got 412 on 2026-11-23 | evidence/deploy-log.csv |
  | Every process executed on db-03 from 01:40 to 03:10 on 2026-11-24 ran from build 411, and the list is complete | evidence/process-accounting.csv |

- Accepted evidence: the job can change the partition only by running on db-03; db-03 held only build 411 and ran only build-411 processes throughout the window, so no build-412 job process ran on db-03 in the window
- Structural exclusion: the job's write or delete requires it to execute on db-03, and the complete accounting shows no build-412 process executing on db-03 in the window, so the job writing or deleting a partition file is mechanically impossible
- Exclusion assumptions: the design description of the job is accurate; the accounting and deploy log are complete as stated; the partition lived only on db-03's local disk; build 411 contains no copy of the compaction job
- Surviving-state possibility: the partition loss is possible without the job, since the db-03 device log shows an unrecovered medium error at 01:52, a failed journal write at 02:31 and a device reset at 02:54, just before queries began failing at 02:55
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; the owner's losses (4 and 1 hours of service impact) are taken as supplied by the storage on-call lead, with no rounding stated; the recommendation licenses only the negation that the job caused the loss, not any claim about what did

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the loss is not identified; the device log is consistent with a sd1 disk fault but no design here licenses that as the cause
- VoI question: none
