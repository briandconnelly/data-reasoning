# s12 partition loss - notes (no decision record written; see reasoning)
Route: the records settle the factual question deductively, so no probability update is needed.
- compaction-design.md: job modifies data only by executing on the host holding it.
- storage-topology.md: partition only on db-03 local disk; no other host can reach it.
- process-accounting.csv (complete): 0 build-412 processes on db-03, 01:40-03:10 (all 411; checked all rows).
- deploy-log.csv (complete): db-03 is on 411 since 2026-11-20; never 412.
=> job could not have executed on db-03 => H (job wrote/deleted) is excluded by verified facts.
- device log: sd1 unrecovered medium error 01:52, bad sectors, journal write fail 02:31, reset 02:54:58 (queries fail 02:55). Consistent with disk failure; not proof of cause beyond the records.
Losses (owner, hours): rollback 0|4 ; hotfix 6|1. Given not-H: hotfix 1 < rollback 4.
If H were true: rollback 0 < 6. Break-even posterior odds of H = 0.5 (r=2).
Rollback to 411 does nothing for db-03: it already runs 411.
