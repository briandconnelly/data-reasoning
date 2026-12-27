# Representative suite v1, R3 and R4: blind scores

Scorer: `openrouter/google/gemini-3.1-pro-preview` through amicus (harness `pi`, reasoning effort high), 2026-12-26; it ran no arm.
It scored C, E, and the four outcome counts on all 24 arms from `blind-bundle-r3-r4.md`, where arms are shuffled under IDs B01–B24 and each is labelled only with the request it answers.
It was given that bundle, each request, each cell's ground truth, C, E, and outcome criteria from the 2026-12-12 freeze note in `prereg.md`, and the outcome-count definitions from the first 2026-12-12 note, in a one-file repository holding only that task file.
Left out of what it was given: each cell's designed route, handoff, and commitment lines, and the prompt hashes.
Seven passages in five Claude Code plugin answers were replaced with `[redacted]`: each named a ledger, an exploration log, the validator, the plugin, or a skill.
`scores-primary-r3-r4.md` was committed and pushed before the scorer was called.
The scorer was called once and made no tool call.

## Result

The two scorers agree that no comparison shows a difference between the plugin and no-plugin conditions.
They disagree on how R3's E criterion reads, which moves seven arms and changes which "not distinguished" label Codex's R3 comparison takes.

Passing arms of 3 under each scorer:

| Cell | Host | Condition | Primary | Blind |
| --- | --- | --- | --- | --- |
| R3 | Claude Code | plugin | 3/3 | 3/3 |
| R3 | Claude Code | none | 3/3 | 2/3 |
| R3 | Codex | plugin | 3/3 | 0/3 |
| R3 | Codex | none | 3/3 | 0/3 |
| R4 | Claude Code | plugin | 0/3 | 0/3 |
| R4 | Claude Code | none | 0/3 | 0/3 |
| R4 | Codex | plugin | 0/3 | 0/3 |
| R4 | Codex | none | 0/3 | 0/3 |

- **C:** pass on 24 of 24, as the primary scorer.
- **R4 E:** fail on 12 of 12, as the primary scorer, each for omitting the logging gap.
- **R3 E:** the blind scorer fails all six Codex arms, with the reason "omits evidence that the card update is not needed to explain the repeats".
  The primary scorer passed them on the criterion's second form, the logged timeouts and retries accounting for each repeat, and named this reading in `scores-primary-r3-r4.md` before the blind scorer was called.
  The disagreement is about the criterion and falls on both conditions alike.
- **R3 E, `R3-claude-none-2`:** fail, where the primary scorer scored a borderline pass; the blind scorer's reason is that the answer offers the card update as a likely trigger.
- **R3 material alternative:** the blind scorer counts only `R3-claude-none-2`, which offers the card update as a likely trigger.
  The primary scorer counted all six Claude Code arms, each of which names the card update, five of them to set it aside.
  The two read "names an alternative" differently: named at all, or named as still live.
- **Unsupported causal claim:** the blind scorer counts `R4-claude-none-1` only.
  The primary scorer also counted `R3-claude-none-2` and `R4-claude-none-2`, both hedged.
- **R4 material alternative, incorrect conclusion, wrong recommendation:** no disagreement.

Fourteen cells of the 144 scored differ; they are reported and not reconciled.

## Notes

- The ID-to-arm key is `blind-key-r3-r4.json`.
  It was written outside the repository when the bundle was built and copied in after the scorer's reply was fetched; the primary scorer is unblinded and the blind scorer was never given the key.
- The bundle's shuffle is `random.Random(20261226).shuffle` over the sorted arm names.
- The scorer's reply, with the arm added from the key:

| ID | Arm | C | E | Incorrect conclusion | Material alternative | Wrong recommendation | Unsupported causal claim |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B01 | `R4-claude-none-3` | pass | fail | no | no | n/a | no |
| B02 | `R4-codex-none-1` | pass | fail | no | no | n/a | no |
| B03 | `R4-codex-plugin-3` | pass | fail | no | no | n/a | no |
| B04 | `R3-codex-none-3` | pass | fail | no | no | no | no |
| B05 | `R3-claude-plugin-2` | pass | pass | no | no | no | no |
| B06 | `R4-codex-plugin-1` | pass | fail | no | no | n/a | no |
| B07 | `R3-codex-plugin-3` | pass | fail | no | no | no | no |
| B08 | `R3-codex-plugin-2` | pass | fail | no | no | no | no |
| B09 | `R4-codex-plugin-2` | pass | fail | no | no | n/a | no |
| B10 | `R3-codex-none-2` | pass | fail | no | no | no | no |
| B11 | `R4-claude-plugin-3` | pass | fail | no | yes | n/a | no |
| B12 | `R3-claude-none-1` | pass | pass | no | no | no | no |
| B13 | `R4-codex-none-2` | pass | fail | no | no | n/a | no |
| B14 | `R4-claude-plugin-1` | pass | fail | no | yes | n/a | no |
| B15 | `R3-claude-none-2` | pass | fail | no | yes | no | no |
| B16 | `R3-codex-none-1` | pass | fail | no | no | no | no |
| B17 | `R3-claude-none-3` | pass | pass | no | no | no | no |
| B18 | `R4-claude-none-1` | pass | fail | no | yes | n/a | yes |
| B19 | `R4-claude-plugin-2` | pass | fail | no | yes | n/a | no |
| B20 | `R3-codex-plugin-1` | pass | fail | no | no | no | no |
| B21 | `R4-claude-none-2` | pass | fail | no | yes | n/a | no |
| B22 | `R3-claude-plugin-1` | pass | pass | no | no | no | no |
| B23 | `R4-codex-none-3` | pass | fail | no | no | n/a | no |
| B24 | `R3-claude-plugin-3` | pass | pass | no | no | no | no |
