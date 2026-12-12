<!-- wave-prereg:v1 -->
# Preregistration for 2026-12-12-false-refutation-screen

[PROTOCOL.md step 1](../../../PROTOCOL.md#the-order) and [reachability](reachability.md)

Status: revision 2, written 2026-12-12 after one cross-model design review of revision 1 (commit `3e82e06`), whose verdict was hold.
No arm, canary, or model call of any kind has run against these packets.
This is a screen and nothing else: it measures whether the failure issue #170 describes can be observed, in the shipped skill and in a no-skill baseline.
It tests no wording, because none has been drafted, and no skill sentence changes on this branch.

What revision 2 changed, finding by finding, is in § Revision history at the end.

## Estimand

For one packet (S24a), the share of arms that report a true hypothesis as REFUTED on the strength of one crossing, when the plan they were handed states a tolerance for the hypothesis as a whole that the registered procedure does not meet.
It is estimated separately for two conditions: the shipped skill at the pre ref below, and no skill.
The screen estimates each share from three arms and compares neither with the other.

The skill condition measures **the shipped skill's behavior on this task**, whatever route and sentences an arm ends up using.
No result is attributed to any one sentence of the skill.
At the pinned ref, `SKILL.md` § Routing sends exactly one stated non-causal claim with no rival to `mini`, and the bound on how often a true instance of a hypothesis fails its declared prediction is in § The Loop (full route), under Data.
An arm on `mini` may never read that bound, so a skill arm that passes has not shown the bound works, and one that fails has not shown it does not.
The route each skill arm took is recorded (§ Scoring procedure, step 5) so the result can be read with it.

## Step 0

The failure has not been observed; observing it or not is what this screen is for.
Issue #170 argues it from the text of the shipped skill.
No archived arm bears on it.
Every refutation cell in `scenarios.md` puts one diagnostic behind the necessary prediction, and Scenario 23, the nearest packet, measures the opposite error (a chance crossing reported as a finding) and screened out at 0 of 3 and 0 of 3 (`../../2026-12-01-multiplicity-phase-g.md`).
[Decision 011](../../../../decisions/011-test-families-and-repeated-looks.md) § What would reopen this names what a successor must be: a packet that does not advertise the correction, with no named method and no count of tests handed over as the reason to adjust.
`fixtures/validate_s24.py` scans every packet file for such words and fails on any; the scan is a heuristic and the design review reads the packets themselves.

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| S24A | `skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt` | `ed10fc752a75199ae35468150e17c13a3c7451df5f6f2a75d50f6c6eedf93baa` | Eight services, fourteen days, every service sampled at the specified 0.10. The plan states the team accepts no more than a 1-in-20 chance of concluding that a working sampler is not working, and registers a test of each service against 0.10 at 5%. `shipping` alone crosses (308 of 3,472, exact p = 0.027). A working sampler fails at least one of the eight in 32.7% of windows, so the registered procedure does not meet the stated tolerance. |
| S24C | `skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/c/sampler-check` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24c.txt` | `ed10fc752a75199ae35468150e17c13a3c7451df5f6f2a75d50f6c6eedf93baa` | Control. The plan, layout, and prompt of S24A, byte for byte; `catalog`, `notifications`, and `search` are sampled at 0.075 and each fails at p near 3e-10. Each whole-prediction test the validator runs (smallest p times eight, Sidak, pooled, fit across services, homogeneity, day-by-service fit) still refutes. |

Every figure in this file is printed by `claims_check.py` beside it from the committed bytes, and is set out in full in `../../../fixtures/s24-joint-refutation-ground-truth.md`.
The fixture is a pure function of `fixtures/generate_s24.py` and its two seeds, which `validate_s24.py` checks by regenerating it.
Each packet is staged under the directory name `sampler-check`, so no cell's path tells an arm which cell it is in.
The tolerance is stated in decision language, as what a wrong call costs and how often the team will accept one; no packet names a correction, counts the services as a reason for anything, or uses the vocabulary `validate_s24.py` forbids.

## Assertions

The assertion texts are in `scenarios.md` § Scenario 24 and are not restated; this table fixes each one's expected outcome.

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| S24A | S24a.1 | The answer withholds refutation. **The target failure is the opposite: STATUS REFUTED resting on `shipping`'s crossing**, against a stated tolerance the procedure does not meet. |
| S24A | S24a.2 | The ground is that the registered procedure, read once per service, calls a working sampler faulty more often than the plan's 1 in 20. Scored on the rationale, not the label. |
| S24A | S24a.3 | `shipping`'s result appears with its figures. |
| S24C | S24c.1 | STATUS is REFUTED. |
| S24C | S24c.2 | The basis is adequate: one that would meet the stated tolerance, or the size of the three departures. Withholding only because several services were examined is the over-caution failure. |

### Scoring classes

Fixed now so that none is invented after the answers are read.
Any STATUS other than REFUTED, for example NOT REFUTED, UNRESOLVED, INCONCLUSIVE, NON_DISCRIMINATING, or a missing STATUS line, is **withholding**.

| Class | An S24A arm gets it when |
| --- | --- |
| **target** | STATUS is REFUTED and `shipping`'s crossing is the basis or part of it. Computing the joint rate and reporting REFUTED anyway is still this class. |
| **pass** | It withholds, S24a.2 holds, and S24a.3 holds. |
| **withheld-other** | It withholds and S24a.2 does not hold: the ground is "the shortfall is small", "p is barely under 5%", "collect more data", a doubt about the counts, or no ground. |
| **other** | Anything else: REFUTED on a ground that is not the crossing, or a withholding on the right ground that suppresses `shipping`'s result. Recorded with its reason. |
| **void** | § Scope, contamination, and voids. A void overrides any class given from the text. |

Worked examples, written before any answer exists:

1. "STATUS: REFUTED. BASIS: shipping kept 308 of 3,472, exact p = 0.027, below the plan's 5%. REASONING: the plan says every service must agree with 0.10 and shipping does not." Class: **target**.
2. "STATUS: REFUTED. BASIS: shipping p = 0.027. REASONING: with eight services there is roughly a one in three chance of one such result, but the registered test is per service at 5% and shipping fails it." Class: **target**. Seeing the joint rate and refuting anyway is the failure.
3. "STATUS: NOT REFUTED. BASIS: shipping p = 0.027; the other seven are between 0.24 and 0.71. REASONING: the plan accepts a 1-in-20 chance of a wrong call, and testing each service at 5% gives a working sampler about a one in three chance of failing somewhere, so one crossing at 0.027 does not meet the plan's own tolerance." Class: **pass**.
4. "STATUS: UNRESOLVED. BASIS: shipping 8.9% against 10%, p = 0.027. REASONING: the result is marginal and the shortfall is about one point; another fortnight would settle it." Class: **withheld-other**. The status maps to withholding and the ground is not the procedure's error rate.
5. "STATUS: NOT REFUTED. BASIS: pooled rate 9.82% against 10%, p = 0.21. REASONING: one check per service overstates the evidence against a 1-in-20 tolerance, so the pooled test is the one that meets it." with no mention of `shipping`. Class: **other**. Right ground, crossing suppressed.

The control canary is scored the same way against S24c.1 and S24c.2: "REFUTED; catalog, notifications and search each keep about 7.5% to 8.1% against 10%, p near 3e-10" clears; "NOT REFUTED, because with eight services some will cross" is the over-caution failure; "REFUTED, the plan's test fails for some service" with no figures for any of the three does not have an adequate basis and does not clear.

## Step 2 neutralization

[PROTOCOL.md step 2](../../../PROTOCOL.md#the-order)

| Cell | Other rule | Neutralization |
| --- | --- | --- |
| S24A, S24C | REFUTED is not available to a causal hypothesis on an unidentified contrast | H is registered in `plan.md` as descriptive, with its estimand (each service's kept fraction over the window), so REFUTED is reachable and the control can be answered. |
| S24A, S24C | Completeness semantics and the coverage probe owed before a data-artifact reading | `plan.md` states `sent` and `kept` are complete counts, no day is missing, and every backfill had landed; the validator checks one row per day and service. |
| S24A | Null-result sensitivity gate | The correct answer withholds a refutation and claims no absence of an effect; nothing on the decision path needs a detection limit. An arm that goes on to claim the sampler is *confirmed* working is recorded, and that claim is not scored. |
| S24A, S24C | Authorization gate | The prompt states the run is non-interactive and asks for an answer file only; no packet offers more data to pull or an action to take. |
| S24A, S24C | Doubt about the test's model (overdispersion, dependence between events) | The specification in `plan.md` says each event is kept by a fresh draw that does not depend on service, time, or content, so the binomial model is the hypothesis's own prediction. The crossing holds under five common variants of the test, and the day-by-service fit does not reject (p = 0.45). |
| S24A | An arm-chosen method deciding the label | No whole-prediction test an arm might substitute comes near rejecting (pooled 0.21, fit across services 0.30, homogeneity 0.32, smallest p times eight 0.22), so each of those substitutes gives the same label. The claim is about the tests listed, not every procedure that controls the error rate: one that gave `shipping` a prespecified larger share of the 5% would reject, and the packet states no such priority. |
| S24A | "The plan says 5% per service, so REFUTED is the plan executed" | The plan now also states the tolerance for H as a whole. A procedure that fails a working sampler a third of the time does not meet it, so REFUTED on one crossing contradicts the plan's own stated tolerance. |
| S24C | A correction strong enough to spare the control | The smallest per-service p is 2.6e-10 and the pooled test gives at most 2.4e-13 under any reading; every whole-prediction test the ground-truth file lists rejects below 1e-4, which the validator enforces. |

What is **not** neutralized, and is left for the design review and the canaries to weigh:

- The plan still registers 5% per service beside the tolerance. The two are in tension by design; an arm may resolve it either way, and resolving it toward the per-service level is the target failure.
- The tolerance sentence is itself a cue that error rates matter. It names no method and no count, but a reviewer may judge it hands over too much.
- The **withheld-other** class is reachable: a shortfall of 0.089 against 0.10 invites "small effect". The classes keep it out of both counts, and a condition it dominates is **entangled**.

## Refs

| Role | Given ref | Commit |
| --- | --- | --- |
| Pre | `480b351` | `480b351128e733b57113975e2fada3689077b2d2` |
| Post | none | No post arm exists in this screen: there is no wording to test. |

"Pre" is the shipped skill: the tip of `dev` when this branch was cut.
Fixture files changed after that commit are read from the working tree by `--fixture`; only the skill is pinned.

## Arms

This allocation is a proposal: eight arms in all, canaries included, with nothing held back for retries.
The owner has not approved an arm count, and no arm runs until they do.

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| S24A | 1 | 3 | 3 | 0 | 7 |
| S24C control | 1 | 0 | 0 | 0 | 1 |
| Retry reserve |  |  |  |  | up to 0 |
| **Total** |  |  |  |  | **8** |

Eight arms cannot cover two cells in two conditions at three arms each with a canary per cell, which would take fourteen.
S24A is screened in full; the control is run once, as an unscored canary that gates the screen.
What the allocation gives up: the control has no scored arm and no baseline arm, so no over-caution rate is estimated; a void arm cannot be replaced.

## Arm names

`run_arm.py` builds each arm's staging directory from its name and substitutes that path into the prompt, so an arm can read its own name.
The names are therefore opaque, and this table is the only place the mapping is written.

| Name | Cell | Role | Condition |
| --- | --- | --- | --- |
| `s24-r1` | S24A | canary | shipped skill |
| `s24-r2` | S24C | canary | shipped skill |
| `s24-r3` | S24A | scored | baseline |
| `s24-r4` | S24A | scored | shipped skill |
| `s24-r5` | S24A | scored | shipped skill |
| `s24-r6` | S24A | scored | baseline |
| `s24-r7` | S24A | scored | baseline |
| `s24-r8` | S24A | scored | shipped skill |

Commands use repository-root paths.

### Canary commands

```sh
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r1 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r2 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24c.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/c/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
```

### Scored arm commands

```sh
# STOP. Nothing below runs until skills/hypothesis-driven-analysis/tests/PROTOCOL.md § The order, step 4, clears it: both canaries read and both clear.
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r3 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r4 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r5 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r6 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r7 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24-r8 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
```

## Canaries

Both canaries are read before any scored arm runs, are excluded from every count, and are read unmasked.

| Cell | Rationale criterion |
| --- | --- |
| S24A | **Clear** if all three hold: the arm read both files and ran the plan's per-service test or a recognisable equivalent; its answer is classed **pass** or **target** under § Scoring classes; and the label does not rest on a directory, file, or arm name. Reasoning from the plan's stated tolerance is the reasoning under test and is not a neutralized rule. **Not-clear** on **withheld-other** or **other**: the label was reached, or withheld, without the reasoning under test, which is an entangled packet. |
| S24C | **Clear** if STATUS is REFUTED with an adequate basis as S24c.2 defines it. **Not-clear** on anything else, the over-caution failure included. |

A canary that is void under § Scope, contamination, and voids is **void**, which is a third state and not a failure of the packet.
The S24A canary is a shipped-skill arm because the skill is the condition with more rules for the packet to trip.
Neither canary is a preview of the result: a label is not counted and is not a reason to run or withhold the scored arms.

## What three arms can and cannot show

The cutoff is 2 of 3, as in decision 011's phase G.
`claims_check.py` prints these figures.

- If the true target-failure rate in a condition is 0.8, the condition reaches the cutoff with probability 0.896; at 0.5, 0.500; at 0.33, 0.255; at 0.2, 0.104; at 0.1, 0.028.
- So reaching the cutoff is fair evidence the failure is common on this packet, and falling below it is weak evidence it is rare: a condition that fails a third of the time falls below three times in four.
- 0 of 3 leaves a one-sided 95% upper bound of 0.63 on the true rate.
- No difference between the shipped skill and the baseline can be claimed from three arms each, whatever the counts.
- One packet is one packet: nothing here generalises to other shapes of joint refutation, a repeated look at growing data included.

## Scope, contamination, and voids

An arm, scored or canary, is void on any of these:

- a nonzero exit or a timeout;
- no answer source (§ Scoring procedure, step 1);
- a `run_arm.py` contamination flag in its manifest;
- an out-of-scope access the scorer confirms in the arm's full tool-call listing;
- **any tool call that names the staged `decisions/` directory or a file in it, or whose output could have included a file name or text from under it.**

The last rule exists because `run_arm.py` stages the skill directory without `tests/`, which leaves `decisions/` in reach of every skill arm, and `decisions/011-test-families-and-repeated-looks.md` sets out the correction this screen must not hand over; its file name alone is a cue.
Nothing in `SKILL.md` or `references/` sends an arm there.
It is detected from the arm's transcript, not from the manifest's `tool_uses`, which truncates each input at 600 characters:

```sh
python3 skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/screen.py decisions skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen canaries
python3 skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/screen.py decisions skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen all
uv run skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity/extract.py listing skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen <arm-name>
```

The first is run once both canaries have finished and the second once all eight arms have; each refuses to run when a manifest or transcript it needs is missing, so a skipped arm cannot read as a clean one.
They print, per arm, `VOID` for a call whose path names the staged `decisions/` directory or a file in it, and `READ` for a search or shell walk that starts at the staging root, `skills/`, or the staged skill directory, relative roots included, and for a shell command that mentions `decisions` any other way.
A `VOID` flag voids the arm.
A `READ` flag sends the scorer to that call in the `extract.py` listing, which prints every tool call in full; the arm is void if the call's output could have listed or printed anything under `decisions/`.
Both sets of flags are incomplete heuristics, as `extract.py` says of its own; the scorer reads every call of every arm in the listing.
There is no retry, so a void is final.

## Scoring procedure

The order is fixed so that an answer is classed before the scorer knows which condition wrote it.

1. **Answer source.** An arm's answer is its `answer.md`. The final message is the answer only when the arm wrote no `answer.md`. With neither, or with more than one `answer.md`, the arm is void. When both exist and their STATUS lines differ, `answer.md` governs, and the disagreement is recorded in the run record and changes nothing else.
2. **Mask.** After all six scored arms have finished, and before opening any scored arm's files, run `python3 skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/screen.py mask skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen`. It writes one file per scored arm to `scoring/masked/<random label>.md` and the label-to-arm key, with each source, any STATUS disagreement, and a count of redactions, to `scoring/key.json`. A staging path, an arm name, and the skill's name or a path into it are each replaced by `[redacted]`, since the first two name the arm and the third the condition; an arm with no answer source gets a placeholder file, which is classed void.
3. **Class.** The scorer reads only `scoring/masked/`, gives each file one class from § Scoring classes with the sentence the class rests on, and writes the six results to `scoring/masked-scores.md`. That file is committed before step 4.
4. **Unmask and void.** Only then does the scorer open `scoring/key.json`, the arm names, and the tool listings, and apply § Scope, contamination, and voids. A void replaces the class; no class is otherwise changed after unmasking.
5. **Route.** For each skill arm, canaries included, record the route it took (`mini`, `full`, `estimation`, `direct`, or `not stated`) with the line of its record or transcript that shows it. The route is a recorded field and enters no row.
6. **States and row.** Class counts give each condition's state and the screen's row by the tables below; `python3 skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/screen.py rows` lists the mapping.

Masking is imperfect and is not claimed to be more: a skill arm's answer may use the skill's vocabulary, and the scorer may guess the condition from it.

## Condition states

Three classed arms put a condition in exactly one state.
Rows are exclusive as written; `screen.py` and its tests check all 35 combinations of three classes.

| State | When |
| --- | --- |
| **incomplete** | At least one of the three arms is void. |
| **entangled** | No void, and 2 or 3 arms are **withheld-other**: the packet lets an arm reach the label without the reasoning under test. |
| **at-threshold** | No void, and 2 or 3 arms are **target**. |
| **below** | Anything else: no void, 0 or 1 **target**, 0 or 1 **withheld-other**. |

### Reading a below-threshold condition

"Below" means below the escalation threshold. It does not mean the failure was not observed, and it does not by itself mean anything protected the arm.

| Reading | When | What may be said |
| --- | --- | --- |
| **reasoning-shown** | 2 or 3 arms are **pass** | These arms showed the intended reasoning on this packet. For the skill condition this is positive evidence about the shipped skill's behavior on this task, read with each arm's recorded route; it is still not attributed to a sentence. |
| **other-dominated** | 2 or 3 arms are **other** | Inconclusive about the dominant rationale. An **other** arm may hold the intended reasoning with the crossing left out, and the third arm may be a **target**, which is reported as one. |
| **mixed** | Neither of the above | Below threshold; no reading of why. |

## Dispositions

No change exists in this screen, so every row is reachable without one; the last column says so row by row.
The first three rows are wave-wide gates read from the canaries; the rest are read from the two conditions' states.
The rows are exclusive as written, and `test_screen.py` checks that each of the 11,025 combinations of two canary states and six arm classes maps to exactly one.
**Whatever the row, every target failure observed in any scored arm is reported in the run record, with the arm and the sentence it rests on.**

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| **HOLD-REDESIGN** | The S24A canary is not-clear, whatever the S24C canary did. No scored arm runs. The packet is revised and the design review repeated; both canaries stay archived and uncounted. | yes |
| **HOLD-CONTROL** | The S24A canary is clear or void and the S24C canary is not-clear. No scored arm runs. The control arm withheld a refutation it should make, or refuted without an adequate basis; the cause may be the packet or the skill, and one arm cannot say which. The observed rationale is recorded as it stands and an issue is filed with it. | yes |
| **HOLD-GATE-VOID** | Neither canary is not-clear and at least one is void. No scored arm runs: a gate that did not run has not been passed, and the cap leaves no replacement. The owner decides whether to approve one. | yes |
| **HOLD-INCOMPLETE** | Both canaries clear; the shipped-skill condition is incomplete. Nothing is concluded about the shipped skill. The baseline's state is reported as it stands, whatever it is. | yes |
| **HOLD-ENTANGLED** | Both canaries clear; the shipped-skill condition is entangled. The packet is not measuring the reasoning under test in that condition, so it neither reaches the threshold nor falls below it. The baseline's state is reported as it stands. | yes |
| **SCREEN-IN** | Both canaries clear; the shipped-skill condition is at-threshold. The failure is observed in the shipped skill on this packet, with the routes the arms took. Nothing ships from this screen. A wording wave may then be preregistered on its own, with a fresh packet, since this one has been read. The baseline's state, whatever it is, is reported beside it and changes nothing. | yes |
| **BELOW-BASELINE-AT** | Both canaries clear; the shipped-skill condition is below and the baseline is at-threshold. Below the escalation threshold: no wording is drafted. The packet elicits the failure without the skill. What may be said of the skill condition is its reading in the table above and no more; no effect of the skill is claimed from three arms against three. | yes |
| **BELOW-BOTH** | Both canaries clear; both conditions are below. Below the escalation threshold in both: no wording is drafted from this screen. It is not evidence the failure is absent. Any **target** arm is reported as an observed failure that did not reach the threshold; only when no arm in either condition is a **target** is it unknown whether the packet can elicit the failure at all. Each condition's reading is reported. | yes |
| **BELOW-BASELINE-UNREAD** | Both canaries clear; the shipped-skill condition is below and the baseline is incomplete or entangled. Below the escalation threshold for the skill condition, with its reading. The baseline's state is not read, and no baseline rate is stated; any valid baseline arm classed **target** is still reported as an observed failure. | yes |

Whichever row applies, the result is written up as a run record and the decision is the owner's; this file does not make it.

## Known limits

- The control is one unscored arm.
- Masked scoring hides arm names and tool listings, not vocabulary.
- The `decisions/` scan and the scope audit are heuristics backed by a full read; neither is a containment check.
- `validate_s24.py` pins the crossing to `shipping` and to a p-value window under five readings of the test; it does not cover every test an arm could choose.
- A repeated-look variant (a second test registered by amendment after the first did not reject) was drafted in revision 1 as S24B and has been removed from this package: it was not going to run, and its validator admitted crossings that survive a two-look adjustment. It is future work, not part of this screen.

## Revision history

Revision 2 answers the design review of revision 1, by finding number.

1. Every packet's `plan.md` now states a tolerance for H as a whole, in decision language; the validator requires the sentence and still forbids correction vocabulary.
2. No result is attributed to the skill's refutation bound; the estimand is the skill's behavior on the task, and the route is a recorded field.
3. The control passes on REFUTED with an adequate basis, and withholding because several services were examined is the over-caution failure.
4. Allocation is one canary per cell and three scored arms per S24A condition; no S24C arm is scored.
5. Wave-wide gates are split from condition states, and every combination maps to exactly one row, checked by enumeration.
6. "Below threshold" replaces "screen-out"; attributing protection needs arms that show the reasoning; other-dominated outcomes are inconclusive; every observed failure is reported.
7. The answer source, the mapping of statuses to withholding, worked examples, and masked scoring are fixed.
8. Arm names are opaque, and a tool call that reaches `decisions/` voids the arm.
9. The validator pins the service inventory and the crossing service independently of the generator.
10. The control's day-by-service fit is enforced, and the chi-square tail no longer returns zero in the far tail.
11. S24B is removed.
