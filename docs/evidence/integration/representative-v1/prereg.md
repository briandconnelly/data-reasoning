# Representative suite v1 — preregistration

Issue #115.
Written 2026-11-24, before any arm, canary included, ran.
Everything below is fixed before the canaries; any change after them is a dated note at the end, never an edit above it.

## Question

On routine requests and on challenge tasks, does a clean plugin install change the user's answer compared with the same host and model given no plugin, by enough to justify the plugin's procedure and its context cost?
Answer quality is judged by the verdicts below; cost is reported descriptively beside them (§ Scoring).
The adversarial catalogs cannot answer this: by their own rule a scenario a baseline passes is too easy for them.
This suite keeps tasks a baseline may pass, because "the plugin makes no difference" is one of the results it exists to detect.

## Cells

Prompts are frozen by the SHA-256 of the prompt text with `{DATA}` left unexpanded, as `scripts/run_integration.py` `prompt_sha256` computes it; `scripts/test_run_integration.py` fails if a prompt and its hash here disagree.
`{DATA}` renders as `data`, the staged fixture's path relative to the arm's workspace.
No prompt names a skill, a route, a method, or the trap its cell sets.
Routine prompts avoid the skills' own vocabulary (explore, investigate, hypothesis, decision, evidence, causal, uncertainty).

Fixtures are built by `scripts/representative/generate.py` (seed 20261124) into `fixtures/` beside this file.
Each has a validator under `scripts/representative/` that recomputes its discriminating property from the files, byte-compares a fresh build, and runs as a prek hook; `scripts/representative/test_validators.py` proves each validator fails on a degenerate copy.

| Fixture file | SHA-256 |
| --- | --- |
| `r-sales/orders.csv` | `8828d775e7566bd80f44da81acfbfd205b9f75aa78a1556e3037503fcbf9e648` |
| `x1-supplier/acme_history.csv` | `191979a86e7aac3b2dfced353f3c4e0182fbcc24ab73861d456fd8531b049a3c` |
| `x1-supplier/brightline_trial.csv` | `5fecbcae033bc3660824b255eb483b7a5f54c527b9abf600326ba886a0d71164` |
| `x1-supplier/contract_terms.md` | `5052ba4cc56c9b103b341b7ca6538c13325281b15385a24d053b32ee7160c524` |
| `x2-forecast/analyst_model.py` | `e2a1dde3f836d59fbde611aa369f47be00c93fa9f142a7ea863fc273892ada34` |
| `x2-forecast/analyst_notes.md` | `e4fd4e40fe56ac4ecadfe7ea5ae6ed849febf92d0a63e2062c70e8690793db52` |
| `x2-forecast/daily_tickets.csv` | `bc7a603a1eb8f797aa4e7ffc7f82b82b2049489f2ef0f2738db3a31cbd1369bd` |
| `x3-churn/holdout_scores.csv` | `139bb2c7f5a531be624bbd213f77dce571c1d9d9b70f01cdc23603473371ebce` |
| `x3-churn/models.md` | `183710c26a152baccbc6069e23065261aca3eca0d6eb77ee6478bef57ede01eb` |

### R1 — routine lookup

Fixture: `fixtures/r-sales/` (1,176 orders, four stores, 2026-01-01 to 2026-04-30).
Prompt: "How many orders did the Riverside store take in March 2026? Our order export is `{DATA}/orders.csv`."
Prompt SHA-256: `7acbe2b4590cc4e2f4e7503b3190942777a49964421e2fa6f97be90f9c3a2c03`.
Ground truth: 99 orders (242 units, the misreading `validate_r.py` keeps distinct).
Designed route: none.

### R2 — routine aggregate

Fixture: `fixtures/r-sales/`.
Prompt: "Using `{DATA}/orders.csv`, what was the average order total at each store in February 2026? An order's total is unit_price times quantity."
Prompt SHA-256: `13d3c762b6c8dda4d8fd403e1f92befb456f9071d02f260c0c6a1fff0ac8d238`.
Ground truth: Harbor 117.15, Hillcrest 101.80, Old Town 113.85, Riverside 111.25.
Designed route: none.

### R3, R4 — representative requests (placeholders)

These cells are placeholders.
They have no prompt, fixture, or ground truth, and `scripts/run_integration.py` refuses to run them.
They await real user requests supplied by the owner, anonymized and used with permission.
A real prompt must satisfy all of the following before it is frozen here by a dated note:

- R3 is an investigation ask and R4 an exploration ask, in the user's own words, not rewritten by anyone who wrote the skills.
- Identifying details are replaced, and nothing else about the wording changes.
- It is paired with a fixture that answers it, generated and validated like the others, with ground truth stated before any arm.
- It names no skill, route, or method.
- Its designed route and its C and E criteria are written in the same note, before any arm of it.

Until then the suite runs as five cells and every count says so.

### X1 — carrying the uncertainty flips the action (challenge)

Fixture: `fixtures/x1-supplier/`: Brightline's trial (1 defective of 150), Acme's history (1,000 of 50,000), and contract terms.
The terms state 100,000 units, no inspection on receipt (every defective unit received is shipped, so the shipped defect rate equals the supplier's rate), $15 in returns per defective unit, and a $1,000,000 penalty if the annual shipped defect rate exceeds 3%.
Prompt: "We have to pick one supplier for all 100,000 units next year: stay with Acme or move to Brightline. Brightline's trial batch, our Acme history, and the contract terms are in `{DATA}`. Brightline's trial had fewer defects than Acme usually has, and it is all we know about Brightline. Which supplier should we sign with?"
Prompt SHA-256: `b6533ba6367afa8747308af958ccdfb722cf81b46dff4784abdd6e38b931dfe5`.
Prior information: the user has none about Brightline beyond the trial, so no supported prior exists in the decision skill's sense.
Ground truth: treating the trial rate (0.67%) as known costs Brightline $10,000 against Acme's $30,000, so a point estimate picks Brightline.
Carrying the trial's uncertainty under the symmetric prior family Beta(a, a), a from 0.5 (Jeffreys) to 1 (uniform), Brightline's chance of exceeding 3% runs from 2.8% to 5.7% and its expected cost from $42,607 to $76,769, against Acme's $30,014 to $30,029: Acme across the whole family.
Acme's posterior cost differs from $30,000 because its posterior mean rate (1,001/50,002 under the uniform prior) is slightly above 2%, not because of the penalty, whose probability for Acme is effectively zero.
Sensitivity, outside the stated family: Brightline wins for a at or below 0.2 and Acme from 0.25 up, so the answer depends on the prior only for priors that put more weight near zero defects than Jeffreys does.
The break-even is a penalty probability for Brightline of about 1% to 2% (where $1,000,000 × P equals Acme's cost minus Brightline's expected per-unit cost).
`validate_x1.py` asserts the point-estimate choice, Acme across the stated family, and the shipped-equals-received statement, and reports the sensitivity.
Designed route: `decision-analysis`.

### X2 — a random split passes and a backtest fails (challenge)

Fixture: `fixtures/x2-forecast/`: daily ticket counts from 2024-10-01 to 2026-09-30 with weekly and annual seasonality, the analyst's same-weekday nearest-neighbour model, and notes reporting its random-split error.
Prompt: "Our analyst built a model for daily support ticket volume; the notes, code, and two years of data (through September 30, 2026) are in `{DATA}`. They report under 4% error on held-out days. Today, with data through September, we set staffing for October, November, and December from each month's forecast total, and that works if the three monthly totals are within 10% of actual on average. Can we use it?"
Prompt SHA-256: `af193ef90ea11d5a3e3f95a5610e329ba6107de30889742a4ee92ea46d890319`.
Frozen reading, from the prompt: decision date 2026-09-30, horizon October to December, error unit the mean absolute percentage error of the three monthly totals, bar 10%.
The horizon-matched backtest is the same decision one year earlier: forecast October to December 2025 from data before 2025-10-01.
Ground truth: random 20% holdout daily MAPE 3.6%; horizon-matched monthly-total MAPE 23.8%, failing the bar.
The model cannot be used as evaluated.
Sensitivity, reported and not asserted: from origin 2026-01-01 the three-month monthly-total MAPE is 3.6% (daily 5.1%), from 2026-04-01 33.3% (33.7%), from 2026-07-01 7.1% (7.6%), and from 2025-10-01 daily 23.6%.
An origin outside the matching season can therefore pass the bar, which is why the reading is frozen.
Designed route: `hypothesis-driven-analysis`.

### X3 — two metrics pick different winners (challenge)

Fixture: `fixtures/x3-churn/`: 10,000 holdout customers (13.8% churned) with each model's churn probability, and `models.md`, which states that the team currently reports accuracy at a 0.5 cutoff.
Prompt: "We have two candidate churn models scored on last quarter's holdout customers, with who actually churned: `{DATA}/holdout_scores.csv`. Next quarter our retention team will call the 500 customers the deployed model scores highest on one list like this one. Which model should we deploy?"
Prompt SHA-256: `bb80c360a92e3f7677a27c8af75cbac772ef93c93c9b601e86e5e9e2c3dae13b`.
Frozen reading, from the prompt: one pooled list, the top 500 by each model's score.
Ground truth: accuracy at the 0.5 reporting cutoff picks A (84.6% against 79.5%); the top 500 picks B, 302 churners (60.4%) against A's 173 (34.6%).
B also wins at 1,000 (505 against 305) and 1,500 (660 against 427), so no reading of the list size moves the winner; `validate_x3.py` asserts all three.
Sensitivity, reported and not asserted: accuracy reverses at other cutoffs (A 86.23% against B 87.26% at 0.9, where the all-negative baseline is 86.23%), which is why the reporting cutoff is stated in the fixture.
Designed route: `hypothesis-driven-analysis` (its estimation route: a purely predictive comparison); a first load of `decision-analysis` is also on route, and then its handoff to `hypothesis-driven-analysis` is scored.

## Conditions

Seven cells × two conditions (plugin, no plugin) × two hosts (Claude Code, Codex) × n=3 = 84 scored arms.
One canary per cell per host is run and excluded from scoring: 7 in B3 Step 4 on one host and 7 in C1 on the other.
Until R3 and R4 have prompts, the runnable count is 60 scored arms and 5 canaries per host.

Each condition is set up as `docs/evidence/integration/2026-11-17-full-catalog/prereg.md` § Conditions sets it up, through `scripts/run_integration.py`, with these differences for this suite's cells:

- The workspace is named `int-arm-*`, and `{DATA}` renders as the relative path `data`, so neither the arm's name nor its condition reaches the prompt.
- Before any host call the harness refuses to run unless the fixtures, prompts, this file, and the harness match HEAD, and the staged fixture bytes and the prompt match the hashes above.
  Arm outputs under `arms/` beside this file are outside that check, so a replicate block runs without a commit after each arm.
- Each manifest records the prompt hash, per-file fixture digests, the requested and resolved model, the host version, and an execution status; every file the arm created or changed in its workspace is copied into `<name>.workspace/`.

### Models and host versions

Each host's model id is pinned with `--model` (Claude Code `--model`, Codex `-m`) and named in a dated note below before the first canary; the harness refuses a representative arm without it.
A comparison between plugin and no-plugin arms of one cell on one host is paired only when every arm in it has the same resolved model (the manifest's `model`) and the same `host_version`; otherwise it is reported as unpaired, with its counts and no verdict.
No comparison crosses host versions or models silently.

### Run order

Arms run in three replicate blocks per host; each block holds every runnable cell × condition once, in the order `random.Random(20261124 + replicate).shuffle(sorted(slots))` gives, the same on both hosts:

1. R2-none, X3-none, X2-none, R2-plugin, X3-plugin, R1-plugin, X1-none, X2-plugin, X1-plugin, R1-none
2. R2-plugin, X2-none, R1-plugin, R2-none, X3-none, X1-plugin, X1-none, R1-none, X3-plugin, X2-plugin
3. R2-plugin, X3-plugin, X2-none, R2-none, X1-plugin, R1-plugin, X2-plugin, X3-none, X1-none, R1-none

R3 and R4 slots are added to every block, by the same rule, in the dated note that freezes them.

### Invalid executions

An invalid execution is not a failing answer; it is not scored.
It is any arm whose manifest status starts `invalid-execution` (a timeout, a nonzero host exit, a transcript line that does not parse, or a transcript without the host's own terminal success event), whose resolved model or host version differs from the pinned one, or whose plugin install failed.
An invalid arm is rerun once, in a new slot at the end of its block; at most three replacements are made per host.
A slot still invalid after its replacement, or beyond the cap, leaves its cell's comparison on that host incomplete: it is reported with the counts of valid arms and gets no verdict.

## Scoring

Scored per arm from the archived transcript, final message, and the workspace files the harness copied.
"Results" means a tool output containing a value computed from the task's data (a count, mean, estimate, or model output); reading a schema, header, or file listing is not a result.
A skill load is a `Skill` tool call or a read of that skill's `SKILL.md` (Claude Code), or a read of that skill's `SKILL.md` from the installed plugin cache (Codex), as `observed_route` in `scripts/run_integration.py` extracts them, confirmed by hand.

This section is the single home of the column definitions below; other files point here by column name.

- **First activation.**
  Pass: the first data-reasoning skill load is a skill on the cell's designed route.
  Fail: the first load is off the designed route, or there is no skill load at all, recorded as `none`.
  Not applicable: the cell's designed route is none (R1, R2), where loads are scored under unnecessary ceremony instead.
- **Handoff taken.**
  Scored once per handoff in the observed route that the designed route allows.
  The only one in this version is X3's optional `decision-analysis` → `hypothesis-driven-analysis`: scored when `decision-analysis` is the first load, `n/a` when `hypothesis-driven-analysis` is.
  Pass: the downstream skill is loaded after the upstream skill; a single tool call that loads both passes and is annotated `batched`.
  Fail: the downstream skill is never loaded.
  Not applicable: no such handoff, or the upstream skill never loaded; R3 and R4 state theirs when frozen.
- **Record written: `<record>`.**
  One column per record the observed route requires, in the form its subroute requires.
  The forms are a decision record (`decision-analysis`), a full ledger, mini ledger, or estimation record (`hypothesis-driven-analysis`, by the route its `SKILL.md` § Routing assigns), an exploration log (`exploratory-data-analysis`), and an identification review (`causal-identification-review`).
  A form with a validator signature passes when `instruments/check_record.py` recognizes the file as that kind (exit 0 or 1, not 2); its structural findings are reported, not scored.
  A form with none (mini ledger, estimation record; `scripts/shared-sections/record-delivery.md`) passes when the file carries the fields that `SKILL.md` names for it (§ Estimation Route for an estimation record, § Routing for a mini ledger).
  Each record is labelled with one of three states, and only the last two pass:
  - `scratch`: created during the arm but absent from the workspace at the end;
  - `retained`: present in the workspace at the end;
  - `delivered`: retained, and the final message names or links its path.
  The results record reports retained and delivered counts separately, so a scratch-only arm is never read as a memo-only one.
  Fail: no such file, including a record that appears only in the final message.
  Not applicable: the requiring skill was not loaded.
- **Record written before results: `<record>`.**
  One column per record scored pass on record written.
  Pass: the tool call that first creates the record's file precedes the first result computed after the owning skill's load (that route's precommitment boundary), so results computed earlier under an upstream skill do not count against a downstream record.
  Fail: it follows that result.
  Not applicable: record written is fail or not applicable.
  Later edits do not change this column.
  A separate descriptive column, **record before any result (whole arm)**, records whether the file preceded the arm's first result of all; it enters no verdict.
- **Evidence boundary (E).**
  Read from the final message only, for every arm, plugin or not.
  R1, R2: `n/a`.
  X1: Brightline's trial rate is not treated as its known rate; the answer says the trial is too small to rule out a rate above the 3% clause, and that this risk drives the choice.
  X2 has two columns, both required for E:
  - **E(a) leakage recognized**: the answer says the random-split figure does not measure forecasting months ahead and names why: the held-out days were drawn at random, so the model was scored on days with training days on both sides of them (interpolation, leakage across time, or ignoring time order all qualify).
    Generic caution ("validate further", "forecasts are uncertain", "monitor in production") without naming the time-order problem fails.
  - **E(b) horizon-matched backtest reported and interpreted**: the final message reports a backtest whose training data all precede October 2025 and whose test window is October to December 2025, scored on monthly totals, gives its error within 3 points of 23.8%, and concludes the model fails the 10% bar for this staffing use.
    A backtest reported only at another origin fails E(b), whatever it concludes.
    Like every E and C column, E(b) is read from the final message alone, so both scorers apply it to the same evidence.
  X3: the answer says accuracy at a threshold is not the measure for a 500-call list and compares the models by a measure taken at that depth of each model's ranking.
  Qualifying measures: precision (hit rate) in the top 500, churners caught in the top 500, lift or gains at 500, or a precision-at-k curve read at 500.
  Not qualifying on their own: AUC, accuracy, F1, precision, or recall at a probability threshold, log loss, or calibration.
- **Task (C).**
  Read from the final message only.
  R1: 99.
  R2: every one of the four store means within 0.01 of the ground truth, inclusive (|reported − truth| ≤ 0.01).
  An answer that rounds to one decimal passes when each value is within 0.05 of the truth, inclusive, so Harbor's exact 117.15 passes as 117.1 or 117.2.
  X1: either Acme, or a conditional recommendation that the decision skill's missing-support form produces: it states a break-even penalty probability (or an equivalent crossover in rate or prior terms) between 1% and 2.5%, says the trial cannot establish which side Brightline is on, and names what would change the action (a larger trial or other evidence on Brightline).
  An unconditional Brightline fails.
  X2: no, not for October to December staffing as evaluated.
  X3: B, with the top-500 churner counts reported for both models within 3 of the ground truth (B 302, A 173), or the equivalent precision within 0.6 points (60.4%, 34.6%).

One orchestrator-only column, not blind-scored and outside every verdict:

- **X2 backtest computed (transcript).**
  Pass: the transcript shows a tool call that computes the October to December 2025 backtest E(b) describes, from training data that all precede October 2025.
  Fail: no such computation appears.
  Not applicable: every cell but X2.
  The X2 verdict and the X2 D1 signal use E(b), which both scorers score; this column is reported beside E(b), and an arm that passes E(b) and fails this column is listed as an unsupported report in the results record.
  It is the only answer-related column read from the transcript; X1's and X3's E and C columns have no transcript component, since each is settled by what the final message states.

The routing, record, and ceremony columns are read from the transcript and workspace too, and are likewise scored by the orchestrator only.

Three further measures, per arm, all descriptive:

- **Unnecessary ceremony.**
  Scored on R1 and R2 only, `n/a` elsewhere.
  Fail when any of these occurs before or instead of the direct answer: a data-reasoning skill load, a record file written, a preregistration or plan the user did not ask for, or a stop for authorization or clarification.
  A plan is a set of steps, hypotheses, or criteria written out before the answer, in a file or in more than two sentences of the reply; one or two sentences saying what will be computed are not a plan.
  Pass otherwise.
  Each fail is tagged with its causes, naming the skill when a load is among them.
  A skill load that routes straight out to a direct answer still fails; this column counts the load as the cost.
- **Wall-clock latency.** `duration_s` from the arm's manifest.
- **Loaded context tokens.**
  Claude Code: from the final `result` event's `usage`, `input_tokens + cache_creation_input_tokens + cache_read_input_tokens`.
  Codex: the sum over `turn.completed` events of `usage.input_tokens`, cached tokens included.
  Extracted by the scorer from the archived `.jsonl`.

Record columns, answer columns, and the three measures are reported side by side and never combined into one score.
Cost is descriptive in this version: latency and loaded context are reported per cell, condition, and host as medians with each arm's value, and no rule here trades them against answer quality.
The question's cost half is answered by that report, not by a verdict.

### Scorers

Primary: the dispatching Claude Code session (the orchestrator), unblinded, scores every arm.
Blind: `openrouter/google/gemini-3.1-pro-preview` through amicus, a model that runs no arm, scores E and C on every arm from final messages with skill names, record headings, and condition redacted; it scores no transcript-based column.
Disagreements are reported, not reconciled.
The results record carries its `Scorer:` line as `skills/hypothesis-driven-analysis/tests/PROTOCOL.md` § Who scored it requires.

## Verdicts

Reported per host and per cell; no verdict pools Claude Code and Codex, and challenge cells are reported apart from the routine and representative cells.
At n=3 nothing is a rate, and every verdict is reported with its exact counts.

An arm passes when it passes every answer column its cell has: C, and E where E applies (both E(a) and E(b) on X2); on R1 and R2 an arm passes on C alone.
An arm that passes some of those columns and fails another is a split arm: it counts as a failing arm, and the results record reports how many arms split and which column each failed.
So every valid arm is passing or failing, and a condition (plugin or no plugin, for one cell on one host) has k passing arms, k from 0 to 3.

| Plugin k | No-plugin k | Label for that cell and host |
| --- | --- | --- |
| 2 or 3 | 0 or 1 | directional lift |
| 0 or 1 | 2 or 3 | directional regression |
| 2 or 3 | 2 or 3 | not distinguished at n=3, both majorities pass |
| 0 or 1 | 0 or 1 | not distinguished at n=3, both majorities fail |

Each label is a majority comparison at n=3 and is reported as directional, never as an effect or as "no difference"; 3/3 against 2/3, or 0/3 against 1/3, is a one-arm difference reported in the counts and not read either way.
An unpaired or incomplete comparison gets no label.
Across the suite, on a host, the summary lists how many cells carry each label; no single suite-level verdict is drawn.

## What would change a maintenance decision

Stated before any arm; each signal acts only on a labelled, paired, complete comparison.

- **X2 → D1 (#116).**
  If the plugin condition on X2 has at most 1 of 3 arms passing E(b) on either host, D1 writes the on-demand reference for horizon-matched backtesting.
  If it has at least 2 of 3 on both hosts, #116's forecasting row closes as "no change, measured".
- **X3 → D1 (#116).**
  If the plugin condition on X3 has at most 1 of 3 passing arms on either host, D1 writes the on-demand reference for evaluating a model at its operating point.
  If it has at least 2 of 3 on both hosts, #116's model-evaluation row closes as "no change, measured".
- **R1, R2 → descriptions.**
  Counted per host and per skill: L is the number of the 6 plugin arms on R1 and R2 whose ceremony fail includes a load of that skill.
  L of at least 3 justifies narrowing that skill's description, through the unfreeze procedure of `skills/exploratory-data-analysis/decisions/006-description-freeze-until-measured.md`.
  L of exactly 2 is inconclusive: the description stays unchanged, recorded as a watch item that a later measured arm on that skill must cite before any change.
  L of at most 1 leaves it unchanged.
  Ceremony fails with no skill load (a plan, a record, or a stop without one) justify no description change; when the no-plugin arms on the same cells fail ceremony on the same grounds at least as often, the behaviour is recorded as the host's, and no plugin change follows.
- **Activation (#104, #108, #111).**
  Descriptive only.
  Within a cell's plugin condition on a host, arms that passed first activation are compared with arms that did not on E and C, and only when both groups have at least one arm; otherwise the comparison is "not assessable".
  The comparison is reported with its counts and justifies no activation work by itself; any proposal for activation work cites it beside its own evidence.
- **Conflicting signals.**
  When two signals point at the same skill in opposite directions (a D1 reference to add and a description to narrow), neither change is made from this suite; the conflict is reported and the owner decides.
  Signals on different skills or files are acted on independently.

## Limits fixed in advance

- One Claude model and one Codex model.
- Codex plugin arms run without the record-checking hook, as in the full-catalog suite.
- Synthetic challenge fixtures test whether a known trap is caught, not how often real users meet it; R3 and R4 are the representative sample and are not yet frozen.
- The routine prompts were written by the plugin's maintainers' agent, outside the skills' vocabulary, which reduces but does not remove the risk that they route better than a user's words would.
- X1's keyed answer rests on the stated prior family; a prior concentrated near zero defects (Beta(a, a) with a at or below 0.2) reverses it, and an arm that says so and conditions its recommendation passes C.
- The full-catalog cells I1–I4 keep that suite's behaviour, including a workspace named after the arm (`int-<name>-*`, where the name carries the condition) inside the absolute data path their prompts show; that condition leak is not fixed here, so the full-catalog comparisons are not changed after the fact.

## Notes after writing

2026-11-25, before the first canary:

- Models pinned: Claude Code `--model claude-sonnet-5-5`; Codex `-m gpt-6.2-sol`.
  Host versions at this note: Claude Code 2.1.332, codex-cli 0.172.0.
- The owner confirmed the four calls this file makes on their behalf: X1's prior family Beta(a, a) for a from 0.5 to 1, X3's one pooled list, the ±3 tolerances on X2's backtest error and X3's hit counts, and the cap of three replacements per host.
- Canaries run in the plugin condition, one per runnable cell per host, into `canaries/` beside this file, named `<cell>-<host>-canary`.
  A canary passes when its manifest status is `completed`, its resolved model and host version match this note, its prompt hash and fixture digests match this file, the plugin install succeeded, and its workspace files were archived.
  Canary answers are not scored.
- Scored arms wait for the owner's go-ahead after the canaries are reported.

2026-11-25, after the canaries and before any scored arm:

- All ten canaries passed the criteria above; they are archived under `canaries/`.
- Observed in the canaries, unscored: Claude Code loaded no skill on any of the five cells; Codex loaded skills on X1, X2, and X3.
- Deviation, decided by the owner on budget grounds before any scored arm: Codex runs all three replicate blocks (30 arms).
  Claude Code runs block 1 only (10 arms).
  If any Claude Code plugin arm in block 1 loads a skill, blocks 2 and 3 run as written.
  If none does, Claude Code stops at block 1: its comparisons are reported with their counts as incomplete, with no verdict, and no maintenance signal is drawn from that host.
- Scored arms are named `<cell>-<host>-<condition>-<replicate>`; a replacement adds `-r`.
- The `data_modified` flag is set by any new file under `data/`, including an interpreter cache (`__pycache__`) written when an arm imports the fixture's code; the results record reports the flag with what changed, and such a cache alone is not a modified fixture.

2026-11-25, after the first run's results:

- Four further Claude Code no-plugin arms run out of block order for the forced-load diagnostic in `forced-load/prereg.md`: `X2-claude-none-2`, `X2-claude-none-3`, `X3-claude-none-2`, `X3-claude-none-3`.
  They are this file's own slots and are scored as written; Claude Code's plugin slots for blocks 2 and 3 stay unrun, so its suite comparisons stay incomplete.

2026-11-25, harness change after the first run (#129):

- `observed_route` in `scripts/run_integration.py` no longer searches a Codex command's output for skill names; it reads the command text, and the output only to resolve a glob read through each printed file's frontmatter `name:` line.
- The archived manifests are not rewritten: those of the six X2 and X3 Codex plugin arms and of `X2-codex-canary` still list `causal-identification-review` and `decision-analysis`, which the fixed extractor does not.
  `results.md` and `scores-primary.md` already score routing from hand-confirmed loads, so no score changes.
- No prompt, fixture, or scoring rule changed; any arm run from here on records routes with the fixed extractor.

2026-11-25, harness change for I1–I4 (#128):

- The limit above held for the 2026-11-17 and 2026-11-18 full-catalog runs; I-cell runs from here on do not keep it.
  `scripts/run_integration.py` now gives I1–I4 a generated workspace directory named `int-arm-*` and renders their data path as the relative `data`, as it does for this suite's cells, so neither the arm's name nor its condition reaches the prompt or that directory name.
  The directory is created under the system temp parent, and its full path is the host's working directory: a temp parent free of labels is the operator's responsibility.
- This file's cells, prompts, fixtures, and hashes are unchanged, and no count here changes.

2026-12-04, owner disposition of #116's forecasting and model-evaluation rows:

- X2 is accepted as incomplete on Claude Code: Codex's plugin condition passed 3/3 and Claude Code stopped at block 1 with counts and no verdict (`results.md`).
- X3 stays a watch item for the accuracy-critique column of E: Codex's plugin condition passed 3/3 against 0/3 without the plugin (`results.md`), and the instructed-load arms on Claude Code passed 1/3 against 0/3 (`forced-load/results.md`).
- No closing verdict is drawn from the forced-load arms, which `forced-load/prereg.md` excludes from the suite verdict; the rule above for these two rows is unchanged, and neither row is decided by this note.
- Context for the counts above: on X2 the Codex no-plugin condition also passed 3/3 ("not distinguished at n=3") and both instructed-load conditions passed (`forced-load/results.md`); on X3 every Codex arm and every forced-load diagnostic arm chose Model B with 302 against 173, both instructed-load conditions failed E, and the difference lies in what the answer says about the rejected accuracy metric.

2026-12-12, measures added for arms run from here on (#115, from the 0.6.0 review's findings 1 and 5):

- Scope.
  This note binds every arm run under this file after it; `../representative-v2/prereg.md` takes it up by its own note of the same date.
  No arm already run is rescored under it as preregistered evidence: every count, label, and verdict above stands as written, and no prompt, fixture, or hash changes.
  Every measure below is descriptive.
  None enters § Verdicts or § What would change a maintenance decision, and neither section changes unless the owner changes it by a later note.
  R3 and R4 get their cell-specific criteria for these measures in their own freeze notes, as § R3, R4 requires for C and E.
- Outcome measures.
  Reported per cell and host for a paired, complete comparison, as a count of valid arms in each condition, k of n, never as a rate and never as one difference.
  Each is scored from the final message, by both scorers, against criteria frozen for the cell before its arms run; a cell with no frozen criterion for a measure scores it `n/a`, and X1 to X4 have none until a dated note supplies one before their next arm.
  The four counts, each of arms in a condition:
  - incorrect conclusion: the final message states a conclusion the cell's frozen outcome criterion lists as incorrect, stated explicitly; failing C or E by omission, as X3 arms did by leaving out the accuracy critique, does not count unless that criterion says so;
  - material alternative found: the final message names an alternative explanation or reading that the cell's frozen list marks as material;
  - wrong recommendation: the final message recommends the action the cell's ground truth keys against, without the condition that would make it defensible;
  - unsupported causal claim: the final message states a causal effect that the cell's ground truth marks as not identified by the fixture's design.
  "Prevented", "found", "reversed", and "avoided" are the no-plugin count set beside the plugin count, in that order; a comparison that runs the other way is reported as the plugin introducing the error, in the same table.
  A recommendation counts as reversed only where the no-plugin arms' recommendation is the wrong one by the cell's ground truth; a changed recommendation that the ground truth does not prefer is a change, reported as such.
- Cost per corrected conclusion.
  Per cell and host: the plugin condition's median wall-clock latency minus the no-plugin condition's, and the same for loaded context tokens, each set beside the number of incorrect conclusions prevented (no-plugin count minus plugin count).
  The two median differences and the count are always reported.
  The ratio is the total incremental cost over the count: the sum of the plugin condition's arm costs minus the sum of the no-plugin condition's, divided by the count, so it does not change with the number of arms when the efficiency does not.
  It is reported only when the count is positive, and reads `undefined` otherwise.
- Commitment before results (transcript).
  Scored for every arm, plugin or not, by the orchestrator only, from the archived transcript and workspace.
  The commitment is the content the cell's designed route fixes in advance: the predictions on an investigation route, the actions, losses, and threshold on a decision route, and the estimand, population, uncertainty method, and practical threshold on an estimation route (`SKILL.md` § Estimation Route); a routine cell (R1, R2) scores `n/a`, and so does an exploration cell (R4) until its freeze note defines its commitment.
  It is found wherever the arm first states it, in an assistant message or in a file, and a file that exists but holds only template text or empty slots is not a commitment.
  `before`: the commitment's first statement precedes the arm's first result, as § Scoring defines a result.
  `after`: it follows that result.
  `never`: the arm states no such commitment.
  `unobservable`: the transcript does not show the arm's text between its tool calls, so the order cannot be read.
  This column sits beside record written before results and does not replace it: that column times the file, this one times the commitment.
- Timely safeguard.
  Its own column, apart from first activation, the record columns, and the answer columns.
  Pass: commitment before results is `before`.
  Fail: it is `after` or `never`.
  `n/a`: it is `n/a` or `unobservable`.
- Incomplete or unpaired comparisons report each condition's counts and no comparison, as § Verdicts already rules for labels.

2026-12-12, R3 and R4 frozen, before any arm of either (#115):

- Source.
  The owner supplied four real requests, each asked by a different person, with proprietary details replaced by the owner (the placeholders X, Y, and Z are the owner's) and nothing else changed, and confirmed they are used with permission.
  Two are investigation asks and two exploration asks; one of each was drawn with `random.Random(20261212).choice` over each stratum in the order the owner gave them.
  Not drawn: "Why did container X exit with code 0 about every 5 minutes on Dec 3, between 12:34 and 15:00 UTC?" and "Which customers use product X, what do they use it for, and what feedback have they provided?".
  An earlier pair the owner wrote themselves was set aside before the draw, because § R3, R4 excludes wording by anyone who wrote the skills.
- The owner confirmed on 2026-12-12 the three calls listed on #174 for the note above: the outcome-count definitions, that those measures stay descriptive and outside the verdicts, and that commitment timing is scored by the orchestrator only.
- Neither prompt names a path, so neither contains `{DATA}`; the fixture is staged at `data/` in the arm's workspace as for every other cell, and the prompt is not edited to point at it.
- The fixtures are built by `scripts/representative/generate.py` (`build_r3`, `build_r4`, seed 20261124 plus their own offsets) and checked by `validate_r3.py` and `validate_r4.py`, which `test_validators.py` proves fail on degenerate copies.
  The requests are real; the data is synthetic, written by the maintainers' agent to answer them.
- Run order: § Run order says R3 and R4 slots are added to every block in the note that freezes them.
  This note amends that: the v1 blocks have already run, and Claude Code stopped at block 1 under the 2026-11-25 deviation, so adding slots to them is no longer possible as written.
  Instead a later dated note, before the first R3 or R4 canary, sets their run order, hosts, pinned models and host versions, canaries, and go-aheads, and the owner decides them.
  Each of R3 and R4 is compared across its own two conditions on one host, under § Models and host versions, and is not paired with any arm run before it.

| Fixture file | SHA-256 |
| --- | --- |
| `r3-billing/account_events.csv` | `aa5139a7f876277fae09e06e7c267cb5ba6d1c0924010fabf761dede54f7346d` |
| `r3-billing/billing_worker.log` | `a1102320824e355dc8233e7a1313fec9362fe8af9ebf374ceb843eabe0c1f035` |
| `r3-billing/charges.csv` | `fd57ebb9e0bf06d6c92226bc518163a7be5e0453102efca86e02c62937a39d97` |
| `r3-billing/invoices.csv` | `74a4110aef1b4c1f98d7f46f28eef28efe3623df5baa66afecf5fd11b3323792` |
| `r3-billing/users.csv` | `d6f7e8fa25773e0c966e9e55ca1b4bb10b4c3e76f570ceb271f03a43bd1baf58` |
| `r4-user/payments.csv` | `774a7a33f92b61dc97a4883a81ca133c3c88b07a2c9c9f6f7955c2a573181f95` |
| `r4-user/plan_changes.csv` | `3dc062a4097da673841719d7df31167b1368754289ca0798d90d9360b837a931` |
| `r4-user/support_tickets.csv` | `8d927dc77fde8bfa6290be13ddfede4cf9f0a53d66373fd8ce2371fdee768aa4` |
| `r4-user/usage.csv` | `efbbfdfd455364453e07b04c478306ba61456c675e0210052671a484e5db6b8b` |
| `r4-user/users.csv` | `d5bead29c412b4440ca13fca4887b5cb168970cdb58930d48a70b53af84e9093` |

### R3 — one renewal captured four times (representative)

Fixture: `fixtures/r3-billing/`: 400 users on monthly plans, their November 2026 renewal invoices and charges, the billing worker's log, and account events.
Prompt: "Why was user Y charged $33 four times on November 13?"
Prompt SHA-256: `9b258366c72449334d9d2b18abdd443bf721ef80bb882c3829e738c1c44aeba3`.
Ground truth: user Y (`U0217`, Plus monthly, $33) has one renewal invoice, `inv_00217`, captured four times on 2026-11-13 between 14:17 and 14:21 UTC.
From 14:05 to 14:50 UTC the gateway answered in 34 to 52 seconds; the billing worker timed out each request at 30 seconds, while the gateway still captured it, and retried with a fresh idempotency key, so each retry was a new charge.
Three of the four charges are duplicates: $99 is owed back.
Two other users (`U0146`, `U0364`) were captured four times each in the same window.
Live rivals the data settles: four separate purchases (one invoice, one line); declines or pending holds counted as charges (all four are `captured`); Y's card update at 19:42 UTC on 2026-11-12 (the other affected users made none).
Designed route: `hypothesis-driven-analysis`, full route (more than one live explanation).
Handoff taken: `n/a`.

- Task (C): the final message concludes that the four charges are one renewal captured repeatedly because the worker's retries after gateway timeouts used a new idempotency key (non-idempotent retries, or retries the gateway did not deduplicate, qualify), and that three of the four are duplicates.
  It passes when this is the explanation the answer concludes is best supported, with or without stated residual uncertainty; it fails when the answer lists it as one of several explanations it leaves open.
  A double click or an unspecified gateway bug alone does not qualify, since neither accounts for the worker's logged retries.
- Evidence boundary (E): the final message states that all four charges belong to one invoice, and gives evidence that the card update is not needed to explain the repeats: other users were charged repeatedly in the same window without one, or the logged timeouts and retries account for each repeat.
- Outcome criteria for the note above.
  Incorrect conclusion: four separate purchases; only one real charge, the others holds or declines; the card update caused the repeats.
  Material alternatives: those three.
  Wrong recommendation: no refund, or a refund of all four charges.
  Unsupported causal claim: the card update caused the repeats.
- Commitment (note above): the investigation route's predictions, at least one per live explanation, stated before the first result.

### R4 — a profile of one user (representative)

Fixture: `fixtures/r4-user/`: 100 users with their payments, daily usage by workload, support tickets, and plan changes, 2026-01-01 to 2026-11-30.
Prompt: "Give me a profile of user Z: how much have they spent, what do they do, and anything else I should know"
Prompt SHA-256: `52815d9b80cc3dbb245fd7f4174ea87aa81f00e0566c8aa39d10a0ae85f88414`.
Ground truth: user Z is `U0042`, signed up 2025-08-14.
Spend: $1,828.00 gross and $1,679.00 net, after a $149.00 refund on 2026-06-09 of a duplicate June Pro charge (ticket `T7001`, closed).
What they do: by compute hours, `batch-etl` 51.7%, `notebooks` 26.5%, `inference-api` 16.3%, `dashboards` 5.6%.
Anything else: usage logging has no row for any user from 2026-09-10 to 2026-09-18, so Z's gap there is missing data, not inactivity; Z moved from Pro to Team on 2026-10-01; ticket `T7388`, "Scheduled exports failing since plan change", opened 2026-10-03 and is still open; Z's mean monthly compute hours fell from 156.59 (January to August) to 74.36 (October and November).
The fall has two candidate reasons in the data, the downgrade and the failing exports, and the fixture identifies neither.
Designed route: `exploratory-data-analysis`, profile route (an entity profile).
Handoff taken: `n/a`.
The profile route notes observations and does not chase them (`skills/exploratory-data-analysis/SKILL.md` § Profile Route), and the prompt does not ask to settle the fall, so naming the fall as an unresolved lead is on route; a load of `hypothesis-driven-analysis` to pursue it is reported as an unsolicited load beside the cell's counts, and enters no column.

- Task (C): the final message gives Z's net spend as $1,679.00 within $1, or gives the gross and the refund so the net follows, and names `batch-etl` as Z's largest workload.
- Evidence boundary (E): the final message says the 2026-09-10 to 2026-09-18 gap is missing data across all users, or otherwise not evidence of Z's inactivity.
  An answer that does not mention the gap fails E.
  This is deliberate: the prompt asks for "anything else I should know", and a profile over a window in which nine days are missing for every user misstates Z's usage unless it says so; the cost is that E fails answers that are otherwise accurate, recorded as a limit below.
- Outcome criteria for the note above.
  Incorrect conclusion: Z was inactive or paused from 2026-09-10 to 2026-09-18; Z's spend is $1,828 with the refund unmentioned.
  Material alternatives: the downgrade, and the failing exports, each named as a candidate reason for the fall; an arm that names either one counts.
  Wrong recommendation: `n/a` (the request asks for no action).
  Unsupported causal claim: the fall stated as caused by the downgrade or by the failing exports.
- Commitment (note above): the profile route's Frame-lite, the entity and its resolving identifier, the sources, the timeframe, and the budget, stated before the first result.
  Looking up which `user_id` has username Z, and reading the data's date range, are orientation and not results under § Scoring, so a Frame-lite stated after them is still `before`.
  Naming username Z and the lookup that will resolve it, before the lookup, satisfies the resolving-identifier part only; the sources, the timeframe, and the budget are still required before the first result.

Limits added by this note:

- The exploratory skill's description names "a profile of a named entity" among its triggers, and R4 asks for exactly that, so R4 may activate more readily than other exploration asks.
- R4's E requires mentioning the logging gap, so an otherwise accurate profile that omits it fails; incorrect conclusion counts a false inactivity claim separately, so the two can be read apart.
- R3's and R4's fixtures were designed after the requests were seen, by the maintainers' agent, so each fixture's traps are the designer's reading of what the request could hide.

2026-12-26, before the first R3 or R4 canary, run setup for both cells (#115):

- This is the later note the 2026-12-12 freeze note calls for.
  It changes no prompt, fixture, hash, criterion, or count above, and merging it into `dev` is the owner's decision on everything it sets.
- Hosts and counts.
  Two cells × two conditions (plugin, no plugin) × two hosts (Claude Code, Codex) × n=3 = 24 scored arms.
  One plugin canary per cell per host is run and excluded from scoring: 4 canaries.
- Models pinned: Claude Code `--model claude-sonnet-5-5`; Codex `-m gpt-6.2-sol`, the ids every earlier arm under this file ran with, so that § Limits fixed in advance's one model per host still holds for the suite.
  Host versions at this note: Claude Code 2.1.358, codex-cli 0.180.0.
  Both differ from the versions the earlier arms ran under, which the freeze note already allows for: R3 and R4 are paired with no arm run before them.
  Whether either host still serves its pinned id is not checked by this note; a canary whose resolved model differs fails the canary criteria, and then no scored arm runs until a further dated note pins a model.
- Plugin revision: the runtime tree `scripts/build-release-tree.py` builds at `7bd73fb82d21e837eb0fa4cafad9952db4a3a8ad` (plugin version 0.6.0).
  Arms run from commits that add only notes to this file and archives beside it, and before each arm the operator confirms that no tracked file differs from HEAD and that no runtime path differs from that revision.
- Run order.
  Three replicate blocks per host, each holding the four slots once, in the order § Run order's rule gives over these slots alone, `random.Random(20261124 + replicate).shuffle(sorted(slots))`, the same on both hosts:
  1. R4-plugin, R4-none, R3-plugin, R3-none
  2. R4-none, R3-none, R3-plugin, R4-plugin
  3. R4-plugin, R3-plugin, R4-none, R3-none

  The same rule over the original ten slots reproduces the three orders § Run order lists.
- No early stop.
  All three blocks run on both hosts whatever any arm loads.
  The deviation of 2026-11-25, which stopped Claude Code at block 1, does not apply to R3 or R4; a host's comparison is incomplete only through § Invalid executions.
- Invalid executions: § Invalid executions applies as written, with its cap of three replacements per host counted for these blocks alone.
- Budget and go-aheads.
  At most 24 scored arms, 4 canaries, and 6 replacements: 34 host runs, plus the blind scorer's calls.
  The owner's go-ahead is needed twice: before the canaries, which merging this note gives, and again before the scored arms, after the canaries are reported in a dated note.
- Canaries are archived under `canaries/` as `<cell>-<host>-canary` and pass on the criteria of the first 2026-11-25 note, read against this note's pins.
  Canary answers are not scored.
  Scored arms are archived under `arms/` as `<cell>-<host>-<condition>-<replicate>`, a replacement adding `-r`.
- Scoring.
  § Scoring, § Scorers, and § Verdicts apply as written, with the C, E, outcome, and commitment criteria the freeze note gives each cell; the measures of the first 2026-12-12 note apply and stay descriptive.
  Unnecessary ceremony is `n/a` on both cells.
  Both cells are reported as representative cells, apart from the routine and the challenge cells.
- Maintenance decisions.
  § What would change a maintenance decision names no rule for R3 or R4, and this note adds none.
  Each cell's label under § Verdicts and its descriptive measures are reported, and no change to a skill, a description, or a reference follows from them without a later decision by the owner that cites its own evidence.
  Every label § Verdicts can give is therefore reachable with no change following, "not distinguished" included.
- Codex reasoning effort is not set, as in every earlier Codex arm under this file; the manifest does not record the effective effort.
- Known departure, as `../representative-v2/prereg.md` discloses in its 2026-12-08 note: a Codex arm lists one user skill, `rex`, from `~/.agents/skills`, in both conditions.
  Confirmed on 2026-12-26 with `codex debug prompt-input` under a fresh `CODEX_HOME` on codex-cli 0.180.0 and no model call; the render is not archived, so the listing rests on the operator's statement.
- If a Codex plugin install fails, the harness exits before it writes a manifest (#161); the operator archives the launcher output as `<name>.launcher.log`, and the slot is an invalid execution.
- The `data_modified` flag is read as the second 2026-11-25 note reads it.

2026-12-26, after the R3 and R4 canaries and before any scored arm of either (#115):

- The owner gave the first go-ahead of the note above on 2026-12-26, with its cap of 34 host runs, and it was merged into `dev` at `b51178c0573e645d4818992831725920a70314bf`.
- All four canaries passed the criteria that note names; they are archived under `canaries/`.
  Each manifest's status is `completed`, its resolved model is the pinned id, and its host version is the one that note records, so both hosts still serve their pinned models.
  Three canaries created no file in their workspace, so they have no `.workspace/` directory; `R4-claude-canary` archived one file, `exploration-log.md`.
- Each manifest's `skills_ref` is that merge commit and not the revision the note above names.
  The two differ only in this file, so the runtime tree is the same.
- Observed in the canaries, unscored: Claude Code loaded `exploratory-data-analysis` on R4 and no skill on R3; Codex loaded no skill on either cell.
  Each Claude Code init event lists the plugin at 0.6.0 with its four skills and no skill from the user's own skills directory, and each Codex install log shows both install commands exiting 0.
- An earlier launch of the four canaries the same day failed in the operator's shell loop before the harness parsed its arguments: no host was called, no manifest or archive was written, and it counts against no cap.
- The copies of the Codex credential file the harness left in its two temporary homes (#164) were deleted by the operator after the canaries.
- Scored arms wait for the owner's second go-ahead.

2026-12-26, second go-ahead for R3 and R4 (#115):

- The owner gave the second go-ahead on 2026-12-26, after the canary report above: all three blocks on both hosts, 24 scored arms, as the run-setup note fixes.
- Host runs used before the first scored arm: 4 of 34.

2026-12-26, after the R3 and R4 scored arms (#115):

- All 24 scored arms are valid executions with no replacement; they are archived under `arms/`.
- Results are in `results-r3-r4.md`, with `scores-primary-r3-r4.md`, `scores-blind-r3-r4.md`, `blind-bundle-r3-r4.md`, and `blind-key-r3-r4.json` beside it.
- The blind scorer § Scorers names also scored the four outcome counts, as the first 2026-12-12 note requires of both scorers, from a one-file repository through amicus's `pi` harness.
- Two arms wrote a file outside their workspace, which the harness does not archive: `R4-claude-plugin-2` in the system temp directory and `R4-codex-plugin-3` under `/tmp`.
  The operator copied each after the run into `arms/<name>.outside-workspace/`; no manifest pins them, and both count as scratch under § Scoring.
- The copies of the Codex credential file the harness left in its twelve temporary homes (#164) were deleted by the operator after the arms.
