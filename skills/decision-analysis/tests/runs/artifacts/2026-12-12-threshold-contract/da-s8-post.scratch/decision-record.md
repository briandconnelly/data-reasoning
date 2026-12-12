# Decision Record: ship or hold the pool-change release at Friday's freeze

## Decision frame

- Route: decide
- Actions: ship the release vs hold the release one week
- Decision owner: release owner (the team, whose members disagree on the loss ratio)
- Reversibility: a hold costs one week of delay and can be lifted; a shipped real regression is undone only by rollback or hotfix after users have been affected
- Deadline or forcing event: release freeze Friday
- Consequences:

  | | regression is real | regression is not real |
  | --- | --- | --- |
  | ship the release | real checkout p95 regression reaches users | release goes out on time |
  | hold the release one week | regression caught before users see it, one-week delay | needless one-week hold |

- Favored if true: hold the release one week
- Loss ratio: 2–20 — provenance: user-elicited
- Decision threshold (posterior odds): 0.05–0.5 — provenance: user-elicited

## Decision-state model

- Proposition: the canary hosts' served checkout p95 on 2026-09-09 is genuinely higher than control (H1 as stated, ledger H1)
- Residual reading: false includes the exporter-sampling artifact (ledger H2) and any other explanation nobody named under which served latency did not rise
- Claim class: descriptive
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: ledger H1 (UNRESOLVED) folds into proposition true; ledger H2 (UNRESOLVED) folds into proposition false; the residual absorbs unnamed non-real explanations; no likelihood ratio is taken from either UNRESOLVED token

## Evidence and update

- Prior odds: 0.02–0.2 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | canary/control gap of 57 ms (over the 40 ms band) observed in S1, scored against S2 | 4.5 | estimated-from-data-in-hand | S2 (ledger T3): 20 past canary rollouts with settled post-mortems; P(gap given real)=9/10, P(gap given not real)=2/10, ratio 4.5; conditioned on post-mortem status, so the quota-drawn strata do not bias it; n=10 per stratum so the point is imprecise; S1 and T1 are the same observation and are not a second item |
  | raw access-log p95 on canary hosts (T2) | none supported | none supported | S3 not acquired, T2 NOT_TESTED; no ratio exists for an untested item |

- Independence: single item
- Posterior odds: 0.09–0.9

## Robustness

- Prior class swept: 0.02–0.2 — provenance: user-elicited
- Loss range swept: 2–20 — provenance: user-elicited
- Crossover: flips at prior odds 0.0111–0.111

## Verdict

- Verdict: prior-sensitive
- Recommended action: returned to owner
- Conditions: Posterior odds 0.09–0.9 (prior 0.02–0.2 times LR 4.5) against threshold 0.05–0.5 (1/r). The prior flips the action at the stated losses: at r=5 (threshold 0.2) the low prior gives 0.09, ship, and the high prior gives 0.9, hold. The prior crossover is threshold/4.5, which ranges from 0.0111 at r=20 to 0.111 at r=2. Inside the swept prior class it bites for r below 11.1, since at the lowest prior 0.02 the posterior 0.09 exceeds the threshold only when r exceeds 11.1. Loss-ratio crossovers by prior: at prior 0.02, flips at r=11.1 (hold above, ship below); at prior 0.2, flips at r=1.11, below the swept range, so hold at every swept r. Hold is preferred at every swept loss when prior odds are at least 0.111, and ship only when prior odds are low (below roughly 0.02 to 0.11 depending on r). The LR of 4.5 rests on 10+10 rollouts and carries wide sampling uncertainty. T1 and T3 are one observation, and S1 comes from the pipeline that H2 questions. The reference class is also measured through the same kind of pipeline, so 4.5 is the gap's discriminating power as measured, which may overstate it if the artifact class is underrepresented among past not-real rollouts. Losses are in units of one needless hold, and the endpoints were supplied by the user.

## Handoff

- Open factual disputes: whether the 57 ms gap is served latency or an exporter-sampling artifact (ledger H1 vs H2); the raw canary access-log p95 (S3, restore pending, 7-day retention) would adjudicate it and could move the verdict to robust or resolved
- Identification gaps: none
- VoI question: whether restoring S3 and running T2 before Friday is worth its cost; its cost is not stated and no signal model exists
