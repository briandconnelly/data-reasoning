# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; losses are given in hours of service impact only
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the requester
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a partition file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, named or not (for example the db-03 disk controller errors), and any case where the job did not touch the partition
- Claim class: descriptive
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the job modifies data only by executing on the host that holds it; the orders partition existed only on db-03's local disk; the process accounting is complete for db-03 in the window; the deploy log is complete
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: files gone from db-03 local disk by 03:10, queries failing from 02:55 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job opens partition files through the local filesystem only, has no network storage client, issues no remote commands, and so can modify data only by executing on the host holding it | evidence/compaction-design.md |
  | Every process that executed on db-03 from 01:40 to 03:10 ran from build 411; none ran from build 412 and none is a compaction process | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and has had no later deploy, while the other hosts got 412 on 2026-11-23 | evidence/deploy-log.csv |
  | db-03's disk controller logged an unrecovered read medium error at 01:52, a failed journal write at 02:31, and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition was lost from db-03's only copy during the window, and in that same window nothing from build 412 executed on db-03, with db-03 carrying build 411 since 2026-11-20, while the disk controller reported faults
- Structural exclusion: the job can modify the partition only by executing on db-03, and no build-412 process executed on db-03 in the window, so the job could not have written to or deleted a partition file there
- Exclusion assumptions: the process accounting and deploy log are complete as stated in the README; the job design is accurate (no remote or network path); the partition existed only on db-03's local disk; build 411 contains no compaction job
- Surviving-state possibility: the loss is possible without the job, as the controller log shows an unrecovered medium error, a failed journal write and a device reset on the disk holding the only copy
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds under the exclusion assumptions above and the owner's point losses (4 vs 1 hours in the surviving state); the exclusion negates only the job-did-it proposition and does not establish what caused the loss

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the partition loss; the controller log is consistent with a disk fault but no cause is established
- VoI question: none
