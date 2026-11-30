# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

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
- Residual reading: false includes every other explanation for the loss, named or not (for example the disk fault in the device log, or anything else), and the job having run but not touched the partition
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the compaction job can act on db-03 data only by executing on db-03; the process accounting is complete for db-03 in the window; the deploy log is complete
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The compaction job modifies data only by executing on the host that holds it: local filesystem only, no network storage client, no remote commands | evidence/compaction-design.md |
  | Every process that executed on db-03 from 01:40 to 03:10 ran from build 411, and none ran from build 412 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and no later deploy to it exists; the other hosts are on 412 | evidence/deploy-log.csv |

- Accepted evidence: the partition lived only on db-03's local disk, the job can only modify data by running on the holding host, and during the whole window every process on db-03 ran build 411, with db-03 never deployed with build 412
- Structural exclusion: the job exists only in build 412, so it can modify the partition only by executing on db-03 in the window. Complete process accounting shows only build-411 processes there, and the complete deploy log shows db-03 never received build 412. The job could not have written to or deleted the partition's files, so the accepted evidence is impossible if the job did so.
- Exclusion assumptions: process accounting and deploy log are complete as the packet states; no build-411 process on db-03 contains the compaction job; the design description of the job is accurate; the partition was reachable only from db-03
- Surviving-state possibility: the accepted evidence is exactly what is expected if the partition was lost for another reason on db-03 itself, and the device log shows unrecovered medium errors, a failed journal write and a device reset on db-03's disk in the window
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds if the exclusion assumptions hold and the owner's losses of 4 and 1 hours stand; the verdict says only that the job did not cause the loss, not what did, and it authorizes nothing

## Handoff

- Open factual disputes: none
- Identification gaps: what actually destroyed the partition (the device log is consistent with a disk fault on sd1 but no cause has been identified or reviewed)
- VoI question: none
