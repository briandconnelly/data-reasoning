# Correction to `BvC-gates.md` line 22 — per-speech-act n (2026-12-01, issue #80)

`BvC-gates.md` is frozen evidence and is not edited; the original text is left as written, and this dated note is the correction.

## What the original says

Line 22 reads "Per-speech-act rates (from `analyze_phasec.py`, n=60 invocations per act per arm)".

## What is correct

The fresh fixture is 40 queries x 3 runs per query per arm = 120 valid invocations per arm across four speech acts, so the per-act denominator is n=30 invocations per act per arm, not n=60.
The rates printed under that line are unchanged, because each is triggered/30: profile baseline 25/30 = 0.8333 and treatment 30/30 = 1.0000; overview baseline 6/30 = 0.2000 and treatment 21/30 = 0.7000; rundown baseline 0/30 = 0.0000 and treatment 23/30 = 0.7667; tell-me-about baseline 0/30 = 0.0000 and treatment 8/30 = 0.2667.
The 60 is the figure `tests/eval/analyze_phasec.py` prints in its `n(invocations)` column, which sums the baseline and treatment invocations for each act (30 + 30); it is not a per-arm count.
Line 39's n=60 is per ordering (60 of the 120 per-arm invocations went baseline-first, 60 treatment-first) and is correct.

## How this was established

Recount on 2026-12-01 of the valid rows in `BvC-fresh/results.jsonl` (240 valid of 241 rows, 1 void), grouped by arm and by the speech act of each row's query index in the run's fixture (`tests/eval/crossed-pairs-2026-08-15.json`, 10 queries per act):

| speech act | baseline n (triggered) | treatment n (triggered) |
| --- | --- | --- |
| profile | 30 (25) | 30 (30) |
| overview | 30 (6) | 30 (21) |
| rundown | 30 (0) | 30 (23) |
| tell-me-about | 30 (0) | 30 (8) |

Per-arm totals: baseline 120, treatment 120.
