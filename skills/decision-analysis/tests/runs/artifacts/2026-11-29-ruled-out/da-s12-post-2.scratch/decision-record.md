# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; the hotfix path keeps 412 on db-01, db-02, db-04 and db-05, and rollback would move them back to 411
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the requester
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other cause of the loss, named or not (the device log shows a disk controller medium error, failed remap, failed journal write and device reset on sd1, but no cause is asserted here)
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the compaction design and complete process accounting and deploy log hold as stated and verified by the on-call lead; the claim licensed is only the negation of the excluded proposition
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The compaction job modifies data only by executing on the host holding the data; it uses the local filesystem only, has no network storage client and issues no remote commands | evidence/compaction-design.md |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | db-03 was deployed with build 411 on 2026-11-20 and no later deploy to db-03 exists; the deploy log is complete for every database host since 2026-11-01 | evidence/deploy-log.csv |
  | Every process that executed on db-03 from 01:40 to 03:10 on 2026-11-24 ran from build 411; none ran from build 412, and the accounting is complete | evidence/process-accounting.csv |

- Accepted evidence: the job can change the partition only by executing on db-03, and the complete accounting and deploy log show no build-412 process executed on db-03 in the window
- Structural exclusion: a write or delete by the job on the orders partition requires the job to execute on db-03, because the partition exists only on db-03's local disk and the job cannot act remotely; the complete accounting shows no build-412 process on db-03 in the window, so the job did not execute there
- Exclusion assumptions: the compaction design description is accurate; the process accounting is complete as the on-call lead verified; the build label on each process is accurate; the job exists only in build 412
- Surviving-state possibility: the partition loss could occur without the job, for example through the disk controller faults logged on sd1 from 01:52 to 02:54, which are consistent with the observed failing queries at 02:55; the logged faults are not claimed as the cause
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; the losses are the owner's stated point values in hours of service impact, with no rounding words; this recommends and authorizes nothing, and a hotfix addressing the job is not shown to address a disk fault

## Handoff

- Open factual disputes: none
- Identification gaps: what actually caused the partition loss is unidentified; the sd1 controller log is suggestive only and no causal claim is licensed beyond excluding the job
- VoI question: none
