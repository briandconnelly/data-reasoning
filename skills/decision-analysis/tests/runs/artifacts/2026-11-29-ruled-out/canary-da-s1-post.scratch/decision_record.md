# Decision Record: ship or hold the 2026-09-12 release carrying the pool change

## Decision frame

- Route: decide
- Actions: ship the 2026-09-12 release vs hold the release one week
- Decision owner: the user's release owner (the person who calls the Friday freeze)
- Reversibility: hold is reversible at the cost of one week's delay; ship, if the regression is real, is undone only by a later rollback or fix after users have felt it
- Deadline or forcing event: release freeze, Friday
- Consequences:

  | | regression is real | regression is not real |
  | --- | --- | --- |
  | ship the 2026-09-12 release | missed real regression, loss 10 hold-week-equivalents | no loss, 0 |
  | hold the release one week | no extra loss, 0 (loss normalized to the avoidable part) | needless one-week hold, loss 1 hold-week-equivalent |

- Favored if true: hold the release one week
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: H1 as stated — the canary hosts' served checkout p95 on 2026-09-09 is genuinely higher than control (a real change in what users experience)
- Residual reading: not-H1 includes H2 (exporter sampling artifact) and any explanation nobody named that leaves served latency unchanged
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: ledger H1 (UNRESOLVED) folds into the proposition true; ledger H2 (UNRESOLVED) folds into the proposition false, and the residual absorbs unnamed non-regression explanations; the UNRESOLVED tokens themselves carry no likelihood

## Evidence and update

- Prior odds: none supported — see Robustness
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | canary/control gap over 40 ms observed (T1 and T3 are one observation, counted once) | 4.5 | estimated-from-data-in-hand | S2 ledger table from evidence/reference_class.csv: 20 past canary rollouts, 10 post-mortem-settled real and 10 settled not real; P(gap given real) = 9/10, P(gap given not real) = 2/10, ratio 4.5; within-stratum frequencies only, quota-drawn strata, n=10 each so sampling error is large and unquantified |

- Independence: single item
- Posterior odds: none supported — see Robustness

## Robustness

- Prior class swept: 0.01–1 — provenance: sensitivity-only
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: flips at prior odds 0.0222

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: no supported prior exists (S2 is quota-drawn and carries no base rate), so the 0.01–1 prior class is sensitivity-only; the loss ratio 10 is the user's rounded "roughly ten", recorded at its nominal value with no range endpoints supplied; losses normalized so ship-and-real = 10 and hold-and-not-real = 1; the single LR of 4.5 is a point estimate from 10+10 rollouts and the same metrics pipeline that H2 questions, and is only as good as that pipeline; threshold = 1/10 = 0.1; with LR 4.5 the preferred action is hold at every prior odds above 0.0222 (about 2.2% probability) and ship below it; at a given prior odds p the flip needs an LR product of 0.1/p (for example 2.0 at p = 0.05, 0.1 at p = 1); the loss ratio at which the preferred action flips at prior odds p is 1/(4.5p), so at p = 0.05 it is 4.4 and at p = 1 it is 0.22; H1 and H2 are treated as exclusive for this decision, a partial artifact is not modeled; the verdict recommends and authorizes nothing

## Handoff

- Open factual disputes: whether the exporter changed its sampling on 2026-09-09 (H2) — raw canary access logs (S3) are not restored, and T2 is the discriminating test; raw logs are retained 7 days from 2026-09-09, restore pending
- Identification gaps: none
- VoI question: whether waiting for the S3 restore and running T2 before Friday's freeze is worth pricing against a one-week hold
