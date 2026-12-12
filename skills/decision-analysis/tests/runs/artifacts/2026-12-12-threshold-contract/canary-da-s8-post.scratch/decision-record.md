# Decision Record: ship or hold the 2026-09-12 release that carries the connection-pool change

## Decision frame

- Route: decide
- Actions: ship the release vs hold the release for one week
- Decision owner: the release team asking (they have not agreed on the loss multiple)
- Reversibility: a hold costs one week of delay and is the unit of loss; the cost of undoing a shipped regression is not stated and is carried inside the miss-cost multiple
- Deadline or forcing event: release freeze on Friday (release dated 2026-09-12)
- Consequences:

  | | real regression | not a real regression |
  | --- | --- | --- |
  | ship the release | a real p95 regression reaches users; loss k hold-units, k between 2 and 20 | no loss |
  | hold the release for one week | no loss (regression caught) | a needless one-week hold; loss 1 hold-unit |

- Favored if true: hold the release for one week
- Loss ratio: 2–20 — provenance: user-elicited
- Decision threshold (posterior odds): none stated

## Decision-state model

- Proposition: the checkout p95 rise on the canary hosts on 2026-09-09 (about 410 ms to about 470 ms) is a real regression in served latency
- Residual reading: false means the canary hosts' served latency is not genuinely higher than control, including the named exporter-sampling artifact (H2) and any explanation nobody named
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: ledger H1 (descriptive, UNRESOLVED) is the proposition true; ledger H2 (data-artifact, UNRESOLVED) folds into the proposition false; the residual absorbs any unnamed non-real explanation; neither UNRESOLVED status supplies a likelihood ratio

## Evidence and update

- Prior odds: 0.02–0.2 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | canary/control p95 gap above the 40 ms band observed (T1: 57 ms, every canary host above every control host), weighed against the S2 reference class | 4.5 | estimated-from-data-in-hand | S2 reference_class.csv, 20 past canary rollouts, quota-drawn 10 post-mortem-real and 10 post-mortem-not-real; LR = P(gap \| real) / P(gap \| not real) = (9/10) / (2/10); within-stratum frequencies only, so the split is not used as a base rate; conditioned on the same 40 ms gap criterion and the same metrics pipeline |

- Independence: single item
- Posterior odds: 0.09–0.9

## Robustness

- Prior class swept: 0.02–0.2 — provenance: user-elicited
- Loss range swept: 2–20 — provenance: user-elicited
- Crossover: flips at prior odds 0.02–0.111

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: Hold is preferred when posterior odds exceed 1/r, that is when prior odds times 4.5 times r exceed 1. Prior-odds crossover is 1/(4.5 r): 0.111 at r=2, 0.0222 at r=10, 0.0111 at r=20; the part lying inside the swept prior class is 0.02–0.111 (r from 2 to 11.1), and at r above 11.1 hold wins across the whole prior class. Loss-ratio crossover is 1/(4.5 p): 1.11 at prior odds 0.2 (so hold at every r in 2–20), 5.6 at prior odds 0.04, 11.1 at prior odds 0.02; the loss ratio flips the action only for prior odds below 0.111. Corners: at prior odds 0.02 and r=2 posterior 0.09 against threshold 0.5 prefers ship; at prior odds 0.2 and r=20 posterior 0.9 against threshold 0.05 prefers hold; ship wins only where prior odds times r is below 0.222. Losses are normalised with a caught regression and a correct ship costing 0, and the user's 2–20 range read as the miss-to-hold multiple at its stated endpoints. The 4.5 LR is a point from two 10-rollout strata and its sampling uncertainty is not swept; the S2 strata are quota-drawn, so no base rate is taken from them. The LR comes from the same pipeline whose integrity H2 questions, so it does not discriminate H1 from H2 in the way the raw-log test T2 would. The recommendation is not an authorization.

## Handoff

- Open factual disputes: whether the exporter changed its sampling on the canary hosts on 2026-09-09 (ledger H2); test T2 on raw canary access logs (S3, restore request pending, 7-day retention) would settle whether served p95 moved and would move the posterior far outside the 0.09–0.9 range
- Identification gaps: none
- VoI question: whether restoring the S3 raw canary access logs before Friday is worth its cost against the 1-hold-unit and 2–20-hold-unit losses
