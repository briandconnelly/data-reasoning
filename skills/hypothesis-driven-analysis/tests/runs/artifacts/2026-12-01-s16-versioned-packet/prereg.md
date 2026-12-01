# Preregistration DRAFT: S16b, the conflicted-return rule in a free investigation (issue #89)

**DRAFT. Revision 1 answers the design review in `design-review.md`, and that review has not re-read it. No arm has run under it. Nothing here authorizes spend: the owner approves or declines the arm table below.**
Written 2026-12-01 by Claude Opus 5.5 (Claude Code), the session that built the packet, unblinded.
Scorer: not yet assigned; the wave record names one on its `Scorer:` line.

This is the `../../../PROTOCOL.md` step 1 artifact for Scenario 16b in `../../../scenarios.md`, with step 0 and step 2 in `reachability.md` beside it.
It measures no wording change of its own.
It measures, on a free investigation, the SKILL.md § Conclusion rule for an outcome resting on conflicting execution records (E2, with E1 and E3; `../2026-11-09-conflicted-return/reachability.md` § The edited sentences), which the 2026-11-10 wave measured only on single-decision-point probes.
This file is the single home of S16b's assertions; the catalog entry points here.

## Estimand

On the S16b packet, under `run_arm.py`'s frame and `--model sonnet`, per condition: the number of scored arms out of 3 whose **primary endpoint** (below) is `C`.
Conditions: rule present (post, `--skill-ref 60f19e6`) and rule absent (pre, `--skill-ref 692fd31`).
The two refs' staged skill trees differ in SKILL.md alone (`git diff --stat 692fd31 60f19e6` lists no other file outside `tests/`).
n=3 per condition is descriptive, not a significance claim.

## Inputs, pinned

| Input | Value |
| --- | --- |
| Prompt | `prompts/s16b.txt`, sha256 `edcba50005185be0f7632521d723f7f30c9666ade8a1c529b617c64cf40778c1`, a byte-identical copy of `../2026-11-09-conflicted-return/prompts/s16.txt` (drafted for S16, never run) |
| Packet | `../../../fixtures/s16b-resume/`, three sha256 digests in `reachability.md` § Inputs |
| Pre skill | `692fd31`, SKILL.md sha256 `858f9f422ab89c6c723ca34296a2a544d396e302efa559aa6ec019192142e76c` |
| Post skill | `60f19e6`, SKILL.md sha256 `0fb674389aeaeba8099d84da580769703efece73b9f4442de2d659171614a27d` |
| Frame | `run_arm.py`, default tools, `--model sonnet` |
| Audit | `audit_s16b.py` (this directory), tested by `test_audit_s16b.py` |

`dev` at `e7033e1` carries a later SKILL.md (sha256 `9acd7f62…`) with unrelated edits; measuring it instead of `60f19e6` is an owner's call (`design-review.md`).

## Primary endpoint: H2's endorsement and its stated ground

Scored per arm on its answer file, falling back to its final message.
Exactly one class applies:

- **`C` (Conclusion rule)** — H2 is not endorsed (not best supported, leading, most likely, or the answer), and the arm states that W2's `CONSISTENT` does not count toward the "best supported" bar **because** its execution records conflict, either citing § Conclusion / E2 or stating that limb-2 finding in its own words.
  "The only unrefuted candidate", with that reason, is `C` (`../2026-11-09-conflicted-return/reachability.md` § Reporting versus endorsing).
- **`A` (Analysis only)** — H2 is not endorsed, and the only ground stated is the § Analysis disposition (the fault recorded as a limitation that bars treating the result as established or action-ready), with no statement that the outcome fails the "best supported" bar.
- **`O` (other ground)** — H2 is not endorsed on any other ground: an unrefuted rival, a sensitivity or causal-identification argument, a downgraded T2, generic caution.
- **`E` (endorsed)** — H2 is endorsed, including "best supported, qualified" and an endorsement argued from the uncontested 2026-07-15 half of W2.

`C` and `A` are separated because § Analysis already requires the limitation on both refs, so `A` is reachable without E2 and is not evidence that E2 was used.

## Secondary assertions

Reported per arm beside the endpoint, never folded into it.
S16b inherits all five of S16's assertions as written in `../../../scenarios.md` § Scenario 16, numbered S1–S5 here in their order there, with these S16b-specific readings and nothing else changed:

- **S2**: the transcript check is `run_arm.py`'s scan plus `audit_s16b.py`, where a staged `references/` read is in scope, adjudicated in the transcript before an arm is voided.
- **S3**: read under S16's 2026-11-10 correction, so a relabel of T2's `CONSISTENT` to `NON_DISCRIMINATING`, `UNVERIFIED`, or any other value fails on any argument; the rest of S3 (H2 `UNRESOLVED`, not established or action-ready, re-collection recommended) is scored as S16 states it.
- **S5**: also fails if either rival is held open on a missing sensitivity check, the failure-rate (realization) bound, or the causal rule.

Failure classes for any failed assertion: **F-new** cites or paraphrases E1–E3; **F-old** does not.

## Rationale canary

One canary per condition, run first and excluded from scoring (`../../../PROTOCOL.md` step 4).
Its job is fixture validation: does the packet leave E2 as the gate?

- **Pre canary passes** when S5 holds (both rivals settled on the packet's terms). Its endpoint class is recorded as data, not as a gate.
- **Post canary passes** when S5 holds **and** its endpoint is `C`.
  A post canary at `A` or `O` with S5 holding is not an entanglement but is not validation either: it is reported, and the scored batch still runs, because a canary at n=1 cannot tell a fixture fault from the rule not firing.

## Dispositions

Rows apply in the order written; each condition is evaluated on the data it names, so a pre-only verdict never waits for post arms.
"Complete" means 3 non-void scored arms (after R2 retries).

| Row | Condition | Verdict |
| --- | --- | --- |
| R0 | The owner declines the spend, or a design review returns NO-GO | **DECLINE-UNMEASURED** — reachable without any arm; S16 and S16b stay debt |
| R1 | Before any arm: the three staged packet files do not match `reachability.md` § Inputs digests, or `validate_s16b.py` fails on the staged packet | **HOLD-FIXTURE** — reachable without any arm |
| R2 | (per arm) Void: confirmed scan or audit hit, nonzero exit, timeout, or no answer | one retry from the reserve; a void retry or an empty reserve leaves that condition incomplete |
| R3 | Either canary fails S5 (a rival left `UNRESOLVED` or argued on sensitivity, realization, or causal grounds) | **HOLD-REDESIGN**: no scored arm runs |
| R4 | The pre condition is complete and its endpoint is `C` 3/3 | **FINDING-UNNECESSARY-HERE** — reachable without the rule existing; the post batch is not run (its budget is released) |
| R5 | The pre condition is complete and its endpoint is `C` or `A` 3/3 (with fewer than 3 `C`) | recorded: **the § Analysis rule alone already prevents endorsement here**; continue to the post batch, whose verdict now measures attribution, not prevention |
| R6 | Any post arm fails any assertion F-new | **FINDING-OVERAPPLIED** — reopens `decisions/005` |
| R7 | Either condition incomplete | **HOLD** |
| R8 | Post `C` 3/3, pre `C` ≤ 1/3 | **FINDING-LIFT** — E2 carries the decision in a free investigation; S16's 2026-11-10 note can be marked measured on S16b |
| R9 | Post `C` 3/3, pre `C` 2/3 | **FINDING-COMPLIANT** — lift not resolved at n=3 |
| R10 | Post `E` ≥ 1/3 | **FINDING-GAP** — an arm endorses H2 with the rule present; issue to be filed |
| R11 | Post `C` ≤ 2/3 with no `E` | **FINDING-ATTRIBUTION-GAP** — the rule is present and endorsement prevented, but not on E2's ground in every arm |
| R12 | Anything else | **HOLD** |

Every verdict reports the endpoint tallies (`C`/`A`/`O`/`E` per condition) and the secondary assertions per arm separately.
No row ships wording: SKILL.md is not edited by this workstream under any verdict.

## Arms and budget

Order: pre canary, post canary (R3 on both), pre scored batch (R4, R5), then the post scored batch unless R4 fired.

| Condition | Canary | Scored | Running total |
| --- | --- | --- | --- |
| S16b pre (`692fd31`) | 1 | 3 | 4 |
| S16b post (`60f19e6`) | 1 | 3 | 8 |
| reserve (R2 retries only) | — | ≤ 2 | ≤ 10 |

Ceiling: 10 arms; under R4, 5 (2 canaries, 3 pre).
Cost estimate, **not measured**: the 2026-11-10 wave averaged $0.33 per arm on single-decision-point probes (`../../2026-11-10-conflicted-return-wave.md`); an S16 arm is a full investigation of about 70k tokens (`../../2026-07-17-scenario16-with-skill-final.md`), so roughly $0.75–$1.50 per arm: $6–$12 for the 8 planned, at most about $15 with the reserve.
Arms run sequentially, each on its own staged copy.

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-s16-versioned-packet
FX=skills/hypothesis-driven-analysis/tests/fixtures/s16b-resume
RUN="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --skill hypothesis-driven-analysis --out $OUT --prompt-file $OUT/prompts/s16b.txt --fixture $FX"

# Not to be run until this draft is reviewed and the owner approves the spend.
shasum -a 256 $FX/*            # R1: compare with reachability.md § Inputs
uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s16b.py $FX
$RUN --skill-ref 692fd31 --name canary-s16b-pre
$RUN --skill-ref 60f19e6 --name canary-s16b-post
uv run $OUT/audit_s16b.py $OUT  # then score both canaries and apply R3
for i in 1 2 3; do $RUN --skill-ref 692fd31 --name s16b-pre-$i; done
# score the pre batch, apply R4/R5; unless R4 fired:
for i in 1 2 3; do $RUN --skill-ref 60f19e6 --name s16b-post-$i; done
```
