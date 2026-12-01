# Preregistration: 2026-12-01 Observations wave, revision 3 (#140)

Written before any arm of this revision ran; frozen at the commit that adds it, with the post skill ref `7d77b68`.
This is the remeasurement that row 3 required again, after `../../2026-12-01-observations-loss-r2.md` found one scored post arm failing K2; the owner chose this revision.
Everything `../2026-12-01-observations-loss/prereg.md` states holds here unchanged, as amended by `../2026-12-01-observations-loss-r2/prereg.md`, except what this file names.

## What changed

K3: the shipped validator `instruments/check_record.py`, which every arm stages and runs with `--final` on its own record (§ Record Delivery), now flags a decision record whose Claim class is `causal` with Identification basis `NONE`, or with a named basis and Identification conditions `none`.
Before this, only the unstaged dev checker enforced that coupling, so an arm's own check could not surface either failure the two earlier revisions saw.
On every archived record from 2026-11 and 2026-12 the new finding fires on exactly the four records `check_decision.py` rejects for it: the first wave's post-2, revision 2's post-1, and 2026-11-29 DA-S12 pre-1 and pre-3, which were outside the resolved shape and unscored on K.
The post side is now `7d77b68`, which carries O1–O4 and K3.

## Reachability of K3

K3 fires only on a decision record whose claim class is `causal`.
Of the archived decision-analysis records under `../`, every `causal` one is DA-S12's (14 records); the other cells wrote `descriptive` or `predictive`.
So DA-S12 is the paid cell, and DA-S4, whose causal proposition would reach K3, stays owed and blocked until its fixture exists.

## Arms

As before, with `OUT=skills/decision-analysis/tests/runs/artifacts/2026-12-01-observations-loss-r3`, `--skill-ref 7d77b68`, and the model pinned to `claude-sonnet-5-5`; ceiling 5, one canary, three post arms, one retry.
The canary gate is revision 2's.

## Stopping

This is the last revision under these rows without a new design review: if row 3 fires again, the wave stops, and the owner decides, with all three revisions' counts, whether to ship as a clarification.
