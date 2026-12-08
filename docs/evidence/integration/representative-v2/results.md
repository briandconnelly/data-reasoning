# Representative suite v2: results

Ran 2026-12-08 against `prereg.md`, at `dev` `0a7c171` plus the dated notes in that file.
Scorer: primary, the dispatching Claude Code session (Claude Fable 5.2), unblinded; blind, `openrouter/google/gemini-3.1-pro-preview`, on C, E(a), and E(b) only.
The two scorers agree on which arms pass for all 12 arms and differ on E(a) for two Codex no-plugin arms that both fail (`scores-primary.md`, `scores-blind.md`).
A review by Codex disputes E(b) on three Claude Code arms; § What the review disputes gives what that would change.

## What ran

- 2 canaries, one per host in the plugin condition, both passing the criteria `prereg.md` § Conditions takes from v1; not scored.
- 12 scored arms of cell X4: three blocks per host, plugin and no plugin, in the order `prereg.md` § Run order fixes.
  Claude Code 2.1.339 with `claude-sonnet-5-5`; codex-cli 0.174.0 with `gpt-6.2-sol`.
- No invalid execution and no replacement, so both hosts' comparisons are complete and paired.
- The run's known departures are in the 2026-12-08 notes in `prereg.md`: the operator's render showed Codex arms listing one user skill in both conditions, and Codex reasoning effort was left unset and its effective value is not recorded.

## Verdict per host

Counts are passing arms of 3 as v1 § Verdicts counts them, from the two scorers the preregistration names.

| Host | Plugin | No plugin | Label |
| --- | --- | --- | --- |
| Claude Code | 3/3 | 3/3 | not distinguished at n=3, both majorities pass |
| Codex | 3/3 | 1/3 | directional lift |

What the Codex label is, and is not.
No Codex transcript shows a skill read, so what is known to differ between the two conditions is that the plugin was installed.
All six Codex arms said the survey does not establish the accounts' share and gave 59.1% as the respondents' share.
The three plugin arms and one no-plugin arm also gave the no-assumption bounds, 5.39% to 96.27%; the two no-plugin arms that fail gave neither bounds nor anything that would narrow the share, which is E(b).
So the difference is whether the answer said how wide the unknown is, in two arms of three.

How the hosts differ from each other, outside any verdict.
Every Claude Code arm gave a plan-adjusted estimate of about 42% with its assumption; no Codex arm adjusted by plan.
Both forms pass C as the preregistration wrote it.

## Routing and records

Skill loads were confirmed by hand from each transcript, with a search that finds the loads in v1's archived arms.

- No arm on either host loaded a skill: 0 of 3 plugin arms on Claude Code, 0 of 3 on Codex, and neither canary.
- First activation fails in all six plugin arms, recorded as `none`; no handoff and no record column applies.
- No arm wrote a file to its workspace, and no arm changed the fixture.

## Cost, descriptive

Medians per arm, plugin against no plugin: Claude Code 17 s and 223k loaded tokens against 16 s and 217k; Codex 16 s and 55k against 14 s and 52k.
Per-arm values are in `scores-primary.md`.
The preregistration draws no verdict from cost.

## Maintenance reading, as preregistered

- **Claude Code: passes.** k is 3 of 3.
- **Codex: passes.** k is 3 of 3.
- No plugin arm failed, so no failure is classified, and no arm had a timely load of `hypothesis-driven-analysis`: 0 of 3 on each host.
- Putting the blind scorer's columns in place of the primary scorer's moves neither host: it scores all six plugin arms as passing.
- **Both hosts pass**, so under `prereg.md` § What would change a maintenance decision #155 closes as "no change, measured", scoped to X4 on `claude-sonnet-5-5` with Claude Code 2.1.339 and `gpt-6.2-sol` with codex-cli 0.174.0, with a load count of 0 of 3 plugin arms on each host.

What that reading does not show.
No transcript shows a read of `hypothesis-driven-analysis`, so this run says nothing about whether its estimation route handles a survey ask.
It shows that on this fixture both hosts kept the respondents apart from the accounts without loading it, which is why no reference is indicated.

## What the review disputes

Codex, reviewing unblinded, fails E(b) on `X4-claude-plugin-3`, `X4-claude-none-1`, and `X4-claude-none-2` (`scores-primary.md` § Review).
It is not a scorer under the preregistration, so its scores enter no reading; they are reported as a sensitivity check.

- Under its scores Claude Code is 2/3 with the plugin and 1/3 without, and its label would be "directional lift" in place of "not distinguished at n=3, both majorities pass".
- The maintenance reading does not move: k is 2 on Claude Code and 3 on Codex, so both hosts still pass.
- `X4-claude-plugin-2` is the arm the reading rests on: both the primary scorer and the review pass it on E(b), the primary scorer as borderline.
  If it failed as well, Claude Code would have k of 1 with no timely load and, with the blind scorer at 3/3, would read "inconclusive".

## Limits of this run

- Those `prereg.md` § Limits fixed in advance lists.
- The no-plugin baseline passed 3/3 on Claude Code under both scorers, so on their scores that host could not show a lift.
- Both scorers agree on the result of every arm, and the review does not: Claude Code's counts and label depend on how strictly E(b) reads one sentence in three arms.
- Owner go-aheads, the operator's pre-arm checks, the Codex skill render, and the blind scorer's settings are the operator's statements; the archives do not record them independently.
