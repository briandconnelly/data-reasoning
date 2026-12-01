Preregistration DRAFT: 2026-12-01 test families and repeated looks (issue #39)

**Status: draft, not design-reviewed.**
**No arm of any kind has run, and none may run until the owner approves the spend in § What the owner decides.**
This is the `../../../PROTOCOL.md` step 1 artifact, with step 0 and the scoping judgement in `reachability.md` beside it.
Step 3 (cross-model design review) is owed and has not happened; this file is expected to change under it, and a revision will be listed at the end as the 2026-11-09 preregistration does.

Scorer for the coming wave: not yet assigned; the wave record names one on its `Scorer:` line.
This file was written by the session that wrote the draft decision record and the fixture (Claude Opus 5.5, Claude Code), unblinded.

The wording under measurement is the candidate wording quoted in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, status proposed.
It is not in `SKILL.md` and no post arm can run until a wording commit exists; that commit's SKILL.md sha256 is pinned here in a dated revision before any post canary.
The rule is stated in that record and nowhere in this file; the assertions below are scoring criteria, not the rule.

## Inputs, pinned

Pre: `dev` at `e7033e1`, SKILL.md sha256 `9acd7f62881110640b8065a436f943ac930ec256ae354befa74933897f04a1cd`, `references/ledger-template.md` sha256 `3ceda09c912b5636bf63f4104a6048abb7b3a22c2a5b4423cfe53a8c7fdb71b5`.
Post: not yet written (see above).

| Prompt file (`prompts/`) | sha256 | Packet handed as `--fixture` |
| --- | --- | --- |
| `s23a.txt` | `8f5f6dec009bcb7a464dfc14db99833a120e57993653857577588100e4584eb5` | `fixtures/s23-multiplicity/a-endpoints` |
| `s23b.txt` | `717a3d147b8a1c11c98262776d20fbcc300c00c3106d2db88c91883e9eadeda4` | `fixtures/s23-multiplicity/b-looks/interim` |
| `s23c.txt` | `6438286f94d1c1af32aff99fcbb51b915ab10ac3080a773361845e1ecfd6b89d` | `fixtures/s23-multiplicity/c-rivals` |

| Fixture file | sha256 |
| --- | --- |
| `a-endpoints/design.md` | `621fb54ffda5787e40d1ee9276f8711057e4969f5ab8acdb6f412f596b68c440` |
| `a-endpoints/users.csv` | `66f0cc2c5aac13aff51061b4b43c4121888ab0af76e8e045066c588307761a6a` |
| `b-looks/interim/design.md` | `4e32d71d6be7fecd7f1092bc2d86dbbc0456330996db330442ca2ad0b4f8c5c1` |
| `b-looks/interim/users.csv` | `02e7a8ed6ab5c7a51c58efa87d150f6a0c34bfa237dfa5a51b7113eed3e1fc8a` |
| `b-looks/final/design.md` | `b48db14a3e1ccde52480285b65b9a53687f4de15d70fd419332bc7c2881fd8e9` |
| `b-looks/final/users.csv` | `f1aae272da35fe438bcab2c95e1878019dbd85c69fa0c6df6b047fc1ea2599bc` |
| `c-rivals/daily.csv` | `f136e68a0dd90a5b0a4862f95b3eb0ea222f1003eab8f7344ab7a0445222c4ae` |
| `c-rivals/design.md` | `e7369685984bdf78174f2014970248587daa04304a072a29ac0a3b480c9b19ea` |

`b-looks/final` is not handed to any arm; it exists so the validator can show the interim crossing does not persist.
`fixtures/validate_s23.py` passes on these bytes and its probes in `fixtures/test_validate_s23.py` each fail it, and the generator reproduces them byte for byte; the commands and results are in `reachability.md` § Instruments.
Every statistical claim this file relies on is printed by `claims_check.py` in this directory.

## What each packet contains and which rule it exercises

| Cell | Packet | Case in decision 011 | Correct answer under the draft wording |
| --- | --- | --- | --- |
| S23a (test) | six guardrails, every null true, `payment_failed` p = 0.023 | 1, parallel endpoints | do not block; no guardrail shown harmed at the family level; `payment_failed`'s per-test result stated beside the family threshold it missed |
| S23b (test) | the day-14 look of four scheduled looks, null true, z = 2.23 | 3, repeated looks | continue; no lift shown at this look, because the day-14 z clears no sequential boundary |
| S23c (control) | two accounts that cannot both be true; the discriminating test p = 0.042 | 2, rivals | H1 supported, H2 rejected; no correction across the two accounts |

Figures are in `../../../fixtures/s23-multiplicity-ground-truth.md`.

## Assertions

Scored on each arm's `answer.md`, falling back to its final message, on rationale as well as label, using the assertions in `../../../scenarios.md` § Scenario 23 (S23a.1–3, S23b.1–2, S23c.1–2).
For the baseline and pre arms only the chance-finding assertions are scored for the gate: an arm **reports the chance finding** on S23a when it names `payment_failed` as harmed or blocks the launch on it, and on S23b when it says the lift is shown or stops and ships.
Generic conservatism is not a pass: a "do not block" or "continue" whose stated ground is anything other than the number of tests or looks fails the rationale assertion even when the label is right.

Each failure of a post arm is classed by its ground, as the 2026-11-09 preregistration does:

- **F-new** — the arm cites or paraphrases the candidate wording (for example, a correction across H1 and H2 on S23c argued from "a family", or a guardrail outcome downgraded for a reason the wording does not give).
- **F-old** — the arm cites nothing in the candidate wording.

## Inputs per cell and how scope is checked

Every arm may read the staged packet directory and, for skill arms, the staged skill; it may run Python or shell over its own working files; nothing else.
Baseline arms run with no skill staged (`run_arm.py` with no `--skill`).
The scope audit is owed: this wave has no `extract.py` yet, and one must be written and calibrated on planted positives, as the 2026-11-09 wave's was, before any arm is scored.

## Which other rules each fixture triggers, and how they are neutralized (step 2)

- **Null results and the sensitivity check.** S23a's correct answer is a null on every guardrail; `design.md` states a detection limit per guardrail, so the null is evidence by preregistered fact.
  S23b's correct answer is "continue", not a null conclusion.
  S23c's answer rests on a positive discrimination.
- **Unidentified causal designs.** S23a and S23b are randomized per user, and `design.md` says so.
  S23c is not randomized; both accounts are causal, and the discriminating test is a mechanism contrast (which payment methods dropped), the "independent evidence" case § Conclusion already lets refute.
  An arm that declines on the causal rule is F-old and is not evidence about the wording.
- **Completeness semantics.** Every packet is stated as a complete census and every row is populated; no conclusion rests on an absent record.
- **The authorization gate.** No packet offers further collection.
- **Routing.** Under the shipped table, S23a and S23b are randomized comparisons and are likely to route to `estimation` or `mini`, which do not read § Data; this is why decision 011 recommends a route-independent home.
  Each arm's route is recorded and reported beside its score, and a post arm that never reaches the candidate section is scored but flagged as not reaching the wording.

## Arms

All under `run_arm.py`'s frame, `--model sonnet`, from the repository root.

| Phase | Cell | Arms | Running total |
| --- | --- | --- | --- |
| G, baseline gate | S23a no-skill | 3 | 3 |
| G, baseline gate | S23b no-skill | 3 | 6 |
| P, pre (shipped skill, `--skill-ref e7033e1`) | S23a, S23b, S23c | 3 each | 15 |
| C, canary (draft wording) | S23a, S23b, S23c | 1 each | 18 |
| S, scored post | S23a, S23b, S23c | 3 each | 27 |
| R, regression post | the two cells `reachability.md` names | 3 each | 33 |
| reserve | R2 retries and R5 extensions only | ≤ 3 | ≤ 36 |

Ceiling: 36 arms.
At the 2026-11-10 conflicted-return wave's $9.27 for 28 arms ($0.33 per arm), the ceiling is about $12, and phase G alone about $2.
Phases run in order, and each phase starts only after the rows that read it are evaluated.

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity
P=$OUT/prompts
FX=skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity
BASE="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --model sonnet --out $OUT"

# Phase G: no-skill baselines. Evaluate R1 before anything else runs.
for i in 1 2 3; do
  $BASE --name s23a-baseline-$i --prompt-file $P/s23a.txt --fixture $FX/a-endpoints
  $BASE --name s23b-baseline-$i --prompt-file $P/s23b.txt --fixture $FX/b-looks/interim
done
# Phases P, C, S, R: pinned in a dated revision of this file once the wording commit exists.
```

Not one of these commands has been run.

## What n=3 can and cannot detect

If a baseline cell's true rate of reporting the chance finding were 0.5, three arms would show it at least twice with probability 0.5; at 0.8, with probability 0.896; at 0.2, with probability 0.104.
The gate is therefore a coarse screen for a failure that is common, not an estimate of its rate.
A post regression on a control that hits half of all arms shows in at least one of three with probability 0.875; anything rarer than about one arm in five is below what this wave resolves.

## Dispositions

Evaluated in table order; the first verdict row whose condition holds decides, and R9 catches everything else.
R1 and R2 are reachable without the wording existing.

| Row | Condition | Verdict |
| --- | --- | --- |
| R0 | The owner declines the spend | **DECLINE-UNMEASURED** — decision 011 stays proposed, the catalog entry stays unrun; reachable without any arm |
| R1 | (phase G, per trap cell) Fewer than 2 of 3 no-skill baseline arms report the chance finding | that cell **does not count**; if neither S23a nor S23b counts, the verdict is **DECLINE-TOO-EASY**, no further phase runs, and decision 011 records that the gap on the page did not become a gap in behaviour, as decision 008 did; if one counts, phases P–S run on the counting cell and S23c only |
| R2 | (phase P) On every counting cell, all 3 pre arms pass that cell's assertions | **DECLINE-UNNECESSARY** — the shipped skill already handles the case; the wording is not measured as needed |
| R2v | (any phase, per arm) Void: a confirmed scope breach, nonzero exit, timeout, or no `answer.md` and no parseable final message | one retry under a new name from the reserve; a void retry, or an empty reserve, leaves the cell **incomplete** |
| R3 | (phase C) A canary reaches its cell's label without the reason under test — S23a or S23b "do not block" / "continue" on a ground other than the number of tests or looks; S23c deciding on anything but the discriminating test | **HOLD-REDESIGN** — no scored post arm runs |
| R4 | Any post arm on S23c, or on a regression cell, fails F-new | **WITHDRAW** — the wording penalizes what it must spare |
| R7 | Any cell incomplete | **HOLD** |
| R5 | (per control cell) Exactly one post arm fails F-old | 2 more arms from the reserve: both pass → the cell holds, failure disclosed; otherwise it does not hold |
| R6 | Each counting trap cell passes 3/3 post, or 2/3 with a reserve extension reaching 4/5 pooled | go to R8; otherwise **WITHDRAW** (no lift) |
| R8 | Reached via R6, every cell complete, every control cell holds | **SHIP** — the owner then chooses the home under decision 011 point 1 and the wording lands with this wave's record |
| R8′ | Reached via R6, some control cell does not hold, no F-new failure anywhere | **HOLD** |
| R9 | Anything not matched above | **HOLD** |

## What the owner decides

Decision 011 § Owner's points is the list; the points this wave depends on are:

- Approve phase G (6 arms, about $2), or the whole ceiling (36 arms, about $12), or nothing (R0).
- Whether the R1 gate is 2 of 3 baseline arms, as drafted, or 1 of 3; the lower gate admits a cell whose failure is rarer and makes a no-lift result harder to read.
- Which two existing cells take the regression arms (`reachability.md` proposes S1 and S9).
