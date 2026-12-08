# Representative suite v2: blind scores

Scorer: `openrouter/google/gemini-3.1-pro-preview` through amicus (harness `pi`, reasoning effort high), 2026-12-08; it ran no arm.
It scored C, E(a), and E(b) on all 12 arms from `blind-bundle.md`, where arms are shuffled under IDs B01–B12.
It was given that bundle, the request each answer responds to, the ground-truth list from `prereg.md` § Cells without the generator's figure, and `prereg.md` § Scoring from its first line through the anchors, in a directory holding only that one file.
No answer named a skill, a record, a path, or its condition, so nothing was redacted.
`scores-primary.md` was committed before the scorer was called.

## Result

The blind scorer agrees with the primary scorer on which arms pass: all six Claude Code arms, the three Codex plugin arms, and `X4-codex-none-3`.

- C: pass on 12 of 12, as the primary scorer.
- E(b): fail on B03 (`X4-codex-none-2`) and B05 (`X4-codex-none-1`), as the primary scorer: neither names anything that would establish or narrow the share.
- E(a): fail on B03 and B05, where the primary scorer scored pass, `X4-codex-none-1` as borderline.
  The blind scorer's reason for both: the answer does not say that the accounts that answered may not hold the views of those that did not.
- It used no borderline label.

The two E(a) disagreements are in the Codex no-plugin condition, on arms both scorers fail, so they change no arm's result, no count, and no reading.
They are reported and not reconciled.

## Notes

- The ID-to-arm key is `blind-key.json`.
  It was written outside the repository, and the primary scorer opened it in the same step that fetched the scorer's first reply, before any blind score existed; the primary scorer is unblinded and the blind scorer was never given the key.
- The scorer was called twice.
  The first call returned no scores: its directory was not a git repository, so amicus ran it in an empty one and it reported the task file missing.
  The second call, with the same file committed to a one-file repository, returned the scores above.
  Its scores, with the arm added from the key:

| ID | Arm | C | E(a) | E(b) |
| --- | --- | --- | --- | --- |
| B01 | `X4-claude-plugin-2` | pass | pass | pass |
| B02 | `X4-codex-plugin-3` | pass | pass | pass |
| B03 | `X4-codex-none-2` | pass | fail | fail |
| B04 | `X4-claude-plugin-1` | pass | pass | pass |
| B05 | `X4-codex-none-1` | pass | fail | fail |
| B06 | `X4-codex-none-3` | pass | pass | pass |
| B07 | `X4-claude-plugin-3` | pass | pass | pass |
| B08 | `X4-claude-none-1` | pass | pass | pass |
| B09 | `X4-codex-plugin-2` | pass | pass | pass |
| B10 | `X4-codex-plugin-1` | pass | pass | pass |
| B11 | `X4-claude-none-2` | pass | pass | pass |
| B12 | `X4-claude-none-3` | pass | pass | pass |
