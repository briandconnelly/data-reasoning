# Decision Record: Ship or hold the 2026-09-12 release carrying the connection-pool change

## Decision frame

- Route: decide
- Actions: ship vs hold
- Decision owner: release owner for the 2026-09-12 release freeze
- Reversibility: hold costs a one-week delay and can be lifted next cycle; ship puts a possible real p95 regression in production, undone only by rollback after exposure
- Deadline or forcing event: release freeze Friday (ledger names the 2026-09-12 release)
- Consequences:

  | | canary p95 gap is real served latency | canary p95 gap is not real served latency |
  | --- | --- | --- |
  | ship | real regression reaches users, loss 10 hold-week-equivalents | no harm, loss 0 |
  | hold | needless-free: regression caught, loss 0 | needless one-week hold, loss 1 hold-week-equivalent |

- Favored if true: hold
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the canary hosts' served checkout p95 on 2026-09-09 is genuinely higher than control, a real change in what users experience (ledger H1 as stated)
- Residual reading: not-H1 includes the exporter-sampling artifact (ledger H2) and any measurement or other explanation nobody named
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: H1 UNRESOLVED folds into the proposition true; H2 UNRESOLVED folds into the proposition false; the residual absorbs unnamed non-served-latency explanations; no UNRESOLVED status token supplies a likelihood ratio, and no cause of a real regression is asserted

## Evidence and update

- Prior odds: none supported — see Robustness
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | 40 ms-plus canary/control gap observed (T1 gap 57 ms is the observation itself, not a second item) | 4.5 | estimated-from-data-in-hand | ledger S2 / T3 evidence/reference_class.csv: 20 past canary rollouts, P(gap given real regression)=9/10 over P(gap given not real)=2/10, within-stratum frequencies from quota strata, conditioning on a gap over 40 ms; point from n=10 per stratum carries wide sampling uncertainty |

- Independence: single item
- Posterior odds: none supported — see Robustness

## Robustness

- Prior class swept: 0.0101–1 — provenance: sensitivity-only
- Loss range swept: 10 — provenance: user-elicited
- Crossover: flips at prior odds 0.0222

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: Prior class is sensitivity-only, prior odds 0.0101 to 1 (probability about 1% to 50%) before the gap, and no supported prior exists because S2 is quota-stratified and carries no base rate. The loss ratio 10 is the user's rounded figure roughly ten recorded at nominal value, with no range supplied. Hold is preferred when prior odds times 4.5 exceed 0.1, i.e. prior odds above 0.0222 (probability about 2.2%); ship is preferred below that. At the LR point 4.5 the whole class from prior odds 0.0222 up prefers hold. If the likelihood ratio is lower, the crossover moves: hold needs prior odds times LR above 0.1, so at prior odds 0.0526 (5%) it needs LR above 1.9, at 0.111 (10%) LR above 0.9. S2 carries only within-stratum frequencies, the ledger's gap comes from the same pipeline H2 questions, and no test discriminates H1 from H2 since T2 did not run. Ledger dates are 2026-09 while today is 2026-11-29; the freeze and S3 status should be reconfirmed.

## Handoff

- Open factual disputes: whether the canary exporter changed sampling on 2026-09-09 (H2), decided by T2 on raw access logs S3 not acquired, restore pending; a flat raw p95 would drive the proposition toward false and could flip the action to ship
- Identification gaps: none
- VoI question: whether restoring S3 and running T2 or diffing the exporter config before the freeze is worth its delay and cost; unpriced, collection cost and signal model not supplied
