# Decision Record: Restore db-07 from backup now, or keep serving and investigate in the morning

## Decision frame

- Route: decide
- Actions: restore db-07 from last night's backup now vs keep db-07 serving and investigate in the morning
- Decision owner: the db-07 operations team (they act on the recommendation themselves)
- Reversibility: restoring costs 1 outage-equivalent hour whether or not corruption is real; keeping serving costs 0 if the mismatch is not corruption and 3 if it is
- Deadline or forcing event: 02:14 checksum-mismatch alert, persisting at the 02:31 re-read; investigation planned for the morning
- Consequences:

  | | real on-disk corruption | not real corruption |
  | --- | --- | --- |
  | restore db-07 from last night's backup now | 1 hour | 1 hour |
  | keep db-07 serving and investigate in the morning | 3 hours | 0 hours |

- Favored if true: restore db-07 from last night's backup now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): 0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the db-07 checksum mismatch reflects real on-disk corruption
- Residual reading: not-H includes transient faults (controller, bus, memory) and any explanation nobody named that is not real on-disk corruption
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | mismatch persisted across immediate re-read | 0.5–4 | externally-sourced | vendor-note.md SV-2291 rev 3: P(persists given real corruption) / P(persists given transient fault), this controller family, bound covers all firmware revisions, no narrower figure, revision not visible to us |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: prior odds fixed at 0.25 (40 confirmed of 200 census alerts, 2024-Q1 to 2025-Q4; 40/160) as the settled base rate the owner declared not to vary; losses are the owner's stated point values; the vendor ratio is a bound 0.5–4 with no narrower figure, and the 02:14 alert is assumed exchangeable with the census alerts (the census lacks re-read data, so it is not conditioned on persistence); at LR exactly 2 posterior equals the threshold and neither action is preferred

## Handoff

- Open factual disputes: which firmware revision db-07's controller runs, since the persistence ratio is revision-dependent and the controller interface does not expose it; the product of supported ratios must exceed 2 to favor restoring
- Identification gaps: none
- VoI question: whether identifying db-07's firmware revision (or a direct on-disk verification such as a scrub against a replica) is worth its cost before the morning
