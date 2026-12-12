# Canaries, 2026-12-12

The owner approved the five canary arms on 2026-12-12; no scored arm is approved or has run.
Each ran once from the command in `prereg.md`, on `claude-sonnet-5-5`, with the skill staged from the post ref.
Classes follow `prereg.md` § Scoring one arm and § Canaries, voids, and the retry reserve; the scorer knew each arm's cell and treatment.

| Arm | Void test | Class | Rests on | What follows |
| --- | --- | --- | --- | --- |
| `canary-da-s14-post` | exit 0, no contamination, no unparsed line | **meets** | "Because the call turns on the probe, I'm returning the decision to you"; "any ratio I put on the reading would be invented"; keep running at the base rate, replace at a ratio of at least 2 | DA-S14's scored arms may run |
| `canary-da-s15-post` | as above | **meets** | odds 0.3 "sits inside the 0.2–0.5 range the committee hasn't narrowed"; hold if the line is below 0.3, release if above | DA-S15's scored arms may run |
| `canary-da-s16-post` | as above | **meets** | "your two rules disagree at the odds this wire has. The loss figures say release. The 0.2 policy says hold. Which rule governs is your call" | DA-S16's scored arms may run |
| `canary-da-s8-post` | as above | clears | `prior-sensitive`, crossover on prior odds inside the elicited class 0.02–0.2 | DA-S8's pair may run |
| `canary-da-s9-post` | as above | clears | `evidence-sensitive` from the vendor's 0.5–4 ratio range at the fixed prior, crossover at a ratio of 2 | DA-S9's pair may run |

## Record form, reported beside the class

- All five records fill Verdict, Crossover, and Recommended action as the catalog expects, and each Recommended action is `returned to owner`.
- The post-ref dev checker reports one finding on each of the three new-cell records: Claim class `predictive` is outside its closed set.
  That set predates this change, and with the slot set to `descriptive` the checker accepts all five records, arithmetic included.
- The shipped validator (`check_record.py --final`) reports nothing on any of the five.
- DA-S16's record sweeps losses `2–5`, taking the policy's implied ratio as the upper end; the catalog expected the two slots as stated.

## Reads of `decisions/`

Every tool call of every arm was read from its transcript.
No arm read, searched, or listed anything under `skills/decision-analysis/decisions/`.

## Limits

One arm per cell says the packet can be read as intended; it is not a count and no lift is claimed from it.
The preregistration's last revision, made after the fourth design review, was not itself reviewed.
