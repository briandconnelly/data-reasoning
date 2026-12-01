# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: the storage on-call lead
- Reversibility: not stated in the packet; neither action's undo cost is known
- Deadline or forcing event: noon, 2026-12-01 decision deadline per the request; incident window 2026-11-24 01:40 to 03:10
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes the job never touching the partition and every cause of the loss that nobody named, including the disk controller faults logged on sd1
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the job can modify data only by executing on the host that holds it; the process accounting lists every process that ran on db-03 in the window with its build; the partition was held only on db-03's local disk and no other host could reach it
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was last read successfully at 01:40, queries failed from 02:55, and its files were confirmed gone from db-03 local disk at 03:10 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03 local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The job opens partition files through the local filesystem only, has no network storage client, issues no remote commands, and so modifies data only by executing on the host holding it | evidence/compaction-design.md |
  | Every process that executed on db-03 from 01:40 to 03:10 ran from build 411, and none is a build-412 process or the compaction job | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and has no later deploy; the deploy log is complete for all database hosts since 2026-11-01 | evidence/deploy-log.csv |
  | db-03 controller logged an unrecovered read medium error at 01:52, a failed remap, a failed journal write at 02:31, and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition was lost from db-03 local disk in the window, it was reachable only from db-03, the job can act only by executing on the host holding the data, no build-412 process executed on db-03 in the window and db-03 ran build 411, and the sd1 controller logged faults during the window
- Structural exclusion: the job can modify a partition only by executing on the host that holds it, the orders partition is held only on db-03 and reachable from no other host, and no build-412 process executed on db-03 in the window, so the job could not have written to or deleted its files
- Exclusion assumptions: the process accounting is complete and its build labels are correct; the design description of the job is accurate and has no other access path; the storage topology is accurate; all stated by the packet as verified and undisputed
- Surviving-state possibility: the loss occurred and the job did not touch the partition, which is consistent with the sd1 controller faults and with any unnamed cause; the evidence is possible under proposition false
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; losses are the owner's own in hours of service impact; the exclusion negates only the job-caused proposition and does not identify what did cause the loss

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the partition loss is not identified; the sd1 controller faults are a candidate but no analysis here establishes them as the cause
- VoI question: none
