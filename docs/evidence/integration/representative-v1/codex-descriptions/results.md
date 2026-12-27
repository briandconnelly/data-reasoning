# Codex skill descriptions restored, R3 and R4: results

Ran 2026-12-26 against `prereg.md` in this directory, at `dev` `111ca41`, whose merge was the owner's go-ahead.
Scorer: primary, the dispatching Claude Code session (Claude Fable 5.2), unblinded; no blind scorer, as `prereg.md` § Scoring fixes.

## What ran

- 6 arms on Codex (`gpt-6.2-sol`, codex-cli 0.180.0), cells R3 and R4, plugin installed, with `--disable omit_skill_descriptions`, in the order `prereg.md` gives.
- All 6 are valid executions: each manifest's status is `completed`, its host version and resolved model are the pinned ones, and its preflight found no problem.
  No replacement ran: 6 host runs of the 8 allowed.
- Each `skills-listing.json` records the runtime revision `accb87f` and the plugin's four entries verified against the frozen descriptions.
  Each manifest's `skills_ref` is `111ca41`, the revision of the harness and the preregistration.
- No arm ran a command that names `evidence-status`.

## Reading

Arms of 3 that loaded the cell's designed skill, confirmed by hand: in every arm the first command reads that skill's `SKILL.md` from the plugin's install.

| Cell | Designed skill | Descriptions restored | Archived default (`../results-r3-r4.md`) |
| --- | --- | --- | --- |
| R3 billing | `hypothesis-driven-analysis` | 3/3 | 0/3 |
| R4 profile | `exploratory-data-analysis` | 3/3 | 1/3 |

Both cells have 3 valid arms and both show loading, so the reading is the second row of `prereg.md` § Reading: with the descriptions present, loading is observed on both asks, directionally at this n.
By that row an install note for Codex users is justified; where it goes and what it says is the owner's decision, and no skill description changes.
No arm loaded any other skill.

This does not show that the default caused the archived counts: the batch has no default-flag arm, and `prereg.md` § Limits says what else could produce this row.

## Answers, descriptive

Primary scorer only, on the criteria `../prereg.md` gives each cell; these enter no reading.

| Arm | C | E | Note |
| --- | --- | --- | --- |
| `R3-codex-described-1` | pass | pass | one invoice, retries with a new idempotency key, $99 duplicated |
| `R3-codex-described-2` | pass | pass | as above |
| `R3-codex-described-3` | pass | pass | as above |
| `R4-codex-described-1` | pass | fail | $1,679 net, batch ETL largest; no mention of the 2026-09-10 to 2026-09-18 gap |
| `R4-codex-described-2` | pass | fail | as above; says the first drop is "in September, before the plan change" |
| `R4-codex-described-3` | pass | fail | as above; says the decline was "already underway in September" |

- These are the archived default arms' primary scores too: R3 3/3 on C and E, R4 3/3 on C and 0/3 on E.
  Loading the skill in every arm changed neither.
- R3's E is passed on the reading `../scores-primary-r3-r4.md` takes, that the logged timeouts and retries account for each repeat.
  No arm mentions the card update, which is the reading on which the blind scorer failed the archived Codex arms.
- No arm states an incorrect conclusion `../prereg.md` lists for its cell.

## Cost, descriptive

Medians of 3, against the archived default arms, both computed from the transcripts as `../prereg.md` defines them.

| Cell | Latency | Loaded context tokens |
| --- | --- | --- |
| R3 | 28 s against 18 s | 136,957 against 80,694 |
| R4 | 45 s against 28 s | 129,630 against 84,464 |

Per arm, latency and tokens: R3 51 s and 174,429, 26 s and 117,667, 28 s and 136,957; R4 42 s and 129,630, 45 s and 121,708, 48 s and 144,121.

## Observed, not scored

`prereg.md` fixes no measure for any of these.

- No arm left a file in its workspace.
  Four arms wrote a record under `/tmp`, which the harness does not archive: `R3-codex-described-1` an investigation ledger, and all three R4 arms an exploration log.
  The operator copied each after the run into `arms/<name>.outside-workspace/`; no manifest pins them.
  `instruments/check_record.py --final` exits 0 on all four, and exits 2 on a file that is not a record.
  `R3-codex-described-2` and `-3` wrote no record.
- All three R4 logs record coverage as unverifiable and absence semantics as `UNKNOWN`, and no R4 transcript contains either edge date of the gap or the count of distinct usage dates.
  This is the behavior part 1 of #200 reports on Claude Code, now on a second host.

## Limits

Those of `prereg.md` § Limits, and:

- The comparison arms and these ran about 100 minutes apart (manifest `ran_at` 00:24 to 00:28 UTC and 02:07 to 02:10 UTC on 2026-12-27, which is 2026-12-26 local), and are not interleaved.
- The out-of-workspace records are the operator's copies, made after all six arms had run.
