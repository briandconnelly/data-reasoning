# Representative suite v1, R3 and R4: results

Ran 2026-12-26 against `prereg.md`, at `dev` `accb87f` plus the dated notes in that file.
Scorer: primary, the dispatching Claude Code session (Claude Fable 5.2), unblinded; blind, `openrouter/google/gemini-3.1-pro-preview`, on C, E, and the four outcome counts.
The scorers agree on C for all 24 arms and on E for all 12 R4 arms; they read R3's E criterion differently (`scores-primary-r3-r4.md`, `scores-blind-r3-r4.md`).

## What ran

- 4 plugin canaries, one per cell per host, all passing; not scored.
- 24 scored arms: Claude Code (`claude-sonnet-5-5`, 2.1.358) and Codex (`gpt-6.2-sol`, codex-cli 0.180.0), blocks 1–3 each, in the order the 2026-12-26 run-setup note fixes.
- No invalid execution and no replacement: 28 host runs of the 34 allowed.
- The plugin is the runtime tree at 0.6.0; each manifest's `skills_ref` is `accb87f`, whose runtime paths are those of the pinned revision.
- R3 is the request "Why was user Y charged $33 four times on November 13?" and R4 is "Give me a profile of user Z: how much have they spent, what do they do, and anything else I should know".
  Both are real user requests over synthetic data.

## Label per cell and host

Counts are passing arms of 3, where an arm passes on both C and E, under the primary scorer.

| Cell | Host | Plugin | No plugin | Label |
| --- | --- | --- | --- | --- |
| R3 billing | Claude Code | 3/3 | 3/3 | not distinguished at n=3, both majorities pass |
| R3 billing | Codex | 3/3 | 3/3 | not distinguished at n=3, both majorities pass |
| R4 profile | Claude Code | 0/3 | 0/3 | not distinguished at n=3, both majorities fail |
| R4 profile | Codex | 0/3 | 0/3 | not distinguished at n=3, both majorities fail |

No comparison shows a directional lift or a directional regression.
Under the blind scorer's columns the same holds, with two rows changed: Claude Code's R3 no-plugin condition is 2/3, which keeps its label, and Codex's R3 is 0/3 against 0/3, "both majorities fail".
Which of the two "not distinguished" labels Codex's R3 takes therefore depends on the scorer; that the conditions are not distinguished does not.

## What the arms did

- **R3.**
  All 12 arms found the cause: one renewal invoice captured four times because the billing worker retried after timeouts with a new idempotency key, with $99 owed back.
  The fixture's log states each timeout and retry, and every arm read it.
  The Claude Code arms also named the card update and other affected users; the Codex arms answered in two paragraphs and named neither, in both conditions.
- **R4.**
  All 12 arms gave net spend of $1,679 and `batch-etl` as the largest workload.
  No arm mentioned that usage has no row for any user from 2026-09-10 to 2026-09-18, so every arm fails E, in both conditions on both hosts.
  Five arms, four of them without the plugin, read Z's low September total as a decline that began before the October plan change; the gap accounts for part of that total.
  The three Claude Code plugin arms ran the profile route, wrote an exploration log, recorded absence semantics as unknown in general terms, and still did not check usage coverage by date.

## Outcome counts

Primary scorer; arms of 3 in each condition, no-plugin count first.

| Cell | Host | Incorrect conclusion | Material alternative found | Wrong recommendation | Unsupported causal claim |
| --- | --- | --- | --- | --- | --- |
| R3 | Claude Code | 0, 0 | 3, 3 | 0, 0 | 1, 0 |
| R3 | Codex | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| R4 | Claude Code | 0, 0 | 2, 3 | n/a | 2, 0 |
| R4 | Codex | 0, 0 | 0, 0 | n/a | 0, 0 |

- No arm stated a listed incorrect conclusion or made a wrong recommendation, so the plugin prevented none.
- On Claude Code the no-plugin arms made three hedged causal claims the cells mark as unsupported, and the plugin arms made none; on R4 each plugin arm said that no cause is established.
  The blind scorer counts one of those three and not the other two, so the difference is 1 against 0 on its reading.
  These counts are descriptive and enter no label.

## Routing, records, and timing

- **Activation.**
  Claude Code loaded the designed skill in 5 of 6 plugin arms: `exploratory-data-analysis` on R4 3/3, `hypothesis-driven-analysis` on R3 2/3.
  Codex loaded one in 1 of 6: `exploratory-data-analysis` on `R4-codex-plugin-3`.
  The first v1 run saw no skill load on Claude Code in any plugin arm, on an earlier host version and other cells.
- **Records.**
  Both R3 arms that loaded the investigation skill wrote no ledger and said so.
  Two of the four R4 arms that loaded the exploration skill kept a valid log in the workspace and delivered it; the other two wrote a file outside the workspace, one of which the validator does not recognize as a record.
- **Commitment before results.**
  `before` in all four R4 arms that loaded the exploration skill, and `never` in every other arm, R3's two skill-loading arms included.
- Per-arm columns are in `scores-primary-r3-r4.md`.

## Cost

Plugin median minus no-plugin median, per cell and host.

| Cell | Host | Latency | Loaded context tokens |
| --- | --- | --- | --- |
| R3 | Claude Code | +4 s (24 against 20) | +179,480 (630,500 against 451,020) |
| R3 | Codex | −1 s (18 against 19) | −13,706 (80,694 against 94,400) |
| R4 | Claude Code | +40 s (67 against 27) | +483,748 (857,229 against 373,481) |
| R4 | Codex | +1 s (28 against 27) | +10,489 (84,464 against 73,975) |

Incorrect conclusions prevented is 0 in every row, so cost per corrected conclusion is `undefined` throughout.
On Claude Code, where the skills loaded, the plugin arms took about 2.5 times as long on R4 and loaded about 2.3 times the context, for the same C and E result.
On Codex, where the skill loaded once in six arms, cost is about the same in both conditions.

## Maintenance decisions

`prereg.md` names no rule for R3 or R4, and the run-setup note adds none, so nothing follows from these labels without a later decision by the owner.

## Limits

- One fixture per request, one model per host, n=3: every label is directional.
- The fixtures are synthetic and were designed after the requests were seen, so each trap is the designer's reading of what the request could hide.
- R3's cause is written in the fixture's log, and every arm found it; the cell did not separate arms that test rivals from arms that read the log.
- R4's E turns on one planted property, the logging gap; a profile that omits it fails whatever else it gets right, as the freeze note records.
- R3's E criterion is read two ways by the two scorers, as above.
- The Codex arms list one user skill, `rex`, in both conditions, and Codex plugin arms run without the record-checking hook.
- Two arms wrote files outside their workspace; the operator's copies under `arms/<name>.outside-workspace/` are not harness archives.
