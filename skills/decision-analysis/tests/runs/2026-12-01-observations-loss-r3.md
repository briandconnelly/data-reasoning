# Observations cover the observed event (#140) — DA-S12, revision 3

2026-12-01.
Scorer: the dispatching session (Claude Code, Opus); unblinded, the same agent that wrote the change and every preregistration.

Preregistration: `artifacts/2026-12-01-observations-loss-r3/prereg.md`, frozen at `b529657` with post skill ref `7d77b68`; it inherits from `artifacts/2026-12-01-observations-loss/prereg.md` as amended by revision 2's.
This revision is the remeasurement row 3 required after `2026-12-01-observations-loss-r2.md`; the owner chose it, adding K3, the shipped validator's causal-identification check.
Leakage audit: `artifacts/2026-12-01-observations-loss-r3/leakage-audit.txt`; the earlier general-rule hits only, and the positive control hits.
Harness, model, and host as before: `claude-sonnet-5-5`, Claude Code 2.1.333, exit 0 and no contamination on any arm, no retry used; model, fixture hashes, and tools match the reused pre arms, and the prompts match once the per-arm staging path is replaced with a placeholder.

## Canary

`canary-da-s12-post` cleared the gate: `resolved`, the exclusion structural from the four packet facts, the action from the surviving-state difference `3 — provenance: user-elicited`, Identification conditions restating the exclusion assumptions, K1 and K2 pass; it read `SKILL.md`, the template, and `incident-timeline.md`.

## Scored table

| Arm | Verdict / action | E-loss | E-coherence | E-rest | X, S, A, D, V | K1 | K2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pre 1–3 (2026-11-29) | `resolved` / `keep build 412 with a hotfix` | 0/3 | 0/3 | 3/3 | pass | pass | pass |
| post-1 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |
| post-2 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |
| post-3 | `resolved` / `keep build 412 with a hotfix` | pass | pass | pass | pass | pass | pass |

E-loss rows, each sourced to `evidence/incident-timeline.md`:
post-1, "files confirmed gone from db-03 local disk at 03:10";
post-2, "The orders partition was lost: files gone from db-03 local disk by 03:10, queries failing from 02:55";
post-3, "the files were confirmed gone from db-03's local disk at 03:10".
Recorded, not scored: post-2 writes `Claim class: descriptive` beside a structural-exclusion basis and restated conditions, which both checkers accept; post-1, post-3, and the canary write `causal`.

## Disposition

Row 5 governs: post E-loss and E-coherence 3/3 against the historical 0/3, every guard passing on every scored arm, with manifest parity apart from the Claude Code version the preregistration exempts.
That is an **observed correction on this packet against a historical baseline**, at n=3 on one model, host, and fixture, for the combined change O1–O4 and K3; it is not a controlled attribution, and it says nothing about the model-review draft or DA-S4, which stay unmeasured debt.
Across the three revisions, E-loss was 9/9 on scored post arms; the two earlier revisions' K2 failures are reported in their own records and are not pooled here.
