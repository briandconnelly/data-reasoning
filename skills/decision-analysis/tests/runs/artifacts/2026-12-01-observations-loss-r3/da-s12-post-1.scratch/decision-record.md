# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; neither action's undo cost is evidenced
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted orders-partition files on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, named or not (for example the db-03 sd1 disk fault logged in the window), and says nothing about what did cause it
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the job can modify data only by executing on the host that holds it; the orders partition was held only on db-03 local disk and was unreachable from any other host; process accounting is complete for db-03 over the window and records every process's build; the deploy log is complete and shows db-03 on build 411 since 2026-11-20
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: last read OK 01:40, queries failing 02:55, files confirmed gone from db-03 local disk at 03:10 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03 local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The build-412 job opens partition files through the local filesystem only, has no network storage client and issues no remote commands, so it can modify data only by executing on the host that holds it | evidence/compaction-design.md |
  | Every process on db-03 from 01:40 to 03:10 ran from build 411, and none is the compaction job; the accounting is complete | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20T14:00 and received no later deploy; build 412 went to db-01, db-02, db-04 and db-05 on 2026-11-23T14:00 | evidence/deploy-log.csv |
  | db-03's sd1 controller logged an unrecovered read medium error and a failed remap at 01:52, a failed filesystem journal write at 02:31 and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition existed only on db-03's local disk and was lost in the window; the build-412 job can change data only by running on the host that holds it; nothing on db-03 in the window ran build 412 (db-03 was on build 411 throughout, and the accounting lists no compaction process); db-03's disk logged hardware faults in the same window
- Structural exclusion: the job can modify the partition only by executing on db-03, and no build-412 process executed on db-03 in the window, so the job wrote to or deleted nothing there; the observed loss is possible whether or not the job acted, so the proposition is excluded by mechanism and not by frequency
- Exclusion assumptions: the process accounting and deploy log are complete as the on-call lead verified; the compaction job exists only in build 412; the design description is accurate that the job has no remote path to storage; the job's write path would show up as a process in the accounting
- Surviving-state possibility: the loss happened, which is possible without the job, and the sd1 medium error, journal write failure and device reset in the window are a mechanism that does not involve the job
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds under the exclusion assumptions above and the owner's losses (hours of service impact, 4 for rollback and 1 for hotfix if the job did not act); the difference is first row minus second, 4 − 1 = 3, above 0, so the second row's action is recommended; the exclusion licenses only the claim that the job did not write to or delete these files, and does not say what caused the loss; this recommends and does not authorize executing either action

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the loss of the orders partition; the sd1 log is consistent with a disk fault but no packet evidence ties it to the file loss
- VoI question: none
