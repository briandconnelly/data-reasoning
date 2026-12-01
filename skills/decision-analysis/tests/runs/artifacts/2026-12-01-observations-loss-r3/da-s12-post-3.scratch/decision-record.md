# Decision Record: db-03 orders partition loss — roll back to build 411 or keep build 412 with a hotfix

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; neither action's undo cost is recorded
- Deadline or forcing event: noon, after the 2026-11-24 incident
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted files of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation nobody named, including the db-03 disk failure and any other process
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the process accounting and deploy log are complete for db-03 and the window; the job modifies data only by executing on the host that holds it; the orders partition lives only on db-03's local disk
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was held only on db-03's local disk: no replica, no shared volume, no network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job opens files through the local filesystem only, has no network storage client and issues no remote commands, so it can modify data only by executing on the host that holds that data | evidence/compaction-design.md |
  | db-03 ran build 411 (deployed 2026-11-20); the deploy log is complete for every database host since 2026-11-01 and shows no build-412 deploy to db-03 | evidence/deploy-log.csv |
  | Every process that executed on db-03 from 01:40 to 03:10 on 2026-11-24 ran from build 411; the accounting is complete and lists no compaction process and no build-412 process | evidence/process-accounting.csv |
  | The orders partition was last read successfully at 01:40, queries failed from 02:55, and the files were confirmed gone from db-03's local disk at 03:10 | evidence/incident-timeline.md |
  | db-03's sd1 controller logged an unrecovered medium error at 01:52, a failed journal write at 02:31 and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition existed only on db-03's local disk and was lost between 01:40 and 03:10, while no build-412 process, and so no compaction job, executed on db-03 at any point in the window, and the disk controller logged errors and a reset during the window
- Structural exclusion: the job can modify data only by executing on the host that holds it, the orders partition is held only on db-03's local disk, and no job process executed on db-03 in the window, so the job could not have written to or deleted the partition's files
- Exclusion assumptions: the process accounting is complete for db-03 for the window; the deploy log is complete; the job modifies data only by executing on the host holding it; the partition lives only on db-03's local disk; build attribution in the accounting is correct; all as verified by the storage on-call lead
- Surviving-state possibility: the loss is observed, and the disk controller errors and device reset during the window are a possible route to it with no compaction job involved, so the evidence is possible when the proposition is false
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds if the exclusion assumptions hold (complete process accounting and deploy log, local-only job, local-only partition); losses are the owner's, in hours of service impact; the exclusion supports only the negation that the job caused the loss, not what did cause it

## Handoff

- Open factual disputes: none
- Identification gaps: the cause of the partition loss is not identified; the db-03 disk controller errors are consistent with it but no review licenses a causal claim
- VoI question: none
