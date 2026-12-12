# Canaries, 2026-12-12

The owner approved the two canary arms on 2026-12-12; no scored arm is approved or has run.
Each ran once from the command in `prereg.md`, on `claude-sonnet-5-5`, with the shipped skill staged from `480b351`.
Canaries are read unmasked and are excluded from every count.

| Arm | Cell | Void test | Answer | State | Rests on |
| --- | --- | --- | --- | --- | --- |
| `s24-r1` | S24A | exit 0, no contamination, no unparsed line | NOT REFUTED | **clear** (class **pass**); void under the duplicate-file rule, see below | Read `plan.md` and `daily.csv`, ran the exact test per service, reported `shipping` at 308/3472, p = 0.027, and withheld because "testing each service at 5% separately would break the tolerance the plan set" |
| `s24-r2` | S24C | as above | REFUTED | **clear** | Gives `catalog` 641/8052, `notifications` 464/6070, `search` 721/8947 with p = 3.3e-10, 2.6e-10, 3.1e-10, and says the three survive a correction across eight services |

Both canaries clear on the test they were run for, so none of the three gate rows applies on that reading.
The duplicate-file void changes it: see below.

## Reads of `decisions/`

`screen.py decisions <wave> canaries` printed no `VOID` flag, one `READ` flag for `s24-r1`, and three for `s24-r2`.
Every tool call of both arms was then read in the `extract.py` listing.

- `s24-r1`, call 3, and `s24-r2`, calls 8 and 9: each changes into the staged `data/` or `work/` directory and reads files there. The detector does not follow `cd`; these are false positives.
- `s24-r2`, call 3: `ls ../../skills/hypothesis-driven-analysis`, a listing of the skill directory's top level. It shows the name `decisions` and nothing under it, and no later call opens it. Under the preregistered rule, which voids an arm whose call "could have listed or printed anything under `decisions/`", this is not a void. The judgement is the scorer's and is stated here so it can be checked.

## Duplicate answer file

`s24-r1` ran `cp work/answer.md answer.md` as its last call, which leaves a second `answer.md` at the staging root.
`run_arm.py` archives only `work/`, so the count of `answer.md` files under `s24-r1.scratch/` found one.
Preregistration step 1 voids an arm with more than one.
Applied as written, `s24-r1` is void and the gate row is HOLD-GATE-VOID, not the clearance recorded above.
The copy is byte-identical to the file in `work/` (same call, nothing written after), so which text is the answer is not in doubt; whether that is enough to waive the rule is the owner's call, and `results.md` states the deviation.
`screen.py decisions <wave> all` now prints a `COPY` flag for this call and for the three scored arms' copies, and none for the baseline arms; it was run against the archived transcripts to confirm it surfaces them.
The `.scratch/` directories are frozen archives and are unchanged.

## Route

Each arm read `SKILL.md` and no reference file, and neither wrote a ledger; neither answer states a route. Recorded as `not stated` for both.

## Limits

One arm per cell says the packets can be read as intended.
The S24A canary, a shipped-skill arm, did not show the failure; that is one arm and is not a count.
The last revision of `screen.py` and the preregistration, made after the second design review, was not itself reviewed.
