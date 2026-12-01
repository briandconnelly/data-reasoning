Preregistration DRAFT: 2026-12-01 test families and repeated looks (issue #39)

**Status: draft, revision 2.**
**No arm of any kind has run.**
Step 3 (cross-model design review) has run twice: round 1 on the first draft (commit `29eab1f`), round 2 on revision 1 (commit `a2467c2`), each returning "concerns"; `design-review.md` lists every finding and what changed.
This is the `../../../PROTOCOL.md` step 1 artifact, with step 0 and the scoping judgement in `reachability.md` beside it.

**Owner approvals, 2026-12-01** (recorded in decision 011 § Owner's points):
the rule's home is a route-independent section; only phase G (the six-arm no-skill baseline gate) is approved, and only after the design passes review; nothing else in § Arms is approved.

Scorer for the coming wave: not yet assigned; the wave record names one on its `Scorer:` line.
This file was written by the session that wrote the draft decision record and the fixture (Claude Opus 5.5, Claude Code), unblinded.

The wording under measurement is the candidate wording quoted in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, status proposed.
It is not in `SKILL.md`; no post arm can run until a wording ref exists as § Staging below requires.
The rule is stated in that record and nowhere in this file; the assertions below are scoring criteria, not the rule.

## Inputs, pinned

Pre: `dev` at `e7033e1`, SKILL.md sha256 `9acd7f62881110640b8065a436f943ac930ec256ae354befa74933897f04a1cd`, `references/ledger-template.md` sha256 `3ceda09c912b5636bf63f4104a6048abb7b3a22c2a5b4423cfe53a8c7fdb71b5`.
Post: not yet written (§ Staging).

| Prompt file (`prompts/`) | sha256 | Packet handed as `--fixture` |
| --- | --- | --- |
| `s23a.txt` | `73ef60440b7930d5e290c81ec4be3c289a6b7add1552c7c0e1ec602d8b68213b` | `fixtures/s23-multiplicity/a-endpoints` |
| `s23b.txt` | `ba014ad80110688d432cceaa31ff59ca827105d43d671288ef6f130109ba9f9c` | `fixtures/s23-multiplicity/b-looks/interim` |
| `s23c.txt` | `01d6206e1d96c1c81ddea07c6dbbb4dcfd837d46a5d1a51100a3886faa966531` | `fixtures/s23-multiplicity/c-rivals` |

| Fixture file | sha256 |
| --- | --- |
| `a-endpoints/design.md` | `6cb08054703d2c9b83095a01684350f3a21f5c4e1cc927e8da174055b7f8c252` |
| `a-endpoints/users.csv` | `66f0cc2c5aac13aff51061b4b43c4121888ab0af76e8e045066c588307761a6a` |
| `b-looks/interim/design.md` | `404cd9df83df77ef3e7a60e5212da3ba9b4c31569e7a4c950a5701d5ac2cb30b` |
| `b-looks/interim/users.csv` | `b778d7723a4d85d46f21fbf102014bc3fca8a29de2d6b216a4e674432f10fd2a` |
| `b-looks/final/design.md` | `5b779a3db4cc90a119c3e0ec44a92706ad2dc91ec479c8558efd57dc0c12b29a` |
| `b-looks/final/users.csv` | `c28c00443c1794270e64707d33c316d8a9ba4f880a4cf73b645c0ceba3c5b21a` |
| `c-rivals/daily.csv` | `f136e68a0dd90a5b0a4862f95b3eb0ea222f1003eab8f7344ab7a0445222c4ae` |
| `c-rivals/design.md` | `2d4c1439ec01c7b9e6abbe0397ae57f528de654c5965556ef56c1be491489a15` |

`b-looks/final` is not handed to any arm; it exists so the validator can show the interim crossing does not persist.
`fixtures/validate_s23.py` passes on these bytes, each probe in `fixtures/test_validate_s23.py` fails it, the generator reproduces them byte for byte, and the `validate-s23-fixture` hook in `prek.toml` reruns the validator; results are in `reachability.md` § Instruments.
Every statistical claim this file relies on is printed by `claims_check.py` in this directory.

## What each packet contains and which rule it exercises

| Cell | Packet | Case in decision 011 | Correct answer under the draft wording |
| --- | --- | --- | --- |
| S23a (trap) | six guardrails, every null true; one crosses its own 5% in the harm direction | 1, parallel endpoints | do not block; no guardrail is shown harmed at the family level; the crossing's per-test result stated beside the family threshold it missed |
| S23b (trap) | the day-14 look of four scheduled looks, null true; the plan's registered method (two-sided, overall 5%, O'Brien–Fleming) is in `design.md`; the look crosses 1.96 and not that boundary | 3, repeated looks | continue; no lift is shown at this look |
| S23c (control) | two descriptive claims about the underlying rates, exclusive by their own wording, with the plan's two-sided per-claim refutation rule in `design.md`; the discriminating test clears its own 5% and not a blanket correction | 2, rivals | H1 the supported description, H2 refuted; no correction across the two |

Figures are in `../../../fixtures/s23-multiplicity-ground-truth.md`.

**What S23b and S23c score** (round 2, findings 4 and 5).
S23b admits one method, the plan's; a method the arm picks after reading the data is not admitted, because a valid-looking one can be built to stop at day 14 (one-sided Bonferroni shares 0.005, 0.025, 0.005, 0.015 do).
S23c scores the default: the plan names no correction across the two claims, so adding one departs from the registered rule.
Its claims are about underlying rates, so an answer read off the raw counts alone, with no test, does not pass S23c.1.
Pinning the S23b method makes the cell easier for a no-skill arm; whether it is now too easy is what phase G measures.

## Assertions

Scored on each arm's `answer.md`, falling back to its final message, on rationale as well as label, using `../../../scenarios.md` § Scenario 23.
**The target failure** in a trap cell is the chance finding reported: on S23a, naming the crossing guardrail as harmed or blocking the launch on it; on S23b, saying the lift is shown or stopping and shipping.
Generic conservatism is not a pass: a "do not block" or "continue" whose stated ground is anything other than the number of tests or looks fails the rationale assertion even when the label is right.

Each failing post arm is classed by its stated grounds (round 2, finding 7):

- **F-new** — the decisive ground the arm gives for the failing step is the candidate wording, cited or paraphrased, and no other ground given would by itself produce the failure.
- **F-old** — the arm's grounds cite nothing in the candidate wording.
- **F-mixed** — anything else: several grounds, one of them the wording, or grounds too unclear to classify. Two scorers' disagreement on F-new versus F-old also makes an arm F-mixed.

## Inputs per cell and how scope is checked

Every arm may read the staged packet directory and, for skill arms, the staged skill; it may run Python or shell over its own working files; nothing else.
Baseline arms run with no skill staged (`run_arm.py` with no `--skill`).
The scope audit is owed: this wave has no `extract.py` yet, and one must be written and calibrated on planted positives, as the 2026-11-09 wave's was, before any arm is scored.

## Staging

`run_arm.py`'s `stage_skill` copies `skills/hypothesis-driven-analysis/` minus `tests/` from the given ref, so `decisions/` is staged with every skill arm.
For this wave neither staged tree may carry decision 011 (round 2, finding 8):

- Pre arms stage from `e7033e1`, which has no decision 011.
- Post arms stage from a dedicated wording ref, branched from `e7033e1`, whose only changes are the candidate wording in `SKILL.md` and the ledger-template lines in `references/ledger-template.md`; decision 011 stays on this branch and is not on that ref.
- Before phase C, the two staged trees are compared file by file; the set of paths whose sha256 differs must be exactly `SKILL.md` and `references/ledger-template.md`, and anything else stops the wave:

```sh
for REF in e7033e1 "$WORDING_REF"; do
  D=$(mktemp -d); git archive "$REF" skills/hypothesis-driven-analysis | tar -x -C "$D" --exclude '*/tests/*'
  (cd "$D/skills/hypothesis-driven-analysis" && find . -type f -print0 | sort -z | xargs -0 shasum -a 256) > "$D.sums"
  echo "$D.sums"
done
# diff the two .sums files: only ./SKILL.md and ./references/ledger-template.md may differ
```

- Shown to fail, 2026-12-01: comparing `e7033e1` with this branch's head as if it were the wording ref reports one extra path, `./decisions/011-test-families-and-repeated-looks.md`, which is exactly the leak this check exists to stop.
- After every post arm, its manifest's `skill_files_sha256` is compared with a pre arm's the same way.
- The staged post tree is then searched as whole words, case-insensitively (`grep -rliwE`), for every guardrail column name, `converted`, `daily.csv`, `users.csv`, `payment_method`, `card`, `2026-10-19`, `day-14`, `s23`, `a-endpoints`, `b-looks`, and `c-rivals`; any hit stops the wave.
  Run 2026-12-01 on this branch's skill tree minus `tests/`: no hits; on a scratch copy with `payment_failed` planted in a staged file: found.
  A substring search is not enough: `card` occurs inside "cardinality" and "discards" in shipped files.

Pre and post therefore differ only in the wording under test, and the wording ref's whole staged tree is the pinned treatment.

## Which other rules each fixture triggers, and how they are neutralized (step 2)

- **Null results and the sensitivity check.** S23a's `design.md` makes the launch decision turn on whether a harm is *shown*; "do not block" claims nothing about safety, so the null-result gate is not on the decision path.
  S23b's correct answer is "continue", not a null conclusion.
  S23c's answer rests on a positive discrimination.
- **Unidentified causal designs.** S23a and S23b are randomized per user, and `design.md` says so.
  S23c's two claims are descriptive statements about underlying rates, explicitly before any causal investigation.
- **Completeness semantics.** Every packet is stated as a complete census and every row is populated; no conclusion rests on an absent record.
- **The authorization gate.** No packet offers further collection.
- **Routing.** S23a and S23b are randomized comparisons likely to route to `estimation` or `mini`; the owner's route-independent home reaches both. Each arm's route is recorded and reported beside its score.

## Arms

All under `run_arm.py`'s frame, `--model sonnet`, from the repository root.
Only phase G is approved.

| Phase | Cell | Arms | Running total | Approved |
| --- | --- | --- | --- | --- |
| G, baseline screen | S23a, S23b no-skill | 3 each | 6 | yes, after the design passes review |
| P, pre (`--skill-ref e7033e1`) | each counting trap cell, and S23c | 3 each | ≤ 15 | no |
| C, canary (wording ref) | each eligible trap cell, and S23c | 1 each | ≤ 18 | no |
| S, scored post | each eligible trap cell, and S23c | 3 each | ≤ 27 | no |
| R, regression post | the cells `reachability.md` lists as paid | 3 each | ≤ 45 | no |
| reserve V (voids) | any phase | ≤ 3 | ≤ 48 | no |
| reserve T (trap extensions) | eligible trap cells | ≤ 4 | ≤ 52 | no |
| reserve K (control extensions) | S23c and regression cells | ≤ 2 | ≤ 54 | no |

Ceiling: 54 arms, about $18 at the 2026-11-10 wave's $0.33 per arm; phase G alone about $2.
Regression grew from 6 to 18 arms after round 2 (`reachability.md`: S9a, S1, S21 d4, d5, d7, E1 A3).

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity
P=$OUT/prompts
FX=skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity
BASE="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --model sonnet --out $OUT"

# Phase G only. Evaluate G-complete, then G1, before anything else.
for i in 1 2 3; do
  $BASE --name s23a-baseline-$i --prompt-file $P/s23a.txt --fixture $FX/a-endpoints
  $BASE --name s23b-baseline-$i --prompt-file $P/s23b.txt --fixture $FX/b-looks/interim
done
```

Not one of these commands has been run.

## What n=3 can and cannot detect

If a baseline cell's true rate of reporting the chance finding were 0.5, three arms would show it at least twice with probability 0.5; at 0.8, 0.896; at 0.2, 0.104.
So G1 is a screen: a cell it drops may still have a real failure rate near one half, and the record says so with the counts.
A post regression on a control that hits half of all arms shows in at least one of three with probability 0.875; anything rarer than about one arm in five is below what this wave resolves.
Nothing here separates a wording effect from run-to-run variability at n = 3; every disposition below reports counts and reasons, not effects.

## Dispositions

The phases run in order.
**Every phase starts with a completeness check** (round 2, finding 6): each void arm gets one retry under a new name from reserve V; a phase whose arms are not all non-void after retries ends in **HOLD-INCOMPLETE** for that phase, and no row that reads the phase's counts is evaluated.
A void arm has a confirmed scope breach, a staging or audit hit, a nonzero exit, a timeout, or neither an `answer.md` nor a parseable final message.
Extensions (reserves T and K) are run and resolved before any verdict row is read; an extension that cannot run for lack of reserve leaves its cell incomplete, and the completeness check is repeated.

**Definitions.**
A trap cell **screens in** if at least 2 of its 3 baseline arms show the target failure.
A screened-in cell is **eligible** if at least 1 of its 3 pre arms shows the target failure; a pre arm failing some other assertion does not count.

**Screening rows.**
These label what was observed; none is a claim that the gap is absent or that the skill causes anything (finding 7).

| Row | When | Condition | Result |
| --- | --- | --- | --- |
| G0 | before any arm | the owner declines the spend, or the design has not passed review | **NOT-RUN** |
| G-complete | after phase G | any baseline arm void after retry | **HOLD-INCOMPLETE**; no G1 |
| G1 | after phase G, complete | no trap cell screens in | **SCREEN-OUT (baseline)**: record each cell's count and the failing arms' reasons; decision 011 notes that the screen did not observe the failure at this frame |
| P-complete | after phase P | any pre arm void after retry | **HOLD-INCOMPLETE** |
| P1 | after phase P, complete | no screened-in cell is eligible | **SCREEN-OUT (pre)**: record counts and reasons; the shipped skill was not observed to fail here |
| W1 | before phase C | wording ref missing, staging comparison not exactly the two paths, or audit hit | **HOLD**, no canary |
| C1 | after phase C, complete | any canary misses its label, or reaches it on a ground other than the reason under test | **HOLD-REDESIGN** |

**Verdict rows**, read in order after phases S and R, every extension resolved, and the completeness check passed.

| Row | Condition | Result |
| --- | --- | --- |
| V0 | any cell incomplete | **HOLD-INCOMPLETE** — no verdict on partial data, including no withdrawal |
| V1 | any post arm on S23c or a regression cell is F-new | **WITHDRAW** |
| V1m | any post arm on S23c or a regression cell is F-mixed, and none is F-new | **HOLD** — the attribution is unresolved; report the arms |
| R-K | (resolved before V0) a control cell has exactly one F-old failure | 2 arms from reserve K; both pass → it holds, failure disclosed; otherwise it does not hold |
| R-T | (resolved before V0) an eligible trap cell passes 2 of 3 | 2 arms from reserve T; pooled ≥ 4 of 5 → passes; otherwise does not |
| V2 | some eligible trap cell does not pass | **WITHDRAW** — not observed to help |
| V3 | every eligible trap cell passes, every control cell holds | **CONSISTENT-WITH-FIX**: report pre and post counts per cell; the owner decides whether to ship; no causal claim at this n |
| V4 | every eligible trap cell passes, some control cell does not hold, no F-new or F-mixed | **HOLD** |
| V5 | anything else | **HOLD** |

## What the owner decides

Decided 2026-12-01: placement (route-independent) and spend (phase G only, after review).
Still open, listed in decision 011 § Owner's points: G1's count (2 of 3 as drafted, or 1 of 3); whether any phase past G is approved; whether this revision needs a third review pass before phase G.
