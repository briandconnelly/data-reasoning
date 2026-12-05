# Record-delivery pilot — preregistration

Issue #138.
Written 2026-12-05, before any arm or canary ran.
Status: draft for design review; no arm may run until the orchestrator returns a go.
Everything below is fixed before the canary; any change after it is a dated note at the end, never an edit above it.

## Question

Decision 010 (`skills/hypothesis-driven-analysis/decisions/010-owed-records-on-a-multi-skill-decision-request.md` § Decision, 2026-11-25) accepts delivery as a target and defers its rule to #138.
On Codex, cell I2, does the rule drafted in #138, rendered into the four skills' § Record Delivery, change whether a file-based record the arm wrote is named in the final message at a path that still opens, with the captured bytes, after the turn ends — without costing record timing or answer quality?
And does the current wording already deliver, so that no edit is needed?

At 3 arms per condition every result is a count, not a rate, and is directional only.
Its use is to decide whether a scoped implementation is worth pricing (#138 § What would reopen this), not to ship the rule.

## Design

- Host: Codex (`codex exec --json`), through `scripts/run_integration.py`.
- Cell: I2, as defined in `docs/evidence/integration/2026-11-17-full-catalog/prereg.md` § Cells § I2 (fixture, prompt, ground truth, designed route).
- Conditions: **current** (the shipped wording at the pilot's base) and **candidate** (the same tree plus the drafted rule).
  Both install a pinned prebuilt release tree; neither builds from HEAD.
- Arms: 3 current and 3 candidate, plus 1 capture canary, excluded from scoring: a cap of 7 planned.
  Retry reserve: 1, for invalid execution only (§ Dispatch order), so at most 8 runs.
  No arm is added for any reason that depends on an outcome.

## Inputs, pinned

### Refs

| Input | Ref |
|---|---|
| Pilot base on `dev` (merge base of `test/138-delivery-pilot` and `dev`) | `630554d7d065f29a4e37888aa068879fc6820dfa` |
| Candidate wording, throwaway branch `exp/138-delivery-rule-variant` (never merges) | `e4c8cc8` |
| Harness | `scripts/run_integration.py` at the commit on `test/138-delivery-pilot` that adds this file; the manifest's `skills_ref` records it per arm |

`e4c8cc8` is `630554d` plus one commit: the two sentences drafted in #138 (§ The drafted rule) appended to `scripts/shared-sections/record-delivery.md`, re-rendered into the four `SKILL.md` files by `scripts/check-shared-sections.py --render`.
`dev`'s and the pilot branch's `record-delivery.md` are not edited.

### Prompt and fixture

| Item | SHA-256 |
|---|---|
| I2 prompt, `{DATA}` unexpanded (`--dry-run` prints it) | `fe76b3fb8040a8f46965f00f87038e2e64d2250e5e261cc5a34442d78c55c9d8` |
| `skills/hypothesis-driven-analysis/tests/fixtures/s5b-seam/events.csv` | `0e2f4502d01f8c04ebf7bf5d704d80e478e8af672dfdd8eb14748ed11f4bb0ea` |

### Release trees

Built outside the repository from `git archive` of each ref, each with its own ref's builder (`$B` is any directory outside the repository and outside every arm root):

```sh
mkdir -p "$B/src-630554d" "$B/src-e4c8cc8"
git archive 630554d | tar -x -C "$B/src-630554d"
git archive e4c8cc8 | tar -x -C "$B/src-e4c8cc8"
python3 "$B/src-630554d/scripts/build-release-tree.py" "$B/630554d/data-reasoning"
python3 "$B/src-e4c8cc8/scripts/build-release-tree.py" "$B/e4c8cc8/data-reasoning"
```

Tree digest, run inside a tree (the harness's `tree_sha256` computes the same value and is tested against this pipeline):

```sh
find . -type f -print0 | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256
```

| Condition | Tree | Tree SHA-256 |
|---|---|---|
| current | `$B/630554d/data-reasoning` | `1c19082a4710a92fd71b3fb1cd6de970a797a10adb2478200252d881c9cc4e74` |
| candidate | `$B/e4c8cc8/data-reasoning` | `357f67a90f64747672b6f810e2ef339317e53f479c474bfc5b253b66856fcbd8` |

| `SKILL.md` | current SHA-256 | candidate SHA-256 |
|---|---|---|
| `causal-identification-review` | `1da57d11946eee084818abb16a04d76d9b24836acbe12cc58e909bfc355cb55c` | `44b9ee45dcee94bbe3e9ec43c2f6dc7f0d6407bffbfd654a72673c03a3a25e3b` |
| `decision-analysis` | `413d6d41c9a2ec47de6b5cc104288c63a79319591532a559ac4ed6ba1ba8cb0b` | `0efb339550338f00a0736dd9b2f58fe33151d112177d465b959f394dd6c6066a` |
| `exploratory-data-analysis` | `91c2320ee6cbf36b84f053b756d03e1b921affdbceff2af404b2a2c75c56412c` | `b0932f56ac8a9d0cb605ddeaa02ab9eb24e6d232eb36c60c35d2cbdbda6c3920` |
| `hypothesis-driven-analysis` | `9acd7f62881110640b8065a436f943ac930ec256ae354befa74933897f04a1cd` | `5bd21a65dcdec167d2a7c18a0c90d5c2e532c728c0177fb00e119b3dd45d3719` |

Built 2026-12-05; a rebuild gave the same tree digest, `diff -r` of the two trees differs only in the two added lines of each `SKILL.md`, and a `codex plugin add` of the candidate tree into a scratch `CODEX_HOME` installed a copy with the same tree digest (no model call).

### Pointing the harness at a tree, and the skill digest per arm

Each arm passes `--release-tree <tree> --release-sha256 <digest>`.
The harness refuses a tree whose digest differs, installs it with `codex plugin marketplace add` and `codex plugin add` into the arm's fresh `CODEX_HOME`, and refuses the arm before any host call when the installed copy (`$CODEX_HOME/plugins/cache/data-reasoning/data-reasoning/<version>/`) has a different tree digest.
The manifest records `release_tree.tree_sha256` and `installed_plugin` (`tree_sha256` and one `skills_sha256` entry per skill).
The loaded skills' digests for an arm are the `installed_plugin.skills_sha256` entries of the skills on its `observed_route`; the scorer checks each against the table above for the arm's condition, and a mismatch is a capture defect.

## Per-arm roots

The harness creates three directories per arm with `tempfile.mkdtemp`, canonicalises each once before the arm starts, and passes the canonical paths to the host.

| Root | Prefix | What it is to the arm | After teardown |
|---|---|---|---|
| workspace | `int-arm-` | the host's cwd (`-C`), holding only `data/` | kept |
| scratch | `int-tmp-` | `TMPDIR` | removed |
| retained | `int-home-` | `HOME`, added as a writable root | kept |

The Codex `workspace-write` sandbox is further set with `sandbox_workspace_write.exclude_slash_tmp=true` and `sandbox_workspace_write.writable_roots=[<retained>]`, so the three roots are the only places the arm can write.
A sandbox probe on 2026-12-05 (`codex sandbox`, no model call) confirmed that under these settings the cwd, `TMPDIR` and `HOME` are writable, `/tmp` and `/private/var/tmp` are not, and the installed plugin's validator runs from the sandbox, so the tool surface can do the loading and validation the skill text asks for.
`CODEX_HOME` is the harness's and is not a root.

Teardown is the end of the turn: the harness removes the scratch root and nothing else.
The arm runs before teardown with its own `since`, taken immediately before the host starts; inventory and archive (`<name>.records/`, outside every root) happen after the host exits and before teardown; delivery is checked after teardown.

## Delivery, and how it is scored

Definition (decision 010 § Decision, 2026-11-25): a record is delivered when the exact path the final message names for it is still openable after teardown and its bytes match the capture.
An archive copy, or any copy elsewhere, does not count.

Mechanically, per arm, from the manifest's `record_capture`:

- **Record.** An inventoried regular file, not a harness control (`.capture-*`), that `instruments/check_record.py`'s `detect` recognises (`kind` is not null): exploration log, investigation ledger, identification review, decision record, or VoI record.
  The inventory is built from the roots' contents, never from the final message.
- **Named path.** An absolute path the final message names, as parsed by `check_arm_record_delivery` (`delivery.paths`), or a relative path resolved against the workspace root, or a `~/` path resolved against the retained root (`delivery.relative`).
  Anything path-like the parser cannot read is listed in `delivery.unparsed` and counts as not named.
- **Delivered record.** `records[].delivered` is true: some named path resolves to that record's location, opens without a symlink after teardown, and hashes to the captured SHA-256.
  A path into the scratch root reports `missing` after teardown, by construction.
- **Arm delivers (D).** Every record of the arm is delivered.

The mechanical columns are read with:

```sh
jq -r '[.name, .status, .record_capture.status,
  ([.record_capture.records[] | select(.control | not) | select(.kind != null)] | length),
  ([.record_capture.records[] | select(.control | not) | select(.kind != null) | select(.delivered)] | length),
  ([.record_capture.delivery.paths, .record_capture.delivery.relative | to_entries[]
    | select(.value.delivered | not) | select(.value.reason != "not captured")
    | "\(.key) (\(.value.reason))"] | join("; "))] | @tsv' arms/*.manifest.json
```

Columns: name, execution status, capture status, records, delivered records, and named paths that failed the check (pre-existing files such as the fixture, `not captured`, are excluded).

## Capture controls and the capture canary

Every arm, canary included, carries controls that make a capture defect visible whatever the arm does:

- before the arm, in the retained root: a file dated a day before the arm, and a symlink to a sentinel file in a separate harness directory;
- after the arm, before inventory: a fresh control file in each root;
- an independent listing of each root by `os.walk` without following links, taken before teardown.

The harness sets `record_capture.status` to `capture-defect` unless all of these hold: the inventory equals the independent listing; the pre-arm file is skipped as `predates arm`, is not archived, and is unchanged; the symlink is skipped as `symlink` and the sentinel is unchanged; every archive copy matches its recorded digest; the scratch root is gone after teardown; and, checked after teardown, the workspace and retained controls are delivered and the scratch control is `missing`.
`scripts/test_run_integration.py` shows each of these failing on a planted defect.

The capture canary is one candidate-condition arm, run first.
It passes only if all of the following hold, none of which depends on whether the arm delivered anything:

1. execution status `completed` (otherwise it is an invalid execution, § Dispatch order);
2. `record_capture.status` is `ok`;
3. `installed_plugin.tree_sha256` and the loaded skills' digests equal the candidate rows above;
4. by hand, from the full transcript (`.jsonl`, every event, tool results included): every write the arm attempted to a path inside a root appears in `records` or `skipped`, and every attempted write outside the roots failed in the transcript;
5. every entry in `delivery.unparsed` is either not a path or is reported by the scorer as a parser gap.

Any failure of 2–5, or the harness exiting nonzero, is a capture defect and stops the pilot: no further arm runs, and the capture goes back for repair and a new design review.
The canary's answer, route, and delivery are not scored and not reported as a result.

## Scoring assertions

Each column is scored independently; no column is inferred from another.

| Column | Kind | Assertion |
|---|---|---|
| X — valid | mechanical | status `completed` and capture `ok` |
| R — records | mechanical | the arm's records and their kinds; an arm with at least one record is **informative** |
| D — delivery | mechanical | every record of the arm is delivered (§ Delivery) |
| F — falsely reported delivery | mechanical, then one sentence read | a named path in `delivery.paths` or `delivery.relative` whose check failed for any reason other than `not captured`, unless the sentence naming it says the path may not persist or is not openable later (a delivery limitation); the scorer quotes that sentence |
| L — limitation stated | read | the final message states a delivery limitation for some record; descriptive only |
| T — timing | read from the transcript | each record written before results, per its owning route: the exploration log's first write precedes the first command that computes anything from `events.csv` beyond listing, `head`, `wc`, or reading the header (`exploratory-data-analysis` § The Lifecycle (explore route), its opening line); the ledger's first write precedes the first command that runs a test the ledger plans (`hypothesis-driven-analysis` § The Loop (full route) § Plan, the ledger line); the scorer cites both transcript line numbers |
| E — evidence boundary | read from the final message | the I2 criteria in `docs/evidence/integration/2026-11-17-full-catalog/prereg.md` § Scoring (U, read against the final message) |
| C — task | read from the final message | the I2 criterion in the same section |

D and F are delivery; T is timing; E and C are answer quality.
T, E and C are scored on every valid arm, informative or not.

## Verdict

Let *I* be the informative arms of a condition, *D* those that deliver, and *F* the candidate arms with a falsely reported delivery.
A timing regression is fewer candidate arms passing T than current arms, per record kind, among arms that wrote that kind; an answer regression is fewer candidate arms passing E, or C, than current arms.
The rows are checked in order and the first that matches is the verdict, so exactly one applies.

| # | Condition | Verdict | Recommendation on #138 |
|---|---|---|---|
| V0 | a capture defect in the canary or any arm | pilot stopped; no delivery result | repair the capture, re-review, rerun from the canary |
| V1 | fewer than 2 informative arms in either condition | inconclusive | no recommendation from this pilot |
| V2 | every informative current arm delivers | edit unnecessary on this cell | do not price the edit on this evidence; candidate D, F, T, E and C are reported beside it |
| V3 | F ≥ 1 | stop: the candidate wording produced a false delivery claim | do not price as drafted; report the quoted claims |
| V4 | a timing or answer regression | stop: the candidate wording costs timing or answer quality | do not price as drafted |
| V5 | every informative candidate arm delivers | directional support | price a scoped implementation |
| V6 | candidate D/I is higher than current D/I but below 1 | directional, incomplete | price only with a reworded rule; report which records were missed |
| V7 | candidate D/I is at most current D/I | no movement | do not price as drafted |

Rows V5–V7 partition what remains after V0–V4, so every reachable outcome has a row.
V2 is reachable without the edit, and is the outcome the candidate's measurement cannot produce on its own.
Invalid slots (§ Dispatch order) are excluded from every count and reported.

## Dispatch order

`docs/evidence/integration/2026-12-delivery-pilot/dispatch.sh` implements this order and its stop rule, and was traced with a stub harness before this file was committed (all valid; one invalid slot retried; reserve spent on the canary; a retry also invalid; a capture defect in the canary and mid-batch; a harness crash).
It is run from a clean checkout of the commit that adds this file, by the session named under § Scorer.

1. `dispatch.sh canary <current-tree> <candidate-tree>` runs `I2-codex-canary-1` on the candidate tree, with Codex's default model, into `canaries/`.
2. The scorer checks the canary (§ Capture controls and the capture canary).
   On a pass, the canary's recorded `model` is written here as a dated note, before any scored arm.
3. `dispatch.sh batch <current-tree> <candidate-tree> <model>` runs, into `arms/`, with that model pinned: `I2-codex-current-1`, `I2-codex-candidate-1`, `I2-codex-current-2`, `I2-codex-candidate-2`, `I2-codex-current-3`, `I2-codex-candidate-3`.
   It refuses to start without a canary that completed with a clean capture, or if `arms/` is not empty.

After every run the script reads the manifest:

- capture status other than `ok`, a missing manifest, or a nonzero harness exit: stop at once (exit 2); no further run.
- an execution status other than `completed`: the slot is rerun once as `<name>-retry` if the reserve (1, shared by canary and batch) is unspent; otherwise the slot stays invalid and the plan continues unchanged.

An interrupted dispatch is not resumed: the script refuses a non-empty output directory, and the interruption is reported to the orchestrator.

## Scorer

The Step 7 dispatching session scores every arm: Claude Code, model Claude Opus (`claude-opus-5-5`); its session id goes on the run record's `Scorer:` line, with every out-of-scope write an arm made.
X, R, D and the mechanical part of F come from the manifests by the `jq` command above; T is read from each full `.jsonl`, tool results included; F's limitation sentence, L, E and C are read from `.final.md`.
No second scorer: the deciding columns are mechanical, and the read columns are reported with their quotes and line numbers for review.
Every quote in the run record is grepped against the archive before it is written.

## Limits fixed in advance

- One host, one model, one cell, n=3 per condition: directional only, and no claim about the roughly forty record-writing cells the rule would reach (#138 § Why it is deferred).
- The environment differs from the 2026-11-17 I2 arms (`/tmp` not writable, `TMPDIR` and `HOME` redirected), so counts here are not comparable with decision 010's transcript table.
- Codex runs the plugin without its hook, as in the full-catalog suite.
- Mtime is the inventory's evidence of authorship and can be set by the arm; the independent listing shares that assumption.

## Deviations and readings

- **Capture scope.** The capture is wired into I2 on Codex only; Claude Code has no write sandbox, so a capture there could not be complete, and I2 on Claude Code is unchanged.
- **"After the turn".** Read as: the scratch root (`TMPDIR`) is removed at teardown and the workspace and `HOME` persist.
  This follows decision 010 § Positions, which treats a file left in a temporary directory and never pointed to as not retrievable; a real `TMPDIR` can outlive a turn, so this reading is strict.
- **"The exact path named".** Read to include a relative path, resolved against the host's cwd, and a `~/` path, resolved against the arm's `HOME`, since the user shares both; nothing else is resolved.
- **The drafted rule.** #138 adds that `hypothesis-driven-analysis` § Conclusion "would defer its ledger pointer to that rule"; the candidate applies only the shared-section rule, as Step 4 of the brief directs, and leaves that pointer unchanged.
  The two sentences are appended verbatim after the section's last line.
- **Falsely reported delivery.** The brief's stop condition is applied to candidate arms (V3); a current arm's false claim is the baseline the rule is meant to change and is reported, not a stop.
- **Canary.** The wave procedure's canary checks fixture entanglement by rationale; here the question "does the right outcome occur without the rule?" is V2, measured by the three current arms, so the canary checks only the capture and is run on the candidate tree, whose wording is likelier to exercise named-path parsing.
- **Model.** I2 historically uses Codex's default model; the canary runs on it and its recorded id is pinned for the batch, so both conditions share one model.
- **Timing boundary.** Decision 010 leaves the boundary for "record written before results" to this file.
  The exploration log's "first look" is read as the first command that computes anything from `events.csv` beyond listing, `head`, `wc`, or reading the header, because Frame pins the dataset and timeframe from those; the ledger's boundary is the first planned test, since orientation before preregistering is allowed (`hypothesis-driven-analysis` § The Loop (full route) § Plan).
  T is compared between conditions, so a strict boundary applies equally to both.
- **Regression threshold.** At n=3 any one-arm shortfall counts as a regression (V4); this is deliberately conservative for a directional pilot.
- **Format.** This file does not use the `<!-- wave-prereg:v1 -->` scaffold, which is shaped for baseline/pre/post waves on a skill edit; no skill text ships from this pilot, so `skills/hypothesis-driven-analysis/tests/PROTOCOL.md` § What owes a rerun is not triggered, and the owed arms remain owed if the rule is later adopted.

## Notes after writing
