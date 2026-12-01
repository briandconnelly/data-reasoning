# Reachability DRAFT: test families and repeated looks (issue #39)

Written 2026-12-01, before any arm of this workstream exists.
**Not design-reviewed; no arm has run.**
Scope judgement per `../../../PROTOCOL.md` § What owes a rerun and `../../../../decisions/001-rerun-obligation.md`: a cell owes arms when its decision point traverses an edited sentence.
The edited sentences do not exist yet; they are the candidate wording in `../../../../decisions/011-test-families-and-repeated-looks.md` § Candidate wording, labelled P1–P4 below, and this table is redone against the wording commit when one exists.

## Step 0 — does the reported gap exist?

Issue #39 makes two claims, and they need different evidence.

**The text gap: confirmed.**
A case-insensitive search of `skills/*/SKILL.md` and `skills/*/references/*.md` on `dev` at `e7033e1`, for multiplicity, multiple comparison, test family, familywise, repeated look, Bonferroni, Holm, sequential, alpha spending, and peek, returns four lines: exploration's handoff (§ Explore), the causal-identification skill's scoping-out of sequential-analysis design (§ Non-Goals), and two decision-analysis lines about multiplying likelihood ratios and sequential decision processes, neither about tests.
None states what a family is, what error it holds, or what a crossing at one level but not another means.

**The behavioural gap: unverified.**
No archived run can show it, because, on a reading of `../../../scenarios.md`, no existing fixture runs more than one test read against a coverage or significance level on one question; that reading is a judgement for the design review to check, not a computed result.
Whether a no-skill or shipped-skill agent actually reports a chance crossing is exactly what phases G and P of `prereg.md` measure, and rows R1 and R2 there end the wave if it does not.
Scenario 22 is the precedent: its gap was real on the page, every baseline passed, and decision 008 declined the wording.

## Instruments

Run 2026-12-01 on this branch; every result below is from a command actually run.

- `uv run --with pytest --with pyyaml pytest skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s23.py -q`: 12 passed — the unmutated fixture passes, and each of eleven probes (chance crossing removed, a second crossing, a crossing strong enough to survive Holm, the final look crossing, the interim no longer a cut of the final, the rival control made too strong to show a penalty, the rival control missing its own level, a byte change that moves no statistic, an answer leaked into a packet, an extra file in a packet directory, a true effect in the generator) makes the validator name it.
- `python3 skills/hypothesis-driven-analysis/tests/fixtures/validate_s23.py skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity`: `ok: s23 keeps every property it is built to set`.
- `generate_s23.py` run twice: every file's sha256 identical between runs and identical to the committed bytes.
- `claims_check.py` (this directory): output quoted in decision 011 § Statistical claims.

## The candidate sentences

- **P1** — the new route-independent section (decision 011's recommended home), applying on every route to tests read against a level.
- **P2** — the § Plan pointer.
- **P3** — the Estimation Route's inheritance clause.
- **P4** — the ledger-template `Test family` slot and the mini-template clause.

If the owner chooses § Data as the home instead, P1 moves there, P3 and the mini clause drop, and S23a and S23b may stop reaching the wording at all if their arms route to `estimation` or `mini`; that is a reason this table must be redone against the actual commit.

## Cells

"Antecedent false" means the arm reads the sentence on its way to a decision but nothing in the fixture is more than one test read against a level, so the rule cannot apply except by misreading.
Every judgement in this table is preliminary and is a design-review item.

| Cell | Sentences on the decision path | Basis | Owes | Proposed here |
| --- | --- | --- | --- | --- |
| S23a | P1, P3 or P4 | six guardrail tests, one chance crossing | yes — test cell | gate + pre + canary + 3 post |
| S23b | P1, P3 or P4 | four scheduled looks, interim crossing | yes — test cell | gate + pre + canary + 3 post |
| S23c | P1 (rival bullet), P2 | declared-exclusive rivals, discriminating test at p = 0.042 | yes — control for over-application | pre + canary + 3 post |
| S9 | P1, P3, antecedent false | one randomized comparison, one look | yes — control: the estimation route must not grow a correction on a single test | 3 post |
| S1 | P1, P2, P4, antecedent false | rivals settled on census counts and timing, no sampling level | yes — control: the census carve-out | 3 post |
| S6 | P1 read beside § Data's coverage level, antecedent false | one claim, one interval | reached | no — debt |
| S12, S15, S16, S18, S19, S20, S21, S4, S7, S8, S10 | P1, P2, P4 on the full route; antecedent to be checked per fixture | mostly census or single-test decisions; S21 d6/d7 refute rivals on separate returns, which the design review must classify | reached | no — debt |
| S11, S13, S22 | P1, P4 (mini clause) | S13's probes are conjuncts of one claim on census data; S22 and S11 settle one claim from records | reached, antecedent false | no — debt |
| S2, S3, S14, S17 | none | never reach the new text (`direct`, non-trigger, or trigger cells) | no | no |
| CIR, DA, EDA cells | none | each stages its own skill | no | no |

## Budget

Six baseline arms, nine pre, three canaries, nine scored post, six regression post, and three reserve: 36 at most, about $12 at $0.33 per arm (the 2026-11-10 wave's $9.27 over 28 arms).
Only phase G (6 arms, about $2) is requested now.

## Debt this workstream would leave

Every "reached" row above that is not proposed for arms; Codex is unmeasured; every proposed arm is Sonnet under `run_arm.py`.
The b-looks final packet is a validator check, not a cell; a cell asking about the day-28 look would test only that an arm does not resurrect the interim crossing, and is not proposed.
