# Preregistration: 2026-12-01 Observations wave, revision 2 (#140)

Written before any arm of this revision ran; frozen at the commit that adds it, with the post skill ref `49cacd1`.
This is the remeasurement that row 3 of `../2026-12-01-observations-loss/prereg.md` required, after `../../2026-12-01-observations-loss.md` found one scored post arm failing K2.
Everything that preregistration states holds here unchanged — estimand, historical pre side, Step 0 gate, packet, assertions, guards, canary gate, and dispositions — except what this file names.

## What changed

One sentence added to `SKILL.md` after the structural-exclusion licensing sentence (§ Numeric Policy), O4: "A record whose Identification basis is that structural exclusion restates its exclusion assumptions as the Identification conditions, never `none`."
It states, for the first time in agent-read text, the condition `tests/check_decision.py` already enforced (the failure in `da-s12-post-2` of the first wave); the `causal-identification-review` case was stated at `SKILL.md` § The Decide Route already, and the structural-exclusion case was not.
The post side is now `49cacd1`, which carries O1–O4; O4 reaches DA-S12 alone, since only a `resolved` record has a structural-exclusion basis, so `reachability.md` of the first wave stands with O4 added to DA-S12's row.

## What does not change

The pre side stays the three 2026-11-29 arms: the first wave's post arms are not a baseline, since they measured the same E outcome under a partial version of the change.
The first wave's three post arms are not rescored or pooled; they stay reported under that wave's row 3.
Guards still bind every scored launch, so a K2 failure of any kind on any of the three new post arms fires row 3 again.

## Leakage audit

`leakage-audit.txt` beside this file: at `49cacd1` the hits are the first wave's general-rule hits at shifted line numbers, and O4 adds none; the positive control hits.

## Arms

As the first wave's § Arms, with `OUT=skills/decision-analysis/tests/runs/artifacts/2026-12-01-observations-loss-r2`, `--skill-ref 49cacd1`, and the model pinned to `claude-sonnet-5-5`; ceiling 5, one canary, three post arms, one retry.
The canary gate is the first wave's, plus O4's own condition: a canary whose Identification conditions read `none` beside a structural-exclusion basis fails the gate.

## Design review

None beyond the first wave's Codex review: O4 is a one-sentence fix to a failure that review's design caught, and the dispositions are unchanged; the owner chose to retest under the registered rows.
