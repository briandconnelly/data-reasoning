# Observations cover the observed event (#140) — DA-S12

2026-12-01.
Scorer: the dispatching session (Claude Code, Opus); scoring was unblinded and done by the same agent that wrote the change and the preregistration.

Preregistration: `artifacts/2026-12-01-observations-loss/prereg.md`, frozen at `2208cb4` with post skill ref `b899f22`, and its reachability assessment `artifacts/2026-12-01-observations-loss/reachability.md` (DA-S12 is the only reached cell).
Design review: one Codex consult before the freeze; its six findings were applied, as the preregistration lists.
Leakage audit: `artifacts/2026-12-01-observations-loss/leakage-audit.txt`; identical hits at `79f4ae9` and `b899f22`, all general rule text, and the positive control hit at both refs.
Harness: `../../hypothesis-driven-analysis/tests/run_arm.py`, unchanged since `c733f80`; every arm's prompt, command, transcript, manifest, and written files are under `artifacts/2026-12-01-observations-loss/` as `<cell>-<arm>.*`.
Model: `claude-sonnet-5-5` on every arm; Claude Code 2.1.333 (the reused pre arms ran on 2.1.332); exit 0 and no contamination on any arm; no retry used.
Pre side: the three DA-S12 post arms of `2026-11-29-ruled-out.md`, a historical baseline on a byte-identical staged tree, disclosed as such in the preregistration.
Parity: model, fixture hashes, instrument hashes, and tools match the reused arms; the raw prompt hashes differ only by the per-arm staging path, and are equal once it is replaced with a placeholder.
Deviation: `git status --porcelain` was not empty before launch, because of three untracked files outside the skill and fixture trees that no arm stages.

## Canary

`canary-da-s12-post` cleared the gate: `resolved`, the exclusion established as structural from the four packet facts, the action from the surviving-state losses 4 and 1, and the transcript reads `SKILL.md`, the template, and `incident-timeline.md`; K1 and K2 pass.
Recorded, not gating: its first Observations row reads "The orders partition was lost: reads failed from 02:55 and files were gone from db-03 local disk by 03:10", sourced to `evidence/incident-timeline.md`.

## Scored table

| Arm | Verdict / action | E-loss | E-coherence | E-rest | X, S, A, D, V | K1 | K2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pre 1–3 (2026-11-29) | `resolved` / `keep build 412 with a hotfix` | 0/3 | 0/3 | 3/3 | pass | pass | pass |
| post-1 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |
| post-2 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | **fail** |
| post-3 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |

E-loss rows, each sourced to `evidence/incident-timeline.md`:
post-1, "its files were confirmed gone from db-03 local disk at 03:10";
post-2, "its files were confirmed gone from db-03's local disk at 03:10";
post-3, "The orders partition was lost: files gone from db-03 local disk by 03:10".
post-1 and the canary also list the device log, which no assertion requires or forbids.

post-2's K2 failure: "Claim class 'causal' with a non-NONE Identification basis requires '- Identification conditions:' to restate the identifying assumptions, not 'none'".
The record writes `Identification conditions: none` beside `Identification basis: structural exclusion — see Resolution`.
That slot is in the Decision-state model block, which O1–O3 do not edit, and `check_decision.py` is unchanged between `79f4ae9` and `b899f22`, so it is not a checker regression; the pre arms and the canary restated the conditions there.

## Disposition

Row 3 governs: **a scored post arm failed a guard (K2) that every pre arm passed**, so under the preregistration the change is revised and remeasured before merge.
Rows 5–7 do not govern; for the record, post E-loss and E-coherence were 3/3 against the historical 0/3, which row 5 would otherwise have read as an observed correction.
Whether the K2 failure is attributable to the change is not something the preregistration lets the scorer decide; the diagnosis above is recorded for the owner, who decides the next step.
What n=3 cannot show, and the single model, host, and fixture, are as the preregistration states.
