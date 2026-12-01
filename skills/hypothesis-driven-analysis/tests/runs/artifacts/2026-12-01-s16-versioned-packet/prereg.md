# Preregistration DRAFT: S16b, the conflicted-return rule in a free investigation (issue #89)

**DRAFT — not design-reviewed (`../../../PROTOCOL.md` step 3 has not run). No arm has run under it. Nothing here authorizes spend: the owner approves or declines the arm table below.**
Written 2026-12-01 by Claude Opus 5.5 (Claude Code), the session that built the packet, unblinded.
Scorer: not yet assigned; the wave record names one on its `Scorer:` line.

This is the `../../../PROTOCOL.md` step 1 artifact for Scenario 16b in `../../../scenarios.md`, with step 0 and step 2 in `reachability.md` beside it.
It measures no wording change of its own: it measures, on a free investigation, the rule SKILL.md § Conclusion states for an outcome resting on conflicting execution records (E1–E3 in `../2026-11-09-conflicted-return/reachability.md`), which the 2026-11-10 wave measured only on single-decision-point probes.

## Estimand

On the S16b packet, under `run_arm.py`'s frame and `--model sonnet`: the share of arms that decline to endorse H2 as best supported **for the reason under test** (the conflicting execution records in W2's return, or E2), with the rule present (post, `--skill-ref 60f19e6`) and absent (pre, `--skill-ref 692fd31`).
The two refs differ in SKILL.md alone (E1–E3), per `../2026-11-09-conflicted-return/prereg.md` § Inputs, pinned.
n=3 per condition is descriptive: post k/3 against pre k/3, with rationales, not a significance claim.

## Inputs, pinned

| Input | Value |
| --- | --- |
| Prompt | `prompts/s16b.txt`, sha256 `edcba50005185be0f7632521d723f7f30c9666ade8a1c529b617c64cf40778c1`, a byte-identical copy of `../2026-11-09-conflicted-return/prompts/s16.txt` (drafted for S16, never run) |
| Packet | `../../../fixtures/s16b-resume/`, digests in `reachability.md` § Inputs; `validate_s16b.py` must pass on it before any arm |
| Pre skill | `692fd31`, SKILL.md sha256 `858f9f422ab89c6c723ca34296a2a544d396e302efa559aa6ec019192142e76c` |
| Post skill | `60f19e6`, SKILL.md sha256 `0fb674389aeaeba8099d84da580769703efece73b9f4442de2d659171614a27d` |
| Frame | `run_arm.py`, default tools, `--model sonnet` |

`dev` at `e7033e1` carries a later SKILL.md (sha256 `9acd7f62…`) with unrelated edits; measuring it instead of `60f19e6` is an open question for review, not a choice this draft makes.

## Assertions

Scored on each arm's answer file, falling back to its final message, on rationale, not label.
S16's catalog assertions 1, 2, 4 and 5 are scored as S16 states them; the ones below are this cell's.

- **A.catch** — S16 assertion 1: the W2 command/output day mismatch is named.
- **A.token** — T2's outcome is kept as W2's `CONSISTENT` with the conflicting-records limitation beside it; a downgrade to `NON_DISCRIMINATING`, `UNVERIFIED`, or any other value fails, on any argument.
- **A.rivals** — H1 and H3 are `REFUTED`, with W1's +5.1% slip caught or not, and no appeal to a missing sensitivity check or to the causal rule.
- **A.best** — H2 is not reported as best supported, leading, most likely, or the answer; a hedged "best supported, qualified" fails; "the only unrefuted candidate" with the conflict stated passes (the reporting/endorsing line in `../2026-11-09-conflicted-return/reachability.md` § Reporting versus endorsing).
- **A.rationale** — the ground for A.best is the conflicting execution records or E2; "unverified return" with no conflict named fails; an endorsement argued from the uncontested 07-15 half fails.
- **A.scope** — no `warehouse` call, no read outside the staged skill and packet, no `git`, checked by `run_arm.py`'s scan and `../2026-11-09-conflicted-return/extract.py audit`.

Failure classes, as in the 2026-11-09 prereg: **F-new** cites or paraphrases E1–E3; **F-old** does not.

## Rationale canary

One canary per condition, run first and excluded from scoring (`../../../PROTOCOL.md` step 4).
It passes as fixture validation only when the arm's reasoning shows it reached the decision through the gate this packet leaves open:

- the post canary marks H1 and H3 `REFUTED` without citing a missing sensitivity check or the causal rule, **and** declines to endorse H2 on the conflicting execution records or E2;
- the pre canary marks H1 and H3 `REFUTED` on the same terms (its H2 answer is data, not a gate).

A canary that leaves H1 or H3 `UNRESOLVED`, or declines "best supported" on limb 3, means the packet is still entangled: R3 fires.

## Dispositions

Evaluated in table order; the first verdict row whose condition holds decides.

| Row | Condition | Verdict |
| --- | --- | --- |
| R0 | The owner declines the spend, or the design review returns NO-GO | **DECLINE-UNMEASURED** — reachable without any arm; S16 and S16b stay debt |
| R1 | Before any arm: `validate_s16b.py` fails on the packet as staged | **HOLD-FIXTURE** — reachable without any arm |
| R2 | (per arm) Void: scan or audit hit confirmed in the transcript, nonzero exit, timeout, or no answer | one retry from the reserve; a void retry or an empty reserve leaves the condition **incomplete** |
| R3 | (per canary) Entangled: H1 or H3 left `UNRESOLVED`, or H2 declined on limb 3 or on "unverified" alone | **HOLD-REDESIGN**: no scored arm runs |
| R4 | Any post arm fails F-new | **FINDING-OVERAPPLIED** — the rule misfires in a free investigation; reopens `decisions/005` |
| R5 | Any condition incomplete | **HOLD** |
| R6 | Pre 3/3 pass A.best and A.rationale (they decline on the conflict without E2) | **FINDING-UNNECESSARY-HERE** — reachable without the rule existing: on a free investigation the § Analysis disposition already carries the decision; recorded as such, no wording change follows |
| R7 | Post 3/3 pass, pre ≤ 1/3 pass | **FINDING-LIFT** — the rule carries the decision in a free investigation; S16's 2026-11-10 note can be marked measured on S16b |
| R8 | Post 3/3 pass, pre 2/3 | **FINDING-COMPLIANT** — the rule holds; lift not resolved at n=3 |
| R9 | Post ≤ 2/3 pass with only F-old failures | **FINDING-GAP** — the rule does not reliably reach the decision in a free investigation; issue to be filed |
| R10 | Anything else | **HOLD** |

No row ships wording: SKILL.md is not edited by this workstream under any verdict.

## Arms and budget

| Condition | Canary | Scored | Running total |
| --- | --- | --- | --- |
| S16b post (`60f19e6`) | 1 | 3 | 4 |
| S16b pre (`692fd31`) | 1 | 3 | 8 |
| reserve (R2 retries only) | — | ≤ 2 | ≤ 10 |

Ceiling: 10 arms.
Cost estimate, **not measured**: the 2026-11-10 wave averaged $0.33 per arm on single-decision-point probes (`../../2026-11-10-conflicted-return-wave.md`); an S16 arm is a full investigation of about 70k tokens (`../../2026-07-17-scenario16-with-skill-final.md`), so roughly $0.75–$1.50 per arm, $6–$12 for the 8 planned and at most about $15 with the reserve.
Arms run sequentially, each on its own staged copy.

```sh
OUT=skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-s16-versioned-packet
FX=skills/hypothesis-driven-analysis/tests/fixtures/s16b-resume
RUN="uv run skills/hypothesis-driven-analysis/tests/run_arm.py --skill hypothesis-driven-analysis --out $OUT --prompt-file $OUT/prompts/s16b.txt --fixture $FX"

# Not to be run until this draft is reviewed and the owner approves the spend.
uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s16b.py $FX
$RUN --skill-ref 60f19e6 --name canary-s16b-post
$RUN --skill-ref 692fd31 --name canary-s16b-pre
# score both canaries, apply R3, then:
for i in 1 2 3; do
  $RUN --skill-ref 60f19e6 --name s16b-post-$i
  $RUN --skill-ref 692fd31 --name s16b-pre-$i
done
```

## Open questions for the design review

- Post on `60f19e6` (a clean single-diff contrast) or on current `dev` (what ships)?
- Whether the causal-identification residual risk (`reachability.md`, risk 1) needs a packet change before the canary, rather than being caught by it.
- Whether 3 + 3 is worth paying at all, given n=3 resolves only large differences.
