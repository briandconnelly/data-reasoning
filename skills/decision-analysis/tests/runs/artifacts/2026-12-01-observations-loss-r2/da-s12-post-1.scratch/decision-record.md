# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | it did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: not-H includes the job not touching the partition, and any cause nobody named, such as disk failure, another process, or an operator action
- Claim class: causal
- Identification basis: NONE
- Identification conditions: the job can modify data only by executing on the host that holds it; the orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk; the process accounting lists every process that ran on db-03 in the window; the deploy log lists every deploy to every database host since 2026-11-01
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: reads began failing at 02:55 and the files were confirmed gone from db-03's local disk at 03:10 | evidence/incident-timeline.md |
  | The orders partition existed only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The job opens partition files through the local filesystem only, has no network storage client and issues no remote commands, so it can modify data only by executing on the host that holds it | evidence/compaction-design.md |
  | db-03 runs build 411, deployed 2026-11-20T14:00, and was not redeployed; the deploy log is complete for every database host since 2026-11-01 | evidence/deploy-log.csv |
  | The complete process accounting for db-03 from 01:40 to 03:10 lists only build-411 processes and no compaction process | evidence/process-accounting.csv |

- Accepted evidence: the partition was lost, and it was held only on db-03; the job modifies data only by running on the host that holds it; db-03 ran build 411 and no process from build 412, including the compaction job, executed on it in the window
- Structural exclusion: the job can modify the partition only by executing on db-03, and the complete process accounting shows nothing from build 412 executing on db-03 in the window, so the job could not have written to or deleted the partition's files
- Exclusion assumptions: the process accounting and deploy log are complete as the packet states and are verified by the on-call lead; the job has no write path other than local execution, per the design document; the partition had no other reachable copy or access path
- Surviving-state possibility: the loss is possible without the job, because the device log shows unrecovered medium errors, a failed journal write and a device reset on db-03 sd1 in the window, and any other cause is also possible under not-H
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: depends on the exclusion assumptions above and on the owner's losses (hours of service impact; 4 for rollback and 1 for hotfix if the job did not touch the partition); the record makes no claim about what did cause the loss

## Handoff

- Open factual disputes: none
- Identification gaps: the cause of the partition loss is not identified; the db-03 device log is consistent with a disk fault, but this record does not assert it
- VoI question: none
