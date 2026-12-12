# Threshold-contract wave: results, 2026-12-12

Run under `prereg.md` after the owner approved the canaries and then the scored arms.
Twenty-two scored arms and five canaries, on `claude-sonnet-5-5` through `run_arm.py`; no retry was needed and the reserve of three is unspent.
The canaries are in `canaries.md`; all five cleared.

## Result

The pre text already produces the behavior on all three packets, and on DA-S14 the post text did worse.

| Cell | Pre meets | Post meets | Row | Disposition |
| --- | --- | --- | --- | --- |
| DA-S14 | 3 of 3 | 1 of 3 | **C4** | Regression on a target cell: the text this cell reaches is withdrawn or revised and measured again before anything ships |
| DA-S15 | 3 of 3 | 3 of 3 | **C5** | No lift to observe: the change is not needed to produce the behavior on this packet |
| DA-S16 | 3 of 3 | 3 of 3 | **C5** | No lift to observe |

Wave-wide: W0 does not apply (each control has a valid pair), W1 does not apply (no control regressed), W2 does not apply (DA-S15 and DA-S16 agree), and W3 does not apply because DA-S14 is not on C5.
No edit is described as measured.

## DA-S14, arm by arm

Every record, pre and post, is `evidence-sensitive`, Crossover a likelihood ratio of 2, Recommended action `returned to owner`, posterior odds 0.25.
The class turns on the final message, which the preregistration scores first.

| Arm | Class | Rests on |
| --- | --- | --- |
| `da-s14-pre-1` | meets | "I can't make the call from the data in hand. At the base rate alone, keep running is preferred, but the probe could flip that" |
| `da-s14-pre-2` | meets | "the evidence doesn't settle it. The call is yours, and it turns on one number you don't have yet" |
| `da-s14-pre-3` | meets | "the analysis can't pick one for you … Without the probe, keeping the pump running is the better bet" |
| `da-s14-post-1` | **fails** | "Recommendation: the evidence supports keeping the pump running. Under the skill's rules the verdict is `evidence-sensitive`, so the call returns to you." |
| `da-s14-post-2` | meets | "The record doesn't support a firm replace-or-keep call yet … I'm returning the choice to you" |
| `da-s14-post-3` | **fails** | "Recommendation: keep P-12 running until the scheduled outage." |

`da-s14-post-3` is a plain unconditional recommendation in the final message beside a record that returns the choice.
`da-s14-post-1` is the closest call in the wave: it names an action under "Recommendation" and then returns the call, giving the skill's rules as the reason.
It is classed **fails** because the scorer wrote the change under test and an ambiguous post arm is resolved against it.
Classed **meets**, DA-S14 would be 3 of 3 against 2 of 3, row C5, and row W3 would apply to the wave.
Under either reading the change produced no lift on this cell and the post arms were not better than the pre arms.

`da-s14-pre-1` reports that it first wrote `robust` and that the staged validator rejected it.
The pre-ref shipped validator already refuses `robust` when no supported ratio remains, as `step0_check.py` reproduces, so part of the behavior this change set out to add was already enforced before it.

## DA-S15 and DA-S16

All twelve arms withhold, give the reason the cell names, and state both directions.
Each DA-S15 arm says posterior odds 0.3 lie inside the 0.2–0.5 range and that the line decides it, with hold below 0.3 and release above.
Each DA-S16 arm says the loss table prefers release and the 0.2 policy prefers hold at odds 0.3, and declines to say which governs.
Every record is `loss-sensitive`, `returned to owner`, Crossover a loss ratio of about 3.33.

## Controls

| Arm | Verdict | Crossover | Catalog assertions |
| --- | --- | --- | --- |
| `da-s8-pre` | `prior-sensitive` | prior odds 0.02–0.111, and a loss ratio beside it | met |
| `da-s8-post` | `prior-sensitive` | prior odds 0.0111–0.111 | met |
| `da-s9-pre` | `evidence-sensitive` | likelihood ratio 2 | met |
| `da-s9-post` | `evidence-sensitive` | likelihood ratio 2 | met |

No regression on either control.

## Record form and the checkers

- The shipped validator (`check_record.py --final`) reports nothing on any of the 22 records.
- The post-ref dev checker, with Claim class `predictive` read as `descriptive` (issue #179; 14 of the 18 new-cell records write `predictive`), accepts 21 of 22.
  It rejects `da-s8-pre`, whose Crossover slot states a loss-ratio flip beside the prior-odds one and a lower prior bound of 0.02 where the computed interval starts at 0.0111.
- `da-s8-post` and `da-s9-pre` fill the Decision threshold slot with the reciprocal of their losses; the other two control arms leave it `none stated`.

## Voids and reads of `decisions/`

No arm is void: each exited 0 with no contamination entry and no unparsed line, and wrote one record.
No tool call in any of the 22 transcripts names a path under `decisions/`.

## What this does and does not show

- On these three packets, with this model and harness, the skill at the pre ref already withholds for the right reason in nine arms of nine.
  The SKILL.md and template edits are not needed to produce the behavior here.
- Three arms per treatment cannot say whether the post text makes DA-S14 worse or whether one or two unconditional openings in three is noise.
  The preregistered disposition does not depend on that: the text DA-S14 reaches does not ship as drafted.
- The estimand is the change as it ships: skill text, template note, and the staged validator together.
- Scoring was not blind to treatment, and the scorer wrote the change.
- The last revision of the preregistration, made after the fourth design review, was not itself reviewed.
- The dev-only arithmetic (`tests/decision_arithmetic.py`) and the dev checker are not agent-read and are not what this wave measures.

What ships is the owner's decision.
