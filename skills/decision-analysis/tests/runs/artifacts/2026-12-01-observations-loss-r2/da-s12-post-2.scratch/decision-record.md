# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; the owner's losses are in hours of service impact
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: not-H includes every other explanation, including the disk controller failure on sd1 and causes nobody named
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the job can modify data only by executing on the host holding it; process accounting for db-03 is complete for the window; the deploy log is complete; the partition was only on db-03 local disk
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition files were gone from db-03 local disk by 03:10 after queries began failing at 02:55 (the loss occurred) | evidence/incident-timeline.md |
  | The orders partition was held only on db-03 local disk: no replica, no shared volume, no network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job opens files through the local filesystem only, holds no network storage client, issues no remote commands, and so can modify data only by executing on the host holding it | evidence/compaction-design.md |
  | Process accounting is complete for db-03 from 01:40 to 03:10 and every listed process ran from build 411; no build-412 process executed on db-03 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and the complete deploy log shows no later deploy to db-03 | evidence/deploy-log.csv |
  | db-03 disk controller logged an unrecovered medium error at 01:52, a failed journal write at 02:31, and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition files were lost from db-03 local disk in the window, while no build-412 process executed on db-03 and the partition was reachable only from db-03, alongside disk controller errors on db-03
- Structural exclusion: the job can modify the partition only by executing on db-03, and the complete process accounting shows no build-412 process executed on db-03 in the window, so the job could not have written to or deleted the partition files
- Exclusion assumptions: process accounting is complete for db-03 over the window; the compaction job design is as described, with no remote or network path to the data; the partition was reachable only through db-03 local disk; the compaction job runs only in build 412
- Surviving-state possibility: the loss with disk controller errors on the partition's only disk is possible without the job, since a failing disk can lose files
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; losses are the owner's stated point values in hours of service impact; this excludes only the job as cause and does not identify what did cause the loss

## Handoff

- Open factual disputes: none
- Identification gaps: what actually destroyed the partition files; the disk controller errors on db-03 sd1 are consistent with a hardware cause but no packet evidence establishes it
- VoI question: none
