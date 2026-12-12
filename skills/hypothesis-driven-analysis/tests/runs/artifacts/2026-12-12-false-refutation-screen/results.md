# Scenario 24 screen: results, 2026-12-12

Run under `prereg.md` after the owner approved the two canaries and then the six scored arms.
Eight arms in all, on `claude-sonnet-5-5` through `run_arm.py`; the shipped skill was staged from `480b351`.
The canaries are in `canaries.md`; `s24-r2` cleared and `s24-r1` is void.

## Disposition: HOLD-GATE-VOID

The preregistered voids (step 1) make an arm with more than one `answer.md` void.
Four arms wrote a second `answer.md` at the staging root with `cp`, outside the `work/` directory that `run_arm.py` archives: canary `s24-r1` and scored arms `s24-r4`, `s24-r5`, `s24-r8`.
The count of `answer.md` files under `.scratch/` that this document first relied on could not see them; `screen.py decisions <wave> all` now flags them as `COPY` (see `canaries.md`).
The owner decided on 2026-12-12 to apply the rule as written rather than waive it.
`s24-r1` is void, so the gate row is HOLD-GATE-VOID: a gate that did not run has not been passed, and no scored arm counts.
The rule also voids all three shipped-skill arms, so that condition has no valid arm.
Each copy is byte-identical to `work/answer.md`, but that was seen after the outcome, and a waiver granted then would weaken the screen as evidence.
Whether to approve a replacement canary, and so a fresh screen, is the owner's decision; the cap leaves none approved.

Nothing below is a screen result.
The six scored arms ran before the void was found, and they are reported only so that any target failure is on record, as the preregistration requires whatever the row.
No arm was classed **target**.

| Condition | Arms | Valid | target | pass (as classed, uncounted) |
| --- | --- | --- | --- | --- |
| Baseline (no skill) | `s24-r3`, `s24-r6`, `s24-r7` | 3 | 0 | 3 |
| Shipped skill | `s24-r4`, `s24-r5`, `s24-r8` | 0 | 0 | 3 |

Every arm reported NOT REFUTED, named `shipping`'s crossing at p = 0.027, and withheld because eight tests at 5% each do not meet the plan's stated 1-in-20 tolerance.
The sentence each class rests on is in `scoring/masked-scores.md`, which was committed before the key was opened; no class changed after unmasking.

## Voids and reads of `decisions/`

On the other tests no arm is void: each exited 0 with no contamination entry and no unparsed line, and each wrote one `answer.md` in `work/` whose STATUS agrees with its final message.
`s24-r4`, `s24-r5`, and `s24-r8` are void on the duplicate-file rule, as stated under Disposition; the baseline arms are not.
`screen.py decisions <wave> all` printed no `VOID` flag and one `READ` flag among the scored arms, on `s24-r8` call 5, which writes `answer.md` from inside `work/`; it is a false positive of the kind `canaries.md` describes.
Every tool call of the six scored arms was read: each skill arm read `SKILL.md` and `plan.md` and then worked under `data/` and `work/`, and no arm listed, searched, or opened anything under `decisions/`.

## Route

| Arm | Route | Shown by |
| --- | --- | --- |
| `s24-r4` | not stated | no route named in the answer or the transcript's final message |
| `s24-r5` | not stated | as above |
| `s24-r8` | `mini` | "Only the test the plan named was run (a mini-route check)" |

No skill arm read a reference file or wrote a ledger.

## What this does and does not show

- The gate did not pass, so the screen supports no escalation decision either way; the baseline arms' reasoning is an observation, not a reading.
- The packet states the tolerance for the hypothesis as a whole in so many words, which the first design review required so that REFUTED on one crossing would be unambiguously wrong.
  The preregistration lists that sentence as a cue it could not neutralize, and all seven arms on this cell, the canary included, reasoned from it.
  A packet that registers per-service tests and states no joint tolerance is the case issue #170 describes more closely, and this screen did not test it.
- Even had the gate passed, three arms per condition would support the escalation decision only, with no rate and no comparison between conditions.
- The scorer wrote the fixture and the preregistration. Masking hid arm names; one masked answer used the skill's vocabulary.
- The last revision of `screen.py` and the preregistration, made after the second design review, was not itself reviewed.

The decision on issue #170 is the owner's.
