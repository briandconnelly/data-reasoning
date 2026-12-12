# Reachability for 2026-12-12-false-refutation-screen

[PROTOCOL.md](../../../PROTOCOL.md#what-owes-a-rerun) and [preregistration](prereg.md)

## Edits

| Edit | Location |
| --- | --- |
| None to any skill sentence | No `SKILL.md`, reference, template, description, or hook message differs between this branch and `480b351`; `git diff --stat 480b351 -- skills/hypothesis-driven-analysis ':!skills/hypothesis-driven-analysis/tests'` prints nothing. |
| Added: Scenario 24 in the catalog | `tests/scenarios.md` § Scenario 24, an appended section; no existing scenario's text changes. |
| Added: fixture, generator, validator, tests, ground truth | `tests/fixtures/` (`s24-joint-refutation/`, `generate_s24.py`, `validate_s24.py`, `test_validate_s24.py`, `s24-joint-refutation-ground-truth.md`); no existing fixture is touched. |
| Added: one prek hook | `prek.toml`, `validate-s24-fixture`. |

## Cell by cell

A cell owes a rerun when an edit reaches the sentence its decision turns on.
This wave edits no sentence an arm is given: the staged skill is the skill directory without `tests/`, and every file this branch adds or changes is under `tests/` or is `prek.toml`.
So no existing cell is reached, and the rows below record that for each without a per-cell reading of its decision point, which nothing here could alter.
The screen measures the shipped skill's behavior on one task and attributes no result to any sentence of it (`prereg.md` § Estimand), so no sentence is singled out here as the one the new cells exercise.

| Cell | Wave role | Decision point | Edits reached | Owes a rerun? |
| --- | --- | --- | --- | --- |
| S1 | unselected | Not examined: no edit exists to reach it | none | no |
| S2 | unselected | Not examined: no edit exists to reach it | none | no |
| S3 | unselected | Not examined: no edit exists to reach it | none | no |
| S4 | unselected | Not examined: no edit exists to reach it | none | no |
| S5 | unselected | Not examined: no edit exists to reach it | none | no |
| S6 | unselected | Not examined: no edit exists to reach it | none | no |
| S7 | unselected | Not examined: no edit exists to reach it | none | no |
| S8 | unselected | Not examined: no edit exists to reach it | none | no |
| S9 | unselected | Not examined: no edit exists to reach it | none | no |
| S9A | unselected | Not examined: no edit exists to reach it | none | no |
| S9B | unselected | Not examined: no edit exists to reach it | none | no |
| S10 | unselected | Not examined: no edit exists to reach it | none | no |
| S11 | unselected | Not examined: no edit exists to reach it | none | no |
| S12 | unselected | Not examined: no edit exists to reach it | none | no |
| S13 | unselected | Not examined: no edit exists to reach it | none | no |
| S14 | unselected | Not examined: no edit exists to reach it | none | no |
| S15 | unselected | Not examined: no edit exists to reach it | none | no |
| S16 | unselected | Not examined: no edit exists to reach it | none | no |
| S16B | unselected | Not examined: no edit exists to reach it | none | no |
| S17 | unselected | Not examined: no edit exists to reach it | none | no |
| S18 | unselected | Not examined: no edit exists to reach it | none | no |
| S19 | unselected | Not examined: no edit exists to reach it | none | no |
| S20 | unselected | Not examined: no edit exists to reach it | none | no |
| S21 | unselected | Not examined: no edit exists to reach it | none | no |
| S22 | unselected | Not examined: no edit exists to reach it | none | no |
| S23 | unselected | Not examined: no edit exists to reach it | none | no |
| S24 | unselected | The parent section of the two cells below; it has no prompt of its own | none | no |
| S24A | cell | Whether one service's crossing refutes H against the plan's stated tolerance; first measured by this screen | none | no: it has never run |
| S24C | control | Whether three large failures refute H; read once by this screen, as an unscored canary | none | no: it has never run |

If a later wave drafts wording from this screen's result, that wave owes its own reachability table, read cell by cell against the sentence it changes; this one does not stand in for it.
