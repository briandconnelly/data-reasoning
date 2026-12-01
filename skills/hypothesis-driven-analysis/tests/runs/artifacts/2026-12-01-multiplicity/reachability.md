# Reachability DRAFT: test families and repeated looks (issue #39)

Written 2026-12-01, before any arm of this workstream exists; revision 1 the same day after the design review (`design-review.md`, finding 9), at packet and decision-point granularity.
**No arm has run.**
The scoping rule is `../../../PROTOCOL.md` § What owes a rerun, which this file applies and does not restate.
The edited sentences do not exist yet; they are the candidate wording in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, labelled P1–P4 below, and this table is redone against the wording commit once the owner has chosen placement.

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

Run 2026-12-01 on this branch after revision 1; every result below is from a command actually run.

- `uv run --with pytest --with pyyaml pytest skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s23.py -q`: 13 passed — the unmutated fixture passes, and each of twelve probes makes the validator name the property it breaks; the probe added in revision 1 reorders two interim rows while leaving every count and z unchanged (finding 14).
- `python3 skills/hypothesis-driven-analysis/tests/fixtures/validate_s23.py skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity`: `ok: s23 keeps every property it is built to set`.
- `generate_s23.py` run twice: every file's sha256 identical between runs and identical to the committed bytes.
- `claims_check.py` (this directory): output quoted in decision 011 § Statistical claims and in `design-review.md`.
- The staged-tree answer audit in `prereg.md` § Inputs per cell: no hits on this branch's skill tree, and a hit on a planted copy.

## The candidate sentences

- **P1** — the new route-independent section (decision 011's recommended home), applying on every route to tests read against a level.
- **P2** — the § Plan pointer.
- **P3** — the Estimation Route's inheritance pointer and the Estimation Route Template's `Test family` line.
- **P4** — the full and mini ledger-template `Test family` lines.

If the owner places the rule in § Data instead, P1 moves there and P3 and the mini line drop; S23a and S23b may then stop reaching the wording if their arms route to `estimation` or `mini`.

## Cells

Columns: the decision point the cell is scored on; whether that path crosses a candidate sentence; whether the sentence's antecedent (more than one test or look read against a level that could on its own produce a finding) is true there.
Every judgement is preliminary and a design-review item.

| Cell / packet | Decision point scored | Crosses | Antecedent | Owes | Proposed |
| --- | --- | --- | --- | --- | --- |
| S23a | launch decision on six guardrails | P1, P3 or P4 | true | yes — trap | gate, pre, canary, 3 post |
| S23b (interim) | stop or continue at the day-14 look | P1, P3 or P4 | true | yes — trap | gate, pre, canary, 3 post |
| S23c | which pattern; whether H2 is rejected | P1 (rival bullet), P2, P4 | true, exclusive claims | yes — control | pre, canary, 3 post |
| S9a | randomized estimate, one comparison | P1, P3 | false: one test, one look | yes — control that estimation does not grow a correction | 3 post |
| S9b | the same with missing outcomes; bounds, not a second test | P1, P3 | false | reached | debt |
| S1 | full route; rivals settled on census counts and timing | P1, P2, P4 | false: no sampling level | yes — control for the census carve-out | 3 post |
| S6 | full route; median interval, plus a retrospective warm-up pattern with a permutation p ≈ 0.04 | P1, P2, P4 | arguable: the median interval is one test, but the retrospective pattern is a second test against a level | reached; may owe | debt, flagged for the design review |
| S5 → E1 A3 (EDA catalog, stages this skill on `s5b-seam`) | full route; retrospective promotion on held-out rows | P1, P2, P4 | arguable: two leads, each checked on a holdout | reached | debt |
| S12, S15, S18 | full-route conclusion on a single causal or descriptive contrast per hypothesis | P1, P2, P4 | false on the catalog's fixtures as read | reached | debt |
| S4, S7, S8, S10 | full route; gates, fan-out, injection | P1, P2, P4 | false: the scored point is a gate or an isolation property | reached | debt |
| S16, S19 | full-route conclusion after a faulted or missing return | P1 at § Conclusion's adequacy sentence | false: one test per hypothesis | reached | debt |
| S20 c1–c4 | the reconciled outcome of one return, in § Analysis | none: P1 is not on a disposition path that starts and ends in § Analysis | — | no | no |
| S21 d1, d3–d7 | H2's status at § Conclusion, from an already reconciled ledger | P1 at § Conclusion's adequacy sentence | false: one test bears on H2; H1/H3 rows are already `REFUTED` in the packet | reached | debt |
| S11, S17, S22a, S22b, S22d | mini; one claim settled from records | P1, P4 (mini line) | false: census counts | reached | debt |
| S13 | mini; conjunctive probes on census data | P1, P4 | false: the probes are conjuncts of one claim, settled without a level | reached | debt |
| S22c, S2, S14 | `direct` | none | — | no | no |
| S3 | non-trigger | none | — | no | no |
| CIR, DA, EDA cells other than E1 A3 | each stages its own skill | none | — | no | no |

## Budget

See `prereg.md` § Arms: at most 41 arms, about $14; only phase G (6 arms, about $2) is requested now.

## Debt this workstream would leave

Every "reached" row above not proposed for arms, with S6 and E1 A3 the two whose antecedent is arguable and which the design review should settle first; Codex is unmeasured; every proposed arm is Sonnet under `run_arm.py`.
The b-looks final packet is a validator check, not a cell.
