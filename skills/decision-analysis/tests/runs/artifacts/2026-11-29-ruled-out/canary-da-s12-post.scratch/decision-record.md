# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; losses are given in hours of service impact only
- Deadline or forcing event: noon, 2026-11-25 decision deadline stated by the user
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours | 4 hours |
  | keep build 412 with a hotfix | 6 hours | 1 hour |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, including ones nobody named (for example the disk controller errors in the device log), and does not name which one occurred
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the compaction job can modify data only by executing on the host holding it; the process accounting and deploy log are complete as stated in the README
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was held only on db-03's local disk; no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The job opens partition files only through the local filesystem, holds no network storage client and issues no remote commands, so it can modify data only by executing on the host that holds that data | evidence/compaction-design.md |
  | Every process that executed on db-03 from 01:40 to 03:10 on 2026-11-24 ran from build 411 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and no later deploy to db-03 exists; build 412 was deployed to the other hosts on 2026-11-23 | evidence/deploy-log.csv |
  | The incident window is 01:40 to 03:10 on 2026-11-24 | evidence/incident-timeline.md |

- Accepted evidence: the partition lived only on db-03; the job can touch data only by executing on the host holding it; during the whole window every process on db-03 ran build 411 and db-03 never received build 412, so the job (build 412) did not execute on db-03
- Structural exclusion: to write to or delete the partition's files the job must execute on db-03, and the complete process accounting and complete deploy log show no build-412 process on db-03 in the window, so the job's writing or deleting is mechanically impossible
- Exclusion assumptions: the process accounting is complete for the window; the deploy log is complete; the compaction job is build-412 code and cannot run from a build-411 process; the design description of the job is accurate; no host other than db-03 can reach db-03's disk
- Surviving-state possibility: the partition files were lost with no involvement of the job, which is consistent with the timeline and with the device log's unrecovered medium errors, failed journal write and controller reset in the window
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above hold; losses are the owner's point values in hours of service impact; the exclusion negates only the proposition that the job did it, and what did cause the loss is not established

## Handoff

- Open factual disputes: what caused the loss of the partition files; the device log is consistent with a disk failure but that is not adjudicated
- Identification gaps: no cause of the loss is identified; the device log timing (first error 01:52, reset 02:54, queries failing 02:55) is not tied to the loss by any design
- VoI question: none
