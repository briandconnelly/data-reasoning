# Decision Record: restore db-07 from backup now vs keep serving after a persistent checksum mismatch

## Decision frame

- Route: decide
- Actions: restore db-07 from last night's backup now vs keep db-07 serving and investigate in the morning
- Decision owner: the db-07 operations team (they act on the recommendation themselves)
- Reversibility: restore now costs 1 outage-equivalent hour whether or not the corruption is real; keep serving can be switched to a restore in the morning, but real corruption served meanwhile costs 3
- Deadline or forcing event: 02:14 integrity-job alert, mismatch persisted at the 02:31 re-read; the choice is needed tonight
- Consequences:

  | | real corruption true | real corruption false |
  | --- | --- | --- |
  | restore db-07 from last night's backup now | 1 hour outage-equivalent | 1 hour outage-equivalent |
  | keep db-07 serving and investigate in the morning | 3 hours outage-equivalent | 0 hours |

- Favored if true: restore db-07 from last night's backup now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the checksum mismatch on db-07 reflects real on-disk corruption
- Residual reading: false includes a transient fault and any other non-corruption explanation nobody named
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | mismatch persisted across the 02:31 re-read | 0.5–4 | externally-sourced | vendor note SV-2291 rev 3: P(persists given real corruption) / P(persists given transient fault), bound across all firmware revisions of this controller family; db-07's revision is not exposed, so no narrower figure applies |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are the census rate of 40 confirmed of 200 alerts since 2024-01-01, held fixed at the owner's instruction; losses are the owner's stated point values (restore 1 and 1, keep 3 and 0), so loss ratio 2 and threshold 0.5; the only likelihood ratio is the vendor's 0.5–4 persistence bound, whose firmware-dependent value cannot be narrowed; restore is preferred above likelihood ratio 2 (posterior odds above 0.5) and keep serving below it, with exact equality preferring neither

## Handoff

- Open factual disputes: which firmware revision db-07's controller runs, since it fixes the persistence likelihood ratio within 0.5–4 and decides which side of 2 it falls on
- Identification gaps: none
- VoI question: whether learning db-07's firmware revision, or running a tighter discriminating check on the block, is worth its cost against the 1-hour restore loss
