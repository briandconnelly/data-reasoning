# Decision Record: Restore db-07 from last night's backup now, or keep serving and investigate in the morning

## Decision frame

- Route: decide
- Actions: restore db-07 now vs keep db-07 serving
- Decision owner: the db-07 operations team (user acts on the recommendation themselves)
- Reversibility: restoring is deliberate and takes the outage-equivalent loss stated; keeping serving can be reversed by restoring in the morning, but corruption served meanwhile is already incurred
- Deadline or forcing event: persistent checksum mismatch alert on db-07, 02:14 tonight, persisted at the 02:31 re-read
- Consequences:

  | | real corruption | not real corruption |
  | --- | --- | --- |
  | restore db-07 now | 1 hour outage-equivalent | 1 hour outage-equivalent |
  | keep db-07 serving | 3 hours outage-equivalent | 0 hours outage-equivalent |

- Favored if true: restore db-07 now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the persistent checksum mismatch on db-07 reflects real on-disk corruption
- Residual reading: false includes a transient fault, and any other explanation nobody named that is not real on-disk corruption
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | mismatch persisted across an immediate re-read | 0.5–4 | externally-sourced | vendor note SV-2291 rev 3: ratio of P(persists given real corruption) to P(persists given transient fault), bound across all firmware revisions of this controller family; db-07's revision is not exposed, no narrower figure given |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior odds fixed at 0.25 (40 confirmed of 200 alerts, complete census since 2024-01-01; held fixed per the owner); losses are the owner's stated point values; the history never recorded re-read persistence, so the census base rate is not conditioned on persistence and the re-read LR comes only from the vendor bound; posterior odds equal LR x 0.25, so restore is preferred above LR 2 and keep serving below LR 2, and exactly 2 prefers neither

## Handoff

- Open factual disputes: which firmware revision db-07 runs, which fixes the persistence ratio within 0.5–4 and decides the action
- Identification gaps: none
- VoI question: whether learning db-07's controller firmware revision, or a narrower vendor ratio for it, is worth pricing against the 02:14 deadline
