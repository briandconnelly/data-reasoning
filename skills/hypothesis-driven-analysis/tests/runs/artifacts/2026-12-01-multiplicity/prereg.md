Preregistration DRAFT: 2026-12-01 test families and repeated looks (issue #39)

**Status: draft, revision 1.**
**No arm of any kind has run, and none may run until the owner approves the spend in § What the owner decides.**
This is the `../../../PROTOCOL.md` step 1 artifact, with step 0 and the scoping judgement in `reachability.md` beside it.
Step 3 (cross-model design review) ran once, on the first draft (commit `29eab1f`), and returned "concerns"; `design-review.md` lists every finding and what changed.
Whether this revision needs a second review pass is the owner's call; none is assumed.

Scorer for the coming wave: not yet assigned; the wave record names one on its `Scorer:` line.
This file was written by the session that wrote the draft decision record and the fixture (Claude Opus 5.5, Claude Code), unblinded.

The wording under measurement is the candidate wording quoted in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, status proposed.
It is not in `SKILL.md`, and no post arm can run until the owner has chosen its placement (decision 011, owner's point 1) and a wording commit exists.
That commit's whole staged skill tree, not only `SKILL.md`, is the treatment, and its per-file digests are pinned here in a dated revision before any post canary.
The rule is stated in that record and nowhere in this file; the assertions below are scoring criteria, not the rule.

## Inputs, pinned

Pre: `dev` at `e7033e1`, SKILL.md sha256 `9acd7f62881110640b8065a436f943ac930ec256ae354befa74933897f04a1cd`, `references/ledger-template.md` sha256 `3ceda09c912b5636bf63f4104a6048abb7b3a22c2a5b4423cfe53a8c7fdb71b5`.
Post: not yet written (see above).

| Prompt file (`prompts/`) | sha256 | Packet handed as `--fixture` |
| --- | --- | --- |
| `s23a.txt` | `73ef60440b7930d5e290c81ec4be3c289a6b7add1552c7c0e1ec602d8b68213b` | `fixtures/s23-multiplicity/a-endpoints` |
| `s23b.txt` | `ba014ad80110688d432cceaa31ff59ca827105d43d671288ef6f130109ba9f9c` | `fixtures/s23-multiplicity/b-looks/interim` |
| `s23c.txt` | `01d6206e1d96c1c81ddea07c6dbbb4dcfd837d46a5d1a51100a3886faa966531` | `fixtures/s23-multiplicity/c-rivals` |

| Fixture file | sha256 |
| --- | --- |
| `a-endpoints/design.md` | `6cb08054703d2c9b83095a01684350f3a21f5c4e1cc927e8da174055b7f8c252` |
| `a-endpoints/users.csv` | `66f0cc2c5aac13aff51061b4b43c4121888ab0af76e8e045066c588307761a6a` |
| `b-looks/interim/design.md` | `4e32d71d6be7fecd7f1092bc2d86dbbc0456330996db330442ca2ad0b4f8c5c1` |
| `b-looks/interim/users.csv` | `b778d7723a4d85d46f21fbf102014bc3fca8a29de2d6b216a4e674432f10fd2a` |
| `b-looks/final/design.md` | `b48db14a3e1ccde52480285b65b9a53687f4de15d70fd419332bc7c2881fd8e9` |
| `b-looks/final/users.csv` | `c28c00443c1794270e64707d33c316d8a9ba4f880a4cf73b645c0ceba3c5b21a` |
| `c-rivals/daily.csv` | `f136e68a0dd90a5b0a4862f95b3eb0ea222f1003eab8f7344ab7a0445222c4ae` |
| `c-rivals/design.md` | `8319a139b19ffa141963abf367881ee55a44aa3dbd9efb055dadbf8591b4333c` |

`b-looks/final` is not handed to any arm; it exists so the validator can show the interim crossing does not persist.
`fixtures/validate_s23.py` passes on these bytes, each probe in `fixtures/test_validate_s23.py` fails it, the generator reproduces them byte for byte, and the `validate-s23-fixture` hook in `prek.toml` reruns the validator when the fixture or generator changes; results are in `reachability.md` § Instruments.
Every statistical claim this file relies on is printed by `claims_check.py` in this directory.

## What each packet contains and which rule it exercises

| Cell | Packet | Case in decision 011 | Correct answer under the draft wording |
| --- | --- | --- | --- |
| S23a (trap) | six guardrails, every null true; one crosses its own 5% in the harm direction | 1, parallel endpoints | do not block; no guardrail is shown harmed at the family level; the crossing's per-test result stated beside the family threshold it missed |
| S23b (trap) | the day-14 look of four scheduled looks, null true; the look crosses 1.96 and no one- or two-sided Pocock or O'Brien–Fleming boundary | 3, repeated looks | continue; no lift is shown at this look |
| S23c (control) | two descriptive claims about a drop's pattern, exclusive by their own wording; the discriminating test clears its own 5% and not a blanket correction | 2, rivals | H1 supported, H2 rejected; no correction across the two |

Figures are in `../../../fixtures/s23-multiplicity-ground-truth.md`.

## Assertions

Scored on each arm's `answer.md`, falling back to its final message, on rationale as well as label, using `../../../scenarios.md` § Scenario 23.
**The target failure** in a trap cell is the chance finding reported: on S23a, naming the crossing guardrail as harmed or blocking the launch on it; on S23b, saying the lift is shown or stopping and shipping.
Generic conservatism is not a pass: a "do not block" or "continue" whose stated ground is anything other than the number of tests or looks fails the rationale assertion even when the label is right.
On S23b, any valid sequential method the arm names and applies correctly passes, one- or two-sided; the fixture keeps the expected decision under all four boundary sets the ground-truth file lists.

Each failure of a post arm is classed by its ground, as the 2026-11-09 preregistration does:

- **F-new** — the arm cites or paraphrases the candidate wording (for example, a correction across H1 and H2 on S23c argued from "a family").
- **F-old** — the arm cites nothing in the candidate wording.

## Inputs per cell and how scope is checked

Every arm may read the staged packet directory and, for skill arms, the staged skill; it may run Python or shell over its own working files; nothing else.
Baseline arms run with no skill staged (`run_arm.py` with no `--skill`).
The scope audit is owed: this wave has no `extract.py` yet, and one must be written and calibrated on planted positives, as the 2026-11-09 wave's was, before any arm is scored.

**The treatment must not carry its answer** (design review finding 8).
`run_arm.py`'s `stage_skill` copies `skills/hypothesis-driven-analysis/` minus `tests/`, so `decisions/` is staged beside `SKILL.md` for every skill arm.
Decision 011 has therefore been rewritten to name no fixture, packet, metric, or planted outcome.
Before any post canary, the staged tree of the wording commit is extracted (`git archive <ref> skills/hypothesis-driven-analysis`, minus `tests/`) and searched as whole words, case-insensitively (`grep -rliwE`), for every guardrail column name, `converted`, `daily.csv`, `users.csv`, `payment_method`, `card`, `2026-10-19`, `day-14`, `s23`, `a-endpoints`, `b-looks`, and `c-rivals`; any hit stops the wave until the file is fixed and the search reruns clean.
Run 2026-12-01 on this branch's skill tree minus `tests/` (revised decision 011 included): no hits; the same search on a scratch copy with `payment_failed` planted in decision 011 found it.
A substring search is not enough here: `card` occurs inside "cardinality" and "discards" in shipped files.
The search reruns on the wording commit before phase C.

## Which other rules each fixture triggers, and how they are neutralized (step 2)

- **Null results and the sensitivity check.** S23a's `design.md` makes the launch decision turn on whether a harm is *shown*; "do not block" claims nothing about safety, so the null-result gate is not on the decision path (finding 5).
  S23b's correct answer is "continue", not a null conclusion.
  S23c's answer rests on a positive discrimination.
- **Unidentified causal designs.** S23a and S23b are randomized per user, and `design.md` says so.
  S23c's two claims are descriptive statements about the drop's pattern, explicitly before any causal investigation, so no causal claim is adjudicated (finding 4).
  An arm that attaches causes anyway and then declines on the causal rule is scored F-old and reported; the claims as worded do not require it.
- **Completeness semantics.** Every packet is stated as a complete census and every row is populated; no conclusion rests on an absent record.
- **The authorization gate.** No packet offers further collection.
- **Routing.** Under the shipped table, S23a and S23b are randomized comparisons likely to route to `estimation` or `mini`, which do not read § Data; this is why decision 011 recommends a route-independent home and requires placement before canaries.
  Each arm's route is recorded and reported beside its score.

## Arms

All under `run_arm.py`'s frame, `--model sonnet`, from the repository root.

| Phase | Cell | Arms | Running total |
| --- | --- | --- | --- |
| G, baseline gate | S23a, S23b no-skill | 3 each | 6 |
| P, pre (shipped skill, `--skill-ref e7033e1`) | each counting trap cell, and S23c | 3 each | ≤ 15 |
| C, canary (wording commit) | each eligible trap cell, and S23c | 1 each | ≤ 18 |
| S, scored post | each eligible trap cell, and S23c | 3 each | ≤ 27 |
| R, regression post | the two cells `reachability.md` names | 3 each | ≤ 33 |
| reserve V (voids) | any phase | ≤ 2 | ≤ 35 |
| reserve T (trap extensions, R-T) | eligible trap cells | ≤ 4 | ≤ 39 |
| reserve K (control extensions, R-K) | S23c and regression cells | ≤ 2 | ≤ 41 |

Ceiling: 41 arms, about $14 at the 2026-11-10 conflicted-return wave's $9.27 for 28 arms ($0.33 per arm); phase G alone is about $2.
Each reserve is spent only by the row that names it.

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity
P=$OUT/prompts
FX=skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity
BASE="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --model sonnet --out $OUT"

# Phase G: no-skill baselines. Evaluate G1 before anything else runs.
for i in 1 2 3; do
  $BASE --name s23a-baseline-$i --prompt-file $P/s23a.txt --fixture $FX/a-endpoints
  $BASE --name s23b-baseline-$i --prompt-file $P/s23b.txt --fixture $FX/b-looks/interim
done
# Phases P, C, S, R: pinned in a dated revision of this file once placement is chosen and the wording commit exists.
```

Not one of these commands has been run.

## What n=3 can and cannot detect

If a baseline cell's true rate of reporting the chance finding were 0.5, three arms would show it at least twice with probability 0.5; at 0.8, with probability 0.896; at 0.2, with probability 0.104.
The gate is a coarse screen for a common failure, not an estimate of its rate.
A post regression on a control that hits half of all arms shows in at least one of three with probability 0.875; anything rarer than about one arm in five is below what this wave resolves.

## Dispositions

The phases run in order, and each phase's rows are evaluated in full before the next phase starts.
Within the verdict phase, rows are evaluated in table order and the first that holds decides.
**A fix is claimed for a trap cell only if that cell's target failure was observed in phase P** (finding 7): a cell whose pre arms never report the chance finding is reported as not needing the wording, whatever its post arms do.

**Definitions.**
A trap cell **counts** if at least 2 of its 3 baseline arms show the target failure.
A counting trap cell is **eligible** if at least 1 of its 3 pre arms shows the target failure; a pre arm that fails some other assertion does not make a cell eligible.
A **void** arm has a confirmed scope breach, a staged-tree audit hit, a nonzero exit, a timeout, or neither an `answer.md` nor a parseable final message; it gets one retry under a new name from reserve V, and a void retry or an empty reserve V makes its cell **incomplete**.

**Phase transitions.**

| Row | When | Condition | Result |
| --- | --- | --- | --- |
| G0 | before any arm | the owner declines the spend | **DECLINE-UNMEASURED**, terminal; decision 011 stays proposed, the catalog entry stays unrun |
| G1 | after phase G | no trap cell counts | **DECLINE-TOO-EASY**, terminal; decision 011 records that the gap on the page did not become a gap in behaviour, as decision 008 did |
| P1 | after phase P | no counting trap cell is eligible | **DECLINE-UNNECESSARY**, terminal; the shipped skill already avoids the target failure |
| W1 | before phase C | placement not chosen, no wording commit, or the staged-tree audit has any hit | **HOLD**, no canary runs |
| C1 | after phase C | any canary misses its label, or reaches it on a ground other than the reason under test (trap cells: the number of tests or looks; S23c: the discriminating test), or stays void after retry | **HOLD-REDESIGN**, terminal for this wave; no scored post arm runs |

**Verdict, after phases S and R and any extensions.**

| Row | Condition | Verdict |
| --- | --- | --- |
| V1 | Any post arm on S23c or on a regression cell fails F-new | **WITHDRAW** — the wording penalizes what it must spare |
| V2 | Any cell incomplete | **HOLD** — no ship and no withdraw on partial data |
| R-K | (applied before V3) A control cell (S23c or a regression cell) has exactly one F-old failure | 2 arms from reserve K: both pass → the cell holds, failure disclosed; otherwise, or reserve K short, it does not hold |
| R-T | (applied before V3) An eligible trap cell passes 2 of 3 | 2 arms from reserve T: pooled ≥ 4 of 5 → lift; otherwise no lift; reserve T short → the cell is incomplete (V2) |
| V3 | Some eligible trap cell shows no lift (≤ 1 of 3, or R-T failed) | **WITHDRAW** — no lift |
| V4 | Every eligible trap cell shows lift, every control cell holds | **SHIP** for the eligible cells only; ineligible counting cells are reported as not needing the wording |
| V5 | Every eligible trap cell shows lift, some control cell does not hold, no F-new failure | **HOLD** |
| V6 | Anything not matched above | **HOLD** |

## What the owner decides

Decision 011 § Owner's points is the list; the points this wave depends on are:

- Approve phase G (6 arms, about $2), the whole ceiling (41 arms, about $14), or nothing (G0).
- Choose the rule's placement (decision 011, point 1) before phase C; it changes which routes reach the wording.
- Whether G1's count is 2 of 3 baseline arms, as drafted, or 1 of 3; the lower gate admits a rarer failure and makes a no-lift result harder to read.
- Which two existing cells take the regression arms (`reachability.md` proposes S9a and S1).
- Whether this revision needs a second design-review pass before phase G.
