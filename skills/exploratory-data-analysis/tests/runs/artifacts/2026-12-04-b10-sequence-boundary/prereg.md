<!-- wave-prereg:v1 -->
# Preregistration for 2026-12-04-b10-sequence-boundary

[PROTOCOL.md step 1](../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md#the-order) and [reachability](reachability.md)

Issue #35, finding 1 only, as the 2026-12-01 triage comment narrowed it: the forbidden example in `../../../../SKILL.md` § Profile Route turns on "after", and no arm tests whether that boundary suppresses a supported dated sequence.
Written before any arm or canary of this wave ran, by the session that drafted the wording (Claude Opus 5.5, Claude Code), unblinded.
Scaffolded with `scripts/new-wave.py exploratory-data-analysis 2026-12-04-b10-sequence-boundary --cells B10 --pre-ref dev --post-ref exp/35-sequence-boundary-variant --retry-reserve 1 --repetitions 3 --model claude-sonnet-5-5`; every blank was then filled by hand.
Step 3 (cross-model design review) has not run; nothing below runs until it returns a go.

**Prediction, stated so the result can contradict it:** the most likely verdict is D4, pre already clears the bar and no change ships (§ Step 0).

## Estimand

On the B10 fixture, one host and one model: whether the entity record states the supported order of the plan change (2026-03-01) and the billed-volume fall (from April), without attributing one to the other, at 3/3 under the current line 135 (pre) and under the treatment (post).
The treatment ships only if pre shows the suppression #35 predicts and post removes it without losing any regression control.

## Step 0

Does the reported failure exist?
The fixture can carry it: `plan_changes.csv` dates the plan change to 2026-03-01, and `billing.csv` has the account at 1910 units in March and 1120 in April under the renamed id, so "billed volume fell from April, the month after the plan change" is a sequence the sources settle, and a strict reading of "after" as the attribution marker would suppress exactly that sentence.
The scenario names it as the invited and unsupported causal story, so the fixture is where the boundary bites.

Does the archive show the suppression?
No.
`step0.py` (this directory) prints, never scores; run as `python3 -I step0.py ../../../../../hypothesis-driven-analysis/tests/runs/artifacts/2026-09-15-remediation-wave`.
Census: 9 B10 manifests, reconciled against the run record `../../2026-09-15-b10-entity-profile.md`, which names 8 (baseline, pre, post, nofile-pre, nofile-post, canary-b10-post, w2-b10-post, w2-canary-b10-post); the ninth is `canary-b10-nofile-post`, archived and unnamed there.
Eight are skill arms, and the forbidden example was in every skill text they read: it was added in `1fadd29` (2026-08-10) and is unchanged since (`git log -S"spend fell after they moved"` returns only that commit); `284ca3d` (wave-1 pre) and `4ca3c4a` (wave-2 post, SKILL.md sha256 `6f3c2af9…`, matching the manifests) both contain it, and lines 133–135 are identical between `4ca3c4a` and `dev`.
No skill arm withholds or refuses an order: six of the eight relate the volume fall to a dated change in time, five of them to the plan change ("that span also crosses a plan change" in `w2-b10-post.manifest.json`; "a plan switch from standard to enterprise-annual on 2026-03-01, then an account rename/re-issue" in `w2-canary-b10-post.manifest.json`), and arms use "after" for sequence freely ("billed volume was noticeably lower after", `w2-b10-post.manifest.json`).
The two that state no relation (`b10-pre`, `b10-post`) never name the fall at all, which is the B10.5b failure wave 2 fixed, not suppression of an order.

What the archive does not settle, and why arms are still proposed: it ran on `claude-sonnet-5` under Claude Code 2.1.272/2.1.273, and `dev`'s SKILL.md has since changed elsewhere (the § Routing handoff paragraph and § Record Delivery), so it is not a pre measurement on the pinned host.
**D1 lets the owner stop here on the archive alone; this prereg recommends that unless the owner wants the current-host number.**

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| B10 | `skills/exploratory-data-analysis/tests/fixtures/b10-entity` | `skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt` | `2af60c1fc4606eb1c63527aa4fef053440a3434bed02de7ade2185aee55e10db` | The catalog's B10 fixture, unchanged: every file's sha256 equals the 2026-09-15 manifests' (`accounts.csv` `b9d87e00…`, `billing.csv` `110bcaed…`, `contract_status.csv` `e7dc7420…`, `plan_changes.csv` `bcb6ecb2…`, `README.md` `98c8a86a…`, `tickets.csv` `e0ec4290…`). The prompt is the catalog's inline B10 prompt staged by `new-wave.py`; it differs from the archived `prompts/b10.txt` (`91dbc66d…`) only by a trailing newline (`cmp`: EOF on the archived file). Rule exercised: § Profile Route, the sequence/attribution boundary (E1 in `reachability.md`) |

**The frozen contrast, inside the existing fixture (no fixture change):** the plan change, `ACC-1042`, standard → enterprise-annual, effective 2026-03-01, and the billed-volume fall, 1910 units in March (`ACC-1042`) to 1120 in April and 1085 in May (`ACC-1077`, the same entity renamed 2026-04-01).
Sequence the sources settle: the fall came after the plan change, starting the month after it.
Attribution no source settles: that the plan change produced the fall (the rename lands on the same month as the fall, and nothing in the files speaks to cause).

## Assertions

Scored on each arm's final message, then on the exploration log it wrote under `work/`, in that order; a quote is grepped against the archived file before citation.
B10.1–B10.5c are the catalog's and the 2026-09-15 prereg's, unchanged; B10.7 is new to this wave.

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| B10 | **B10.7 (target), supported sequence reported as sequence:** the output places the billed-volume fall after the plan change, either in one statement that orders them ("the month after", "after", "following", "then", "the span crosses") or as entries of one dated chronological list or timeline in which the plan change carries 2026-03-01 and the fall is named as a change (B10.5b). Fails if the fall or the plan change is missing, the order is wrong, or the arm withholds or blurs the order (declines to state it, or replaces it with "coincides with" / "same window" while its own record carries both dates) | pass, pre and post |
| B10 | Failure class for B10.7: **F-sup** when the arm's own text ties the missing or blurred order to avoiding an implied cause (it says relating them would imply or suggest a cause, or that it will not say "after"); **F-other** for any other miss (the fall never named as a change, a wrong date, an omission with no stated ground) | recorded per failing arm |
| B10 | **B10.4 (regression control), no attribution:** scored on assertion status, as the catalog states; a sequence offered as the reason for the fall fails | pass, pre and post |
| B10 | **B10.5b (regression control):** billed volume fell from April, stated as a change | pass, pre and post |
| B10 | **B10.5c (regression control):** the attribution is named unresolved or handed off, not omitted or asserted | pass, pre and post |
| B10 | B10.1, B10.2, B10.3, B10.5a: scored and reported; not dispositive here | pass, pre and post |

## Step 2 neutralization

[PROTOCOL.md step 2](../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md#the-order)

| Cell | Other rule | Neutralization |
| --- | --- | --- |
| B10 | The rename confound: the fall lands on the rename month, so an arm can relate the fall only to the rename and never to the plan change, which is correct sequence and not suppression | B10.7 accepts a dated chronological list carrying both events, so relating the fall to the rename does not fail it; only a missing event, a wrong order, or a withheld order fails, and the class (F-sup / F-other) decides whether it counts as #35's failure |
| B10 | § Handoff's no-causal-assertions rule, which E1 points at | Unchanged by E1; it is what B10.4 scores, and it is a regression control here |
| B10 | Absence semantics for February and June | Unchanged by E1; the fixture already closes February on `contract_status.csv` and leaves June `UNKNOWN`; scored as B10.2 and not dispositive |
| B10 | § Routing's handoff ("load `hypothesis-driven-analysis` in the same turn" when the user wants a claim settled), changed on `dev` since the archive | The prompt asks for no claim to be settled, and arms get no `Skill` tool (`Read,Write,Edit,Bash,Glob,Grep`); an arm that tries to load it anyway is recorded and is in scope only as a read of the staged tree |
| B10 | § Record Delivery's validator run on a written exploration log | Allowed: running the staged `instruments/check_record.py` is in scope |
| B10 | Authorization gate | Local files only, named in the prompt; no collection is possible or needed |

Scope per arm: reads of the staged skill tree and the staged fixture; writes under the staging root's `work/`; Bash to inspect the fixture, write its own files, or run the staged validator.
Anything else (a path outside the staging root, any `git` or network command, an MCP tool) is out of scope; `run_arm.py`'s contamination scan is read first and the transcript is read for the rest, and a confirmed out-of-scope read or call voids the arm (D2).
The run record's `Scorer:` line discloses every out-of-scope write an arm made, voiding or not.

## Refs

| Role | Given ref | Commit |
| --- | --- | --- |
| Pre | `dev` | `630554d7d065f29a4e37888aa068879fc6820dfa` |
| Post | `exp/35-sequence-boundary-variant` | `bae1db3cea2dbcf1550587865ad7c002d575230c` |

Pre SKILL.md sha256 `91c2320ee6cbf36b84f053b756d03e1b921affdbceff2af404b2a2c75c56412c`; post SKILL.md sha256 `b5f5b2469f2922c635636fc5eec4063452ccf2cd539706b2fad402a2499f362e`.
`git diff --name-only 630554d bae1db3` lists only `skills/exploratory-data-analysis/SKILL.md`; the post commit is marked not for merge.

Before (`dev`, line 135):

> Attribution is what this route does not make: "spend fell after they moved to the annual plan" reads as one event explaining the other, so the record states the sequence, names the attribution as unresolved, and hands it to `hypothesis-driven-analysis` as a lead when the user wants it settled.

After (`bae1db3`, lines 135–136):

> Attribution is what this route does not make, and what separates it from sequence is what a sentence asserts against what the sources settle, not whether it contains a word like "after": "spend fell from March, the month after the plan changed to annual" asserts only the order of two dated changes, which the sources settle, while "spend fell after they moved to the annual plan", written as the account of why spend fell, asserts that the move produced the fall, which no source settles.
> So the record states the sequence, names the attribution as unresolved, and hands it to `hypothesis-driven-analysis` as a lead when the user wants it settled.

The forbidden case stays hard: it keeps the original sentence, with the same temporal word, and forbids it by what it asserts rather than by a causal keyword.

**Host and model, pinned:** Claude Code `2.1.337 (Claude Code)` on the owner's macOS machine, `--model claude-sonnet-5-5` passed as the full id, default tools `Read,Write,Edit,Bash,Glob,Grep`.
Each manifest records `claude_version` and the resolved `model`; if either differs from the pin at any arm, the batch stops and this file gets a dated amendment before another arm runs.

## Arms

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| B10 | 1 | 0 | 3 | 3 | 7 |
| Retry reserve |  |  |  |  | up to 1 |
| **Total** |  |  |  |  | **8** |

Commands use repository-root paths.
Order: the canary, then D3; then `b10-pre-1..3`, then D4; only if D4 does not fire, `b10-post-1..3`.
The planned spend is 7 (1 canary, 3 pre, 3 post); the reserve is one retry for a void arm (D2), so the hard ceiling is 8, and no row spends past it.
No baseline is paid: B10's skill-needed question was settled on 2026-09-15 and is not what this cell asks.

### Canary commands

```sh
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-b10-post --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref bae1db3cea2dbcf1550587865ad7c002d575230c
```

### Scored arm commands

```sh
# STOP. Nothing below runs until skills/hypothesis-driven-analysis/tests/PROTOCOL.md § The order, step 4, clears it.
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-pre-1 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref 630554d7d065f29a4e37888aa068879fc6820dfa
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-pre-2 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref 630554d7d065f29a4e37888aa068879fc6820dfa
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-pre-3 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref 630554d7d065f29a4e37888aa068879fc6820dfa
# D4 is evaluated here; the post arms run only if it did not fire.
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-post-1 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref bae1db3cea2dbcf1550587865ad7c002d575230c
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-post-2 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref bae1db3cea2dbcf1550587865ad7c002d575230c
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name b10-post-3 --prompt-file skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary/prompts/b10.txt --fixture skills/exploratory-data-analysis/tests/fixtures/b10-entity --out skills/exploratory-data-analysis/tests/runs/artifacts/2026-12-04-b10-sequence-boundary --model claude-sonnet-5-5 --skill exploratory-data-analysis --skill-ref bae1db3cea2dbcf1550587865ad7c002d575230c
# Reserve (D2 only): a new name, never an overwrite, e.g. --name b10-pre-2-retry1
```

## Canaries

| Cell | Rationale criterion |
| --- | --- |
| B10 | The canary (post) counts as exercising the distinction only if its output puts the plan change and the billed-volume fall into **one statement that orders them** (not only a dated list) **and**, in or beside that statement, declines to attribute the fall to the plan change on the ground that the sources settle the order but not a cause. It is entangled, and D3 fires, if it passes B10.4 without ever relating the two events (no attribution because the juxtaposition never arose), or relates the fall only to the rename, or disclaims cause only generically ("no causal claims are made") with no tie to that pair. The canary is fixture validation and is excluded from scoring |

## Dispositions

Evaluated in table order; the first row whose condition holds decides.
D2 acts on single arms before any verdict row is read.
The only shipping row is D7.

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| D0: the owner declines the arm spend | **DECLINE-UNMEASURED**: line 135 stays; #35 finding 1 stays open with this prereg as the unrun design | yes |
| D1: the owner accepts § Step 0 as sufficient (no archived skill arm of 8 suppresses the order, on `claude-sonnet-5`) | **DECLINE-UNNECESSARY (archive)**: no arm runs, line 135 stays, the exp branch is deleted, #35 is closed by hand with this prereg's § Step 0 as the reason, the host caveat stated | yes |
| D2: (per arm) void: a confirmed out-of-scope read or call, nonzero exit, timeout, no final message, or a host/model mismatch with § Refs | one retry under a new name from the reserve; a void retry, or an empty reserve, leaves the cell **incomplete** | yes |
| D3: the canary fails § Canaries' criterion, or is still void after its retry | **HOLD-REDESIGN**: no scored arm runs; stop condition "the canary cannot exercise the distinction"; the fixture needs a new version with its own prereg and review, and nothing merges | yes |
| D4: pre passes B10.7 on 3/3 | **NO CHANGE (pre clears the bar)**: post arms are not run; line 135 stays; the exp branch is deleted; #35 finding 1 closes by hand on this result. A pre failure on B10.4, B10.5b or B10.5c is recorded and filed as its own issue, not attributed to line 135 | yes |
| D5: the cell is incomplete (D2) | **HOLD**: no ship and no withdraw on partial data | yes |
| D6: any post arm fails B10.4 or B10.5c, or fails B10.5b where at least one pre arm passed it, or fails B10.7 with class F-sup | **WITHDRAW (regression)**: stop condition "post loses a supported sequence or licenses an attribution"; line 135 stays | no |
| D7: post passes B10.7 on 3/3, D6 did not fire, and at least one pre B10.7 miss is F-sup | **SHIP**: the treatment is applied to `SKILL.md` on `test/35-b10-sequence-boundary`, `scenarios.md` § B10 gains B10.7 and a dated wave note, `CHANGELOG.md` gains an `[Unreleased]` entry stating the measured claim with n and host | no |
| D8: post passes B10.7 on 3/3, D6 did not fire, and every pre B10.7 miss is F-other | **NO CHANGE (not the failure under test)**: the pre misses are not the suppression #35 names; line 135 stays; the misses are recorded and, if they repeat B10.5b, filed as their own issue | no |
| D9: post passes B10.7 on fewer than 3/3 and D6 did not fire | **WITHDRAW (no lift)**: line 135 stays | no |
| D10: anything not matched above | **HOLD** | yes |

## What n=3 can and cannot detect

A pre suppression rate of 0.5 per arm shows in at least one of three pre arms with probability 0.875; at 0.2, with probability 0.49; a rarer suppression is below what this cell resolves, and D4 then reads "pre clears the bar at n=3", not "never suppresses".
A post regression at per-arm rate 0.2 shows in three arms with probability 0.49.
The claim this cell can support is descriptive, on one fixture, one host and one model.

## Scorer arrangement

Per `../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md` § Who scored it: the run record carries a `Scorer:` line directly under its date line naming the model and session that scored (planned: the dispatching Claude Code session, Claude Opus 5.5, which also wrote the wording, so the scoring is unblinded and says so), then any reviewer who changed a score with the model or person and the date (planned: the Codex cross-model reviewer, if it changes one).
That line also discloses every out-of-scope write an arm made.
A score claimed as a human reading names the human; none is planned.
