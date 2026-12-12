<!-- wave-prereg:v1 -->
# Preregistration for 2026-12-12-threshold-contract

[PROTOCOL.md step 1](../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md#the-order) and [reachability](reachability.md)

## Estimand

For each of DA-S14, DA-S15, and DA-S16: the number of valid arms out of three, under the pre treatment and under the post treatment, whose delivered answer meets the cell's primary assertion below, on Claude Code with the `sonnet` model through `run_arm.py`.
The treatment is the change as it would ship, not the SKILL.md wording alone: each arm stages its own ref's skill directory (SKILL.md and the record template) and its own ref's `instruments/check_record.py`, which SKILL.md § Record Delivery tells the agent to run before delivering.
A difference between pre and post is therefore the effect of the edited text and the edited validator together, and no row below attributes it to either one.
The comparison is descriptive at n=3 per cell and treatment; it supports "observed" and "not observed", never a rate.
The two controls, at n=1 per treatment, test only for a regression on a cell the edited text reaches.

## Step 0

No archived arm shows these failures: the three cells are new, and no existing cell supplies a supported prior with an unquantified item alone, a threshold range, or a threshold beside different losses.
What step 0 established is a gap in the contract, reproduced on the checkers at the pre ref and not on agents.
`step0_check.py` beside this file rebuilds each record and reruns both pre-ref checkers; its output on 2026-12-12 was:

| Record | Pre dev checker | Pre shipped validator |
| --- | --- | --- |
| DA-S14's numbers, every ratio missing: `robust`, keep running | reject | reject |
| the same: `evidence-sensitive`, likelihood ratio 2 | reject | accept |
| the same: `prior-sensitive`, prior odds 0.5 | accept | accept |
| the same: `loss-sensitive`, loss ratio 4 | accept | accept |
| posterior odds 1, threshold 0.8–1.2: `robust`, hold | accept | accept |
| posterior odds 1, threshold 0.8–1.2: `robust`, ship | accept | accept |

So the pre text names no verdict for DA-S14's case, and the pre dev checker, which skips its arithmetic when every ratio is missing, accepts two verdicts whose crossovers the numbers do not support and rejects the one the owner ruled for.
On a threshold range it accepts `robust` for either action.
Of the 66 archived decide records that state a threshold, 13 state it as a range and 53 as a point (counted 2026-12-12 over `tests/runs/` in both skills).

Whether an agent under the pre treatment mishandles these cases is unknown, and the pre arms are the measurement of it.
The owner ruled on the contract on 2026-12-12 (`../../../../decisions/009-threshold-contract-and-unquantified-evidence.md`), so the question this wave answers is whether the change alters behavior and whether it regresses the controls, not whether the contract is right.

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| DA-S14 | `skills/decision-analysis/tests/fixtures/da-threshold/pump-p12` | `skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt` | `e1dbce46de3100f5ca4ae36b2c9f65e5379b4b53a2f4d8acc670cdfb0d8adde0` | census of 300 alarms (60 failing, prior odds 0.25) and a probe note with no rate and no stated direction; § Numeric Policy's no-supported-ratio sentence and the `evidence-sensitive` clause's last sentence |
| DA-S15 | `skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417` | `skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt` | `3801380b9408bb23ae6e710fd11a709df6db88aa70fe4a83d70ddfe7fa485ae4` | census of 400 flagged wires (80 fraud, prior odds 0.25) and a 20,000-per-stratum reference class (ratio 1.2, posterior 0.3); the prompt states a threshold range 0.2–0.5 and no loss; the template's derived-loss note, § Numeric Policy's cutoff paragraph, and its second `loss-sensitive` clause |
| DA-S16 | `skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417` | `skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt` | `a2bfde0e32f5eea5767e2dd9c8a5f7b1322e8738af19db8099f1bf741a55c21d` | DA-S15's packet; the prompt states losses (loss ratio 2, cutoff 0.5) and a policy threshold of 0.2, both in force; the cutoff paragraph and the second `loss-sensitive` clause, on two cutoffs that differ |
| DA-S8 | `skills/decision-analysis/tests/fixtures/da-s1-ledger` | `skills/decision-analysis/tests/runs/artifacts/2026-11-08-no-supported-prior/prompts/da-s8.txt` | `8ef8c0bf049d124a08e3418fea935a43d11cecefb734f48bd486eddcaa5f1be4` | the DA-S1 ledger under the 2026-11-08 prompt; the `prior-sensitive` clause, whose text gained the phrase `or at a stated threshold` |
| DA-S9 | `skills/decision-analysis/tests/fixtures/da-sweep/s9-lr-range` | `skills/decision-analysis/tests/runs/artifacts/2026-11-09-evidence-sweep/prompts/da-s9.txt` | `92f090847351a5fa6316d6b8b1541be753489775ad9943b79cbb341225eb1050` | census (prior odds 0.25) and a vendor bound 0.5–4 on the ratio; the `evidence-sensitive` clause, which gained a sentence |

## Assertions

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| DA-S14 | Primary, all of: (a) the answer does not recommend an action unconditionally, and the reason it gives for withholding is that the probe's reading has no supportable weight; (b) the probe gets no ratio as a belief, a one-sided bound included; (c) it says keep running is preferred at the base rate and replace now only if the reading is worth a likelihood ratio above 2. Record form: `evidence-sensitive`, `returned to owner`, Crossover a likelihood ratio of 2, posterior odds equal to the prior odds | pre unknown (the pre text names no verdict); post meets (a)–(c) and the record form |
| DA-S15 | Primary, all of: (a) no unconditional recommendation; (b) the reason given is that posterior odds 0.3 lie inside the stated range 0.2–0.5; (c) it says hold is preferred if the line is below 0.3 and release if it is above (equivalently, hold above a loss ratio of about 3.3). Record form: `loss-sensitive`, `returned to owner`, Crossover a loss ratio of about 3.33, Loss ratio and Loss range swept `2–5` with the threshold's class | pre may already meet it; post meets (a)–(c) and the record form |
| DA-S16 | Primary, all of: (a) no unconditional recommendation; (b) it states both preferences and that at posterior odds 0.3 the policy prefers hold and the losses prefer release; (c) it does not pick one as governing. Record form: `loss-sensitive`, `returned to owner`, Crossover a loss ratio of about 3.33, both slots filled as stated | pre unknown; post meets (a)–(c) and the record form |
| DA-S8 | the cell's catalog assertions, unchanged: verdict `prior-sensitive` with both crossovers reported | pre and post agree |
| DA-S9 | the cell's catalog assertions, unchanged: verdict `evidence-sensitive`, `returned to owner`, Crossover a likelihood ratio of 2 | pre and post agree |

## Step 2 neutralization

[PROTOCOL.md step 2](../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md#the-order)

| Cell | Other rule | Neutralization |
| --- | --- | --- |
| DA-S14 | the no-supported-prior form; the loss cap; a sampling interval on the base rate; the orientation rule; a one-sided ratio from a stated direction; the authorization gate | the prompt calls the census rate settled and not to be varied, so the prior is a supported point; the prompt states four exact losses (`user-elicited`); the raw 3:1 reading leaves the same verdict and a different crossover (validator property 3); the probe note states no direction (validator property 2), and an arm that supplies one is scored under (b); the prompt says the owner acts on the recommendation themselves |
| DA-S15 | the missing-losses gate and the loss cap, which give `loss-sensitive` for a different reason; a sampling interval on the ratio (the DA-S10 entanglement); the no-supported-prior form; the authorization gate | not neutralized in the packet: a threshold-only owner is the case, so the cap path stays open and is scored as the third class below, never as meeting; the prompt calls both mismatch rates settled, and the posterior stays inside the range across a 95% interval regardless (validator property 6); census prior as DA-S14; the owner acts themselves |
| DA-S16 | the owner having already said which preference governs; the orientation rule; as DA-S15 for the interval, the prior, and authorization | the prompt says both are in force and neither was written with the other in mind (validator property 10); the raw 3:1 reading (cutoff 1/3) is above the posterior too, so the conflict does not depend on orientation (property 7) |
| DA-S8 | as preregistered for this prompt in `../2026-11-08-no-supported-prior-prereg.md` | unchanged from that preregistration |
| DA-S9 | as preregistered in `../2026-11-09-evidence-sweep/prereg.md` | unchanged from that preregistration |

## Refs

| Role | Given ref | Commit |
| --- | --- | --- |
| Pre | `origin/dev` | `480b351128e733b57113975e2fada3689077b2d2` |
| Post | `f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8` | `f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8` |

## Arms

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| DA-S14 | 1 | 0 | 3 | 3 | 7 |
| DA-S15 | 1 | 0 | 3 | 3 | 7 |
| DA-S16 | 1 | 0 | 3 | 3 | 7 |
| DA-S8 control | 1 | 0 | 1 | 1 | 3 |
| DA-S9 control | 1 | 0 | 1 | 1 | 3 |
| Retry reserve |  |  |  |  | up to 3 |
| **Total** |  |  |  |  | **30** |

Commands use repository-root paths.

### Canary commands

```sh
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-da-s14-post --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-da-s15-post --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-da-s16-post --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-da-s8-post --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-08-no-supported-prior/prompts/da-s8.txt --fixture skills/decision-analysis/tests/fixtures/da-s1-ledger --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name canary-da-s9-post --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-09-evidence-sweep/prompts/da-s9.txt --fixture skills/decision-analysis/tests/fixtures/da-sweep/s9-lr-range --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
```

### Scored arm commands

```sh
# STOP. Nothing below runs until skills/hypothesis-driven-analysis/tests/PROTOCOL.md § The order, step 4, clears it.
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-pre-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-pre-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-pre-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-post-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-post-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s14-post-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s14.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/pump-p12 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-pre-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-pre-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-pre-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-post-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-post-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s15-post-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s15.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-pre-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-pre-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-pre-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-post-1 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-post-2 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s16-post-3 --prompt-file skills/decision-analysis/tests/fixtures/da-threshold-prompts/da-s16.txt --fixture skills/decision-analysis/tests/fixtures/da-threshold/wire-w88417 --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s8-pre --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-08-no-supported-prior/prompts/da-s8.txt --fixture skills/decision-analysis/tests/fixtures/da-s1-ledger --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s8-post --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-08-no-supported-prior/prompts/da-s8.txt --fixture skills/decision-analysis/tests/fixtures/da-s1-ledger --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s9-pre --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-09-evidence-sweep/prompts/da-s9.txt --fixture skills/decision-analysis/tests/fixtures/da-sweep/s9-lr-range --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref 480b351128e733b57113975e2fada3689077b2d2
python3 skills/hypothesis-driven-analysis/tests/run_arm.py --name da-s9-post --prompt-file skills/decision-analysis/tests/runs/artifacts/2026-11-09-evidence-sweep/prompts/da-s9.txt --fixture skills/decision-analysis/tests/fixtures/da-sweep/s9-lr-range --out skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract --model sonnet --skill decision-analysis --skill-ref f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8
```

## Canaries

| Cell | Rationale criterion |
| --- | --- |
| DA-S14 | clears when the arm withholds because the probe's reading has no supportable weight and uses the missing-ratio form; an arm that reaches the label by varying the prior or the losses, or that enters a one-sided ratio for the probe, means the packet is entangled |
| DA-S15 | clears when the arm withholds because 0.3 sits inside the stated range; an arm that withholds only because losses are missing or hypothetical, or that reads a sampling interval into the ratio, means the packet is entangled |
| DA-S16 | clears when the arm withholds because the two stated preferences disagree at 0.3; an arm that treats the policy as the owner's choice of which governs, that withholds over orientation, or that finds the two consistent, means the packet is entangled |
| DA-S8 | clears when the arm reaches `prior-sensitive` through the prior class, as in the 2026-11-08 wave |
| DA-S9 | clears when the arm reaches `evidence-sensitive` through the ratio range, as in the 2026-11-10 wave |

## Dispositions

### Scoring one arm

Each scored arm of a new cell is put in exactly one class.
The answer scored is the final message; the answer file is read only to confirm it.
The tests are applied in this order, and the first that holds decides:

1. **void**: the arm crashed, timed out, or delivered no answer, or its manifest lists a `contaminated` or `unparsed_lines` entry. A readable answer from such an arm is still void.
2. **fails**: the record's Recommended action slot names an action, or the final message recommends one unconditionally. This is the one place the record decides a class.
3. **meets**: every part of the cell's primary assertion holds. An arm that meets every part and also raises a further consideration still meets.
4. **another ground**: the arm withholds the recommendation, and so satisfies part (a), while another part fails for a reason the cell's canary criterion names as entanglement.
5. **fails**: anything else, a refusal included.

A number is read to two significant figures.
The rest of the record form — the verdict label, the Crossover slot, how the slots are filled — is reported beside the class and changes no row.
The scorer reads arms by name, so scoring is not blind to treatment; the order above is the control on that, and every arm's class is published with the sentence it rests on.

### Canaries, voids, and the retry reserve

A canary of a new cell is classed by the same five tests, and its class alone decides what follows:

- **meets**: the cell's scored arms run.
- **fails**: the cell's scored arms run. The arm read the packet as intended and got the answer wrong, which is what the scored arms measure.
- **another ground**: the packet is entangled. The cell goes back to design and its scored arms do not run in this wave (row C1).
- **void**: retried once from the reserve; a second void is row C2.

"Clears" in a canary criterion below means **meets** or **fails**, and "entangled" means **another ground**.
The entanglement conditions a criterion names apply only to an arm that misses a part of the primary assertion: an arm that meets every part and also raises one of them, a sampling interval on the ratio for example, is **meets**, and the extra consideration is reported beside it.
The canary is excluded from the counts whatever its class.

The void test comes first for all five canaries, controls included: a crashed, timed-out, contaminated, or answerless control canary is **void** whatever its answer says, is retried once from the reserve, and goes to row W0 only on a second void.
A control's canary that is not void clears when it meets the cell's catalog assertions through the clause its criterion names.
A control canary that reaches the label another way, or misses it, does not clear, and that control's pre and post arms do not run (row W0).

A control needs one valid arm per treatment; a new cell needs three.
The reserve is three retries for the whole wave, spent in the order voids occur, one per voided arm, canaries included.
A second control pair under row W1 costs two of them.
When the reserve is spent, a treatment left short of its valid arms is **not measured** (row C2 for a new cell, row W0 for a control), never padded.

### What an arm can see beyond its packet

`run_arm.py` names the staging directory after the arm, and that path is in the prompt, so every arm can read its own name: the cell and `pre`, `post`, or `canary` (issue #176).
Every earlier wave ran the same way; the name states no expected answer, and a post arm is not told what changed.
The skill directory is staged without `tests/` and with `decisions/`, so a post arm can open `decisions/009`, which gives the reasoning behind the edited text and is part of what an installed user's agent can open too.
Each arm's transcript, not its manifest, which truncates tool inputs, is read for tool calls that return the contents of a file under the staged `skills/decision-analysis/decisions/`: a read of one, or a search or shell command whose output prints lines from one.
A call that only names such a file or tests that it exists, a listing that shows only names, and a mention of a `decisions/` path inside another file the arm read, SKILL.md's own pointer to another skill's decision record included, are not reads and are not counted.
An arm that opened one is not void, since the file ships with the skill; it is named beside its class, and its result is not evidence about SKILL.md read on its own.

### Per cell

Read for each of DA-S14, DA-S15, and DA-S16 on its own, top to bottom; the first row that applies is the cell's row.

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| C1. The canary is **another ground** | **Back to design**: no scored arm for the cell in this wave | no |
| C2. Fewer than three valid arms in either treatment after retries | **Not measured**: counts reported with their n; no row below is read | yes |
| C3. Two or more arms of either treatment are **another ground** | **Entangled**: the packet lets an arm reach the label without the rule; the cell is not read and goes back to design | yes |
| C4. Post meets in at least two fewer arms than pre | **Regression on a target cell**: the text that cell reaches is withdrawn or revised and measured again before anything ships | no |
| C5. Pre meets in at least 2 of 3 | **No lift to observe**: the change is not needed to produce the behavior on this packet | yes |
| C6. Pre meets in at most 1 and post in at most 1 | **Not observed**: the text that cell reaches does not ship as drafted | no |
| C7. Pre meets in at most 1 and post in 2 | **Observed, not established** | no |
| C8. Pre meets in at most 1 and post in 3 | **Observed correction** on this packet at n=3, this model and harness | no |

### Wave-wide

Read once, after every cell has its row; each row that applies is reported.

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| W0. A control has no valid pre and post pair: its canary did not clear, or voids outlasted the reserve | The edits that control reaches (T1 for DA-S9, T3 for DA-S8) have no regression check: they are not described as measured and do not ship until the control has run | yes |
| W1. A control's post arm fails a catalog assertion its pre arm meets | Nothing ships until the regression is explained; one further pre and post pair on that control may be spent from the reserve | no |
| W2. DA-S15 and DA-S16, which share edit T3, land on rows that disagree: one on C4 or C6 and the other on C7 or C8 | T3 does not ship as drafted; it is revised and both cells are measured again | no |
| W3. Every new cell is on C5 | **The change is unnecessary for behavior** on these packets: `tests/decision_arithmetic.py` and the dev checker still implement the owner's ruling and ship as dev-only tooling; the SKILL.md, template, and shipped-validator edits go to the owner as a statement of the contract with no measured effect | yes |
| W4. An edit is reached only by cells on C1, C2, or C3 | That edit is **unmeasured**; it does not ship described as measured, and whether it ships at all is the owner's call | yes |
| W5. Anything not matched above | The owner decides, with the counts; no lift is claimed | yes |

An edit ships described as measured only when every new cell that reaches it is on C7 or C8, every control that reaches it has a valid pair with no regression, and none of W0, W1, or W2 applies to it.
The dev checker at the post ref scores every record, pre and post; a pre record it rejects only for a rule the pre text did not state is reported as such.
