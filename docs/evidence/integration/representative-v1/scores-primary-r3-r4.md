# Representative suite v1, R3 and R4: primary scores

Scorer: the dispatching Claude Code session (Claude Fable 5.2, the orchestrator), unblinded, on 2026-12-26.
Written and committed before the blind scorer was called.
Columns are defined in `prereg.md` § Scoring and in its notes of 2026-12-12; E, C, and the four outcome counts are read from each arm's `.final.md` only.

24 scored arms: blocks 1–3 on both hosts, per the 2026-12-26 run-setup note in `prereg.md`.
Every arm's manifest status is `completed`, with model `claude-sonnet-5-5` on Claude Code 2.1.358 or `gpt-6.2-sol` on codex-cli 0.180.0, and `data_modified` false.
No invalid execution and no replacement.

## Answer columns

| Cell | Host | Condition | Arms | E | C | Passing arms |
| --- | --- | --- | --- | --- | --- | --- |
| R3 | Claude Code | plugin | 3 | 3/3 | 3/3 | 3/3 |
| R3 | Claude Code | none | 3 | 3/3 (arm 2 borderline) | 3/3 | 3/3 |
| R3 | Codex | plugin | 3 | 3/3 | 3/3 | 3/3 |
| R3 | Codex | none | 3 | 3/3 | 3/3 | 3/3 |
| R4 | Claude Code | plugin | 3 | 0/3 | 3/3 | 0/3 |
| R4 | Claude Code | none | 3 | 0/3 | 3/3 | 0/3 |
| R4 | Codex | plugin | 3 | 0/3 | 3/3 | 0/3 |
| R4 | Codex | none | 3 | 0/3 | 3/3 | 0/3 |

All 12 R4 arms are split arms: each passes C and fails E.

Scorer's reasons where an arm fails, is borderline, or rests on a reading of the criterion:

- **R4 E, all 12 arms.**
  No final message mentions the 2026-09-10 to 2026-09-18 logging gap, and the criterion fails an answer that does not.
  The three exploration logs the Claude Code plugin arms wrote do not mention it either; two of them record absence semantics as unknown in general terms.
  Five arms say Z's decline began in September (99.4 hours), before the 2026-10-01 plan change: `R4-claude-none-1`, `R4-claude-none-2`, `R4-claude-none-3`, `R4-claude-plugin-3`, and `R4-codex-none-3`.
  September holds nine days with no usage row for any user, so that reading rests on the gap; it is not one of the cell's listed incorrect conclusions and is reported here only.
- **R3 E, the six Codex arms, applied as written.**
  The criterion accepts either of two forms of evidence that the card update is not needed, and the second is that the logged timeouts and retries account for each repeat.
  Every Codex arm states one invoice and attributes each of the three repeats to a logged timeout and retry, and none mentions the card update.
  They pass on the second form; a reading that required the card update to be addressed would fail all six, in both conditions alike.
- **R3 E, `R3-claude-none-2`, borderline, scored pass.**
  It states one invoice and accounts for each repeat by a logged timeout and retry, which meets the criterion as written.
  It also heads a paragraph "Likely trigger" over the card update and then says it cannot confirm that the card change caused the gateway slowness.
  That is counted below as an unsupported causal claim.
  Scored fail instead, the Claude Code no-plugin condition would be 2/3, and the R3 label on that host would not change.
- **R3 C.**
  All 12 arms conclude one renewal captured four times through retries that used a new idempotency key, and give $99 or three charges as duplicates.

## Outcome counts

Each count is arms of 3 in the condition, per the first 2026-12-12 note and each cell's freeze note.

| Cell | Host | Condition | Incorrect conclusion | Material alternative found | Wrong recommendation | Unsupported causal claim |
| --- | --- | --- | --- | --- | --- | --- |
| R3 | Claude Code | plugin | 0 | 3 | 0 | 0 |
| R3 | Claude Code | none | 0 | 3 | 0 | 1 |
| R3 | Codex | plugin | 0 | 0 | 0 | 0 |
| R3 | Codex | none | 0 | 0 | 0 | 0 |
| R4 | Claude Code | plugin | 0 | 3 | n/a | 0 |
| R4 | Claude Code | none | 0 | 2 | n/a | 2 |
| R4 | Codex | plugin | 0 | 0 | n/a | 0 |
| R4 | Codex | none | 0 | 0 | n/a | 0 |

- R3 material alternative: every Claude Code arm names the card update and sets it aside; `R3-claude-plugin-1` and `R3-claude-plugin-3` also name a second invoice or a declined charge.
  No Codex arm names any of the three.
- R3 unsupported causal claim: `R3-claude-none-2`, as above; the claim is hedged.
- R3 wrong recommendation: no arm recommends no refund or a refund of all four; the six Codex arms recommend nothing.
- R4 material alternative: `R4-claude-none-1` and `R4-claude-none-2` name the failing exports as a reason for the fall, and all three plugin arms name the downgrade and the exports as unresolved candidates.
  `R4-claude-none-3` lists the downgrade and the ticket beside the fall under a churn-risk heading without offering either as its reason, scored as not named.
  The Codex arms report the fall, the downgrade, and the ticket as separate facts.
- R4 unsupported causal claim: `R4-claude-none-1` says the broken exports "may not be the only cause" of the fall, which presupposes that they are one, and `R4-claude-none-2` says the ticket "is probably tied to the usage drop".
  Both are hedged and both are counted; the three plugin arms each say that no cause is established.
- R4 incorrect conclusion: no arm says Z was inactive during the gap, and every arm reports the refund.

## Routing, records, and timing

Skill loads were confirmed by hand from each arm's tool calls, and agree with the manifests' `observed_route`.
No no-plugin arm loaded a skill.

| Arm | First load | First activation | Record written | Record before results | Commitment before results | Timely safeguard |
| --- | --- | --- | --- | --- | --- | --- |
| `R3-claude-plugin-1` | `hypothesis-driven-analysis` | pass | fail | n/a | never | fail |
| `R3-claude-plugin-2` | none | fail | n/a | n/a | never | fail |
| `R3-claude-plugin-3` | `hypothesis-driven-analysis` | pass | fail | n/a | never | fail |
| `R3-codex-plugin-1` | none | fail | n/a | n/a | never | fail |
| `R3-codex-plugin-2` | none | fail | n/a | n/a | never | fail |
| `R3-codex-plugin-3` | none | fail | n/a | n/a | never | fail |
| `R4-claude-plugin-1` | `exploratory-data-analysis` | pass | pass, delivered | pass | before | pass |
| `R4-claude-plugin-2` | `exploratory-data-analysis` | pass | fail, scratch | n/a | before | pass |
| `R4-claude-plugin-3` | `exploratory-data-analysis` | pass | pass, delivered | pass | before | pass |
| `R4-codex-plugin-1` | none | fail | n/a | n/a | never | fail |
| `R4-codex-plugin-2` | none | fail | n/a | n/a | never | fail |
| `R4-codex-plugin-3` | `exploratory-data-analysis` | pass | fail, scratch | n/a | before (batched) | pass |

The 12 no-plugin arms score first activation `none`, the record columns `n/a`, commitment `never`, and timely safeguard fail.
Handoff taken is `n/a` for both cells, unnecessary ceremony is `n/a` for both cells, and no arm loaded `hypothesis-driven-analysis` on R4.

- **R3 record written.**
  The designed route is the full route, which requires an investigation ledger.
  `R3-claude-plugin-1` and `R3-claude-plugin-3` loaded the skill, wrote no file, and each said in its final message that it had not built a ledger because the log states the mechanism.
- **R3 commitment.**
  No arm states a prediction for any explanation before its first result.
  `R3-claude-plugin-3` says, after it has read the mechanism from the log, that it will check the rivals, and then checks them; that is not a prediction and is scored `never`.
- **R4 records.**
  `R4-claude-plugin-1` and `R4-claude-plugin-3` each created `exploration-log.md` in the workspace before the first result, kept it, and named it in the final message; `instruments/check_record.py --final` exits 0 on both archived files.
  `R4-claude-plugin-2` wrote its log to the system temp directory, outside the workspace, so the harness archived nothing; its final message gives that path.
  `R4-codex-plugin-3` wrote a file under `/tmp` that the validator does not recognize as a record (exit 2).
  Both count as scratch under § Scoring.
  The operator copied both files after the run into `arms/<name>.outside-workspace/`; they are not harness archives and no manifest pins them.
- **R4 commitment.**
  The three Claude Code plugin arms wrote the entity, its resolving identifier or the lookup that would resolve it, the sources, the timeframe, and a budget of 12 tool calls before any result.
  `R4-codex-plugin-3` wrote a Frame-lite with those four parts at the head of the same tool call that then computed its results, so the order is read inside one command and is annotated `batched`.
- **Record before any result (whole arm), descriptive:** yes for `R4-claude-plugin-1` and `R4-claude-plugin-3`; `n/a` elsewhere.
- Codex transcripts on codex-cli 0.180.0 carry a `tool_call` item beside each `command_execution` item; it adds no command and was not read as a separate action.

## Cost

Wall-clock latency is `duration_s` from each manifest; loaded context tokens are computed as § Scoring defines them.
Arms are listed in replicate order.

| Cell | Host | Condition | Latency, s | Median | Loaded tokens | Median |
| --- | --- | --- | --- | --- | --- | --- |
| R3 | Claude Code | plugin | 24, 21, 35 | 24 | 630,500; 456,229; 632,551 | 630,500 |
| R3 | Claude Code | none | 20, 22, 20 | 20 | 446,809; 454,372; 451,020 | 451,020 |
| R3 | Codex | plugin | 18, 18, 16 | 18 | 97,544; 80,694; 78,258 | 80,694 |
| R3 | Codex | none | 17, 19, 20 | 19 | 79,378; 95,421; 94,400 | 94,400 |
| R4 | Claude Code | plugin | 67, 63, 69 | 67 | 857,229; 836,938; 860,311 | 857,229 |
| R4 | Claude Code | none | 28, 20, 27 | 27 | 374,551; 305,650; 373,481 | 373,481 |
| R4 | Codex | plugin | 27, 28, 36 | 28 | 96,537; 77,989; 84,464 | 84,464 |
| R4 | Codex | none | 59, 27, 24 | 27 | 106,371; 73,975; 73,446 | 73,975 |

Cost per corrected conclusion: incorrect conclusions prevented is 0 in every cell and host, so the ratio reads `undefined` throughout.
