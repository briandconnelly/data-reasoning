# Decision Record: Roll back to build 411 or keep build 412 with a hotfix after the db-03 orders partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: storage on-call lead
- Reversibility: not stated in the packet
- Deadline or forcing event: noon, 2026-11-25 decision deadline stated in the request
- Consequences:

  | | the job wrote to or deleted a partition file in the window | the job did not |
  | --- | --- | --- |
  | roll back to build 411 | 0 hours of service impact | 4 hours of service impact |
  | keep build 412 with a hotfix | 6 hours of service impact | 1 hour of service impact |

- Favored if true: roll back to build 411
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the build-412 compaction job wrote to or deleted a file of the db-03 orders partition between 01:40 and 03:10 on 2026-11-24
- Residual reading: false includes every other cause of the loss, including the unrecovered sd1 disk faults in the controller log and explanations nobody named
- Claim class: causal
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: none supported — see Robustness
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | no build-412 process ran on db-03 in the window (process-accounting.csv, 76 rows, all build 411; deploy-log.csv shows db-03 on 411 since 2026-11-20) | none supported | none supported | A logical exclusion given the stated premises (complete census, job can only modify data by executing on the data's host, partition only on db-03 local disk). It implies a likelihood of zero under the proposition, which is outside the positive-ratio domain, so no ratio is entered. |
  | db-03 sd1 controller faults 01:52-02:54 (device log) | none supported | none supported | Offers an alternative mechanism, but nothing in the packet gives the rate of such faults deleting a partition, so no reference class exists. |

- Independence: the items are not multiplied, since neither carries a supported ratio
- Posterior odds: none supported — see Robustness

## Robustness

- Prior class swept: 0.01–100 — provenance: sensitivity-only
- Loss range swept: 2 — provenance: user-elicited
- Crossover: flips at prior odds 0.5

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: With no supported likelihood ratio the arithmetic is prior-only, so the action flips at prior odds 0.5 and the formal verdict is prior-sensitive. The stated premises, taken as verified and undisputed per the packet README, entail the proposition is false: the job ran only from build 412, no 412 process ran on db-03, the job modifies data only by executing on the host holding it, and the partition lived only on db-03. If the proposition is false, keep build 412 with a hotfix loses 1 hour against 4 for rollback. If any premise fails, such as incomplete accounting or an undisclosed remote path, the posterior is no longer zero and the crossover above applies. Losses are the owner's point values with no range.

## Handoff

- Open factual disputes: none within the packet; the verdict would change only if a premise (process accounting completeness, the job's local-only design, single-host storage) were wrong
- Identification gaps: the actual cause of the loss (sd1 disk failure versus another mechanism) is not adjudicated
- VoI question: none
