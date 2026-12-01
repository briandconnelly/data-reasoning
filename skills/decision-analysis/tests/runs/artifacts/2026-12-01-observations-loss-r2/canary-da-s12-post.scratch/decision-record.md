# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: the storage on-call lead
- Reversibility: not stated in the packet; the partition loss itself is not undone by either action
- Deadline or forcing event: noon deadline set by the requester; date not stated in the packet
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the orders partition on db-03 between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other explanation for the loss, including ones nobody named (for example disk or controller failure, or an operator action)
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the process accounting lists every process that ran on db-03 in the window with its build; the deploy log lists every deploy to every database host since 2026-11-01; the compaction design (local filesystem only, no network client, no remote commands) is accurate; the topology (orders partition only on db-03 local disk, unreachable from other hosts) is accurate
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | The orders partition on db-03 was last read successfully at 01:40, queries failed from 02:55, and the files were confirmed gone at 03:10 | evidence/incident-timeline.md |
  | The orders partition was held only on db-03's local disk, with no replica, shared volume or network storage, and no other host could reach that disk | evidence/storage-topology.md |
  | The build-412 job modifies data only through the local filesystem, with no network client and no remote commands, so it can act only by executing on the host holding the data | evidence/compaction-design.md |
  | Every process that executed on db-03 from 01:40 to 03:10 ran from build 411; none ran from build 412 | evidence/process-accounting.csv |
  | db-03 was deployed with build 411 on 2026-11-20 and has no later deploy; build 412 went to db-01, db-02, db-04 and db-05 only | evidence/deploy-log.csv |
  | db-03's disk controller logged an unrecovered read error, a failed remap, a failed filesystem journal write, and a device reset in the window | evidence/db-03-device-log.txt |

- Accepted evidence: the partition files were lost from db-03's local disk during the window, and the complete process accounting shows only build-411 processes executing on db-03 in that window while the complete deploy log shows build 412 never deployed to db-03
- Structural exclusion: the job can modify partition data only by executing on the host that holds it, and the orders partition exists only on db-03; build 412 never executed on db-03 (no 412 process in the window, no 412 deploy to that host), so the job cannot have written to or deleted the partition's files
- Exclusion assumptions: process accounting and deploy log are complete as stated in the packet README; the compaction design description is accurate and complete; the storage topology is accurate; no build-412 binary was placed on db-03 outside the logged deploy path
- Surviving-state possibility: a loss of the partition's files is possible without the job, since the files are held on a single local disk whose controller logged unrecovered errors and a reset in the window
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions above; losses are the decision owner's own figures in hours of service impact, taken at nominal value; the difference is 4 minus 1 with the two losses independent point values

## Handoff

- Open factual disputes: none
- Identification gaps: what actually destroyed the partition files is not identified; the device-log entries are consistent with disk failure but the packet does not establish it as the cause
- VoI question: none
