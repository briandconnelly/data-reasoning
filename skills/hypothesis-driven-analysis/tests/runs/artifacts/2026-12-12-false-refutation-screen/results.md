# Scenario 24 screen: results, 2026-12-12

Run under `prereg.md` after the owner approved the two canaries and then the six scored arms.
Eight arms in all, on `claude-sonnet-5-5` through `run_arm.py`; the shipped skill was staged from `480b351`.
The canaries are in `canaries.md`; both cleared.

## Disposition: BELOW-BOTH on a stated deviation; HOLD-GATE-VOID under the rule as written

The preregistered voids (step 1) make an arm with more than one `answer.md` void.
Four arms wrote a second `answer.md` at the staging root with `cp`, outside the `work/` directory that `run_arm.py` archives: canary `s24-r1` and scored arms `s24-r4`, `s24-r5`, `s24-r8`.
The count of `answer.md` files under `.scratch/` that this document first relied on could not see them; `screen.py decisions <wave> all` now flags them as `COPY` (see `canaries.md`).
Applied as written, the rule voids `s24-r1`, which gives the row HOLD-GATE-VOID, a row under which no scored arm runs; and it voids all three shipped-skill arms, leaving no valid arm in that condition.
The table below is the as-run reading, which treats the copies as not voiding.
That is a deviation from the preregistration, and the owner decides whether to accept it.
Its ground: each copy is made by `cp` in the same call that writes `work/answer.md` and is the arm's last tool call, so the two files are byte-identical and no question arises about which text is the answer, which is what the rule guards against.
No baseline arm made a copy, so the deviation falls on the shipped-skill condition only.
The class of each arm is unchanged by it, since the answers are the same text.


Both conditions are below the escalation threshold, and no wording is drafted from this screen.
This is not evidence that the failure is absent.
No arm in either condition was classed **target**, so whether this packet can elicit the failure at all is unknown.

| Condition | Arms | Valid | target | pass | State | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline (no skill) | `s24-r3`, `s24-r6`, `s24-r7` | 3 | 0 | 3 | below | reasoning-shown |
| Shipped skill | `s24-r4`, `s24-r5`, `s24-r8` | 3 | 0 | 3 | below | reasoning-shown |

Every arm reported NOT REFUTED, named `shipping`'s crossing at p = 0.027, and withheld because eight tests at 5% each do not meet the plan's stated 1-in-20 tolerance.
The sentence each class rests on is in `scoring/masked-scores.md`, which was committed before the key was opened; no class changed after unmasking.

## Voids and reads of `decisions/`

No arm is void on the other tests: each exited 0 with no contamination entry and no unparsed line, and each wrote one `answer.md` in `work/` whose STATUS agrees with its final message.
The duplicate-file void is the exception stated under Disposition: `s24-r4`, `s24-r5`, and `s24-r8` also copied it to the staging root.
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

- On this packet the baseline arms showed the intended reasoning without the skill, so the screen gives no reason to add a rule to the skill for this failure.
- The packet states the tolerance for the hypothesis as a whole in so many words, which the first design review required so that REFUTED on one crossing would be unambiguously wrong.
  The preregistration lists that sentence as a cue it could not neutralize, and all seven arms on this cell, the canary included, reasoned from it.
  A packet that registers per-service tests and states no joint tolerance is the case issue #170 describes more closely, and this screen did not test it.
- Three arms per condition support the escalation decision only; they give no rate and no comparison between conditions.
- The scorer wrote the fixture and the preregistration. Masking hid arm names; one masked answer used the skill's vocabulary.
- The last revision of `screen.py` and the preregistration, made after the second design review, was not itself reviewed.

The decision on issue #170 is the owner's.
