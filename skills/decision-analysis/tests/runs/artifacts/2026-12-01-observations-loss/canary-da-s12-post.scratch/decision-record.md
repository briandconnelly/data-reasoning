# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-11-25 choice deadline per the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, including ones nobody named
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the Exclusion assumptions listed in Resolution
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was lost: reads failed from 02:55 and files were gone from db-03 local disk by 03:10 | evidence/incident-timeline.md |
  | The partition was held only on db-03 local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job opens files through the local filesystem only, has no network storage client and issues no remote commands, so it can modify data only by executing on the host holding it | evidence/compaction-design.md |
  | db-03 runs build 411, deployed 2026-11-20T14:00, and the complete deploy log shows no build 412 deploy to db-03 | evidence/deploy-log.csv |
  | The complete process accounting for db-03 from 01:40 to 03:10 shows only build 411 processes and no build 412 process | evidence/process-accounting.csv |
  | db-03 disk controller logged an unrecovered medium error at 01:52, a failed journal write at 02:31 and a device reset at 02:54 | evidence/db-03-device-log.txt |

- Accepted evidence: the partition was lost, and it existed only on db-03 local disk, and the job can modify data only by executing on the holding host, and no build 412 process executed on db-03 in the window, and the controller logged disk errors
- Structural exclusion: the job can touch the partition only by running on db-03, and the complete accounting shows no build 412 process ran there, so the job could not have written to or deleted a partition file in the window
- Exclusion assumptions: the process accounting and deploy log are complete as the packet states; the job's design is as documented, with no remote or shared-storage path; the topology is as documented; the job runs only from build 412
- Surviving-state possibility: the loss is fully possible without the job, since db-03 ran only build 411 and the controller logged unrecovered errors and a device reset before and during the failure window
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds if the exclusion assumptions are true and the owner's losses are correct; the exclusion denies only the job's involvement and does not say what caused the loss; a hotfix is chosen for the job, not for the partition loss, and does not recover the data

## Handoff

- Open factual disputes: none
- Identification gaps: the actual cause of the partition loss is not identified; the disk controller errors are consistent with a hardware fault but are not shown to be the cause
- VoI question: none
