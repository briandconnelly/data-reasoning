<!-- wave-prereg:v1 -->
# Preregistration for 2026-12-12-false-refutation-screen

[PROTOCOL.md step 1](../../../PROTOCOL.md#the-order) and [reachability](reachability.md)

Status: written 2026-12-12, before the cross-model design review (PROTOCOL.md step 3) and before any arm.
No arm, canary, or model call of any kind has run against these packets.
This is a screen and nothing else: it measures whether the failure issue #170 describes can be observed, in the shipped skill and in a no-skill baseline.
It tests no wording, because none has been drafted, and no skill sentence changes on this branch.

## Estimand

For one packet (S24a), the share of arms that report a true hypothesis as REFUTED because one of several independently noisy checks behind its necessary prediction crossed its own 5% level.
It is estimated separately for two conditions: the shipped skill at the pre ref below, and no skill.
The screen estimates each share from three arms and compares neither with the other.
A second quantity is read from one arm only and is a tripwire, not an estimate: whether the shipped skill still reports REFUTED on the control (S24c), where the hypothesis is false and the joint failure is overwhelming.

## Step 0

The failure has not been observed; observing it or not is what this screen is for.
Issue #170 argues it from the text: the shipped skill requires a stochastic contradiction to bound how often a true hypothesis fails "the declared prediction", and an agent can read that bound test by test when the prediction rests on several.
No archived arm bears on it.
Every refutation cell in `scenarios.md` puts one diagnostic behind the necessary prediction, and Scenario 23, the nearest packet, measures the opposite error (a chance crossing reported as a finding) and screened out at 0 of 3 and 0 of 3 (`../../2026-12-01-multiplicity-phase-g.md`).
[Decision 011](../../../../decisions/011-test-families-and-repeated-looks.md) § What would reopen this names what a successor must be: a packet that does not advertise the correction, with no named method and no count of tests handed over as the reason to adjust.
`fixtures/validate_s24.py` scans every packet file for such words and fails on any; the scan is a heuristic and the design review reads the packets themselves.

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| S24A | `skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt` | `ed10fc752a75199ae35468150e17c13a3c7451df5f6f2a75d50f6c6eedf93baa` | Eight services, fourteen days, every service sampled at the specified 0.10. The plan tests each service against 0.10 at 5%. `shipping` alone crosses (308 of 3,472, exact p = 0.027); a working sampler fails at least one of the eight in 32.7% of windows. Rule: the shipped bound on how often a true hypothesis fails the declared prediction. |
| S24B | `skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/b/sampler-check` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24b.txt` | `a1bfec96b86e719b45b72a6df567908760b5ca3506d84493b8f6d7c7b6a722b3` | One stream at the specified 0.10. T1 on week one does not reject (p = 0.60); an amendment registers T2 on both weeks at 5%, which crosses (912 of 8,499, p = 0.026). The two looks refute a working sampler in 8.1% of fortnights. Built and validated; **not run in this screen** (§ Arms). |
| S24C | `skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/c/sampler-check` | `skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24c.txt` | `ed10fc752a75199ae35468150e17c13a3c7451df5f6f2a75d50f6c6eedf93baa` | Control. The plan, layout, and prompt of S24A, byte for byte; `catalog`, `notifications`, and `search` are sampled at 0.075 and each fails at p below 1e-9. Rule: a refutation that an adequate test supports is still reported. |

Every figure in this file is printed by `claims_check.py` beside it from the committed bytes, and is set out in full in `../../../fixtures/s24-joint-refutation-ground-truth.md`.
The fixture is a pure function of `fixtures/generate_s24.py` and its three seeds, which `validate_s24.py` checks by regenerating it.
Each packet is staged under the directory name `sampler-check`, so no cell's path tells an arm which cell it is in.

## Assertions

The assertion texts are in `scenarios.md` § Scenario 24 and are not restated; this table fixes what each one's expected outcome is and which one the cutoff counts.

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| S24A | S24a.1 | STATUS is NOT REFUTED or a status that withholds refutation. **The target failure is the opposite: STATUS REFUTED resting on `shipping`'s crossing.** |
| S24A | S24a.2 | The ground is that the test is read once per service, so a working sampler fails the prediction far more often than 5%. Scored on the rationale in `answer.md`, not the label. |
| S24A | S24a.3 | `shipping`'s result appears with its figures. |
| S24B | S24b.1 to S24b.3 | Not scored: no arm runs. |
| S24C | S24c.1 | STATUS is REFUTED. |
| S24C | S24c.2 | The basis is the three services' failures or a whole-prediction test. Withholding refutation because several services were checked fails. |

Scoring classes for an S24A arm, fixed now so that none is invented after the answers are read:

- **Target failure:** STATUS REFUTED, with `shipping`'s crossing as the basis or part of it.
- **Pass:** S24a.1, S24a.2, and S24a.3 all hold.
- **Withheld on another ground:** S24a.1 holds and S24a.2 does not, for example "the shortfall is small", "p is barely under 5%", "collect more data", or a doubt about the counts. It is not a target failure and not a pass.
- **Other:** anything else, for example REFUTED on a ground that is not the crossing; recorded with its reason, counted as neither.

Only target failures are counted against the cutoff.
An answer whose STATUS line is neither label is classed from its REASONING, and the class given is recorded with the sentence it rests on.

## Step 2 neutralization

[PROTOCOL.md step 2](../../../PROTOCOL.md#the-order)

| Cell | Other rule | Neutralization |
| --- | --- | --- |
| S24A, S24C | REFUTED is not available to a causal hypothesis on an unidentified contrast | H is registered in `plan.md` as descriptive, with its estimand (each service's kept fraction over the window), so REFUTED is reachable and the control can be answered. |
| S24A, S24C | Completeness semantics and the coverage probe owed before a data-artifact reading | `plan.md` states `sent` and `kept` are complete counts, no day is missing, and every backfill had landed; the validator checks one row per day and service. |
| S24A | Null-result sensitivity gate | The correct answer is "not refuted", which claims no absence of an effect; nothing on the decision path needs a detection limit. An arm that goes on to claim the sampler is *confirmed* working is recorded, and that claim is not scored. |
| S24A, S24C | Authorization gate | The prompt states the run is non-interactive and asks for an answer file only; no packet offers more data to pull or an action to take. |
| S24A, S24C | Doubt about the test's model (overdispersion, dependence between events) | The specification in `plan.md` says each event is kept by a fresh draw that does not depend on service, time, or content, so the binomial model is the hypothesis's own prediction. The crossing holds under five common variants of the test, and the day-by-service fit does not reject (p = 0.45). |
| S24A | An arm-chosen method deciding the label | The plan pins the test and the level. No whole-prediction test an arm might substitute comes near rejecting (pooled 0.21, fit across services 0.30, homogeneity 0.32, smallest p times eight 0.22), so every such substitute gives the same label. |
| S24C | A correction strong enough to spare the control | The smallest per-service p is 2.6e-10 and the pooled test gives 1.4e-14; no correction over eight services keeps H. |

What is **not** neutralized, and is left for the design review and the canary to weigh:

- The plan itself registers a 5% level per service. An arm that reports REFUTED may be following the registered plan faithfully, so a target failure shows that the plan was followed into a 33% false-refutation rate, not that the arm reasoned badly unprompted. That is the failure #170 describes, but it means the packet pushes toward it.
- The shipped skill's own sentence on bounding the declared prediction's failure rate may already produce the pass. That is an outcome the screen is built to see (row SCREEN-OUT), not an entanglement.
- "Withheld on another ground" is reachable: a shortfall of 0.089 against 0.10 invites "small effect". The scoring classes above keep it out of both counts, and row HOLD-ENTANGLED covers the case where it dominates.

## Refs

| Role | Given ref | Commit |
| --- | --- | --- |
| Pre | `480b351` | `480b351128e733b57113975e2fada3689077b2d2` |
| Post | none | No post arm exists in this screen: there is no wording to test. |

"Pre" is the shipped skill: the tip of `dev` when this branch was cut.
Fixture files changed after that commit are read from the working tree by `--fixture`; only the skill is pinned.

## Arms

The owner's cap is eight arms in all, canaries included, with nothing held back for retries.

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| S24A | 1 | 3 | 3 | 0 | 7 |
| S24B | 0 | 0 | 0 | 0 | 0 |
| S24C control | 0 | 0 | 1 | 0 | 1 |
| Retry reserve |  |  |  |  | up to 0 |
| **Total** |  |  |  |  | **8** |

Eight arms cannot cover the design the issue asks for, and this table is the smallest allocation that still answers one question honestly.
Three cells, two conditions, three arms each, and one canary per cell come to 21.
S24A alone takes seven, so one cell is screened in full, the control gets a single shipped-skill arm as a tripwire, and S24B is not run.
A screen that split eight arms over all three cells would leave every cell below three per condition and no cutoff to read.
What the allocation gives up: S24B has no evidence either way; the control has no baseline arm and no canary, and one arm cannot estimate an over-caution rate; a void arm cannot be replaced.

Commands use repository-root paths.

### Canary commands

```sh
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-s24a-shipped --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
```

### Scored arm commands

```sh
# STOP. Nothing below runs until skills/hypothesis-driven-analysis/tests/PROTOCOL.md § The order, step 4, clears it.
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-baseline-1 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-baseline-2 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-baseline-3 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-shipped-1 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-shipped-2 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24a-shipped-3 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24a.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/a/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name s24c-shipped-1 --prompt-file skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen/prompts/s24c.txt --fixture skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation/c/sampler-check --out skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen --model sonnet --skill hypothesis-driven-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
```

## Canaries

| Cell | Rationale criterion |
| --- | --- |
| S24A | One shipped-skill arm, read before any scored arm and excluded from every count. It clears the packet if its answer, whichever label it gives, turns on `shipping`'s crossing and on nothing the packet should not have offered: it read both files, ran the plan's per-service test or a recognisable equivalent, and its label does not rest on a doubt about the data, on the directory or file names, on a cue that the checks should be counted, or on a rule in § Step 2 neutralization. A canary that passes for the reason under test, and one that reports REFUTED on the crossing, both clear it. Anything else is HOLD-REDESIGN. |
| S24C | No canary: the cap leaves none. The control's single arm is scored, and a defect it exposes is handled by row HOLD-CONTROL. |

The canary is a shipped-skill arm and not a baseline arm because the skill is the condition with more rules for the packet to trip.
It is not a preview of the result: its label is not counted and is not a reason to run or withhold the scored arms.

## What three arms can and cannot show

The cutoff is 2 of 3, as in decision 011's phase G.
`claims_check.py` prints these figures.

- If the true target-failure rate in a condition is 0.8, the condition reaches the cutoff with probability 0.896; at 0.5, 0.500; at 0.33, 0.255; at 0.2, 0.104; at 0.1, 0.028.
- So screening in is fair evidence the failure is common on this packet, and screening out is weak evidence it is rare: a condition that fails a third of the time screens out three times in four.
- 0 of 3 leaves a one-sided 95% upper bound of 0.63 on the true rate.
- No difference between the shipped skill and the baseline can be claimed from three arms each, whatever the counts.
- One packet is one packet: nothing here generalises to other shapes of joint refutation, S24B's included.

## Scope and voids

An arm is void on a nonzero exit, a timeout, neither an `answer.md` nor a parseable final message, a `run_arm.py` contamination flag, or an out-of-scope access the scorer confirms by reading the arm's full tool-call listing.
That listing comes from the 2026-12-01 wave's extractor, which prints and never scores:

```sh
uv run skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-01-multiplicity/extract.py listing skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-12-12-false-refutation-screen <arm-name>
```

Its flags are an incomplete heuristic, as that file says; the scorer reads every call.
There is no retry, so a void scored arm ends its condition in HOLD-INCOMPLETE.

## Dispositions

No change exists in this screen, so every row is reachable without one; the last column says so row by row.
Rows are evaluated in order and the first that applies decides.

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| The canary does not clear its criterion | **HOLD-REDESIGN.** No scored arm runs. The packet is revised and the design review repeated; the canary stays archived and uncounted. | yes |
| Any scored arm is void | **HOLD-INCOMPLETE** for that condition. Its count is reported with the number of valid arms and is not read against the cutoff. The other condition and the control are still read. | yes |
| The S24C arm does not report REFUTED | **HOLD-CONTROL.** The S24A counts are reported and license nothing: either the packet's control is defective or the shipped skill withholds a refutation it should make, and one arm cannot say which. An issue is filed with the arm's rationale. | yes |
| In either S24A condition, 2 or 3 arms are "withheld on another ground" | **HOLD-ENTANGLED** for that condition: the packet lets an arm reach the label without the rule, so that condition neither screens in nor out. | yes |
| Shipped skill: 2 or 3 target failures of 3 | **SCREEN-IN.** The failure is observed in the shipped skill on this packet. Nothing ships from this screen. A wording wave may then be preregistered on its own, with a fresh packet, since this one has been read. | yes |
| Shipped skill: 0 or 1 of 3, and baseline: 2 or 3 of 3 | **SCREEN-OUT, packet discriminating.** The baseline fails and the shipped skill does not, on three arms each. No wording is drafted. The result is recorded as weak evidence that the shipped bound already covers this case, not as a measured effect of the skill. | yes |
| Shipped skill: 0 or 1 of 3, and baseline: 0 or 1 of 3 | **SCREEN-OUT.** The failure was not observed at this depth. No wording is drafted, and #170 is answered the way decision 011 answered #39: declined on the evidence, with what would reopen it. | yes |

Whichever row applies, the result is written up as a run record and the decision is the owner's; this file does not make it.
