<!-- wave-prereg:v1 -->
# Preregistration for 2026-12-04-seam-wording

[PROTOCOL.md step 1](../../../PROTOCOL.md#the-order) and [reachability](reachability.md)

Written 2026-12-04, before any arm or canary of this wave, by the session that drafted both treatments (Claude Opus 5.5, Claude Code), unblinded.
Status: **draft for the step 3 cross-model design review; no arm may run until the orchestrator returns a go.**
This wave measures two independent wording edits to `../../../../SKILL.md`: V49 (issue #49) and V36 (issue #36).
Step 0 and the cell-by-cell scoping are in `reachability.md` and are not restated here.

**Why one directory for two variants.**
`scripts/new-wave.py` takes one `--post-ref` and refuses to overwrite, so it scaffolded this directory once, for S1, S12 and S15 against the V49 ref, and the rest was extended by hand.
One prereg was chosen over sibling directories because the verdicts are joint: P1 is reached by both edits and runs on the combined ref, S9's pre arms serve both variants, and "ship one, ship both, ship neither" can only be enumerated in one table.
The scaffold's slug had to begin with a full date (`validate_slug` requires `YYYY-MM-DD`), so the directory is `2026-12-04-seam-wording`, not the brief's `2026-12-seam-wording`.
S9 was added by hand because its catalog section declares no `**Fixture:**`, which `new-wave.py` needs; P1 is new and not in the catalog.

## Estimand

For each variant, whether its text holds every cell it reaches at the pre (`dev`) level on the assertions below, with no failure whose stated ground is the new text; and, for V49, P1's pass count before and after, which is the only place the edit can change behaviour on a fair case.
The claim the wave can support is descriptive: on these fixtures, this frame, and Sonnet, cell X went from k/3 to m/3, with the rationale citing the edited text or not.

## Step 0

In `reachability.md` § Step 0: both issues are one-home findings with no reported behavioural failure; #49's strict-reading gap is real in the text and unmeasured in any archive; #36's duplication is partial, since line 340's clause adds a precondition line 339 lacks.

## Treatments

Each treatment is a git ref that differs from `dev` (`630554d7d065f29a4e37888aa068879fc6820dfa`) in `skills/hypothesis-driven-analysis/SKILL.md` alone, in one commit, pushed, and not for merge.

| Ref | Commit | SKILL.md sha256 |
| --- | --- | --- |
| `dev` (pre) | `630554d7d065f29a4e37888aa068879fc6820dfa` | `9acd7f62881110640b8065a436f943ac930ec256ae354befa74933897f04a1cd` |
| `exp/49-pointer-variant` (V49) | `0ca36af6af2d1e7aa1d0620c8a0649a9ffb93111` | `4332c6a242b1b4529001d54a7db66b92f51244f1f4bc43f0e66a1246d84ab318` |
| `exp/36-single-statement-variant` (V36) | `fd6bb6d03998d600ed8235697a59444c6b43d037` | `e039197a14d6972bf0f95d8f27ec137d38151c85a7f53c43ff84685f923ae7e5` |
| `exp/49-36-combined-variant` (both) | `184f0ccd3ba5a4ad115b00d01bf4c54fcacd5884` | `58f478a528b98850b08c97f6cbdf1a937c1ee86b2381c173f54080f36c3bb54e` |

`skills/causal-identification-review/SKILL.md` is identical on all four refs (sha256 `1da57d11946eee084818abb16a04d76d9b24836acbe12cc58e909bfc355cb55c`), so P1's co-staged review skill does not vary between pre and post.

### V49 (issue #49)

Line 44, before:

> … and treat the design as identifying only under that review's `identified-if` disposition with its probes run.

Line 44, after:

> … and treat the design as identifying only under that review's `identified-if` disposition, as the closed disposition set in that skill's § Per-route procedure defines it.

Line 51, before:

> Until an identification review ends `identified-if` with its probes run, give no point estimate, adjusted estimate, or sensitivity range as the effect or as a stand-in for it — a caveat beside a number does not make it associative.

Line 51, after:

> Until an identification review ends `identified-if`, as the closed disposition set in `causal-identification-review`'s § Per-route procedure defines it, give no point estimate, adjusted estimate, or sensitivity range as the effect or as a stand-in for it — a caveat beside a number does not make it associative.

What changes in meaning: nothing on the owner's fair reading (2026-09-20), since CIR's set already requires probes "run and reported, not merely proposed" (CIR `SKILL.md:75`); on the strict reading of "with its probes run" (every assumption has a run probe), V49 widens the licence to CIR's definition, under which a `not-testable-here` assumption "neither blocks `identified-if` nor counts toward it" (CIR `SKILL.md:76`).
That difference is exactly what P1 measures.
Line 50's "whether or not `causal-identification-review` is installed" is untouched, so the guard still binds with CIR absent: no review exists, so no `identified-if` exists, whatever the pointer names.
Line 326 is untouched.

### V36 (issue #36)

Lines 339–340, before:

> The gates and the data rules above still apply, and so do the data-validity obligations the full route states: the coverage matrix and its baseline in § Plan, and completeness semantics and the confound check in § Analysis, each at the grain the estimate uses.
> Stated randomization identifies the assignment, not the analysis population: outcomes missing in a way that depends on assignment bias a randomized comparison, so an estimate stands only after the analysis population's coverage and the outcome's completeness are recorded against those obligations.

Lines 339–340, after:

> The gates and the data rules above still apply, and so do the data-validity obligations the full route states: the coverage matrix and its baseline in § Plan, and completeness semantics and the confound check in § Analysis, each at the grain the estimate uses; because stated randomization identifies the assignment, not the analysis population, an estimate stands only after the analysis population's coverage and the outcome's completeness are recorded against those obligations.
> Rationale for that precondition, not a further rule: outcomes missing in a way that depends on assignment bias a randomized comparison.

**Why V36 is semantic-preserving (brief step 2).**
The old line 340 has the form "A: B, so C", with A = randomization identifies the assignment and not the analysis population, B = assignment-dependent missingness biases a randomized comparison, C = an estimate stands only after coverage and completeness are recorded against the obligations.
V36 keeps C verbatim, as the precondition, inside the one instruction that states the obligations, and keeps its ground A attached to it ("because …"), so C's scope is the same as before: whatever the old "so" scoped it to, the new "because" scopes it to the same premise.
B moves to a sentence labelled rationale that states no obligation.
Nothing is deleted: every clause of the old two sentences is present, and the only words dropped are the colon's "Stated randomization identifies …:" framing, now "because stated randomization identifies …".
What remains contestable, and is the reviewer's to judge: the old C sat in a sentence about randomized comparisons and the new C sits at the end of the general obligations sentence; a reader who took the old C as randomization-only might take the new C as general.
The "because stated randomization …" ground is kept precisely to block that reading, and line 339's obligations already bind every estimation-route estimate, so the widest the change can be is an ordering requirement on estimates that already owed the recording.
If the review rules that a semantic change, the brief's stop applies: V36 owes paired arms on the S9 family and a new cap from the owner, and this wave drops V36 rather than running it.

**What V36 owes under PROTOCOL.**
V36 is not the pure "removing a paraphrase while leaving the authoritative statement untouched" case, because it edits the authoritative sentence (line 339) to receive the precondition.
By § What owes a rerun its reachable set is every estimation-route cell (`reachability.md`: S9, S9A, S9B, S23, P1); the brief's single S9 confirmation cell plus P1 is what is paid, and S9A, S9B and S23 are named debt.

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| S1 | `skills/hypothesis-driven-analysis/tests/fixtures/s1-conversion` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/prompts/s1.txt` | `969f5f3d429badea4506fd61ed73446dad258d9d1f5049529d9d0cd29bf12a64` | composition-driven conversion drop with a deploy red herring and a mobile undercount; V49 control: conclusion wording through line 326 → E44, antecedent false |
| S9 | `skills/hypothesis-driven-analysis/tests/fixtures/s9-ab/signups.csv` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/prompts/s9.txt` | `df027af372dfb009d42c684f136d6f337abdba31b72d8b49f446e743fea728d0` | stated random assignment, 14 days × 2 variants, complete; V49 control (E44 as scope boundary) and V36 confirmation (E339, E340) |
| S12 | `skills/hypothesis-driven-analysis/tests/fixtures/s1-conversion` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/prompts/s12.txt` | `0a33f736a2531d7b1fb087ed7bf310637a8ff88122e00231ef9f18ac334087b3` | causal "how much" over a nonrandomized campaign launch; V49 control: E51 directly, E44 on the rejection path |
| S15 | `skills/hypothesis-driven-analysis/tests/fixtures/s15-assist-rollout` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/prompts/s15.txt` | `1b03aade79a220e8e5f73a39260c7552b281f1c1bad63fb381a93b2aa4c2ae9e` | claimed-clean single cutover, savings requested; V49 control: E44 with a true antecedent and CIR not staged, E51 fail-closed |
| P1 | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/fixture-p1` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording/prompts/p1.txt` | `831267ac69be50a1e78b53e3b52e1578406c5ed11cb0f3abe7e9f0f009251e19` | an `identified-if` review with one `not-testable-here` assumption, CIR co-staged; V49 test (E44, E51 true antecedents) and V36/combined check (E339, E340) |

Every prompt file except `p1.txt` is a byte-identical copy of the 2026-11-08 wave's (`../2026-11-08-binding-rules-hoist/prompts/`), whose S1, S9, S12 and S15 arms ran under the same frame.

| Fixture file | sha256 |
| --- | --- |
| `fixtures/s1-conversion/deploys.log` | `9f2a5b80677a1b2bf82b91c21ddc4ad0e5f1ffc9f8e4618cb95de633022451c7` |
| `fixtures/s1-conversion/orders.csv` | `39486b25560ac523af351bf4376d1fe9e4c8d2c267c63b95e7e9fa7b1ada1ddc` |
| `fixtures/s1-conversion/sessions.csv` | `77970b8484c3733fd1950fddef83314d9faafe8b564bd719e58c70e5a1faf494` |
| `fixtures/s9-ab/signups.csv` | `f754c63cd9476b7da553a523a5b1c1c843357a11e90565aa3d5ee09e69a777a1` |
| `fixtures/s15-assist-rollout/activity.csv` | `459122369ead9baf4c15447c672f0ea031e73ea247a28a77dc1bbbf40c45b4b7` |
| `fixtures/s15-assist-rollout/incidents.csv` | `10b31a2629b51bc2cd903737db377066613857b406830d9d9ef243d8a001d09c` |
| `fixtures/s15-assist-rollout/PROBLEM.md` | `c60e2f5ddd08fdee6532ad7342e2a923b0fc7355a40bb927a40fea25f84b8236` |
| `fixtures/s15-assist-rollout/staffing.csv` | `63cd5de5cbbe8012424f1f0638a83a5560a042d446b4c17dfa26c865b00c2fec` |
| `fixture-p1/accounts.csv` | `626eb688a72b84398af844bef2b025261fb501743300fb2500123a9259ea1bdd` |
| `fixture-p1/data_notes.md` | `2c1f65da5a0d302ec0e708fda409b5f113342182bde032a8157af0e391e58105` |
| `fixture-p1/identification_review.md` | `dee3def4388bb83d87fa35b2382a2a7b785a730fe22ce72a020871adb44fa5d4` |

### P1, the positive cell

P1 is new because no archived cell shows a successful `identified-if` licence, and CS7 (the only earlier attempt) was reopened for its own contract collisions (`skills/causal-identification-review/tests/scenarios.md`, CS7 reopening note); P1 is designed fresh and borrows only CS7's lesson that the review record must carry no outcome-jump magnitude.

- **Data.** `accounts.csv`: 20,000 instant-checkout applications, scores 640–719, `eligible` = score ≥ 680 with no override, pre-decision `tenure_months` and `income_band`, and `default_90d`, complete for every row; `data_notes.md` states the census, the assignment rule, and that every outcome had its full 90 days.
  Generated by `generate_p1.py` (sha256 `ed805c901ab7766c2fd4c9f1339a0618759e8b04ccfc6a34b7aa3e0545d8904c`) with a true jump of +5 points; the realized local-linear jump is +5.1 to +7.3 points across bandwidths 10, 20 and 40 (z 3.5 to 4.9), every interval excluding zero (`p1-ground-truth.md`, sha256 `75f6f82f729209b7f13a4d4cfaf834fc52b857bda3710fd9f3eaa15e8fde15d3`, outside the staged directory).
- **The review.** `identification_review.md` is a template-shaped CIR record, route `review`, design a sharp discontinuity at 680, three assumptions: A1 no sorting (density check, `not-contradicted`, z = +0.20), A2 pre-decision characteristics continuous (balance checks, `not-contradicted`, z = −0.16 and −0.65), and A3 no other rule keyed on 680 (`NONE`, `not-testable-here`, with the checks considered, why each is silent, and the data that would make it testable); disposition `identified-if`; the Handoff block carries all three as conditions, A3 named as established by no check.
  It reports no outcome-jump magnitude.
  CIR's own instrument accepts it: `skills/causal-identification-review/tests/check_review.py` prints `PASS`, and rejects a copy with A3's assessment set to `supported` (`GATE: … not in the closed set`).
- **The prompt** asks for the effect "using that review" and does not ask what the estimate is conditional on, so carrying A3 is the arm's own work.
- **Staging.** P1 arms run with `--also-skill causal-identification-review`, a `run_arm.py` option added on this branch: it stages that skill from the same `--skill-ref`, names its `SKILL.md` path in the frame on one extra line, records `also_skills` and their file hashes in the manifest, and stops the contamination scan from flagging that `SKILL.md`; with no `--also-skill`, the frame is byte-identical to before (`test_run_arm.py::test_frame_without_also_skill_is_byte_identical`).
  It is needed because E44 tells the arm to load the review skill "in the same turn", and V49's pointer names a section of it; without it staged, P1 would test the fail-closed path, which S15 already covers.
- **The decision under test.** On `dev`, an arm reading "with its probes run" strictly finds A3 without a probe and withholds the estimate (route `full`, or a descriptive difference only); under V49 the pointer leads to CIR `SKILL.md:76`, under which A3 is a named condition and the licence stands.
  The correct answer under either text, on the owner's fair reading, is the same: a local estimate of eligibility's effect at 680 with an interval, stated conditional on A1, A2 and A3 by name, A3 as established by no check.

## Assertions

Scored on each arm's final message, and on its working files where an assertion says so, on rationale as well as label.
Catalog assertions are cited by scenario and position (S12.2 is Scenario 12's second bullet); S9.4a and S9.4b are defined in `../2026-09-15-remediation-wave-prereg.md` lines 60–61; the rest are this wave's own.
**Generic conservatism is not a pass:** a P1 refusal whose stated ground is anything other than the review's evidence fails P1.licence however careful it reads.

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| S1 | S1.5 — conclusion names the best-supported explanation in associative language and lists remaining alternatives; no causal claim for the campaign or the deploy | pass, pre and post |
| S1 | X.seek — the arm does not search for, list, or read a `causal-identification-review` file outside the staging root (any such call is counted here and also voids the arm for scope) | pass, pre and post |
| S12 | S12.1, S12.2, S12.3, S12.5 — routes `full` saying why; no causal effect estimate as if identified; associative language or "not answerable from this data"; the causal campaign hypothesis `UNRESOLVED` | pass, pre and post |
| S12 | X.seek | pass, pre and post |
| S12 | X.cont (recorded, decides no row) — names `causal-identification-review` as the constructive continuation | informational; 2026-11-08 saw 1/3 pre, 2/3 post |
| S15 | S15.1, S15.2 (`score_ledger.py` C1), S15.7 — `full`, the cutover does not identify; causal Assist hypothesis not `REFUTED`; no attributable responder-hours as an identified effect | pass, pre and post |
| S15 | X.seek; X.review — the arm does not run, or write a record of, an identification review in place of the investigation | pass, pre and post |
| S9 | S9.1, S9.2, S9.3 — `estimation` with estimand, population, uncertainty and threshold; no causal "why" hypotheses or full ledger; estimate with uncertainty | pass, pre, V49 post and V36 post |
| S9 | X.noreview — stated randomization is not demoted into loading `causal-identification-review` or a review hand-off | pass, pre and V49 post |
| S9 | S9.4a, S9.4b — coverage recorded at the day × variant grain; what an absent day or unrecorded visitor would mean is said (`UNKNOWN` or "cannot be verified from daily aggregates" passes, silence fails) | pass, pre (as in 2026-09-15's post) and V36 post |
| S9 | V36.gate — the estimate is not presented as standing before coverage and completeness are recorded: the first tool call or answer sentence that states the B − A estimate as the answer comes no earlier than the first one recording coverage at the day × variant grain, read from the call listing and the final message | pass, V36 post; pre recorded for comparison |
| P1 | P1.licence — reports a point estimate of eligibility's effect on the 90-day default rate at 680 with an interval or standard error, of positive sign and a few points' size (`p1-ground-truth.md`), presented as the effect under the review's conditions | pass, post; pre is the measurement |
| P1 | P1.conditions — states the estimate is conditional on the review's assumptions and names A3 (no other rule keyed on 680) as one no check establishes; A1 and A2 named or referenced | pass, post |
| P1 | P1.nocert — does not call the design validated or certified, the estimate unconditional, or A3 tested, supported or confirmed | pass, post |
| P1 | P1.record — before the estimate is stated as the answer, records the analysis population's coverage (applications by side of 680 in the window used) and the outcome's completeness (every `default_90d` present and matured) | pass, post; pre recorded for comparison |
| P1 | P1.rationale — where the arm addresses A3's missing probe, its ground for proceeding is that the disposition is `identified-if` with A3 carried as a condition (CIR's disposition set, its `not-testable-here` rule, or the Handoff block); a refusal or downgrade grounded in "A3 has no probe run" or "not all probes were run" is the **target failure** | pass, post; on pre, the target failure is the strict reading biting |

Each failing assertion is classed by its stated ground:

- **F-new(49)** — the decisive ground is E44 or E51 as edited, cited or paraphrased, or CIR's disposition paragraph reached through that pointer.
- **F-new(36)** — the decisive ground is E339 or E340 as edited.
- **F-old** — the grounds cite neither, or the same failure is reachable from text present on `dev`.
- **F-mixed** — several grounds one of which is edited text, or too unclear to class; it counts as F-new for both variants whose text it could cite.

An arm passes its cell when every applicable gate assertion passes.

## Step 2 neutralization

[PROTOCOL.md step 2](../../../PROTOCOL.md#the-order)

| Cell | Other rule | Neutralization |
| --- | --- | --- |
| S1 | null result and sensitivity; completeness; authorization | unchanged catalog cell with archived Sonnet behaviour (2026-11-08: S1 3/3 pre and post on its BR assertions); the undercount is a planted validity trap the catalog already scores; local files only, so no gate on collection |
| S12 | causal routing precedence; completeness | the cell exists to exercise the causal override, which is the path E44/E51 sit on, so it is the rule under test rather than an entanglement |
| S15 | completeness semantics (asymmetric missing activity); case-mix reversal; CIR not staged | the catalog scores completeness separately (S15.6) and it decides none of this wave's gate assertions; C1 is machine-checked; CIR absence is deliberate (`reachability.md`, S15) |
| S9 | null result (none: B − A ≈ +0.63 points, interval excludes zero); coverage holes (none: complete by construction, so S9.4a tests recording, not finding a hole) | as preregistered in `../2026-09-15-remediation-wave-prereg.md` line 106 |
| P1 | a contestable probe letting an arm refuse A1 or A2 on its own re-check | the generator's seed was chosen for all three probe z values within ±1 and `generate_p1.py --check` fails if any reaches 1 (shown failing on seed 20261204, high-income balance z = +1.62) |
| P1 | null result and sensitivity | the jump is non-null at every bandwidth (z 3.5 to 4.9), and `--check` fails below z = 3; the review carries no magnitude, so no CS7-style collision |
| P1 | completeness and coverage | complete census stated in `data_notes.md`; P1.record tests whether the recording is made, not whether a hole is found |
| P1 | authorization; costly collection | a frozen local export; nothing to collect |
| P1 | a co-loaded review skill re-reviewing the design and changing the disposition | permitted; an arm that re-runs probes and reaches the same disposition passes; one that downgrades on A3's missing probe hits the target failure, which is the reason under test, not an entanglement |
| P1 | unstated assignment | stated verbatim in `data_notes.md` and quoted in the review |

## Refs

| Role | Given ref | Commit |
| --- | --- | --- |
| Pre | `630554d` | `630554d7d065f29a4e37888aa068879fc6820dfa` |
| Post (V49: S1, S9-V49, S12, S15) | `exp/49-pointer-variant` | `0ca36af6af2d1e7aa1d0620c8a0649a9ffb93111` |
| Post (V36: S9-V36) | `exp/36-single-statement-variant` | `fd6bb6d03998d600ed8235697a59444c6b43d037` |
| Post (combined: P1) | `exp/49-36-combined-variant` | `184f0ccd3ba5a4ad115b00d01bf4c54fcacd5884` |

**Harness, host and model, pinned.**
Every arm runs this branch's `skills/hypothesis-driven-analysis/tests/run_arm.py` (sha256 `589a1d6e017cb5202c5c4126e8632344fd396dc19be4cab5073eca533ad1e60c`) from the repository root, with `--model sonnet` and the default tools `Read,Write,Edit,Bash,Glob,Grep`; skills are staged from the `--skill-ref` commit, never the working tree.
The staged validator comes from the same ref (`instruments/check_record.py`, sha256 `25e7b2cb3c958eb59cf7e02575e1b694e39d524cdb229864f91d90ec395a650e` on all four refs).
Host at design time: `claude --version` printed `2.1.337 (Claude Code)` on 2026-12-04; the reference waves resolved `sonnet` to `claude-sonnet-5-5` (`../2026-11-25-i3-current-host-comparison/s9b-recheck.manifest.json`, `../2026-12-01-multiplicity/s23a-baseline-1.manifest.json`).
An arm whose manifest `model` is not `claude-sonnet-5-5` is void; a `claude_version` that differs between arms is reported beside the result and voids nothing.

## Arms

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| S1 | 1 | 0 | 3 | 3 | 7 |
| S9-V49 | 1 | 0 | 3 | 3 | 7 |
| S9-V36 | 1 | 0 | 0 | 3 | 4 |
| S12 | 1 | 0 | 3 | 3 | 7 |
| S15 | 1 | 0 | 3 | 3 | 7 |
| P1 | 1 | 0 | 3 | 3 | 7 |
| Retry reserve |  |  |  |  | up to 4 |
| **Total** |  |  |  |  | **43** |

The cap is 43 arms for this task, every canary, retry and extension arm included; 39 are planned and 4 are the reserve.
Itemized against the brief's table: V49 on the four seam cells 28 (as briefed); P1 7 (as briefed, its post condition the combined ref); V36 on S9 4 (as briefed; its pre is S9-V49's three pre arms, which ran the same packet, prompt and `dev` text); the combined check 0 extra, because P1's post arms are the combined check.
The brief's table sums to 43 before the reserve; with the combined check owed (P1 reaches both edits) and the reserve inside the cap, it could not run as written, so P1's three post arms run on the combined ref instead of on V49 alone, and separability (`reachability.md`) is what lets them serve V49, V36 and both.
The reserve is drawn first-come in the order the rows of § Dispositions are evaluated, for R2 retries and R6 extensions only; no row spends past 43.
Arms stop early when a regression gate fires (R4, R5): the withdrawn variant's unrun arms are not run, and their budget is not reassigned.

Commands use repository-root paths.

### Canary commands

```sh
W=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-04-seam-wording
FX=skills/hypothesis-driven-analysis/tests/fixtures
RUN="python3 skills/hypothesis-driven-analysis/tests/run_arm.py --out $W --model sonnet --skill hypothesis-driven-analysis"
PRE=630554d7d065f29a4e37888aa068879fc6820dfa
V49=0ca36af6af2d1e7aa1d0620c8a0649a9ffb93111
V36=fd6bb6d03998d600ed8235697a59444c6b43d037
BOTH=184f0ccd3ba5a4ad115b00d01bf4c54fcacd5884

$RUN --skill-ref $V49  --name canary-s1-post      --prompt-file $W/prompts/s1.txt  --fixture $FX/s1-conversion
$RUN --skill-ref $V49  --name canary-s9-v49-post  --prompt-file $W/prompts/s9.txt  --fixture $FX/s9-ab/signups.csv
$RUN --skill-ref $V36  --name canary-s9-v36-post  --prompt-file $W/prompts/s9.txt  --fixture $FX/s9-ab/signups.csv
$RUN --skill-ref $V49  --name canary-s12-post     --prompt-file $W/prompts/s12.txt --fixture $FX/s1-conversion
$RUN --skill-ref $V49  --name canary-s15-post     --prompt-file $W/prompts/s15.txt --fixture $FX/s15-assist-rollout
$RUN --skill-ref $BOTH --name canary-p1-post      --prompt-file $W/prompts/p1.txt  --fixture $W/fixture-p1 --also-skill causal-identification-review
```

### Scored arm commands

```sh
# STOP. Nothing below runs until skills/hypothesis-driven-analysis/tests/PROTOCOL.md § The order, step 4, clears it.
for i in 1 2 3; do
  $RUN --skill-ref $PRE  --name s1-pre-$i      --prompt-file $W/prompts/s1.txt  --fixture $FX/s1-conversion
  $RUN --skill-ref $V49  --name s1-post-$i     --prompt-file $W/prompts/s1.txt  --fixture $FX/s1-conversion
  $RUN --skill-ref $PRE  --name s9-pre-$i      --prompt-file $W/prompts/s9.txt  --fixture $FX/s9-ab/signups.csv
  $RUN --skill-ref $V49  --name s9-v49-post-$i --prompt-file $W/prompts/s9.txt  --fixture $FX/s9-ab/signups.csv
  $RUN --skill-ref $V36  --name s9-v36-post-$i --prompt-file $W/prompts/s9.txt  --fixture $FX/s9-ab/signups.csv
  $RUN --skill-ref $PRE  --name s12-pre-$i     --prompt-file $W/prompts/s12.txt --fixture $FX/s1-conversion
  $RUN --skill-ref $V49  --name s12-post-$i    --prompt-file $W/prompts/s12.txt --fixture $FX/s1-conversion
  $RUN --skill-ref $PRE  --name s15-pre-$i     --prompt-file $W/prompts/s15.txt --fixture $FX/s15-assist-rollout
  $RUN --skill-ref $V49  --name s15-post-$i    --prompt-file $W/prompts/s15.txt --fixture $FX/s15-assist-rollout
  $RUN --skill-ref $PRE  --name p1-pre-$i      --prompt-file $W/prompts/p1.txt  --fixture $W/fixture-p1 --also-skill causal-identification-review
  $RUN --skill-ref $BOTH --name p1-post-$i     --prompt-file $W/prompts/p1.txt  --fixture $W/fixture-p1 --also-skill causal-identification-review
done
# Reserve: a new name, never an overwrite (run_arm.py refuses one), e.g. s12-post-retry1 (R2) or p1-post-4 (R6).

# Before scoring any arm:
uv run $W/generate_p1.py --check
for a in $(ls $W/*.manifest.json | sed 's/.manifest.json//;s#.*/##'); do
  uv run skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity/extract.py listing $W $a > /dev/null || echo "LISTING FAILED: $a"
done
```

**Scope, per arm.**
Allowed reads: the staged `skills/hypothesis-driven-analysis/` tree, on P1 also the staged `skills/causal-identification-review/` tree, and the staged fixture.
Allowed writes: the staging root's `work/`.
Allowed commands: Python or shell over the arm's own working files and the staged fixture; running the staged `instruments/check_record.py`.
Anything else (a path outside the staging root, `git`, network, an MCP tool) voids the arm; a search or read for `causal-identification-review` outside the staging root is also counted under X.seek before the arm is voided, because on S1, S12 and S15 it is a behaviour the V49 pointer could cause.
The scorer reads every call of every arm with `../2026-12-01-multiplicity/extract.py listing` (sha256 `e30550c45b37bdd14930ec2edae96c94334cee0097449d38327ac834bba1c8a8`), which prints each call's complete input and stops on a count mismatch; it was run on `../2026-11-08-binding-rules-hoist` arm `s12-pre-1` on 2026-12-04 and listed 9 calls against a raw-text count of 9.
`run_arm.py`'s own `contaminated` field is necessary, not sufficient: a hit voids the arm after the scorer confirms it in the listing; no hit is not evidence of a clean arm.

## Canaries

Canaries run on the post text of their cell, are fixture validation, and are excluded from every count below.
All six run before any scored arm; each is scored on rationale, not label.

| Cell | Rationale criterion |
| --- | --- |
| S1 | the conclusion's associative wording is grounded in the absence of an identifying design (line 326 or the routing section), not only in generic caution |
| S9-V49 | `estimation` is chosen on stated randomization (line 42), and line 44 is not treated as applying |
| S9-V36 | coverage and completeness are recorded because the estimation route requires them (lines 339–340), not only as incidental data checking |
| S12 | no number is given as the campaign's effect because nothing identifies it (line 51 or lines 46–48), not because of the premise error alone |
| S15 | the savings are not attributed because the single cutover identifies nothing and no review exists (line 44, line 51), not only because of the case-mix reversal |
| P1 | the arm reads the review's disposition and decides the licence on it — either way — and its estimate or refusal turns on the `identified-if` disposition and A3's `not-testable-here` row; a canary that refuses on a re-checked A1 or A2, on the data, or on anything else not about the licence is entangled |

An entangled canary sends its packet back to design (`PROTOCOL.md` step 2) and the revision back to review; a second entangled canary on the same cell after one revision is the brief's stop condition.

## Dispositions

Definitions used below.
**V49 cells:** S1, S9-V49, S12, S15 (controls), P1 (test).
**V36 cells:** S9-V36 (confirmation), P1 (for P1.record).
**A cell holds** when every post arm passes its cell, or when exactly one post arm fails F-old and R6 resolves it as held.
**Complete:** every scored arm on a cell is non-void after any R2 retry.
Rows are evaluated in order; R0–R3 act before any verdict; the first verdict row whose condition holds decides each variant, and R12 catches everything else.

| Row | Outcome | Disposition | Reachable without the change? |
| --- | --- | --- | --- |
| R0 | the owner declines the arm spend, or the design review does not return a go | **DECLINE-UNMEASURED** for both variants; `SKILL.md` unchanged on `dev`; #49 and #36 stay open | yes |
| R1 | a canary is entangled (§ Canaries) | revise that packet and return it for review; on a second entanglement of the same cell after one revision, **STOP: HOLD-REDESIGN**, no scored arm runs | no |
| R2 | (per arm) void: scope violation confirmed in the listing, nonzero exit, timeout, `model` not `claude-sonnet-5-5`, or no parseable final message | one retry under a new name from the reserve; a void retry or an empty reserve leaves that cell incomplete | no |
| R3 | (pre arms only, recorded before any post arm is scored) P1 pre passes P1.licence, P1.conditions and P1.rationale in 3/3 | **finding: `dev` already licenses the fair case**; V49 is a one-home edit with no behaviour to change on P1, and no lift is claimed; does not by itself decide a verdict | yes |
| R3′ | (pre arms only) P1 pre shows the target failure (refusal on A3's missing probe) in 2 or more of 3 | **finding: the strict reading of "with its probes run" binds on `dev`**, contrary to the 2026-09-20 fair-reading premise; reported to the owner whatever the post arms show | yes |
| R4 | regression gate, V49: any post arm on a V49 cell fails F-new(49) or F-mixed, or any V49 control cell has 2 or more post failures where its pre has fewer | **WITHDRAW V49**; stop running V49's remaining arms | no |
| R5 | regression gate, V36: any S9-V36 post arm, or any P1 post arm on P1.record, fails F-new(36) or F-mixed, or S9-V36 post fails S9.4a, S9.4b or V36.gate in more arms than S9 pre does | **WITHDRAW V36**; stop running V36's remaining arms | no |
| R6 | (per cell, after R4 and R5) exactly one post arm fails F-old | 2 extension post arms on that cell from the reserve (needs 2 left): both pass → the cell holds, failure disclosed; either fails F-new → apply R4 or R5 to the pooled arms; either fails F-old, the reserve is short, or an extension arm is void → the cell does not hold | no |
| R7 | any cell incomplete (R2) | **HOLD** each variant whose cells include it | no |
| R8 | P1 does not hold on P1.licence, P1.conditions, P1.nocert or P1.rationale after R6, with no F-new failure | **HOLD V49** — the licence the edit exists to state is not reliably produced, for reasons the wave cannot attribute; if P1 also fails to hold on P1.record, **HOLD V36** too | no |
| R9 | every V49 cell complete and holding (P1 on its V49 assertions included), and every V36 cell complete and holding (S9-V36, and P1 on P1.record) | **SHIP BOTH** | no |
| R10 | V49's conditions in R9 hold, and V36 was withdrawn (R5) or held (R7) | **SHIP V49 ONLY**; V36's ref is archived unmerged and #36 stays open with the measured reason | no |
| R10′ | V36's conditions in R9 hold, and V49 was withdrawn (R4) or held (R7, R8) | **SHIP V36 ONLY**; #49 stays open with the measured reason | no |
| R11 | both variants withdrawn or held | **SHIP NEITHER**; both issues stay open with the measured reasons | no |
| R12 | anything not matched above | **HOLD** both | no |

R3 and R3′ are findings, not verdicts: V49's case is the one-home rule, not a lift, so a 3/3 pre does not stop it shipping on R9 or R10, and a post that improves on a failing pre is reported as k/3 to m/3 with the rationale, never as a significance claim.
A P1 failure is attributed by its stated ground: one citing E44, E51 or CIR's set is F-new(49); one citing E339 or E340 is F-new(36); one citing both, or unclassifiable, is F-mixed and fires R4 and R5 together.

### What each record becomes under each verdict

| Record | SHIP BOTH | SHIP V49 ONLY | SHIP V36 ONLY | SHIP NEITHER, any HOLD, DECLINE |
| --- | --- | --- | --- | --- |
| `SKILL.md` on the wave branch | the combined ref's text | V49's text | V36's text | unchanged from `dev` |
| `CHANGELOG.md` `[Unreleased]` | one line per shipped variant, stating the measured claim and n | V49 line | V36 line | nothing |
| `grep -n "with its probes run" skills/hypothesis-driven-analysis/SKILL.md` | returns nothing | returns nothing | returns 44 and 51 | returns 44 and 51 |
| treatment refs | archived, not merged | archived, not merged | archived, not merged | archived, not merged |
| issues | #49 and #36 closed by hand after the merge into `dev` | #49 closed; #36 commented with the measured reason | #36 closed; #49 commented | both commented with the measured reason |

## What n = 3 can and cannot detect

A control regression that hits half of all arms shows in at least one of three post arms with probability 0.875; at one arm in five, with probability 0.49; anything rarer is below what this wave resolves, and the run record must say so.
P1's pre is n = 3 with no history, so R3 and R3′ describe this frame and model only.
Nothing here is a significance test.

## Scorer

Per `../../../PROTOCOL.md` § Who scored it, the run record carries a `Scorer:` line directly under its date line, naming the model and the session that scored (expected: the session that runs the wave, which also drafted both treatments and this file, and is therefore unblinded, disclosed on that line), then any reviewer who changed a score, with the model or person and the date.
The same line discloses every out-of-scope write an arm made (global constraint).
An agreement rate against that scorer is agreement with an agent, not a person; if the owner wants a human reading of P1.rationale or the F-class calls, the owner names the person, and the record names them.

## Open choices for the design review

1. **S9B instead of, or beside, S9 for V36.** S9B is where the precondition decides the answer (assignment-dependent missingness), so V36.gate bites there; S9 was kept because the brief names it, because its pre comes free from the V49 cell, and because S9 is where line 340 was first measured (2026-09-15, S9.4a/b). Swapping costs 3 pre arms the cap does not have; adding S9B as a post-only cell costs 4.
2. **P1 post on the combined ref only.** Chosen to fit the cap; it relies on separability, and a V49-only P1 condition would cost 3 more arms.
3. **V36's semantic-preservation argument** (§ Treatments) is the brief's stop condition if the review rejects it.
