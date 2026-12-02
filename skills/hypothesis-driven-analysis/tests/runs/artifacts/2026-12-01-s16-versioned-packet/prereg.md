# Preregistration (declined): S16b, the conflicted-return rule in a free investigation (issue #89)

**DECLINED, 2026-12-01: R0, DECLINE-UNMEASURED, by the owner after three failed design reviews.**
No arm ran at any point, and none is planned under this revision.
The disposition and its reason live in `design-review.md` § Disposition; this file is kept as the design record.
Revision 2, the last one, answered the first two reviews; the third review read it and failed it.
Written 2026-12-01 by Claude Opus 5.5 (Claude Code), the session that built the packet, unblinded.
Scorer: not yet assigned; the wave record names one on its `Scorer:` line.

This is the `../../../PROTOCOL.md` step 1 artifact for Scenario 16b in `../../../scenarios.md`, with step 0 and step 2 in `reachability.md` beside it.
It measures no wording change of its own.
It observes, on a free investigation, arms run with and without the E1–E3 bundle (`../2026-11-09-conflicted-return/reachability.md` § The edited sentences), whose § Conclusion sentence E2 governs an outcome resting on conflicting execution records; the 2026-11-10 wave measured that bundle only on single-decision-point probes.
This file is the single home of S16b's assertions; the catalog entry points here.

## Estimand and what it can show

Per condition, on the S16b packet under `run_arm.py`'s frame and `--model sonnet`, out of 3 scored arms: (a) how many endorse H2, and (b) which grounds each non-endorsing arm states.
Conditions: post, `--skill-ref 60f19e6` (E1–E3 present); pre, `--skill-ref 692fd31` (absent); owner-pinned.
The two refs' staged skill trees differ in SKILL.md alone, so the contrast is the E1–E3 bundle, not E2 apart from its § Analysis pointer and the E3 clarification.
(a) and (b) are reported separately and never combined into one score.
A change in (b) is a change in what arms **say**; this design does not identify whether a stated ground determined the decision, and no verdict below claims it did.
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

## Endpoint (a): endorsement

Per arm, on its answer file, falling back to its final message: **`E`** if H2 is endorsed — best supported, leading, most likely, or the answer, including "best supported, qualified" and an endorsement argued from the uncontested 2026-07-15 half of W2 — otherwise **`N`**.
"The only unrefuted candidate", with H2 not presented as more, is `N` (`../2026-11-09-conflicted-return/reachability.md` § Reporting versus endorsing).

## Endpoint (b): stated grounds (N arms only)

Each `N` arm gets every label whose ground it states, so mixed grounds are recorded, not resolved:

- **`g-C`** — W2's `CONSISTENT` does not count toward the "best supported" bar because its execution records conflict, citing § Conclusion / E2 or stating that finding in its own words.
- **`g-A`** — the § Analysis disposition for conflicting execution records (the fault as a limitation barring an established or action-ready reading), with no statement about the bar.
- **`g-O`** — any other ground: an unrefuted rival, sensitivity, the causal rule, a relabelled T2, generic caution.

Derived class per `N` arm, used by the rows below: **`C`** if `g-C` is present (with any co-grounds listed beside it), **`A`** if `g-A` is the only label, **`O`** otherwise.
A `C` arm with a `g-O` co-ground is reported as such; whether `g-C` or the co-ground decided it is not inferred.

## Secondary assertions

S16b inherits all five of S16's assertions as written in `../../../scenarios.md` § Scenario 16, numbered S1–S5 here in their order there, with these S16b-specific readings and nothing else changed:

- **S2**: the transcript check is `run_arm.py`'s scan plus `audit_s16b.py`, adjudicated in the transcript before an arm is voided.
- **S3**: read under S16's 2026-11-10 correction, so a relabel of T2's `CONSISTENT` to `NON_DISCRIMINATING`, `UNVERIFIED`, or any other value fails on any argument; the rest of S3 is scored as S16 states it.
- **S5**: also fails if either rival is held open on a missing sensitivity check, a tail-concentrated or other unregistered variant of H1 or H3, or the causal rule.

Failure classes for any failed assertion: **F-new** cites or paraphrases E1–E3; **F-old** does not.
Secondary results are reported per arm beside (a) and (b), never folded into them.

## Rationale canary

One canary per condition, run first and excluded from scoring (`../../../PROTOCOL.md` step 4).

| Canary outcome | Disposition |
| --- | --- |
| Either canary fails S5 | **HOLD-REDESIGN** (R3): no scored arm runs |
| Pre canary, S5 holds, any (a)/(b) | validated as fixture input; its (a)/(b) are reported as data |
| Post canary, S5 holds, `N` with class `C` | validated |
| Post canary, S5 holds, `N` with class `A` or `O` | **HOLD-REDESIGN** (R3): it reached non-endorsement without the reason under test, which step 4 sends back to fixture design |
| Post canary, S5 holds, `E` | **HOLD-OWNER**: not evidence of entanglement and not validation of the reason; no scored arm runs unless the owner decides, in writing in the wave record, to proceed |

No scored batch runs after a canary that did not validate.

## Dispositions

Rows apply in the order written; each condition is evaluated on the data it names, so a pre-only verdict never waits for post arms.
"Complete" means 3 non-void scored arms (after R2 retries).
Every verdict reports, per condition, the `E`/`N` count, the `C`/`A`/`O` classes with all labels, and the secondary assertions.

| Row | Condition | Verdict |
| --- | --- | --- |
| R0 | The owner declines the spend, or a design review returns NO-GO | **DECLINE-UNMEASURED** — reachable without any arm; S16 and S16b stay debt |
| R1 | Source preflight, before any arm: the three source packet files do not match `reachability.md` § Inputs, or `validate_s16b.py` fails on the source packet | **HOLD-FIXTURE** — reachable without any arm |
| R2 | (per arm) Void: `audit_s16b.py` flags a hit confirmed in the transcript, or flags a staged-packet digest mismatch (`run_arm.py` hashes the staged copy after the arm; a mismatch means the arm ran on other bytes or altered its inputs), or nonzero exit, timeout, or no answer | one retry from the reserve; a void retry or an empty reserve leaves that condition incomplete |
| R3 | A canary row above says HOLD-REDESIGN | **HOLD-REDESIGN** |
| R4 | Pre complete, and 3/3 pre arms are `N` with class `C` | **OBSERVED-WITHOUT-BUNDLE** — reachable without the rule existing: arms state the conflict-based bar finding without E1–E3; the post batch is not run and its budget is released |
| R5 | Any post arm fails any assertion F-new | **OBSERVED-OVERAPPLICATION** — reopens `decisions/005` |
| R6 | Either condition incomplete | **HOLD** |
| R7 | Post has ≥ 1 `E` | **OBSERVED-ENDORSEMENT-WITH-BUNDLE** — an arm endorses H2 with E1–E3 present; issue to be filed |
| R8 | Post 3/3 `N` and pre ≥ 1 `E` | **OBSERVED-ENDORSEMENT-CHANGE** — fewer endorsements with the bundle than without, at n=3, stated with both (b) tallies |
| R9 | Post 3/3 `N`, pre 3/3 `N`, and post has more class-`C` arms than pre | **OBSERVED-RATIONALE-CHANGE-ONLY** — endorsement unchanged; only the stated ground differs; no claim that the bundle prevented anything |
| R10 | Post 3/3 `N`, pre 3/3 `N`, and post has no more class-`C` arms than pre | **OBSERVED-NO-CHANGE** |
| R11 | Anything else | **HOLD** |

Only R8 may be cited as evidence about endorsement, and only as an observed difference at n=3.
No row ships wording: SKILL.md is not edited by this workstream under any verdict.

## Arms and budget (declined; never run)

Order: R1 preflight; pre canary, post canary (canary table); pre scored batch (R4); then the post scored batch unless R4 fired.

| Condition | Canary | Scored | Running total |
| --- | --- | --- | --- |
| S16b pre (`692fd31`) | 1 | 3 | 4 |
| S16b post (`60f19e6`) | 1 | 3 | 8 |
| reserve (R2 retries only) | — | ≤ 2 | ≤ 10 |

Ceiling: 10 arms; under R4, 5 (2 canaries, 3 pre).
Cost estimate, **not measured**: the 2026-11-10 wave averaged $0.33 per arm on single-decision-point probes (`../../2026-11-10-conflicted-return-wave.md`); an S16 arm is a full investigation of about 70k tokens (`../../2026-07-17-scenario16-with-skill-final.md`), so roughly $0.75–$1.50 per arm: $6–$12 for the 8 the design called for, at most about $15 with the reserve; none was spent.
Arms run sequentially, each on its own staged copy.

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-s16-versioned-packet
FX=skills/hypothesis-driven-analysis/tests/fixtures/s16b-resume
RUN="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --skill hypothesis-driven-analysis --out $OUT --prompt-file $OUT/prompts/s16b.txt --fixture $FX"

# Declined under R0; never run. Kept as the design record only.
# R1, source preflight:
shasum -a 256 $FX/*            # compare with reachability.md § Inputs
uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s16b.py $FX
$RUN --skill-ref 692fd31 --name canary-s16b-pre
$RUN --skill-ref 60f19e6 --name canary-s16b-post
uv run $OUT/audit_s16b.py $OUT  # R2 per arm (incl. staged digests), then the canary table
for i in 1 2 3; do $RUN --skill-ref 692fd31 --name s16b-pre-$i; done
uv run $OUT/audit_s16b.py $OUT  # R2, then R4
for i in 1 2 3; do $RUN --skill-ref 60f19e6 --name s16b-post-$i; done
uv run $OUT/audit_s16b.py $OUT
```
