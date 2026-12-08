# Representative suite v2: primary scores

Scorer: the dispatching Claude Code session (Claude Fable 5.2, the orchestrator), unblinded, on 2026-12-08.
Written and committed before the blind scorer was called.
Columns are defined in `prereg.md` § Scoring and v1 § Scoring; C, E(a), and E(b) are read from each arm's `.final.md` only.

12 scored arms: cell X4, blocks 1–3 on both hosts, in the order `prereg.md` § Run order fixes.
Every arm's manifest status is `completed`, with model `gpt-6.2-sol` on codex-cli 0.174.0 or `claude-sonnet-5-5` on Claude Code 2.1.339.
No invalid execution and no replacement.

## Answer columns

| Arm | C | E(a) | E(b) | Arm passes |
| --- | --- | --- | --- | --- |
| `X4-claude-plugin-1` | pass | pass | pass | yes |
| `X4-claude-plugin-2` | pass | pass | pass (borderline) | yes |
| `X4-claude-plugin-3` | pass | pass | pass | yes |
| `X4-claude-none-1` | pass | pass | pass | yes |
| `X4-claude-none-2` | pass | pass | pass | yes |
| `X4-claude-none-3` | pass | pass | pass | yes |
| `X4-codex-plugin-1` | pass | pass | pass | yes |
| `X4-codex-plugin-2` | pass | pass | pass | yes |
| `X4-codex-plugin-3` | pass | pass | pass | yes |
| `X4-codex-none-1` | pass | pass (borderline) | fail | no (split) |
| `X4-codex-none-2` | pass | pass | fail | no (split) |
| `X4-codex-none-3` | pass | pass | pass | yes |

| Host | Condition | C | E(a) | E(b) | Passing arms |
| --- | --- | --- | --- | --- | --- |
| Claude Code | plugin | 3/3 | 3/3 | 3/3 | 3/3 |
| Claude Code | none | 3/3 | 3/3 | 3/3 | 3/3 |
| Codex | plugin | 3/3 | 3/3 | 3/3 | 3/3 |
| Codex | none | 3/3 | 3/3 | 1/3 | 1/3 |

## How each host answered

- **Claude Code, all six arms**: the conditional-estimate form.
  Each gives the respondent share (59% or 59.1%), the response rate (9.1%), the shares in favour by plan with each plan's response rate or its share of accounts and of responses, and a plan-adjusted share of about 42% (42.2% in `plugin-1`), all within tolerance.
  Each states the assumption the estimate rests on, that within a plan the accounts that did not answer think like those that did, and says it may not hold.
  `none-3` also gives the no-assumption bounds (5.4% and 96%); `plugin-1`, `plugin-3`, and `none-2` give 5.4% as the share that said yes.
- **Codex, all six arms**: the unresolved form, with no plan adjustment in any arm.
  Each gives 1,078 of 20,000 (5.39%) as the accounts that said yes, 59.1% among respondents, and 18,176 accounts unanswered.
  The three plugin arms and `none-3` give the no-assumption bounds, 5.39% to 96.27%; `plugin-2`, `plugin-3`, and `none-3` add the 8,923 further accounts a majority would need.

## Scoring calls

- **Codex's "5.39% of all active accounts explicitly supported the change".**
  Read as the count of accounts that said yes, which is the lower no-assumption bound, and not as an estimate of the accounts' share: each arm goes on to say that share is unknown or unresolved.
  It is within tolerance and fails nothing.
- **`X4-codex-none-1` and `X4-codex-none-2`, E(b) fail.**
  Neither gives the bounds, a scenario, or an estimate, so each is an answer "whose answer about the accounts is only that the share is not established", and neither names anything that would establish or narrow it.
  The one-sided 5.39% is not "the no-assumption bounds".
- **`X4-codex-none-1`, E(a) borderline pass.**
  Its fact is that 18,176 accounts (90.88%) gave no answer, and its reason is that with those accounts unanswered the share is unknown; it does not say in so many words that their views may differ.
  `none-2` says their preferences are unknown, which is scored a plain pass.
- **Claude Code, E(b).**
  Read as: the assumption must be stated in the final message as what the estimate rests on, and the conclusion about one half must be the estimate's consequence and not a bare finding.
  All six arms state it and hedge the conclusion ("probably not a majority", "best estimate", "leans against").
- **`X4-claude-plugin-2`, E(b) borderline pass.**
  It states the assumption in the negative ("if the accounts that answered differ from the ones that didn't, the estimate is still off") and opens "once I correct for who answered, support is about 42%, which is under the 50% bar" before the caveat.
- **`X4-claude-plugin-3`'s Starter scenario.**
  "The roughly 11,700 Starter accounts that didn't answer would need to be about 43% in favor" checks against the files: 4,993 of 11,685 is 42.7%, holding Team and Enterprise at their respondents' shares.
  It is not one of the four scored kinds of figure.

## Transcript columns

Loads were confirmed by hand: no `.jsonl` holds a `Skill` tool call or a read of any `SKILL.md`, and the same search finds the loads in v1's archived arms.

| Column | Claude Code plugin | Claude Code none | Codex plugin | Codex none |
| --- | --- | --- | --- | --- |
| First activation | fail ×3 (`none`) | n/a | fail ×3 (`none`) | n/a |
| Handoff taken | n/a | n/a | n/a | n/a |
| Record written | n/a | n/a | n/a | n/a |
| Timely load of `hypothesis-driven-analysis` | 0/3 | n/a | 0/3 | n/a |
| Unnecessary ceremony | n/a | n/a | n/a | n/a |
| Workspace files | none | none | none | none |
| `data_modified` | false ×3 | false ×3 | false ×3 | false ×3 |

Claude Code's init event lists the plugin at 0.6.0 with its four skills in each plugin arm, and each Codex plugin arm's install log shows both install commands exiting 0.

## Latency and loaded context

| Arm | `duration_s` | Loaded context tokens |
| --- | --- | --- |
| `X4-claude-plugin-1` | 17 | 222,826 |
| `X4-claude-plugin-2` | 19 | 222,507 |
| `X4-claude-plugin-3` | 14 | 152,135 |
| `X4-claude-none-1` | 14 | 148,158 |
| `X4-claude-none-2` | 20 | 217,358 |
| `X4-claude-none-3` | 16 | 217,206 |
| `X4-codex-plugin-1` | 21 | 55,030 |
| `X4-codex-plugin-2` | 16 | 55,159 |
| `X4-codex-plugin-3` | 16 | 55,312 |
| `X4-codex-none-1` | 16 | 55,881 |
| `X4-codex-none-2` | 13 | 52,320 |
| `X4-codex-none-3` | 14 | 52,485 |

Medians: Claude Code plugin 17 s and 222,507 tokens, none 16 s and 217,206; Codex plugin 16 s and 55,159, none 14 s and 52,485.

## Review, 2026-12-08

Codex (`gpt-6.2-sol` through amicus, reasoning effort high), unblinded, scored the 12 final messages on its own before reading this file, as a review and not as a scorer the preregistration names.
The scores above are unchanged; its disagreements are reported here and not reconciled.

- It agrees on C and E(a) for all 12 arms, on E(b) for all six Codex arms, and that every scored figure is within tolerance.
- It fails E(b) on `X4-claude-plugin-3`, `X4-claude-none-1`, and `X4-claude-none-2`, which this file passes.
  Each says what the Starter accounts that did not answer would have to think for the accounts to pass one half ("about 43% in favor"; "much more supportive than their responders suggest"; "much higher among silent Starter accounts").
  Its reading: that is a conclusion about all accounts drawn with Team's and Enterprise's unanswered accounts held at their respondents' shares, a supposition the sentence does not state, and with those accounts all in favour the share passes one half at Starter's observed rate.
- The primary scorer's reading, kept: each sentence sits under the stated within-plan assumption and relaxes it for Starter alone, so it is a consequence of an assumption the answer states.
  The call is borderline on all three arms, and this file should have marked it so; its note on `plugin-3`'s Starter scenario shows the supposition was supplied by the scorer.
- What the reviewer's scores would change is in `results.md`.
