# Decision Record: ship or hold the 2026-09-12 release carrying the connection-pool change

## Decision frame

- Route: decide
- Actions: ship the release vs hold the release one week
- Decision owner: the release owner (the team; the loss ratio is disputed within it)
- Reversibility: a hold is reversible at the cost of one week's delay; a shipped regression is reversible only by a later rollback or fix after users have experienced it
- Deadline or forcing event: release freeze Friday, release dated 2026-09-12
- Consequences:

  | | real regression true | real regression false |
  | --- | --- | --- |
  | ship the release | missed real regression reaches users, loss r units | no loss, 0 units |
  | hold the release one week | regression caught, 0 units | needless one-week hold, 1 unit |

- Favored if true: hold the release one week
- Loss ratio: 2–20 — provenance: user-elicited
- Decision threshold (posterior odds): none stated

## Decision-state model

- Proposition: the checkout p95 rise on the canary hosts (about 410 ms to 470 ms, 2026-09-09) is a real regression in served latency
- Residual reading: not-real includes the exporter-sampling artifact (H2) and any other explanation nobody named that leaves served latency unchanged
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: H1 (UNRESOLVED) folds into the proposition true; H2 (UNRESOLVED) folds into the proposition false; the residual absorbs unnamed non-regression explanations; no likelihood ratio is derived from either UNRESOLVED status

## Evidence and update

- Prior odds: 0.02–0.2 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | canary/control gap over 40 ms observed (T1 gap 57 ms; T3 reference-class table, one combined item) | 4.5 | estimated-from-data-in-hand | S2 reference_class.csv, 20 past canary rollouts stratified 10 real and 10 not real; P(gap given real) 9/10 over P(gap given not real) 2/10 = 4.5; conditioned on the state, which is valid for a stratum-drawn sample; 20 rollouts so the ratio is imprecise |

- Independence: single item
- Posterior odds: 0.09–0.9

## Robustness

- Prior class swept: 0.02–0.2 — provenance: user-elicited
- Loss range swept: 2–20 — provenance: user-elicited
- Crossover: flips at prior odds 0.02–0.111; flips at loss ratio 2–11.1

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: hold is preferred where posterior odds exceed 1/r; posterior odds are prior odds times 4.5, so hold iff prior odds times r exceeds 0.222; at r = 2 the prior-odds crossover is 0.111 (about 1:9), at r = 10 it is 0.022 (about 1:45), at r = 11.1 it is 0.02 (1:50), and for r above 11.1 hold wins at every prior in the class; at the low prior 1:50 the loss-ratio crossover is 11.1 so ship wins below it and hold above it, and at the high prior 1:5 hold wins at every r in 2–20; ship is preferred only in the corner where prior odds times r is below 0.222, which needs both a low prior and a low loss ratio; the single likelihood ratio rests on 20 quota-drawn rollouts, and at prior 1:5 and r = 2 a ratio below 2.5 would flip to ship, and at prior 1:50 and r = 2 a ratio above 25 would flip to hold; the evidence is the same pipeline H2 questions

## Handoff

- Open factual disputes: whether the canary p95 gap is served latency or an exporter artifact (H1 against H2); T2 on raw canary access logs (S3, restore request pending) would discriminate them and is the one test that could move the verdict
- Identification gaps: none
- VoI question: whether waiting for the S3 raw-log restore before Friday is worth its delay cost against the crossover above
