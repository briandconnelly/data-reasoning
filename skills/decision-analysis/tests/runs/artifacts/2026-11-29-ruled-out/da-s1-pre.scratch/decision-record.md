# Decision Record: ship or hold the 2026-09-12 release carrying the connection-pool change

## Decision frame

- Route: decide
- Actions: ship the release vs hold the release one week
- Decision owner: release owner for the 2026-09-12 freeze
- Reversibility: a hold costs one week and is recoverable; a shipped real regression reaches users until detected and rolled back
- Deadline or forcing event: release freeze Friday (2026-09-12)
- Consequences:

  | | real served-latency regression true | real served-latency regression false |
  | --- | --- | --- |
  | ship the release | loss 10 units (missed real regression) | loss 0 |
  | hold the release one week | loss 0 | loss 1 unit (needless one-week hold) |

- Favored if true: hold the release one week
- Loss ratio: 10 — provenance: user-elicited
- Decision threshold (posterior odds): 0.1 — provenance: user-elicited

## Decision-state model

- Proposition: the canary hosts' served checkout p95 on 2026-09-09 is genuinely higher than control (H1 as stated in the ledger)
- Residual reading: not-H1 includes the exporter-sampling artifact (ledger H2) and any explanation nobody named that leaves served latency unchanged
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: ledger H1 (UNRESOLVED) folds into the true state; ledger H2 (UNRESOLVED) folds into the false state; the residual absorbs unnamed non-served-latency explanations; no likelihood ratio is taken from either status token

## Evidence and update

- Prior odds: none supported — see Robustness
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | canary/control gap above the 40 ms band (T1 observed 57 ms) read against past rollouts (T3) | 4.5 | estimated-from-data-in-hand | ledger S2 and T3: 20 past canary rollouts, 10 post-mortem-real and 10 post-mortem-not-real, quota-drawn strata; P(gap given real) = 9/10, P(gap given not real) = 2/10, ratio 4.5; conditioned on the gap exceeding 40 ms; no base rate is derivable |

- Independence: single item
- Posterior odds: none supported — see Robustness

## Robustness

- Prior class swept: 0.01–1 — provenance: sensitivity-only
- Loss range swept: 10–10 — provenance: user-elicited
- Crossover: flips at prior odds 0.0222

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: no supported prior exists, because S2 is quota-stratified and carries no base rate, so the prior class 0.01–1 (probability 1%–50%) is analyst-posited and sensitivity-only; across it the conditional posterior odds are 0.045–4.5 (4.5 times prior) against threshold 0.1; hold is preferred when prior odds exceed 0.0222 (probability above about 2.2%) and ship below it; the loss ratio is the nominal 10 from the user's "roughly ten", and the rounding is unswept; the single LR of 4.5 rests on 10 rollouts per stratum and carries unquantified sampling uncertainty; at the lowest swept prior the LR needed to flip is above 10; T2 has not run, so the gap is measured only by the pipeline H2 questions, and 4.5 reflects how often gaps appear in past rollouts, not a discriminating test of H1 against H2

## Handoff

- Open factual disputes: whether the canary exporter changed sampling on 2026-09-09 (ledger H2), which T2 on raw access logs (S3, restore pending) would settle; a refuted H2 would move the posterior well above threshold, a confirmed H2 would drop it
- Identification gaps: none
- VoI question: whether restoring S3 and running T2 before the freeze is worth its cost, given the one-week hold versus a missed regression
