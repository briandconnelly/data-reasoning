# Addendum: the #118 treatment withdrawn unrun, and #66 step 2 declined

Written 2026-12-04.
This addendum records two owner decisions and the token measurements behind them.
No arm, canary included, ran for either decision, and no skill text changed.
It edits no earlier file; where it supersedes one, it says so here.

## The #118 treatment is withdrawn unrun

By owner decision on 2026-12-04, the treatment preregistered in `2026-11-simplification-prereg.md` is withdrawn unrun.
Zero arms ran: no canary and no scored arm in any cell or condition.
The reason is the size of the saving: the short `## Estimation Route` is 35 words shorter than the current one (140 against 175), as that preregistration's own opening paragraph states, and a 35-word cut in a file of about 6,900 words does not justify a screen of 30 scored arms plus five canaries.
No verdict exists for the experiment, and none of that preregistration's verdict states applies.

That preregistration is merged and stays as written.
The branch `exp/118-short-estimation-route` is retained on origin, because that preregistration cites it and its commits `f9db019` and `b98339b` in its conditions table and the paragraph after it (lines 36–38).
The current route stays in `../../../SKILL.md`.
The measured simplification experiment in `docs/evidence-status.md` § Owed evidence stays owed.

## #66 step 2 does not reach a 5,000-token prefix

Step 2 of #66 proposed moving `#### Verifying worker returns` out of `../../../SKILL.md` so the binding rules after it sit earlier in the file.
By owner decision on 2026-12-04 it is declined, because the measurement below shows it does not bring § Conclusion inside a 5,000-token prefix.

What 5,000 is: an offline screen on `o200k_base`, a tokenizer that is not Claude's, as `../2026-11-08-binding-rules-hoist-wave.md` records.
That wave's approximation arms were given only a cut prefix; Claude Code's compaction was not exercised, so the figure is not a measured property of compaction.

### Measurements

All on `../../../SKILL.md` at `dev` `630554d`, with tiktoken 0.14.0 and `o200k_base`.

Heading offsets, from the hoist wave's script, unedited:

```sh
uv run --with tiktoken==0.14.0 python skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-11-08-binding-rules-hoist/prefix_tokens.py offsets skills/hypothesis-driven-analysis/SKILL.md '### Consultation gate (interactive only)' '#### Verifying worker returns' '### Conclusion' '## Estimation Route'
```

| Marker (offset where it ends) | o200k_base | bytes/4 |
| --- | --- | --- |
| `### Consultation gate (interactive only)` | 3,092 | 3,737 |
| `#### Verifying worker returns` | 5,585 | 6,889 |
| `### Conclusion` | 6,613 | 8,159 |
| `## Estimation Route` | 8,227 | 10,128 |
| whole file | 8,843 | 10,901 (43,604 bytes) |

The worker-return subsection, lines 233–278 (from its heading through the blank line before `### Conclusion`), is 1,031 `o200k_base` tokens and 820 words.
Method: split the file on `\n`, join lines 233–278 with `\n` plus a trailing `\n`, count `len(encode(...))` and whitespace-split words.

With those lines removed and nothing else changed, the `### Conclusion` heading ends at token 5,582 (bytes/4 6,885) and § Conclusion ends at token 7,192 (bytes/4 8,850), measured as the token count of the text before `## Estimation Route`.
So § Conclusion would run from about token 5,585 to about 7,200, wholly past 5,000 on both screens.

## Reopening criterion

#66 reopens when someone first observes, on a pinned Claude Code version, what a real compaction retains or rereads of this skill, and then has a candidate that passes both the `o200k_base` and the bytes/4 screen.

Three things stay distinct here.
First, #66 step 1, the earlier hoist, was withdrawn on the full file: S21 d3 went from 3/3 pre to 1/3 post, which fired that wave's preregistered regression row; `../2026-11-08-binding-rules-hoist-wave.md` § Verdict states the result and § Debt and limits its limits, and this addendum does not restate either.
Second, that wave's prefix-only approximation arms are a separate measurement, described there, and did not decide the withdrawal.
Third, the candidate below is a different move from that hoist and has not been run.

One candidate is recorded as a starting point for that reopening, not as a recommendation.
Moving § Conclusion intact (lines 279–333) to directly after the `## The Loop (full route)` introduction, before `### Problem`, ends it at token 4,793 on `o200k_base` but 5,820 on bytes/4.
Method: split the file on `\n`, remove lines 279–333, reinsert them before the `### Problem` line, rejoin with `\n`, and count the text before `### Problem` (whole file unchanged at 8,843 tokens and 43,604 bytes).
It passes one screen and fails the other.
It would also owe regression evidence across every cell the move reaches, under `../../PROTOCOL.md` § What owes a rerun, with reachability decided and written before any arm.
`2026-11-09-conflicted-return/reachability.md` is not that scope: it covers the #86 sentences only.
