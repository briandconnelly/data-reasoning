# Cross-model design review — 2026-12-01 test families and repeated looks (issue #39)

PROTOCOL step 3, run before any arm.
Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch `test/39-multiplicity-fixture` against `dev` at commit `29eab1f` (the first draft); the reviewer read and recomputed the CSVs in the workspace.
Reviewed together: draft decision 011, the fixture, `generate_s23.py`, `validate_s23.py`, `test_validate_s23.py`, `claims_check.py`, the prompts, `prereg.md`, `reachability.md`, and the Scenario 23 catalog entry.
Verdict: **concerns** — revise decision 011 and the preregistration before any model arm.
The review reached this session as a transcription by the dispatching session, which did not verify it; every finding below was checked against the tree, and every statistical one by computation, before it was acted on, and the dispositions are this session's (Claude Opus 5.5, Claude Code).

## What the reviewer confirmed

Recomputed two-sided results for all three packets; byte-identical regeneration of all eight fixture files; the pinned prompt, fixture and pre-skill hashes; all `claims_check.py` output groups; the rounded Pocock and O'Brien–Fleming constants and the 12.6% nominal four-look rate by Gaussian integration; Holm's validity under arbitrary dependence given valid marginal p-values; no conflict with causal-identification-review's exclusion of sequential design.

## Findings and dispositions

`claims_check.py` claim numbers are those of revision 1.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | S23b could fail an arm applying valid sequential control: day 14's z = 2.234 cleared one-sided Pocock (≈2.067), and day 7 crossed one-sided nominal 5%; the validator checked two-sided boundaries only. | **Accepted, verified.** C4 recalibrates one-sided Pocock at 2.064 and one-sided O'Brien–Fleming at (3.464, 2.450, 2.000, 1.732), matching the reviewer. | b-looks re-seeded (`20261202467`): day-14 z = 2.030 (pooled 2.030), between 1.96 and the lowest accepted boundary at that look (one-sided Pocock 2.068); every other look below 1.645. The validator now checks one- and two-sided boundaries of both families and a window of 1.985 to 2.045. S23b.2 accepts any valid method, either sidedness. Not taken: pinning the boundary in the packet, which would hand the cue to a no-skill arm. |
| 2 | high | The contract leaves combined endpoint × look error uncontrolled; Holm after outcome-dependent stopping is invalid; the fallback has no precedence. | **Accepted, verified.** C1: 1 − 0.95² = 0.0975; C6: two independent null endpoints each at O'Brien–Fleming 5% cross in 0.0985, at a calibrated 2.5% each in 0.0503; C7: Holm at every look with stopping gives 0.1294. | Decision 011 gains § Composition (one budget; split across endpoints, calibrate each boundary at its share); the undeclared fallback becomes Bonferroni over every test-and-look pair; the choice of a graphical procedure is owner's point 8. |
| 3 | high | The rival exception must bind the actual nulls over the admissible parameter space and controls only false refutation; the first draft's nulls intersected at "no change anywhere". | **Accepted, verified.** C3c: with no change in either group, each test at 5% gives 0.0730 familywise false refutation. | Decision 011 case 2 states the parameter-space condition, the whole-refutation-rule condition, and the false-refutation-only guarantee. c-rivals' claims now each assert the card drop, so they are exclusive over their whole parameter space. Requiring this is owner's point 4. |
| 4 | high | S23c does not neutralize the causal-identification gate: two interventions on one date, an outcome contrast that cannot isolate either. | **Accepted; rescoped.** The shipped § Conclusion can rightly leave such causal accounts unresolved. | c-rivals `design.md` and the prompt now pose two descriptive claims about the drop's pattern, explicitly before any causal investigation; the daily data is unchanged. S23c.1–2 score the descriptions, not causes. |
| 5 | medium | S23a's detection limits do not close the sensitivity gate (no harm margin), so an arm can decline for an unrelated reason. | **Accepted.** | a-endpoints `design.md` now makes the launch decision turn on whether a harm is *shown*, states that higher is worse for every guardrail, and drops the detection limits (which were also a cue; see the baseline note). |
| 6 | medium | Adequacy versus family eligibility, one-outcome-per-row ledger semantics for looks, and the estimation template's missing field are undefined. | **Accepted.** | Candidate wording: a test is adequate for Conclusion only if adequate under Data *and* clear of its family's threshold; each scheduled look is its own test row; the Estimation Route Template gets the `Test family` line. |
| 7 | high | Dispositions can advance without observing the target failure; a wrong-label canary falls through; reserve and first-match order are inconsistent. | **Accepted.** | Dispositions split into phase transitions (G0, G1, P1, W1, C1) and verdict rows (V1–V6) with named reserves V, T, K; a fix is claimed for a trap cell only if its target failure was observed in phase P; C1 fires on a wrong label or a wrong reason. |
| 8 | high | `decisions/` is staged for treatment arms and named the planted outcomes; placement was chosen after the run. | **Accepted, verified** in `run_arm.py`'s `stage_skill`, which removes only `tests/`. | Decision 011 rewritten to name no fixture, packet, metric, or outcome; the prereg adds a whole-word staged-tree audit (clean on this branch, catches a planted identifier) before phase C; placement must be chosen before phase C (row W1); the whole staged tree is the pinned treatment. |
| 9 | medium | Reachability omitted or misclassified paths: S17, S9a/S9b, S6, E1 A3, S21's start point. | **Accepted.** | `reachability.md` redone per packet and decision point; S6 and E1 A3 marked as arguable antecedents for the next review; the regression controls are S9a and S1. |
| 10 | medium | C3 omitted the adjusted false-refutation rate; the 9.8% needed independence stated. | **Accepted, verified:** blanket Holm lowers H1's false refutation from 0.0501 to 0.0376 (C3). | Decision 011 now presents the blanket correction as extra conservatism for lower power, states independence for 9.75%, and makes allowing it owner's point 5. |
| 11 | medium | The log-odds interaction is a different null from H2's equal-percentage-point prediction. | **Accepted in part.** The nulls differ, and the ground truth no longer presents them as interchangeable. | The validator still holds the log-odds p in the window, now documented as a scoring-robustness check for an arm that fits it anyway, not as H2's test. |
| 12 | medium | C5 treated near-equal accrual as exact equal spacing. | **Accepted.** | C5 now simulates the tabulated boundaries at the realized fractions (0.0500 to 0.0504) and the ground truth calls them an approximation; decision 011 requires the boundary to match statistic, schedule, sidedness and stopping. |
| 13 | low | Šidák's restriction too broad; "wider at every look" unsupported for confidence sequences; "grows without bound" for a probability. | **Accepted.** | All three corrected in decision 011; the Šidák and confidence-sequence statements are listed under "Not checked". |
| 14 | medium | The validator compared interim z only; no S23 prek hook beside S21 and S22's. | **Accepted, verified** (`prek.toml` has `validate-s21-fixture` and `validate-s22-fixture`). | Row-by-row interim check, a statistic-preserving reorder probe, and a `validate-s23-fixture` hook. |
| 15 | low | C2b counted any nominal crossing, a broader event than the planted trap. | **Accepted.** On 300 fresh seeds: any crossing 78/300; qualifying under the current validator 8/300 (the reviewer's 18 used a looser criterion). | C2b prints both; the ground truth labels the 26% as any nominal crossing. |
| 16 | low | Pointers paraphrased their rules: the catalog's gate sentence, `reachability.md`'s rerun rule, decision 011's pointers with triggers. | **Accepted.** | The catalog points at prereg rows G1 and P1; `reachability.md` points at PROTOCOL.md § What owes a rerun; the proposed pointers are bare cross-references, and the template's stop-condition clause is gone. |

## The reviewer's baseline-difficulty observation

The reviewer judged that both prompts advertised the reason to adjust: S23b's opening sentence stated the four looks and the stopping rule, and S23a foregrounded six guardrails with detection limits computed at a Bonferroni level.
**Agreed.**
The S23a detection limits were computed at 0.05 / 6 by the generator, which a careful reader could reverse-engineer.
Revision 1 removes the limits, drops "registered six" from the S23a prompt, and moves the look schedule and stopping rule out of the S23b prompt into `design.md` alone, where it must stay because the correct answer depends on it.
Nothing was hidden that the packet needs: the guardrail list, the launch rule, and the look schedule are all still in `design.md`.
Whether a no-skill arm now reports the chance finding is exactly what row G1 measures.

## Not verified

The closure-principle, Shaffer and Šidák attributions are from memory; the Howard et al. reference was not read.
The reviewer did not run the file-writing mutation suite; this session did (13 passed).

## Round 2, 2026-12-01

Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch at `a2467c2` (revision 1), route-independent placement assumed.
Verdict: **concerns** (confidence high) — revise before any arm.
Transcribed by the dispatching session, which checked only the arithmetic in findings 1, 2 and 4; this session checked every finding against the files and recomputed findings 1, 2, 4 and 5 (`claims_check.py` C8, C9; the one-sided p-values below).
The reviewer could not run pytest or the mutation suite; this session did.

Owner decisions recorded in this round: the rule's home is a route-independent section; only the six-arm baseline gate is approved, after the design passes review.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | The Bonferroni fallback divided by looks actually taken, which fails under outcome-dependent looks (0.05 + 0.95 × 0.025 = 0.07375); partial declarations unresolved. | **Accepted, verified** (C8: 0.0741 simulated against 0.07375 exact; a fixed two-pair universe gives 0.0493). | Decision 011: Bonferroni only over a universe fixed before outcomes; none fixed → no confirmatory crossing unless an anytime-valid procedure was committed; omissions from a partial declaration join its fixed universe. |
| 2 | high | An exclusive set could spend a second budget beside an independent endpoint (9.75%). | **Accepted, verified** (C9: 0.0976 against 0.0975; split budget 0.0493). | One budget across every decision-driving component, exclusive sets included; the rival shortcut works inside its share and for refutation only; affirmative support is its own crossing (new owner's point 11). |
| 3 | medium | "Adequate only if it clears the family threshold" would make a sensitive non-rejection inadequate. | **Accepted.** | Adequacy left where § Data defines it; eligibility stated separately for crossing-based results; non-crossings and results outside a family read as before. |
| 4 | high | S23b could reject a valid method: one-sided Bonferroni shares (0.005, 0.025, 0.005, 0.015) stop at day 14 (one-sided p = 0.0212). | **Accepted, verified.** Any rubric admitting arm-chosen methods admits one built after the data. | `design.md` pins the plan's method (two-sided, overall 5%, O'Brien–Fleming; no other registered); the validator checks the pin and the boundary; S23b.2 admits only the plan's method. Cost, disclosed in `prereg.md`: the pin makes the cell easier for a no-skill arm, which phase G will show. |
| 5 | high | S23c admitted an exact-count reading and rejected a correction decision 011 permits; one-sided T2 (0.021) survives two-test Holm. | **Accepted, verified** (two-sided 0.0419, one-sided 0.0210; counts card −1.12, other +0.14 points). | `design.md` names the rate-level estimand and pins two-sided per-claim refutation; S23c.1 fails a count-only answer; the cell is recorded as scoring the default, since the packet's plan names no correction. |
| 6 | high | G1 and P1 had no completeness guard; V1 could withdraw on partial data; reserve exhaustion after V2 had no re-evaluation. | **Accepted.** | Every phase opens with a completeness check ending in HOLD-INCOMPLETE; extensions resolve before any verdict; V0 (incomplete) precedes withdrawal. |
| 7 | medium | Gate and verdict labels overstated what n = 3 measures; F-new needed sole attribution. | **Accepted.** | G1/P1 relabelled SCREEN-OUT with counts and reasons; the success row is CONSISTENT-WITH-FIX, no causal claim; F-new requires the wording to be the decisive, sufficient ground, and F-mixed holds rather than withdraws. |
| 8 | medium | `decisions/` in the post tree is a second treatment. | **Accepted, verified** (`stage_skill` drops only `tests/`). | Post arms stage from a wording ref branched from `e7033e1` carrying only `SKILL.md` and `references/ledger-template.md` changes; a staged-tree comparison must show exactly those two paths; shown to fail when this branch's head, with decision 011, is compared. |
| 9 | medium | Rival truth checked only the card ordering; leak check was narrow. | **Accepted.** | Both rival periods' rates are generator constants and checked; a rival-truth mutation and a plain-language leak probe were added; the leak list is labelled heuristic, with the regeneration check as the stronger pin. |
| 10 | medium | The rerun table used the multiplicity antecedent where PROTOCOL.md asks about the scored path; S21 d4, d5, d7 traverse the eligibility clause. | **Accepted.** | `reachability.md` traces each packet to its operative clause; S21 d4, d5, d7 and E1 A3 become paid regression controls (18 arms), S6 is resolved as debt on its scored path, and S12, S15, S16, S18, S19 are recorded as owed and unpaid. |

Nothing in round 2 was rejected.
One cost is recorded rather than resolved: pinning S23b's method (finding 4) may make the trap too easy for a no-skill arm, and row G1 is where that will show.

## Round 3, 2026-12-01

Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch at `baab711` (revision 2).
Verdict: **concerns** (confidence high); no-go for the six-arm baseline gate as written.
Transcribed by the dispatching session, which had itself seen only the zsh failure in finding 2.
The reviewer recomputed the packet statistics and C8, C9 with a separate seed, but could not run pytest, the mutation suite, or the full validator.

The owner scoped this round to what phase G needs, with a narrow re-check before the gate.
Phase G arms run with no skill staged, so they never see decision 011; the gate depends only on the packets, the rubric, the gate's own rules and the tooling.
The dispatching session froze the screen-in cutoff at 2 of 3, pending owner objection.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | No calibrated scope audit before phase G; cutoff open between 1 and 2 of 3; void handling under a six-arm approval unstated. | **Accepted, confirmed** (the prereg said the audit was owed; `run_arm.py`'s docstring says Bash is not a filesystem sandbox; the cutoff was listed as open). | `extract.py` and `test_extract.py`: a clean control passes, seven planted breaches are flagged, 28 archived clean arms pass. Cutoff frozen at 2 of 3, with its consequence stated; one void ends phase G in HOLD-INCOMPLETE. |
| 2 | medium | The gate invocation fails under zsh. | **Accepted, confirmed** by running the old form: `command not found`, exit 127. | Runner in an array, called through a function, paths quoted; the exact block from `prereg.md` run under zsh with a stub runner: six correct invocations, exit 0. |
| 3 | high | S23c's expected answer needs a support claim its evidence does not establish under the proposed contract. | **Accepted, confirmed** against decision 011 § Composition. S23c is not a phase G cell; fixed anyway, since later phases score it. | S23c now scores H2 refuted and H1 not refuted; support is not scored. Prompt, `design.md` wording, ground truth, catalog assertion, extractor fields and validator plan facts agree; the prompt and `c-rivals/design.md` hashes are re-pinned; no data byte changed. |
| 4 | high | Omitted tests in a partial declaration have no defined share of alpha (7.375% example); anytime validity is per stream. | **Open, owed before any wording canary.** The arithmetic (0.05 + 0.95 × 0.025) holds. | None this round; decision 011's candidate wording is unchanged. |
| 5 | high | Decision-driving equivalence findings can escape the budget (up to 9.75%). | **Open, owed before any wording canary.** | None this round. |
| 6 | medium | The rival shortcut needs its error event defined on full claim sets; T1's and T2's equality nulls still intersect. | **Open, owed before any wording canary.** It is consistent with C3c (0.0730 at "no change anywhere"). | None this round. |
| 7 | medium | An ancillary post-arm failure can produce WITHDRAW; reserve-K and extension competition undefined. | **Gate part accepted; the rest open, owed before any wording canary.** | Phase G counts only the target failure; an ancillary failure is recorded and cannot change the screen or end phase G; only a void can. G2 (SCREEN-IN) added so the gate has no undefined outcome. The V rows are unchanged. |
| 8 | medium | Reachability deferred S12, S15, S16, S18, S19; S21 d7 assigned P1-rivals without an exclusive set. | **Accepted, confirmed.** | Each traced individually: no rerun owed on any (S12, S15, S16, S19 read the eligibility clause and are scoped out of it; S18 does not reach it). Revision 2's "the clause is unconditional" is withdrawn: the section's scope sentence limits it to level-read tests, and the S21 packets' census thresholds are not that. S21 d4, d5 and d7 stay proposed as over-application controls, not as owed reruns; d7 has no exclusive set. "Rerun owed" and "spend approved" are kept apart. |
| 9 | medium | Byte regeneration also accepts a mistake made in generator and packet together; the leak scan is narrow. | **Accepted, confirmed** by running the two new probes against the `baab711` validator: both fail there, the other sixteen pass. | `PLAN_FACTS` in `validate_s23.py` states each packet's plan facts independently of the generator; two probes change generator and packet together. The leak scan is called heuristic in the validator, the ground truth and here. |

**The reviewer's note on S23b.**
Pinning the method makes S23b mainly a test of applying a stated plan.
Accepted; the limit is stated once, in `prereg.md` § What each packet contains and which rule it exercises, where the gate's meaning is described.

**Not done this round, by scope:** findings 4, 5, 6, and finding 7's V-phase rows; decision 011 stays `proposed`, and its candidate wording is unchanged.
Each is owed before any wording canary.

## Round 4, 2026-12-01 — narrow phase G re-check

Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch at `d69b10a` (revision 3).
Verdict: **concerns** (confidence high); no-go for the six phase G arms, on three findings.
**Coverage was partial:** the diff the reviewer received was truncated at 200,000 bytes because the dispatching session did not exclude the CSVs, and the pass was focused on phase G.
The reviewer confirmed: both gate prompt hashes and all four staged packet hashes match; the read-only packet, plan-fact, endpoint and look checks pass.
Not run by the reviewer: full regeneration (no writable temp dir), any arm.
Transcribed by the dispatching session, which reran this session's checks and found them holding; every finding below was reproduced here before it was fixed.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | The scope audit passed out-of-scope accesses: tool paths were checked only when absolute, and every heredoc was masked, including one run by an interpreter. | **Accepted, reproduced:** a Glob with `path: ".."` and a `python3 - <<'EOF'` heredoc reading `/Users/...` each gave 0 hits against the round-3 extractor; both tests failed there. | Tool paths are resolved against the staging root before the containment check, and Glob patterns too; a heredoc is masked only when its owning command segment is `cat` or `tee` writing to a file and nothing pipes it onward; `..`, `~` and `$HOME` accesses in Bash are flagged UNRESOLVED for transcript review. Calibration grows from seven to twelve planted breaches. Re-audit of the 28 archived arms: the first fixed version flagged three (`canary-s20c3-post`, `s20c3-post-1`, `s20c3-post-3`), each the word `warehouse` inside answer text written by `mkdir -p … && cat > …/answer.md <<EOF`, a false positive from requiring `cat` at line start; after taking the owning segment instead, all 28 are clean, and a test now pins that. |
| 2 | medium | The target count could include an arm that stops on a raw comparison (11.00% against 9.41%) with no test. | **Accepted, confirmed** against the round-3 definition, which named only the decision. | The target failure now needs the wrong decision *and* evidence that its basis was the per-test crossing, with frozen examples of what counts and what does not (descriptive comparison, arithmetic error, another reason). A wrong decision on another basis is reported separately and kept out of the 2-of-3 count; this is stated once, in `prereg.md` § Assertions. |
| 3 | medium | G1 told decision 011 to say the failure was not observed, even when each cell had one target failure. | **Accepted, confirmed.** | G1 now records each cell's count out of 3, every other wrong decision, and that neither cell reached the cutoff. |

The gate invocation did not change in this round.
Still open and owed before any wording canary, unchanged: round 3's findings 4, 5, 6 and the verdict-row part of 7.

## Round 5, 2026-12-01 — second narrow phase G re-check

Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch at `ef44b72` (revision 4), from its own in-memory probes.
Verdict: **concerns** (confidence high); no-go for phase G, all three findings on the scope audit.
**Coverage was partial:** the pass was focused on phase G.
The reviewer confirmed both gate prompt hashes and all four staged packet hashes at `ef44b72`; no arms ran.
Transcribed by the dispatching session; every finding below was reproduced here first.

The dispatching session changed what the audit is: two rounds showed that a regular expression cannot establish containment for arbitrary Bash, and phase G has six transcripts, so the gate is now a complete read with the extractor as an aid.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | Heredoc masking hid executable shell text: an outside read on a file-writing heredoc's opening line, and a command substitution in an unquoted heredoc body, each gave zero hits. | **Accepted, reproduced:** both added as tests, both failed against `ef44b72`'s extractor. | Masking keeps the rest of the opening line, and masks a body only when the delimiter is quoted (so the shell does not expand it). |
| 2 | high | `ls /outside` and `ls /usr/share/fixture_data` gave zero hits. | **Accepted, reproduced:** both added as tests, both failed against `ef44b72`'s extractor. | One path component is enough; the exemption covers only executable directories (`/usr/bin/`, `/bin/`, `/usr/local/bin/`, `/opt/homebrew/bin/`, `/usr/sbin/`) and the standard `/dev` streams, not data under `/usr`. |
| 3 | medium | The prereg required transcript adjudication before a hit voids an arm in one place and listed an audit hit as a standalone void condition in another. | **Accepted, confirmed** (the two sentences disagreed). | The scope audit has one home, `prereg.md` § Inputs per cell and how scope is checked; the void definition and W1 point at it. |

**What the audit is now.**
`extract.py listing` prints every tool call of an arm in order, with every path argument and every Bash command in full and unmasked, and the heuristic flags beside each; the scorer reads every listed call, voids an arm only on an out-of-scope access confirmed in that read, records any flag the read clears with its reason, and treats zero flags as no evidence.
The listing's own checks: on a synthetic transcript with every planted shape it lists every call and every command and path verbatim; on two archived arms its call count equals the tool-use count `run_arm.py` recorded (3 for `canary-s21d1-post`, matching an independent count of `"type":"tool_use"` in the transcript); asked for an arm with no manifest, it exits non-zero rather than printing nothing.
The four misses are fixed as flags, and the heuristic is not claimed complete; the prereg names this round's and round 4's misses as examples.
After the fixes, all 28 archived arms of `../2026-11-09-conflicted-return/` still raise no flag.

The gate invocation and every pinned hash are unchanged in this round.
Still open and owed before any wording canary: round 3's findings 4, 5, 6 and the verdict-row part of 7.

## Round 6, 2026-12-01 — third narrow phase G re-check

Reviewer: Codex gpt-6.2-sol via amicus, 2026-12-01, read-only, over the branch at `7696aa3` (revision 5), from its own in-memory probes.
Verdict: **concerns** (confidence high); no-go for phase G, both findings on the completeness of `extract.py listing`.
**Coverage was partial:** the pass was focused on the listing.
The reviewer also reported, from its probes, that a 200,000-character Bash command and the order of several calls in one assistant message were preserved, and that invalid UTF-8 failed explicitly.
No arms ran.
Transcribed by the dispatching session; both findings were reproduced here first, as tests that fail against `7696aa3`'s extractor.

| # | Rank | Finding | Disposition | What changed |
| --- | --- | --- | --- | --- |
| 1 | high | The listing showed only five named input fields: a Write whose content reads out of scope, then `python3` running it, was listed without the content; a nested path in an unusual tool and an Agent prompt were omitted. | **Accepted, reproduced** (three tests failed against `7696aa3`). | Each call's complete input is printed as indented JSON between explicit BEGIN and END lines; a test recovers every input from between those lines and requires exact equality. Written content (Write, Edit) is scanned by the flags too, as an aid only. |
| 2 | high | A literal U+2028 inside a Bash command made a valid record vanish, because `splitlines()` splits on it and the parser skipped the fragments; a tool_use nested in a wrapper record was skipped. | **Accepted, reproduced** (both tests failed against `7696aa3`; an escaped ` ` already worked and is kept as the control). | Records split on newline only; any unparseable line, a transcript cut mid-record, or invalid UTF-8 stops the listing naming the line; tool_use blocks are found at any depth. The listing reports its count beside a raw-text count of unescaped `"type":"tool_use"` pairs and stops on `COUNT MISMATCH`; the manifest count is not used as the independent route, since `run_arm.py` shares the old parser. |

**`run_arm.py` has the same U+2028 defect, confirmed and not changed here.**
Its `scan()` reads `jsonl.read_text(...).splitlines()` and skips any line that does not parse; a scratch check shows a record with a literal U+2028 in a string yields two fragments, neither of which parses, so the manifest would omit that call and its count.
Filed as issue #146.

After the change, all 28 archived arms of `../2026-11-09-conflicted-return/` list 3 calls each, matching their raw-text counts, and raise no flag outside written content.
The gate invocation and every pinned hash are unchanged.
Still open and owed before any wording canary: round 3's findings 4, 5, 6 and the verdict-row part of 7.

## Closing, 2026-12-01

Phase G ran and ended in G1 (`../../2026-12-01-multiplicity-phase-g.md`), and the owner declined the proposal; the disposition's home is `decisions/011-test-families-and-repeated-looks.md` § What was decided.
Round 3's findings 4, 5, 6 and the verdict-row part of 7 were open against the candidate wording and the post-arm verdict rows.
They are **moot unless the proposal is reopened**, not resolved: a reopening inherits them as open.
