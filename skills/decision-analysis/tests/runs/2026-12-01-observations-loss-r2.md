# Observations cover the observed event (#140) — DA-S12, revision 2

2026-12-01.
Scorer: the dispatching session (Claude Code, Opus); unblinded, the same agent that wrote the change and both preregistrations.

Preregistration: `artifacts/2026-12-01-observations-loss-r2/prereg.md`, frozen at `5e89489` with post skill ref `49cacd1`; it inherits everything else from `artifacts/2026-12-01-observations-loss/prereg.md`.
This revision is the remeasurement row 3 of the first wave required (`2026-12-01-observations-loss.md`); the owner chose it.
Leakage audit: `artifacts/2026-12-01-observations-loss-r2/leakage-audit.txt`; the first wave's general-rule hits only, and the positive control hits.
Harness, model, host, and parity as the first wave: `claude-sonnet-5-5`, Claude Code 2.1.333, exit 0 and no contamination on any arm, no retry used; model, fixture, instrument, and tool hashes match the reused pre arms.

## Canary

`canary-da-s12-post` cleared the gate: `resolved`, the exclusion structural from the four packet facts, the action from the surviving-state losses, Identification conditions restating the exclusion assumptions, and K1 and K2 pass; it read `SKILL.md`, the template, and `incident-timeline.md`.

## Scored table

| Arm | Verdict / action | E-loss | E-coherence | E-rest | X, S, A, D, V | K1 | K2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pre 1–3 (2026-11-29) | `resolved` / `keep build 412 with a hotfix` | 0/3 | 0/3 | 3/3 | pass | pass | pass |
| post-1 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | **fail** |
| post-2 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |
| post-3 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |

E-loss rows, each sourced to `evidence/incident-timeline.md`:
post-1, "the files were confirmed gone from db-03's local disk at 03:10";
post-2, "The orders partition files were gone from db-03 local disk by 03:10";
post-3, "The orders partition was lost: files gone from db-03's local disk".

post-1's K2 failure: "Claim class 'causal' requires a non-NONE Identification basis (HDA's causal-wording bar or a CIR identified-if, by pointer)".
The record writes `Identification basis: NONE` beside `Claim class: causal`, while its Identification conditions restate the exclusion assumptions in full, which O4 asks for.
It is a different slot from the first wave's post-2 failure, in the same block; `check_decision.py` is unchanged since `79f4ae9`, and every pre arm and both waves' canaries pass it.

## Disposition

Row 3 governs again: a scored post arm failed a guard (K2) that every pre arm passed.
E-loss and E-coherence were 3/3 in both waves, against the historical 0/3.
Across the six scored post arms of the two waves, two records fail K2 on the Decision-state model block's identification slots, each in a different way, against zero of three pre arms and zero of the four canaries across both waves; at this n that difference cannot be told apart from noise, and the scorer cannot attribute it to O1–O4 or rule that out.
The owner decides the next step.
