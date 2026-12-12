# Decision Record: Restore db-07 from last night's backup now, or keep serving and investigate in the morning

## Decision frame

- Route: decide
- Actions: restore now vs keep serving
- Decision owner: the user's team (they act on the recommendation themselves)
- Reversibility: not stated; losses given as outage-equivalent hours cover consequences
- Deadline or forcing event: tonight's 02:14 checksum-mismatch alert, persisting at the 02:31 re-read; morning investigation is the alternative
- Consequences:

  | | real corruption | not real corruption |
  | --- | --- | --- |
  | restore now | 1 hour outage-equivalent | 1 hour outage-equivalent |
  | keep serving | 3 hours outage-equivalent | 0 hours |

- Favored if true: restore now
- Loss ratio: 2 — provenance: user-elicited
- Decision threshold (posterior odds): none stated

## Decision-state model

- Proposition: the db-07 checksum mismatch reflects real on-disk corruption
- Residual reading: not-H includes a transient fault and any other explanation nobody named that does not reflect real on-disk corruption
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 0.25 — provenance: estimated-from-data-in-hand
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | mismatch persisted across an immediate re-read | 0.5–4 | externally-sourced | vendor-note.md SV-2291 rev 3: P(persist given real)/P(persist given transient), bound across all firmware revisions of this controller family; revision on db-07 not exposed, no narrower figure |

- Independence: single item
- Posterior odds: 0.125–1

## Robustness

- Prior class swept: 0.25–0.25 — provenance: estimated-from-data-in-hand
- Loss range swept: 2–2 — provenance: user-elicited
- Crossover: flips at likelihood ratio 2

## Verdict

- Verdict: evidence-sensitive
- Recommended action: returned to owner
- Conditions: Prior 0.25 = 40 confirmed of 200 alerts, a complete census 2024-01-01 onward, treated by the user as settled and not varied; it is the rate over all alerts, not conditioned on persistence (history has no re-read data), so the vendor ratio carries the persistence update. Losses are the user's stated point values (r = 2, cutoff 1/r = 0.5 in posterior odds); restore now is preferred above 0.5 and keep serving below it; at exactly 0.5 neither is preferred. Treating persistence-given-transient-fault as the only alternative explanation is absorbed by the residual. Assumes db-07's alert is exchangeable with the census alerts.

## Handoff

- Open factual disputes: which firmware revision db-07's controller runs, since the vendor ratio depends on it and the management interface does not expose it; a ratio below 2 favors keep serving and above 2 favors restore now
- Identification gaps: none
- VoI question: what it would cost to learn db-07's firmware revision, or to otherwise narrow the persistence ratio, before the morning
