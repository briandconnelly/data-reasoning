# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; the owner's losses are in hours of service impact
- Deadline or forcing event: noon, as stated in the request, date not stated (incident window 2026-11-24 01:40 to 03:10)
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation nobody named or named, such as the db-03 sd1 disk fault logged in the window, and any process other than the job
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the job can modify data only by executing on the host that holds it; the process accounting lists every process that executed on db-03 in the window; the deploy log lists every deploy to every database host since 2026-11-01; the orders partition was only on db-03's local disk and no other host could reach it
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: files gone from db-03's local disk, last good read 01:40, queries failing from 02:55, confirmed gone 03:10 | evidence/incident-timeline.md |
  | The partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The job opens files through the local filesystem only, holds no network storage client and issues no remote commands, so it can modify data only by executing on the host that holds that data | evidence/compaction-design.md |
  | db-03 was deployed build 411 on 2026-11-20T14:00 and has no later deploy; the log is complete for every database host since 2026-11-01 | evidence/deploy-log.csv |
  | Every one of the 76 process rows on db-03 from 01:40 to 03:10 (complete list) ran from build 411; none is the compaction job or build 412 | evidence/process-accounting.csv |
  | db-03's sd1 controller logged an unrecovered medium error at 01:52, failed remapping, a journal write failure at 02:31 and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition files were lost from db-03's local disk, they existed only there, the job can modify data only by executing on db-03, and no build-412 process executed on db-03 in the window (db-03 ran only build 411 and the accounting is complete), together with the sd1 controller fault log
- Structural exclusion: the job can modify partition files only by executing on db-03, and the complete deploy log and process accounting show no build-412 process executed on db-03 in the window, so a write or delete by the job is mechanically impossible
- Exclusion assumptions: the deploy log and process accounting are complete as the packet states and verified by the on-call lead; the job's design description is accurate, so it has no remote path; the partition was reachable only from db-03; the job is identified by build 412 in the accounting
- Surviving-state possibility: the loss is possible without the job, since db-03 ran only build 411 processes and its disk controller logged unrecovered medium errors, a failed journal write and a device reset in the window
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; the losses are the owner's own, in hours of service impact; this licenses only the negation that the job did not write to or delete the partition files, not any claim about what did

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the partition loss is not identified; the sd1 controller log is consistent with a disk fault but no review or adjudication has established it
- VoI question: none
