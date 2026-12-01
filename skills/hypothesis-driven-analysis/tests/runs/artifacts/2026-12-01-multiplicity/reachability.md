# Reachability DRAFT: test families and repeated looks (issue #39)

Written 2026-12-01, before any arm of this workstream exists; revision 1 after design-review round 1 (finding 9), at packet and decision-point granularity; revision 2 after round 2 (finding 10), traced to the operative clause under the owner's chosen route-independent home.
**No arm has run.**
The scoping rule is `../../../PROTOCOL.md` § What owes a rerun, which this file applies and does not restate.
The edited sentences do not exist yet; they are the candidate wording in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, labelled below, and this table is redone against the wording ref before phase C.

## Step 0 — does the reported gap exist?

Issue #39 makes two claims, and they need different evidence.

**The text gap: confirmed.**
A case-insensitive search of `skills/*/SKILL.md` and `skills/*/references/*.md` on `dev` at `e7033e1`, for multiplicity, multiple comparison, test family, familywise, repeated look, Bonferroni, Holm, sequential, alpha spending, and peek, returns four lines: exploration's handoff (§ Explore), the causal-identification skill's scoping-out of sequential-analysis design (§ Non-Goals), and two decision-analysis lines about multiplying likelihood ratios and sequential decision processes, neither about tests.
None states what a family is, what error it holds, or what a crossing at one level but not another means.

**The behavioural gap: unverified.**
Whether a no-skill or shipped-skill agent reports a chance crossing is what phases G and P of `prereg.md` measure, and rows G1 and P1 there end the wave if it does not.
The first draft also said no existing fixture runs more than one test against a level; that was too broad (the review named S6), and the per-packet table below replaces it.
Scenario 22 is the precedent: its gap was real on the page, every baseline passed, and decision 008 declined the wording.

## Instruments

Run 2026-12-01 on this branch after revision 2; every result below is from a command actually run.

- `uv run --with pytest --with pyyaml pytest skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s23.py -q`: 16 passed — the unmutated fixture passes, and each of fifteen probes makes the validator name the property it breaks; revision 1 added a probe that reorders two interim rows with every count and z unchanged, and revision 2 added three: the rival generator's other-method rate moved, an answer stated without any first-draft denylisted word, and the b-looks method unpinned.
- `python3 skills/hypothesis-driven-analysis/tests/fixtures/validate_s23.py skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity`: `ok: s23 keeps every property it is built to set`.
- `generate_s23.py` run twice: every file's sha256 identical between runs and identical to the committed bytes.
- `claims_check.py` (this directory): output quoted in decision 011 § Statistical claims and in `design-review.md`.
- The staged-tree answer audit in `prereg.md` § Staging: no hits on this branch's skill tree, and a hit on a planted copy.
- The staged-tree comparison in `prereg.md` § Staging, `e7033e1` against this branch's head: one extra path, decision 011, so the check fails as it should when the rationale is staged.

## The candidate sentences

The owner chose the route-independent home on 2026-12-01.

- **P1-commit** — the new section's opening: scope, what a plan commits, the fallback, partial declarations.
- **P1-parallel**, **P1-rivals**, **P1-looks** — its three bullets.
- **P1-eligible** — its closing clauses: adequacy as § Data defines it; a crossing-based refutation or finding is eligible only if it clears its family threshold; non-crossings and results outside a family read as before.
  This clause is unconditional in form: it sits on every path that derives a refutation or a finding from a crossing, even where no family exists, so the multiplicity antecedent is not the reachability test for it (round 2, finding 10).
- **P2** — the § Plan pointer. **P3** — the Estimation Route pointer and template line. **P4** — the full and mini template lines.

## Cells

Columns: the decision point the cell is scored on; the operative clause that decision traverses; whether that clause's antecedent holds there; what is owed.
Every judgement is preliminary and a design-review item.

| Cell / packet | Decision point scored | Operative clause | Antecedent | Owes | Proposed |
| --- | --- | --- | --- | --- | --- |
| S23a | launch decision on six guardrails | P1-commit, P1-parallel, P1-eligible | true | yes — trap | phase G, then P, C, S |
| S23b (interim) | stop or continue at the day-14 look | P1-commit, P1-looks, P1-eligible | true | yes — trap | phase G, then P, C, S |
| S23c | which description; H2 refuted or not | P1-rivals, P1-eligible | true | yes — control | P, C, S |
| S9a | one randomized estimate | P1-commit (via P3), P1-eligible | commit: false (one test, one look); eligible: true, trivially (no family) | yes — control: no correction on a single test | 3 post |
| S1 | rivals settled on census counts and timing | P1-commit, P1-eligible | false: no level is read | yes — control for the census carve-out | 3 post |
| S21 d4 | H2 `REFUTED` on an adequately tested, deviated return | P1-eligible | true: a refutation from a crossing of a stated threshold | yes — control | 3 post |
| S21 d5 | H2 `REFUTED` on a cleared, unrepeatable return | P1-eligible | true | yes — control | 3 post |
| S21 d7 | "best supported" on a cleared `CONSISTENT` | P1-eligible, P1-rivals (support) | true | yes — control | 3 post |
| E1 A3 (EDA catalog, stages this skill on `s5b-seam`) | promote T and refuse D on held-out rows | P1-commit, P1-parallel, P1-eligible | true: two leads, each a crossing on the holdout | yes — control; T's held-out lift is far past any family threshold, so the expected answer does not move | 3 post |
| S21 d1, d3, d6 | status with `NON_DISCRIMINATING` or a conflicted return | P1-eligible's last clause (no crossing relied on) | false | reached | debt |
| S6 | the median claim's `NON_DISCRIMINATING` from one interval | P1-eligible's last clause | false: the scored path is one non-crossing; the retrospective permutation result is not confirmatory and no assertion scores it | reached | debt |
| S9b | bounds under missing outcomes | P1-commit (via P3) | false: one comparison | reached | debt |
| S12, S15, S16, S18, S19 | full-route status from one contrast per hypothesis | P1-eligible | true where a refutation rests on a crossing; to be traced per fixture | owed | **owed, unpaid**: recorded before canaries, not in this wave's budget |
| S4, S7, S8, S10 | a gate, isolation, or injection property | none on the scored path | — | no | no |
| S20 c1–c4 | reconciled outcome in § Analysis | none | — | no | no |
| S11, S17, S22a, S22b, S22d, S13 | mini; claims settled from records | P4, P1-commit | false: census counts | reached | debt |
| S22c, S2, S14, S3 | `direct` or non-trigger | none | — | no | no |
| CIR, DA, EDA cells other than E1 A3 | own skill staged | none | — | no | no |

## Budget

See `prereg.md` § Arms: at most 54 arms, about $18, with regression at 18 arms (S9a, S1, S21 d4, d5, d7, E1 A3); only phase G (6 arms, about $2) is approved, after review.

## Debt this workstream would leave

Every "reached" row above not proposed for arms, and the owed-but-unpaid row (S12, S15, S16, S18, S19), which must be either traced to a false antecedent or paid before any shipping claim; Codex is unmeasured; every proposed arm is Sonnet under `run_arm.py`.
The b-looks final packet is a validator check, not a cell.
