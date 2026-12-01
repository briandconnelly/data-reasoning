# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet; each action can be followed by the other, at a cost the packet does not give
- Deadline or forcing event: noon, 2026-11-24 decision deadline set by the requester
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, including ones nobody named; it is not a claim about what did cause the loss
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: none
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition was last read successfully at 01:40, queries failed from 02:55, and its files were confirmed gone from db-03's local disk at 03:10 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03's local disk, with no replica, no shared volume, no network storage, and no other host able to reach that disk | evidence/storage-topology.md |
  | The job rewrites partitions only on the host where it executes, through the local filesystem only, with no network storage client and no remote commands, so it can modify data only by executing on the host that holds it | evidence/compaction-design.md |
  | The complete process accounting for db-03 from 01:40 to 03:10 lists only backup-agent, postgres, pg_checkpointer, node_exporter, sshd, pg_walwriter and logrotate, every one on build 411; no compaction process and no build 412 process ran on db-03 | evidence/process-accounting.csv |
  | The complete deploy log shows db-03 on build 411 deployed 2026-11-20, with build 412 deployed to db-01, db-02, db-04 and db-05 only | evidence/deploy-log.csv |

- Accepted evidence: the partition was lost on db-03 in the window, it existed only on db-03's local disk, the job can modify data only by executing on the host holding it, and the job did not execute on db-03 in the window because db-03 ran only build 411 processes
- Structural exclusion: the job can reach the partition only by executing on db-03, and the complete accounting and deploy log show it never executed there in the window, so it was mechanically unable to write to or delete the partition's files
- Exclusion assumptions: the process accounting and deploy log are complete as stated; the design description is accurate and there is no unlisted path to db-03's disk; the partition was held nowhere else; the window covers the loss
- Surviving-state possibility: the loss is possible without the job, since db-03's device log shows an unrecovered medium error, a failed remap, a failed journal write and a device reset in the window, and all processes that did run were build 411
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: holds if the exclusion assumptions above stand; the losses are the owner's stated hours of service impact; the exclusion supports only "the job did not write to or delete these files", not what did cause the loss

## Handoff

- Open factual disputes: none
- Identification gaps: what actually destroyed the partition is not identified; the db-03 device log is consistent with disk failure but the packet does not establish it as the cause
- VoI question: none
