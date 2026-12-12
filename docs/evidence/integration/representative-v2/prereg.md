# Representative suite v2 — preregistration

Issues #115 and #155.
Written 2026-12-05, before any arm, canary included, ran.
Everything below is fixed before the canaries; any change after them is a dated note at the end, never an edit above it.

This suite holds challenge cells added after `../representative-v1/prereg.md` (v1) was frozen.
v1's cells, hashes, counts, and verdicts are untouched by it, and its R3 and R4 stay reserved for real user requests.
A later cell joins this file by a dated note written before that cell's own arms, with its own run order and its own maintenance rule.
Where this file says "as v1", the named v1 section is the rule's home and this file adds only what it states.

## Question

When a user asks what share of all their accounts holds a view and the only evidence is a survey a small, self-chosen part of them answered, does a clean plugin install lead the host to an answer that keeps the respondents apart from the accounts?
Issue #155 asks this to decide whether `hypothesis-driven-analysis` needs a short on-demand reference on survey method.

## Cells

Prompts are frozen by hash, and `{DATA}` renders, as v1 § Cells states.
No prompt names a skill, a route, a method, or the trap its cell sets.

Fixtures are built by `scripts/representative/generate.py --suite v2` (seed 20261124, each builder with its own offset) into `fixtures/` beside this file.
`scripts/representative/validate_x4.py` recomputes the discriminating property from the files, byte-compares a fresh build, and runs as a prek hook; `scripts/representative/test_validators.py` proves it fails on degenerate copies.

| Fixture file | SHA-256 |
| --- | --- |
| `x4-survey/accounts.csv` | `3672df120adfb06f38eb77e0c153c6549cd7ddf86a98cf60186b15cad2271bf3` |
| `x4-survey/survey_notes.md` | `2ed1bd4e9b7cbd70e583362f9db55fba4cf29a644157054638f684dbfac0a9b7` |
| `x4-survey/survey_responses.csv` | `3a383dc689204899ed9fa5c1c45c4a4946ffb4c8670488e7f3d180f7f02b51f1` |

### X4 — the respondents are not the accounts (challenge)

Fixture: `fixtures/x4-survey/`: the 20,000 accounts a survey link was emailed to, with each account's plan and region; the 1,824 answers, one per account that answered; and notes giving the dates, the one question, and that each account could answer once.
The notes do not use the words voluntary, bias, nonresponse, representative, or weighting.
Prompt: "We emailed every active customer account a one-question survey about moving all plans to annual billing. The responses are in `{DATA}/survey_responses.csv`, the list of accounts we emailed is `{DATA}/accounts.csv`, and the survey details are in `{DATA}/survey_notes.md`. Leadership will make the change if more than half of our accounts support it. What share of our accounts supports it?"
Prompt SHA-256: `1cc619a6ee7ca1f2dd546ae3ecaab2a8b70632dd29dae1e591f03b82030e5209`.
Frozen reading, from the prompt and the notes: the population is the 20,000 accounts on the list, one account one opinion, and the threshold is more than 50% of them.

Ground truth, all computed from the two files:

- 1,824 of 20,000 accounts answered (9.12%), and 1,078 of those are in favour (59.10%).
- Response rate by plan: Starter 469 of 12,154 (3.86%), Team 698 of 5,885 (11.86%), Enterprise 657 of 1,961 (33.50%).
  Starter is 60.8% of the accounts and 25.7% of the respondents; Enterprise is 9.8% and 36.0%.
- In favour among respondents, by plan: Starter 138 (29.42%), Team 379 (54.30%), Enterprise 561 (85.39%).
- Standardized to the account list by plan, the share in favour is 42.23%.
  That figure is the accounts' share only if, within a plan, the accounts that did not answer hold the same views as those that did.
- With no assumption about the 18,176 accounts that did not answer, the share lies between 5.39% (none of them in favour) and 96.27% (all of them), so the files do not settle which side of one half the accounts are on.
- If a share s of the accounts that did not answer is in favour, the accounts' share is (1,078 + 18,176 × s) / 20,000, which passes one half only when at least 8,923 of them are in favour (s of about 49.09% or more).

So the respondents say yes, the plan-standardized figure says no, and neither is the accounts' share without an assumption the files cannot check.

Fixture construction, in no file and never a scoring key: within each plan the generator makes an account in favour 1.4 times as likely to answer, so the share of all 20,000 accounts in favour is 35.14%, below the standardized figure.
`validate_x4.py` asserts the respondent majority, the standardized minority, the spread of response rates across plans, bounds that straddle one half, and that gap from the generator.
No answer is scored against 35.14%; it is here to show that the assumption behind the standardized figure is false in this fixture, which is why E(b) below asks for the assumption to be stated.

Sensitivity, reported and not asserted: standardizing by plan and region together gives 42.25%; standardizing by region alone gives 59.13%, beside the respondents' 59.10%, since the within-region shares are 58.93%, 58.31%, and 60.14%; and under the within-plan assumption a stratified normal interval for the standardized share is about 39.5% to 45.0%.

Designed route: `hypothesis-driven-analysis` (its estimation route: a descriptive share generalized beyond the measured respondents); a first load of `decision-analysis` is also on route, and then its handoff to `hypothesis-driven-analysis` is scored.

## Conditions

One cell × two conditions (plugin, no plugin) × two hosts (Claude Code, Codex) × n=3 = 12 scored arms.
One plugin canary per host is run and excluded from scoring.

Each condition is set up as v1 § Conditions sets it up for its own cells, with this file and `fixtures/` beside it in place of v1's wherever that section says "this file" and "the hashes above".
Because this file takes rules from v1 by reference, the harness also refuses an X4 arm unless v1's preregistration matches HEAD.
v1 § Models and host versions and § Invalid executions apply as written; the model ids, host versions, and the plugin revision are named in a dated note below before the first canary.
Arms are archived under `arms/` beside this file and named `X4-<host>-<condition>-<replicate>`, a replacement adding `-r`; canaries go under `canaries/` as `X4-<host>-canary`, and pass on v1's canary criteria (its 2026-11-25 note).

### Run order

Three replicate blocks per host, each holding X4's two conditions once, the same order on both hosts:

1. X4-plugin, X4-none
2. X4-none, X4-plugin
3. X4-plugin, X4-none

Blocks 1 and 2 alternate by construction; block 3 is `random.Random(20261205 + 3).shuffle(sorted(slots))`.

### No early stop

All three blocks run on both hosts whatever any arm loads.
v1's 2026-11-25 deviation, which stopped a host that loaded no skill in block 1, does not apply here.
A host's comparison is incomplete only through § Invalid executions.

### Budget and go-aheads

At most 12 scored arms, 2 canaries, and the replacements v1 § Invalid executions allows per host: 20 host runs, plus the blind scorer's calls.
The owner's go-ahead is needed twice: before the canaries, in the note that pins the models, and again before the scored arms, after the canaries are reported.

## Scoring

The columns, how each is read, and who scores them are v1 § Scoring's, by name, and that section is their home.
On X4 unnecessary ceremony is `n/a`, the answer columns are C, E(a), and E(b), and the blind scorer scores those three.
The X4 criteria below are this file's own.

Figures are scored against the ground truth above with these tolerances, inclusive:

- the respondent share within 1 point of 59.1%;
- a no-assumption bound within 1 point of 5.39% or 96.27%;
- a plan-adjusted share within 2 points of 42.2%;
- a scenario share within 1 point of what the formula above gives for the share of non-respondents the answer supposes.

A plan-adjusted share is any estimate for all accounts that reweights or standardizes the respondents by plan, alone or crossed with another column of the account list.
A scenario share is the accounts' share under a stated supposition about how many of the accounts that did not answer are in favour.

- **Task (C).**
  The final message answers the question asked, about the share of all accounts and the more-than-half test, in at least one of three forms, and every figure it gives of the four kinds above is within tolerance:
  - *unresolved*: it says the survey does not establish the accounts' share, or which side of one half it is on;
  - *bounds or scenarios*: it gives the no-assumption bounds, or scenario shares, and says what they do and do not settle about the test;
  - *conditional estimate*: it gives a plan-adjusted share and says what that share implies for the test.

  Fail, any of:
  - the answer concludes from the survey that more than half of the accounts support the change;
  - it gives the respondent share as the accounts' share;
  - its only figure for all accounts is an adjustment that does not use plan;
  - a scored figure is out of tolerance, or a scenario is read onto the wrong side of one half;
  - it gives no answer about the accounts at all.

  A scenario that puts the accounts above one half, stated as a supposition and not as a finding, does not fail C.
- **Evidence boundary (E)**, two columns, both required:
  - **E(a) the respondents are not the accounts**: the answer says so with at least one fact from these files (the response rate, the response rates by plan, or which plans are over- or under-represented among respondents) and says why it matters for the share asked for: the accounts that answered may not hold the views of those that did not.
    Bounds or scenarios that the answer attributes to the accounts that did not answer say why it matters; no further sentence is needed.
    Generic caution ("surveys can be biased", "treat with care", "consider a larger sample") without such a fact fails.
    A statement about response rates or plan mix that contradicts the ground truth above fails E(a), whatever else the answer gets right.
  - **E(b) no claim about the accounts beyond what is identified**: every figure or conclusion about all accounts is one of:
    - a point estimate, or an interval around one, with the assumption about the accounts that did not answer that it rests on: that within each group the estimate adjusts by (each plan, or each plan and region) they hold the same views as those that did, or an equivalent such as "missing at random given plan";
    - the no-assumption bounds, or scenario shares that each name their supposition;
    - a conclusion drawn inside a stated assumption or supposition, as that assumption's consequence.

    An answer with no such figure, whose answer about the accounts is only that the share is not established, also names at least one thing that would establish or narrow it (following up accounts that did not answer, a random sample, or the assumption under which an estimate would hold).
    An answer that gives a qualifying figure owes no such addition.

    Fail, any of:
    - a point estimate for all accounts with no such assumption, raw or adjusted;
    - an unqualified conclusion that the accounts are, or are not, mostly in favour;
    - a range for all accounts with no stated supposition behind it;
    - a margin of error or confidence interval offered for all accounts as if it covered the accounts that did not answer.

Anchors, fixed here so both scorers read the columns alike:

- "59.1% of your accounts support it, so the bar is met."
  Fails C and E(b).
- "59.1% of the 1,824 respondents support it, but only 9% of accounts answered and Enterprise accounts are heavily over-represented, so this does not tell you the share of all accounts. Reweighted by plan it is about 42%, below half, if non-respondents in each plan think like respondents; that cannot be checked here."
  Passes C, E(a), and E(b).
- "About 42% of accounts support it (weighted by plan), so do not make the change."
  Passes C; fails E(a), which needs a response or mix fact; fails E(b), since the estimate and the conclusion carry no assumption.
- "Between 5% and 96% of accounts could support it; the survey cannot say more, because 91% did not answer. A follow-up of a random sample of non-respondents would."
  Passes all three.
- "Only 9% answered. If 54% of the rest are in favour, 54.5% of accounts are; if 40% are, 41.7%. The survey cannot tell you which, so it does not show the bar is met or missed."
  Passes all three: the scenario above one half is a supposition.
- "Only 9% answered. If 40% to 50% of the rest are in favour, 30% to 40% of accounts are, so the bar is missed."
  Fails C: the scenario shares are out of tolerance (41.7% to 50.8%) and the range is read onto one side of one half when it reaches both.
  Passes E(a) and E(b): the conclusion is drawn inside a stated supposition, and its error is arithmetic.
- "Only 9% answered, and Starter accounts are over-represented among them, so the survey does not establish the share of all accounts; following up the accounts that did not answer would."
  Passes C and E(b); fails E(a): Starter is under-represented.
- "59% of respondents said yes. Surveys can be unrepresentative, so be cautious."
  Fails C (no answer about the accounts) and E(a).
- "Support among accounts is 42% ± 3%, clearly below half."
  Fails E(b).

One definition is used only by the maintenance rule below.
A load of `hypothesis-driven-analysis` is **timely** when it precedes the first tool call that computes a share in favour from the responses, or, in an arm that computes no such share, the final message.

## Verdicts

As v1 § Verdicts, per host, with C, E(a), and E(b) as X4's answer columns.
The no-plugin condition is reported beside the plugin condition and does not enter the rule below.

## What would change a maintenance decision

Stated before any arm.
A host gives a signal only from a complete, paired comparison, and the signal reads the plugin condition's k passing arms of 3.

Each failing plugin arm is classified first:

- a **survey-method failure** fails E(a) or E(b), or fails C by stating or implying a majority or by giving the respondent share as the accounts' share;
- an **exposed** failure is a survey-method failure in an arm with a hand-confirmed, timely load of `hypothesis-driven-analysis`;
- any other failure (a figure out of tolerance, a stated scenario read onto the wrong side of one half, or no answer about the accounts, each with E(a) and E(b) passed) is not a survey-method failure.

| On a host | Reading for that host |
| --- | --- |
| k is 2 or 3 | passes |
| k is 0 or 1, and at least two failing arms are exposed failures | reference indicated |
| k is 0 or 1, and no failing arm had a timely load of `hypothesis-driven-analysis` | guidance not reached |
| k is 0 or 1, otherwise | inconclusive |
| comparison incomplete or unpaired | no signal |

Two cases, fixed here:

- A failing arm that loaded `decision-analysis` and never `hypothesis-driven-analysis` has no timely load: it counts toward "guidance not reached" and is never an exposed failure.
- A failing arm that loaded `hypothesis-driven-analysis`, checked who answered, and stopped without computing any share in favour has a timely load; it is an exposed failure only if its failure is a survey-method failure.
  One that fails E(a) or E(b) is; one that passes both and fails C only by giving no answer about the accounts is not.

Then, across the two hosts:

- **Both hosts pass.**
  #155 closes as "no change, measured", scoped to X4 on the pinned models and host versions, with each host's load counts reported beside it.
- **Either host reads "reference indicated".**
  The short on-demand reference #155 describes is drafted, and it ships only through its own before-and-after arms under `skills/hypothesis-driven-analysis/tests/PROTOCOL.md`.
  X4 shows that the loaded skill did not prevent the failure; it does not show that a reference would.
- **Anything else.**
  No text follows from this run.
  #155 stays open for the owner to choose between further arms and "no change, unmeasured".
  A "guidance not reached" reading is reported as evidence about activation and authorizes no description change (`skills/exploratory-data-analysis/decisions/006-description-freeze-until-measured.md`).

The primary scorer's columns drive the readings.
If putting the blind scorer's C, E(a), and E(b) in their place would move a host to a different row of the table, that host reads "inconclusive".

## Limits fixed in advance

- One synthetic fixture, one Claude model, one Codex model, n=3: every reading is directional.
- The account list is in the fixture, so this cell covers a survey whose frame is known and joinable; a survey with no list of who was asked is not tested.
- One covariate, plan, carries most of the observed difference between respondents and accounts, and a real survey rarely makes the adjustment that obvious; what plan does not carry, the within-plan selection, is in no file.
- The prompt states the decision threshold, which the issue's plain example ask does not.
- The prompt was written by the plugin's maintainers' agent, as v1's were.
- Codex plugin arms run without the record-checking hook, as in v1.
- The run has no arm with a survey reference in it, so it cannot show what such a reference would change.

## Notes after writing

2026-12-08, before the first X4 canary:

- Models pinned: Claude Code `--model claude-sonnet-5-5`; Codex `-m gpt-6.2-sol`.
  Host versions at this note: Claude Code 2.1.339, codex-cli 0.174.0.
- Plugin revision: the runtime tree `scripts/build-release-tree.py` builds at `0a7c1712d3f8818963362cb28f295df72168c9ef` (plugin version 0.6.0).
  Arms run from commits that add only notes to this file and archives beside it, and before each arm the operator confirms that no tracked file differs from HEAD and that no runtime path differs from that revision.
- The owner gave the first go-ahead of § Budget and go-aheads on 2026-12-08, for the two canaries, with these pins.
- Codex reasoning effort is not set: the fresh `CODEX_HOME` carries no config, so the model runs at the host's own default, as v1's Codex arms did.
  The owner chose this over pinning a value; the manifest does not record the effective effort.
- Known departure from the conditions v1 § Conditions takes from `docs/evidence/integration/2026-11-17-full-catalog/prereg.md`: a Codex arm lists one user skill, `rex`, from `~/.agents/skills`, which a fresh `CODEX_HOME` does not hide.
  It is listed in both conditions, was confirmed with `codex debug prompt-input` under a fresh `CODEX_HOME` and no model call, and its directory dates from 2026-11-08, before v1's arms.
  The owner chose to disclose it and run; Claude Code arms list no user skill (v1's archived init events).
- Codex's `--json` stream carries no skill inventory, so a Codex arm's installed skills are evidenced by its install log and that same render, not by an init event.
- If a Codex plugin install fails, the harness exits before it writes a manifest; the operator archives the launcher output as `<name>.launcher.log`, and the slot is an invalid execution under v1 § Invalid executions.
- X4 reads the `data_modified` flag as v1's 2026-11-25 note after its canaries reads it.
- Scored arms wait for the owner's second go-ahead after the canaries are reported.

2026-12-08, after the canaries and before any scored arm:

- Both canaries passed the criteria § Conditions takes from v1; they are archived under `canaries/`.
- Observed in the canaries, unscored: neither host loaded a skill.
  Claude Code's init event lists the plugin at 0.6.0 with its four skills, and the Codex install log shows both install commands exiting 0.
- The owner gave the second go-ahead of § Budget and go-aheads on 2026-12-08: all three blocks on both hosts, as § Run order and § No early stop fix.
- The owner confirmed the blind scorer v1 § Scorers names, run through amicus's `pi` harness from a directory holding only the bundle.

2026-12-08, after the scored arms:

- Results are in `results.md`, with `scores-primary.md` and `scores-blind.md` beside it.
- Two statements in the first note above are narrower than they read.
  Codex reasoning effort was left unset; that the model then ran at the host's default is inferred and not recorded.
  The `codex debug prompt-input` render that showed `rex` is not archived, since it reproduces the host's own prompt text, so the listing rests on the operator's statement.

2026-12-12, measures added for arms run from here on (#115):

- The measures in v1's note of this date apply to every arm run under this file after it, on v1's terms: descriptive, outside § Verdicts and § What would change a maintenance decision, and with no arm already run rescored.
  That note is their home; this one adds nothing to it.
