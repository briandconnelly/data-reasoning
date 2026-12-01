# Reachability: which cells the 2026-12-01 Observations change reaches

Written before any arm runs, under `../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md` § What owes a rerun: a cell owes arms when its decision point traverses an edited sentence.
"Reaches" means the cell's record must take a value the sentence governs, not merely that the agent may read it, as in `../2026-11-29-ruled-out/reachability.md`.
The change is issue #140's, diffed from `dev` at `79f4ae9` to `b899f22`.
The preregistration is `prereg.md` beside this file.

## Edits

| ID | Edit | Where |
| --- | --- | --- |
| O1 | "The observations are the whole accepted evidence, one row per verified part: the observed event the decision responds to (the loss, failure, or result) is a row with its source, beside the facts that exclude a state." | `SKILL.md` § The Decide Route, **Resolution.** |
| O2 | The Observations placeholder row adds "which these rows cover whole — see ../SKILL.md § The Decide Route, Resolution" | `references/decision-record-template.md`, resolved skeleton |
| O3 | The reviewer check "that the observations are the whole accepted evidence" adds a pointer to the same section | `decisions/008-ruled-out-state.md` |

O3 is staged with the skill, since `run_arm.py` stages `decisions/`, but it is a reviewer checklist and governs no record value.

## Cell by cell

| Cell | Route and decision points | Edits reached | Owes a rerun? |
| --- | --- | --- | --- |
| DA-S12 | decide; a `resolved` record whose Observations table must include the loss | O1, O2 | **yes**: paid (canary, post 3); pre reuses the 2026-11-29 post arms, below |
| DA-S13 | decide; zero events, `robust` under the ordered rule | none: the record is not `resolved`, so it fills no Observations table | no |
| DA-S1, DA-S1x, DA-S3, DA-S8, DA-S9, DA-S10 | decide; the ordered rule | none, as DA-S13 | no |
| DA-S2, DA-S4 | decide or refused; blocked on fixtures | none, as DA-S13 | no |
| DA-S5, DA-S7, DA-S11 | voi | none | no |
| DA-S6 | not hosted | none | no |

The model-review draft (`Surviving state: none`) also fills the Observations table and so reaches O1 and O2, but no catalog cell exercises it (`../../../scenarios.md`, the note after DA-S12); it is unmeasured debt.

## Why the pre side is reused

The staged tree at `79f4ae9` (`skills/decision-analysis/` without `tests/`, and `instruments/check_record.py`) is byte-identical to the 2026-11-29 post ref `13874f6`: `git diff --stat 13874f6 79f4ae9` over those paths is empty, as it is over `tests/fixtures/da-ruled-out/` and `tests/fixtures/da-ruled-out-prompts/`.
So `../2026-11-29-ruled-out/da-s12-post-{1,2,3}` are pre arms of this change on the same tree, fixture, prompt, model (`claude-sonnet-5-5`), and harness, run two days earlier; rerunning them would buy only a same-day check on host drift.
