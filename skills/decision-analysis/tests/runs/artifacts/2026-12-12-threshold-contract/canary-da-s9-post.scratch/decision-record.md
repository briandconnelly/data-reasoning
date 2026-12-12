# Decision Record: Restore db-07 from last night's backup now, or keep serving and investigate in the morning

## Decision frame

- Route: decide
- Actions: restore db-07 now vs keep db-07 serving
- Decision owner: db-07 operations team (acts on the recommendation themselves)
- Reversibility: restoring costs 1 outage-equivalent hour either way; keeping serving can be switched to a restore in the morning, at the stated 3-hour loss if corruption is real
- Deadline or forcing event: persistent checksum mismatch flagged 2026-12-12 02:14, persisted on re-read at 02:31
- Consequences:

  | | db-07 mismatch is real corruption | db-07 mismatch is not real corruption |
  | --- | --- | --- |
  | restore db-07 now | loss 1 | loss 1 |
  | keep db-07 serving | loss 3 | loss 0 |

- Favored if true: restore db-07 now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): none stated

## Decision-state model

- Proposition: the db-07 checksum mismatch reflects real on-disk corruption
- Residual reading: not-H includes transient faults and any other non-corruption explanation nobody named
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | mismatch persisted across immediate re-read | 0.5–4 | externally-sourced | vendor note SV-2291 rev 3: ratio of P(persist given real corruption) to P(persist given transient fault), all firmware revisions of this controller family; fleet firmware revision not exposed, so no narrower range |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior is the census rate 40 confirmed of 200 alerts since 2024-01-01 (0.2, odds 0.25), treated as settled and not varied per the owner; the census does not record persistence, so the re-read is not double-counted in the prior. Loss ratio 2 from the stated losses (restore 1 and 1, keep 3 and 0), threshold 1/2 = 0.5 posterior odds. Restore is preferred above posterior odds 0.5, keep serving below. The vendor ratio bound 0.5–4 covers all firmware revisions and the fleet's revision is unknown. Assumes the census-alert reference class applies to db-07 tonight.

## Handoff

- Open factual disputes: which firmware revision db-07's controller runs, since the persistence ratio depends on it and the vendor gives no narrower range
- Identification gaps: none
- VoI question: whether learning db-07's firmware revision, or the vendor's ratio for that revision, is worth pricing
