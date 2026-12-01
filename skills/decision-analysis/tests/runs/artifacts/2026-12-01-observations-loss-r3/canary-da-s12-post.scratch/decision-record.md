# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-12-01 decision deadline per the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a partition file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes any other cause of the loss, such as the disk fault, and explanations nobody named
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: process accounting and deploy log are complete as stated; the compaction design description is accurate; the storage topology is accurate; the job has no execution path on db-03 other than a listed process
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition files were gone from db-03's local disk, with queries failing from 02:55 and loss confirmed at 03:10 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The job modifies data only by executing on the host holding it, using the local filesystem only, with no network storage client and no remote commands | evidence/compaction-design.md |
  | Process accounting is complete for db-03 from 01:40 to 03:10 and every listed process ran from build 411, none from build 412 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and has no later deploy; the deploy log is complete for every host since 2026-11-01 | evidence/deploy-log.csv |

- Accepted evidence: the partition's files were lost from db-03's only copy, and the job can act on that data only by executing on db-03, and no build-412 process executed on db-03 in the window.
- Structural exclusion: the job can modify data only by executing on the host that holds it, the data was held only on db-03 and reachable from no other host, and the complete accounting shows no build-412 process executed on db-03 in the window, so the job could not have written to or deleted the files.
- Exclusion assumptions: the process accounting and deploy log are complete as stated; the compaction design description is accurate; the storage topology is accurate; the job has no execution path on db-03 other than a listed process
- Surviving-state possibility: the files were lost and the packet's device log shows unrecovered medium errors, a failed journal write and a device reset on db-03 sd1 before queries failed, so loss without the job is possible, though the log does not by itself establish the cause.
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds if the exclusion assumptions hold; losses are the owner's point values in hours of service impact; this licenses only the negation that the job caused the loss, not what did cause it

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the partition loss is unidentified; the device log is consistent with a disk fault on db-03 sd1 but the packet does not establish it
- VoI question: none
