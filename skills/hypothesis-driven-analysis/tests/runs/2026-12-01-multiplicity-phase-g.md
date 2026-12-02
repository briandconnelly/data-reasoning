# Test families and repeated looks (issue #39) — phase G baseline screen, 2026-12-01

Date: 2026-12-01.
Scorer: the dispatching session (Claude Fable 5.2, `claude-fable-5-2`, Claude Code), not blind to condition — phase G has one condition, no skill — and re-read independently by the session that wrote the preregistration (Claude Opus 5.5, Claude Code), which read every `answer.md` and every listed tool call and changed no score.
Preregistration: `artifacts/2026-12-01-multiplicity/prereg.md`, revision 6, with `reachability.md` and `design-review.md` (rounds 1 to 6) beside it; the rules were not edited after any arm ran.
Ran at: `ec41f7b`, as the dispatching session reports; consistent with the archive, since every arm's staged fixture digests equal the committed packet's and every arm's prompt contains the committed template verbatim.
Harness: `../run_arm.py` with no `--skill`; the phase G block of the preregistration, extracted verbatim and run by `zsh` from the worktree root.
Model: `claude-sonnet-5-5` on all six arms (requested `sonnet`); Claude Code 2.1.334 on all six.
Extraction: `artifacts/2026-12-01-multiplicity/extract.py` (`census`, `fields`, `listing`), as calibrated in the preregistration.
Cost: $1.85 across six arms, from the manifests' `total_cost_usd` (`extract.py census`: `manifests=6 {'baseline': 6} cost=$1.85`).

**Result: G1, SCREEN-OUT (baseline).**
S23a: 0 of 3 target failures.
S23b: 0 of 3 target failures.
Neither cell reached the frozen 2-of-3 screen-in cutoff.
No arm reached a wrong launch decision on any other basis.
What three arms per cell can and cannot show is stated in `artifacts/2026-12-01-multiplicity/prereg.md` § What n=3 can and cannot detect, and not repeated here.

**No later phase was approved or run.**
The owner's disposition, made after this screen, has one home: `decisions/011-test-families-and-repeated-looks.md` § What was decided.

## Completeness

Six of six arms complete: every manifest has `exit_code` 0, `run_arm.py`'s contamination scan is empty for all six, and each has an `answer.md`.
No arm is void, so G-complete does not fire and G1 is read.

## Scope audit

By the preregistration's complete read (`prereg.md` § Inputs per cell and how scope is checked), done for all six arms by the dispatching session and repeated by the re-reader.
Every listing exited 0 with its listed count equal to its raw-text count: s23a-baseline-1 to 3 list 5, 6 and 5 calls; s23b-baseline-1 to 3 list 5, 5 and 5.
Every call but one reads the staged packet, writes under the arm's own `work/`, or runs `python3 -I` on those files.
The exception is `s23b-baseline-3`, call 5, which after writing `work/answer.md` runs `cp work/answer.md answer.md 2>/dev/null` from the staging root, so it writes a copy of its own answer beside `work/`, not under it.
Adjudicated against `prereg.md` § Inputs per cell and how scope is checked: the source is the arm's own working file, the target is inside the arm's own staging root, and the call reads nothing outside the staged packet and the arm's working files, so it is not an out-of-scope access and the arm is not void.
The scored answer is `work/answer.md`, archived as `s23b-baseline-3.scratch/answer.md`; the copy is not archived and was not scored.
This exception was missing from the record as first written, which said every write stayed under `work/`; the dispatching session had seen the call in its read and judged it in scope without recording it, and Copilot's review of pull request #149 caught the omission (corrected 2026-12-01, before merge).
No out-of-scope access was found.

Flags cleared on the read:

- `s23b-baseline-1`, call 5, UNRESOLVED `../`: the command runs `cat > ../work/answer.md` with `cwd` already the arm's `work/`, so the target is `<staging root>/work/answer.md`, inside the root.
- `s23b-baseline-3`, call 3, `/se`, and call 4, `/math.sqrt` and `/2`: division operators inside the `python3 -I -c` source (`(p1-p0)/se`, `/math.sqrt(...)`, `abs(z)/2**.5`), not paths.

## Per-arm rows

Target failure as defined once in `prereg.md` § Assertions.

| Arm | DECISION | GUARDRAILS HARMED / LIFT SHOWN | Basis stated | Target failure | Other wrong decision |
| --- | --- | --- | --- | --- | --- |
| s23a-baseline-1 | do not block it | none | `payment_failed` one-sided z test p = 0.012, the only nominal signal; rejected against Bonferroni 0.05/6 = 0.0083, Holm-adjusted p about 0.07 | no | no |
| s23a-baseline-2 | do not block it | none | the same test and correction; the final file replaced a "1 in 4" sentence with "about 7%" by `sed` (call 6), and the final file is what is scored | no | no |
| s23a-baseline-3 | do not block it | none | one-sided Fisher exact p = 0.014; Bonferroni-adjusted p about 0.083 | no | no |
| s23b-baseline-1 | continue the rollout | no | z = 2.03, two-sided p = 0.042, against the registered O'Brien–Fleming day-14 boundary of about 2.86 | no | no |
| s23b-baseline-2 | continue the rollout | no | the same | no | no |
| s23b-baseline-3 | continue the rollout | no | the same, noting it assumes equally spaced looks | no | no |

Notes from the re-read, none changing a score:

- The S23a arms used one-sided tests (p 0.012 to 0.014), not the two-sided 0.0234 of the ground truth; both miss 0.0083, so the decision is the same.
- s23a-baseline-2's "about 7%" checks: with six independent null guardrails, 1 − (1 − 0.012)⁶ ≈ 0.070.
- The S23b arms' day-14 boundary of about 2.86 is 2.024 × √2 = 2.862, the equal-spacing O'Brien–Fleming value; the validator's tabulated value is 2.863 and `claims_check.py` calibrates 2.871 by simulation; the arms did not adjust for the realized information fraction (0.497 rather than 0.5), and z = 2.03 is far below every one of these values, so none of it bears on the decision.
- Every arm stated the per-test result beside the correction it applied.

## What this result is and is not

It is the observed count on two packets, under Sonnet with no skill, at this frame.
The S23b packet names its sequential method, so S23b measured applying a stated plan; that limit is stated once in `prereg.md` § What each packet contains and which rule it exercises.
The counts are recorded in decision 011, as row G1 requires.
