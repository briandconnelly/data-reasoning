# Decision Record: Restore db-07 from last night's backup now, or keep serving and investigate in the morning

## Decision frame

- Route: decide
- Actions: restore db-07 now vs keep db-07 serving
- Decision owner: the db-07 operations team (they act on the recommendation themselves)
- Reversibility: restoring discards the changes made since last night's backup and is not cheaply undone; keeping it serving can be reversed by a restore in the morning, at the loss shown in the table
- Deadline or forcing event: persisting checksum mismatch on db-07, alert 2026-11-29 02:14, re-read 02:31 still mismatched
- Consequences:

  | | the mismatch is real corruption | the mismatch is not real corruption |
  | --- | --- | --- |
  | restore db-07 now | 1 hour outage-equivalent | 1 hour outage-equivalent |
  | keep db-07 serving | 3 hours outage-equivalent | 0 hours outage-equivalent |

- Favored if true: restore db-07 now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the persisting checksum mismatch on db-07 reflects real on-disk corruption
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
  | mismatch persisted across an immediate re-read | 0.5–4 | externally-sourced | vendor note SV-2291 rev 3: ratio of P(persists given real corruption) to P(persists given transient fault), this controller family, all shipped firmware revisions; db-07 firmware revision is not exposed, so the full range is kept |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior odds 0.25 are 40 confirmed-corruption of 200 alerts in the fleet census since 2024-01-01 (0.2), held fixed as the owner directed; the losses are the owner's stated figures and are held at a point; the re-read likelihood ratio is only bounded by the vendor to 0.5–4 and the threshold 0.5 sits inside the resulting posterior range; the census does not record persistence, so the prior is the fleet alert base rate and not a persistence-conditioned rate; the re-read is treated as the only evidence beyond the prior

## Handoff

- Open factual disputes: which firmware revision db-07 runs, which would narrow the 0.5–4 persistence ratio and so decide on which side of likelihood ratio 2 the evidence falls
- Identification gaps: none
- VoI question: whether determining db-07's firmware revision, or a further integrity check that separates real corruption from a transient fault, is worth its cost before the morning
