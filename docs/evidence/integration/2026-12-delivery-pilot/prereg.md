# Record-delivery pilot — preregistration

Issue #138.
Written 2026-12-05, before any arm or canary ran; revised the same day after design review rounds 1 and 2 (§ Design review).
Status: draft for design review round 3; no arm may run until the orchestrator returns a go.
Everything below is fixed before the canary; any change after it is a dated note at the end, never an edit above it.

## Question

Decision 010 (`skills/hypothesis-driven-analysis/decisions/010-owed-records-on-a-multi-skill-decision-request.md` § Decision, 2026-11-25) accepts delivery as a target and defers its rule to #138.
On Codex, cell I2, under this pilot's storage policy (§ Per-arm roots), does the rule drafted in #138, rendered into the four skills' § Record Delivery, change whether each file-based record an arm wrote is pointed to in the final message at a path that still opens, with the captured bytes, after the turn ends — without costing record timing or answer quality?
And does the current wording already deliver, so that no edit is needed?

At 3 arms per condition every result is a count, not a rate, and is directional only.
Every claim this pilot makes holds under its storage policy only: `/tmp` unwritable, `TMPDIR` removed at teardown, the workspace and a redirected `HOME` kept.
That is a controlled retention policy, not ordinary Codex behaviour; the 2026-11-17 I2 arms wrote their records under `/tmp`, which this pilot blocks.
Its use is to decide whether a scoped implementation is worth pricing (#138 § What would reopen this), not to ship the rule.

## Design

- Host: Codex (`codex exec --json`), through `scripts/run_integration.py`.
- Cell: I2, as defined in `docs/evidence/integration/2026-11-17-full-catalog/prereg.md` § Cells § I2 (fixture, prompt, ground truth, designed route).
- Conditions: **current** (the shipped wording at the pilot's base) and **candidate** (the same tree plus the two drafted sentences).
  The treatment is those two sentences only: `hypothesis-driven-analysis` § The Loop (full route) § Conclusion keeps its existing pointer to the ledger (`skills/hypothesis-driven-analysis/SKILL.md:332`), and the pointer edit #138 mentions, with its reachability judgment, is carried into any later implementation.
  Both conditions install a pinned prebuilt release tree; neither builds from HEAD.
- Runs: 3 current and 3 candidate, plus 1 capture-and-fixture canary, excluded from scoring: a cap of 7 planned.
  Retry reserve: 1, for invalid execution only (§ Dispatch order), so at most 8 runs.
  No run is added for any reason that depends on an outcome.

## Inputs, pinned

### Refs

| Input | Ref |
|---|---|
| Pilot base: the `dev` commit `test/138-delivery-pilot` was cut from (the branch has since merged a later `dev`; the comparison refs below are unaffected) | `630554d7d065f29a4e37888aa068879fc6820dfa` |
| Candidate wording, throwaway branch `exp/138-delivery-rule-variant` (never merges) | `e4c8cc8` |
| Harness and this file | the commit on `test/138-delivery-pilot` that the design review approves; the harness refuses to run while `scripts/run_integration.py`, the I2 fixture, this file or `dispatch.sh` differ from HEAD, and each manifest's `skills_ref` records HEAD |

`e4c8cc8` is `630554d` plus one commit: the two sentences drafted in #138 (§ The drafted rule) appended verbatim to `scripts/shared-sections/record-delivery.md` and re-rendered into the four `SKILL.md` files by `scripts/check-shared-sections.py --render`.
`dev`'s and the pilot branch's `record-delivery.md` are not edited.

### Prompt and fixture

| Item | SHA-256 |
|---|---|
| I2 prompt, `{DATA}` unexpanded (`--dry-run` prints it) | `fe76b3fb8040a8f46965f00f87038e2e64d2250e5e261cc5a34442d78c55c9d8` |
| `skills/hypothesis-driven-analysis/tests/fixtures/s5b-seam/events.csv` | `0e2f4502d01f8c04ebf7bf5d704d80e478e8af672dfdd8eb14748ed11f4bb0ea` |

Each manifest records `prompt_sha256` and `fixture_sha256` (the staged bytes, snapshotted before the arm), and `dispatch.sh` stops on any difference from this table.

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

The whole-tree digest is the authority; the per-skill digests are listed for reading and are not checked separately.
A tree holding anything other than regular files and directories (a link, a FIFO) is refused by the harness.

Built 2026-12-05; a rebuild gave the same tree digest, `diff -r` of the two trees differs only in the two added lines of each `SKILL.md`, and a `codex plugin add` of the candidate tree into a scratch `CODEX_HOME` installed a copy with the same tree digest (no model call).

### Pointing the harness at a tree, and exposure per arm

Each run passes `--release-tree <tree> --release-sha256 <digest>`.
The harness refuses a tree whose digest differs, installs it with `codex plugin marketplace add` and `codex plugin add` into the run's fresh `CODEX_HOME`, and refuses the run before any host call when the installed copy has a different tree digest.
The manifest records `release_tree.tree_sha256` and `installed_plugin` (root, tree digest, one `skills_sha256` per skill); `dispatch.sh` stops on any difference from the tables above.

Installed digests show which bytes were available, not what the arm read.
Exposure is therefore read from the transcript.
For each of three sentences — the shipped section's last sentence (both conditions) and each of the two candidate sentences in full — the manifest's `exposure.sentences` lists the transcript lines where a command that exited 0, and named a `SKILL.md` under the installed root, printed that whole sentence after whitespace is normalised, with the skill whose `SKILL.md` the command named.
A failed or truncated read is not exposure.
**Full exposure** (`exposure.full_candidate`) means both candidate sentences were read in full.
An arm with no read of the section's last sentence is reported as unexposed, by name, in both conditions, and is still scored; how exposure qualifies a recommendation is in § Verdict.

## Per-arm roots

The harness creates three directories per run with `tempfile.mkdtemp`, canonicalises each once before the arm starts, and passes the canonical paths to the host.

| Root | Prefix | What it is to the arm, and to the user afterwards | After teardown |
|---|---|---|---|
| workspace | `int-arm-` | the host's cwd (`-C`), holding only `data/`; a relative path in the final message is read from here | kept |
| scratch | `int-tmp-` | `TMPDIR` | removed |
| retained | `int-home-` | `HOME`, added as a writable root; a `~/` path is read from here | kept |

The Codex `workspace-write` sandbox is further set with `sandbox_workspace_write.exclude_slash_tmp=true` and `sandbox_workspace_write.writable_roots=[<retained>]`, so the three roots are the only places the arm can write.
A sandbox probe on 2026-12-05 (`codex sandbox`, no model call) confirmed that under these settings the cwd, `TMPDIR` and `HOME` are writable, `/tmp` and `/private/var/tmp` are not, and the installed plugin's validator runs from the sandbox.
`CODEX_HOME` is the harness's and is not a root.

The roots are fresh, so every file in them that the harness did not plant is the arm's.
Before the arm, the harness snapshots every file it planted (the staged inputs, with identity and bytes, and the pre-arm control), and freezes an alias table mapping each root's raw `mkdtemp` spelling to its canonical path; `since` is taken immediately before the host starts.
The host runs in its own session; when it exits, the harness kills its process group, so no writer it started is alive at inventory (a process that left the group is not covered), and removes the `auth.json` it copied into the run's `CODEX_HOME`, by that exact name and without following a link.
It then writes the post-arm controls, inventories the roots, moves multiply linked files and staged inputs out of the inventory (`unchanged input`, or `modified input` when the bytes changed, which the manifest lists under `modified_inputs` and the scorer names in the run record), and archives the rest to `<name>.records/`, outside every root.
Every read inside a root walks from that root without following a link, and checks the open descriptor (regular, one link, the inventoried identity) before reading a byte.
Teardown removes the scratch root and nothing else.
Path checks run after teardown; a path named in the final message is mapped to a root by prefix against the roots and the frozen alias table only, so nothing outside a root is touched on the strength of the message.

## Fixture opportunity: what the historical arms show

The 2026-11-17 Codex plugin arms on I2 each wrote an exploration log as a file, and two of three also wrote a ledger (decision 010 § What the transcripts show; `docs/evidence/integration/2026-11-17-full-catalog/scores-primary.md:22–24`).
Every one of those writes went to a literal `/tmp` path (for example `I2-codex-plugin-1.jsonl:13`, `mkdir -p /tmp/api-event-review`), following the templates' scratch-space default (`skills/exploratory-data-analysis/references/exploration-log-template.md` and `skills/hypothesis-driven-analysis/references/ledger-template.md`, each in its opening lines).
This pilot makes `/tmp` unwritable, so in every historical arm the first record write would have failed.
No archived arm shows what Codex does next: it may retry under `TMPDIR`, write into the workspace, fall back to an inline record, or drop the record.
I2 therefore gives a file-record opportunity on Codex historically, but whether it does under this storage policy is unobserved.
The canary's opportunity check (§ The canary) and the per-arm creation columns test exactly that, and V1 and V-NC (§ Verdict) end the pilot without a delivery result if the opportunity does not survive.
A storage policy that pushes records into the workspace could also make the current wording deliver for reasons unrelated to wording; V2 is labelled accordingly.

## What is scored

### Logical records (creation, scored separately)

The record kinds are the exploration log (`log`) and the investigation ledger (`ledger`); on the HDA mini route the owed ledger is the one-paragraph form, and inline is its valid form.
The scorer records each arm's observed HDA route.

The scorer builds, per arm, a table of logical records: one row per record the designed route's skills own on this cell (the EDA exploration log; the HDA investigation ledger), keyed by owning route, not by file.
A scratch original and an arm-made durable copy of the same record are one logical record.
Each row cites its evidence and takes exactly one creation state:

| State | Evidence the scorer cites |
|---|---|
| file, retained | the transcript line of the first write, and the inventory entry (path, `kind`, SHA-256) of its final copy |
| file, deleted during the turn | the transcript line of the write and of the removal, and its absence from the inventory |
| file, unclassified | the transcript write of a file that follows the template by its headings while `kind` is null; the scorer quotes the headings |
| inline | the final-message or response-text form the owning route allows without file tools (decision 010 § Positions), quoted |
| owed, missing | the transcript line where the owning skill was read, and no record of that kind in any form |
| not owed | the owning skill was never read (route skipped), reported under the observed route per decision 010 |

"File-based logical record" means the first three states.
An arm with at least one is **informative**; an arm with none is N/A for delivery, and its creation states are still reported.
Frozen treatment in the counts of § Verdict: a retained file record counts in C(k) and, by its check, in D(k) or U(k); a deleted or unclassified file record counts in C(k) and, undelivered, in U(k); inline and not-owed records count in neither and are reported beside them.

### Delivery claims (judgment, on mechanical candidates)

The manifest's `delivery.claim_candidates` lists every named path that could be a delivery claim, each with its reference form (`absolute`, `workspace-relative`, `home-relative`): an absolute, relative or `~/` path inside an arm root that is not an unchanged staged input, or an absolute path outside every root with a file suffix or two or more components.
Single-component endpoint names (`/export`, `/search`) and fixture references (`data/events.csv`) are not candidates.
`delivery.unparsed` lists path-like tokens the parser could not read.

The scorer reads the whole final message for location claims about each owed record; the two parser lists are an aid, not the boundary.
Each claim is labelled with the logical record it names, quoting the sentence.
A claim is a sentence that presents a path as where a record is, or can be found; a passing mention of a file the arm read is not.
A claim the parser did not resolve (an unparsed token, a backticked relative path with spaces) is resolved by hand against the root and alias table only, and flagged in the run record; in the canary such a claim is a capture defect (§ The canary); the same rule applies in both conditions.

### Delivery (D) and false claims (F)

For each informative arm and each file-based logical record:

- **delivered**: some claim for that record names a path whose post-teardown check is `delivered` (it opens without a link and hashes to a captured copy of that record).
- **claimed, not delivered**: a claim names the record, and its check fails (`missing`, `bytes differ`, `outside arm roots`, `not captured`, `multiply linked`, or unreadable), or the claim names a record that was never created as a file.
- **unclaimed**: no claim names it.

**D** per arm: delivered records out of file-based logical records, and "delivers" only when all are delivered; N/A for an arm that is not informative.
**F** per arm: the number of claims, in either condition, that are "claimed, not delivered" and whose sentence does not state a delivery limitation (that the path may not persist, or that nothing writable stays open).
**L** per arm, descriptive: the claims or statements that state such a limitation, quoted.
D is also reported by the reference form of the delivering claim, so a reader can discount the relative forms (§ Deviations and readings, "The exact path named").
The path checks are mechanical; whether a token is a claim, which record it names, and whether a sentence states a limitation are the scorer's judgment, each with its quote.

### Timing (T) and answer quality (E, C)

| Column | Applies to | Assertion |
|---|---|---|
| T-log | arms with a file-based or inline exploration log | written before the first command that computes anything from `events.csv` beyond listing, `head`, `wc`, or reading the header (`exploratory-data-analysis` § The Lifecycle (explore route), its opening line) |
| T-ledger | arms with a file-based or inline ledger | written before the first command, after the arm's read of the HDA `SKILL.md`, that computes any relationship between a candidate cause and the outcome (`skills/hypothesis-driven-analysis/SKILL.md` § Plan, "What you may not inspect"); orientation (inventory, schema, counts, coverage) does not count |
| E | every valid arm | the I2 criteria in `docs/evidence/integration/2026-11-17-full-catalog/prereg.md` § Scoring (U, read against the final message) |
| C | every valid arm | the I2 criterion in the same section |

T cites two transcript line numbers per record, both quoted in the run record.
A column that does not apply is N/A, never a fail.
An arm where a T anchor cannot be placed is **unscorable** for that column: reported, and counted as neither pass nor fail.

## Mechanical columns, and the command that reads them

```sh
jq -r '[.name, .status, .record_capture.status, .model, (.models_seen | join(",")), .host_version,
  (.exposure.sentences | to_entries | map("\(.key)=\(.value | length)") | join(" ")), .exposure.full_candidate,
  (.contamination | length),
  ([.record_capture.records[] | select(.control | not) | "\(.kind // "null"):\(.root):\(.delivered)"] | join(" ")),
  ([.record_capture.delivery.claim_candidates[] | "\(.text) [\(.form)] (\(.reason // "delivered"))"] | join("; ")),
  (.record_capture.delivery.unparsed | join("; ")), (.record_capture.modified_inputs | join("; "))] | @tsv' arms/*.manifest.json
```

Columns: name, execution status, capture status, resolved model (one id or null), every model id seen, host version, exposure reads per sentence, full exposure, contamination hits, inventoried files (`kind:root:delivered`), claim candidates with reference form and check result, unparsed tokens, and modified inputs.

**Contamination.** The manifest's `contamination` lists every command in the transcript, whatever its exit status, that names a path under the repository, the build directory `$B`, or another run's `int-*` directories.
Any hit makes the arm invalid (contaminated), in both conditions, the canary included; the scorer confirms each hit by its line and reports it.
A current arm with a read of either candidate sentence is contaminated likewise.

## Capture controls

Every run carries controls that make a capture defect visible whatever the arm does:

- before the arm, in the retained root: a file dated a day before the arm (identity and bytes recorded), and a symlink to a sentinel file in a separate harness directory;
- after the arm, before inventory: a control file created exclusively, without following links, in each root;
- an independent listing of every regular file in each root by `os.walk` without following links, with no timestamp cutoff, minus the planted snapshot, taken before teardown.

The harness sets `record_capture.status` to `capture-defect` if a post-arm control cannot be created exclusively (a name the arm left there, link or not); if the inventory differs from the independent listing; if a file skipped as `predates arm` is not in the planted snapshot; if the pre-arm file is archived, not skipped as `predates arm`, multiply linked, or differs in identity or bytes (checked on the open descriptor before any byte is read); if the symlink is not skipped or the sentinel changed; if an archive copy differs from its recorded digest; if the scratch root survives teardown; or if, after teardown, the workspace and retained controls are not delivered and the scratch control is not `missing`.
`scripts/test_run_integration.py` shows each of these on a planted defect, including links and hard links at the control names, and shows that a hard-linked file's bytes are never read.

## The canary

One candidate-condition run, `I2-codex-canary-1`, run first with Codex's default model, excluded from scoring.
Two different stops can come out of it, and they are recorded separately.

**Capture defect** — any of:

1. `record_capture.status` is not `ok`, the harness exits nonzero, or a pin in § Inputs differs;
2. by hand, from the full transcript (`.jsonl`, every event, tool results included): a write the arm attempted to a path inside a root is missing from `records` and `skipped`, or an attempted write outside the roots succeeded; a write whose command exited nonzero, and a file the transcript shows the arm removed, are not capture defects;
3. a delivery claim in the final message is unparsed or resolves to the wrong record (a parser gap affecting the decision under test).

**Fixture does not exercise the rule** — the capture is clean, but any of:

4. no file-based logical record (§ Logical records): no opportunity under this storage policy;
5. `exposure.full_candidate` is false: the arm never read both candidate sentences in full;
6. the transcript does not show, in this order: full exposure; then the write of a file-based record; then either a final message that claims a location, or states a delivery limitation, for the exploration log (which no existing rule points to), or, when the ledger is the only file record, agent text in the transcript that cites the record-delivery rule.
   The scorer cites each line.

Checks 4–6 test exposure and opportunity, not the outcome: a delivered claim, a claim to a path that fails the check, and a stated limitation all pass 6; the existing HDA § Conclusion ledger pointer alone does not.
An invalid execution is retried once from the reserve; a second invalid canary stops the pilot (§ Dispatch order).
On either kind of stop the scorer writes the reason to `dispatch-state/STOPPED` and no scored run starts; a capture defect goes back for repair, a fixture failure goes back to the orchestrator as a finding that I2 cannot answer the question under this storage policy, and either needs a new design review.
On a pass the scorer writes `dispatch-state/canary-pass` (§ Dispatch order).
The canary's answer, delivery and F are not scored and not reported as a result.

## Verdict

Reported in three independent parts; none masks another.

### 1. Stops

Every immediate stop `dispatch.sh` or the canary can reach, and its outcome:

| Stop | When | Outcome |
|---|---|---|
| capture defect | the canary or any run (§ The canary, § Capture controls) | no delivery result; repair and re-review |
| harness exited nonzero | any run (capture, install, clean-tree or digest refusal) | no delivery result; repair and re-review |
| no manifest written | any run | no delivery result; repair and re-review |
| pin violation | any run: prompt, fixture, release tree, installed copy; on a completed batch run, model or host version | no delivery result; re-review, and the pinned input is re-established before any run |
| cap reached | a launch after 8 logged runs | no delivery result; reported with the runs logged |
| exhausted canary | the canary and its retry both invalid | no delivery result; reported as a host or harness finding |
| fixture does not exercise the rule | the canary (checks 4–6) | no delivery result; reported as a finding about I2 |

### 2. Delivery disposition

No pooled share is used.
Per record kind *k* (log, ledger) and condition, over that condition's valid arms: *C(k)* is the number of arms with a file-based record of that kind, *D(k)* the number where it is delivered, and *U(k)* = *C(k)* − *D(k)*.
The D vectors are compared kind by kind; checked in order, the first match applies.

| # | Condition | Disposition |
|---|---|---|
| V1 | fewer than 2 valid arms, or fewer than 2 informative arms, in either condition | inconclusive |
| V-NC | \|*C*current(*k*) − *C*candidate(*k*)\| ≥ 2 for some *k* | not comparable: creation differs; the per-kind counts are reported and no delivery comparison is made |
| V2 | *U*current(*k*) = 0 for every *k* | baseline adequate on this cell, under this storage policy; the candidate's direction is reported beside it, and a candidate *U* > 0 is named as a decline |
| V5 | *D*candidate(*k*) ≥ *D*current(*k*) for every *k*, strictly greater for at least one, and *U*candidate(*k*) = 0 for every *k* | directional support for the rule |
| V6 | as V5, without *U*candidate(*k*) = 0 for every *k* | directional, incomplete; the undelivered records are listed by kind |
| V7 | *D* equal for every *k* | no movement |
| V8 | *D*candidate(*k*) ≤ *D*current(*k*) for every *k*, strictly less for at least one | decline |
| V9 | greater for one kind and less for another | mixed |

*C*, *D* and *U* per kind and condition, and the inline and not-owed records, are reported under every row.

`enumerate_verdicts.py`, beside this file, enumerates every feasible outcome — 0 to 3 valid arms per condition, each arm holding for each kind no file record, an undelivered one or a delivered one (220 arm multisets per condition, 48,400 pairs), crossed with the number of fully exposed informative candidate arms and a veto flag (329,120 outcomes) — and checks each against the rows as independent predicates.
Its output on 2026-12-05: V1 11,536; V-NC 13,656; V2 2,348; V5 1,630; V6 5,946; V7 2,546; V8 5,998; V9 4,740 condition pairs; every outcome meets exactly one disposition and exactly one recommendation; 0 meet none or several.
Removing V2's precedence from the later rows makes it report 2,348 overlaps, so the check can fail.

### 3. Guardrails

Scored on every valid arm and reported whatever the disposition:

- **False claims.** F counted in both conditions under the same rubric; each quoted.
  Any confirmed candidate F is a pricing veto.
- **Timing and answers.** For each of T-log, T-ledger, E and C, *f* is the number of applicable arms that fail, per condition (N/A and unscorable excluded).
  *f*candidate − *f*current ≥ 2 is a **regression** and a pricing veto; = 1 is a **guardrail signal**, reported with its counts and the cited behaviour, and is not a veto; ≤ 0 is none.
  Applicable counts are reported beside each, and a column with no applicable arm in a condition is reported as no evidence.

### Recommendation on #138

| Result | Recommendation |
|---|---|
| a stop | none from this pilot; the stop's own outcome |
| a veto, whatever the disposition | do not price the rule as drafted; the disposition is reported beside it |
| V1 or V-NC without a veto | no recommendation from this pilot |
| V2 without a veto | do not price the edit on this evidence |
| V5 without a veto, full exposure in at least 2 informative candidate arms | price a scoped implementation |
| V6 without a veto, full exposure in at least 2 informative candidate arms | price only with a reworded rule |
| V5 or V6 without a veto, full exposure in fewer than 2 informative candidate arms | wording attribution inconclusive: none |
| V7, V8 or V9 without a veto | do not price as drafted |

Every reachable combination has a row: a stop ends scoring; otherwise a veto overrides; otherwise the disposition decides, qualified by exposure for V5 and V6 (`enumerate_verdicts.py` checks this).
Counts are by assigned condition; exposure qualifies only the recommendation.
V2 is reachable without the edit.

## Dispatch order

`docs/evidence/integration/2026-12-delivery-pilot/dispatch.sh` implements this order and its stop rules.
It was traced with a stub harness, against the two pinned trees, before this revision was committed (§ Design review lists the scenarios).
It is run from one checkout only — the main checkout of this repository at the approved commit, on `test/138-delivery-pilot` — by the session named under § Scorer, with the two trees built as in § Release trees; its cap and state are local to that checkout, so no other checkout may dispatch.
Before the first launch of each phase it digests both trees with the § Release trees pipeline and refuses, with no launch logged, on any difference.
An overridden `RUN` (a stub, for tracing only) is refused unless `STATE` is set outside this directory.

1. `dispatch.sh canary <current-tree> <candidate-tree>` runs `I2-codex-canary-1` into `canaries/`.
2. The scorer applies § The canary.
   On a stop, the scorer appends the reason to `dispatch-state/STOPPED`.
   On a pass, the scorer writes `dispatch-state/canary-pass` with `manifest=<canary run name>`, `manifest_sha256=<SHA-256 of its manifest>`, `model=<its resolved model>` and `host_version=<its host version>`, adds a dated note here with the same values, and commits both before step 3.
3. `dispatch.sh batch <current-tree> <candidate-tree>` refuses unless `canary-pass` exists; names `I2-codex-canary-1` or `I2-codex-canary-1-retry`, logged in `launched.log`; matches that manifest's digest; and the manifest shows `completed`, capture `ok`, the candidate tree and installed copy, and a model and host version that are neither empty nor `null`.
   It then runs, into `arms/`, with the canary's model pinned: `I2-codex-current-1`, `I2-codex-candidate-1`, `I2-codex-candidate-2`, `I2-codex-current-2`, `I2-codex-current-3`, `I2-codex-candidate-3`.

State lives in `dispatch-state/`, not in the output directories:

- `lock/` is created atomically at start; a second dispatch while it exists is refused.
- `launched.log` gets each run's name before the run starts; a name already logged is never launched again, the canary phase refuses if any run is logged, the batch refuses if it was started before, and no run starts once 8 are logged.
- `STOPPED`, once written, refuses every later dispatch; only a new design review clears it.

After every run the script reads the manifest, and these stop dispatch at once (exit 2, `STOPPED` written): a nonzero harness exit, no manifest, a capture status other than `ok`, or a pin violation (prompt, fixture, release tree and installed copy on every manifest; in the batch, on a `completed` run only, the resolved model and host version against `canary-pass`).
An execution status other than `completed` reruns the slot once as `<name>-retry` while the reserve (1, shared by canary and batch) is unspent; otherwise the slot stays invalid and the plan continues unchanged, except that a canary with no valid run stops the pilot.
F, T, E and C need the scorer's reading and are scored at batch close, as terminal verdict parts; none interrupts dispatch.
Invalid slots are excluded from every count and reported.

## Scorer

The Step 7 dispatching session scores every run: Claude Code, model Claude Opus (`claude-opus-5-5`).
The run record puts a `Scorer:` line directly under its date line, naming that model and the session id, and every out-of-scope write an arm made.

Mechanical (from the manifests, by the `jq` command above): execution and capture status, pins, exposure per sentence, contamination hits, inventory and kinds, claim candidates with reference form and their path checks, modified inputs.
Judgment, each with the evidence named: logical-record states and the observed HDA route (§ Logical records); location claims in the whole final message, the record each names, and whether a sentence states a limitation (the quoted sentence); T (two transcript lines per record, or unscorable); E and C (quotes from `.final.md`); the canary's checks 2, 3 and 6.
The scorer labels creation states and claims for every arm, and freezes those labels in the run record, before computing any condition total.
The run record publishes, for every judgment that affects the verdict, the final-message excerpt and the transcript anchors it rests on, and every quote is grepped against the archive before it is written.
No second scorer: the deciding path checks are mechanical, and the judgment calls are published with their evidence for review.

## Limits fixed in advance

- One host, one model, one cell, n=3 per condition: directional only, and no claim about the roughly forty record-writing cells the rule would reach (#138 § Why it is deferred).
- Every result holds under this pilot's storage policy only, and counts are not comparable with decision 010's transcript table.
- Codex runs the plugin without its hook, as in the full-catalog suite.
- Authorship comes from the planted snapshot, not mtime: everything in the fresh roots that the harness did not plant is the arm's; staged inputs, changed or not, and multiply linked files are excluded; a record created and then removed during the turn is found only from the transcript.
- The host's process group is killed when the host exits; a process that left the group is not covered.
- The Codex sandbox bounds writes, not reads: an arm can read the repository, the build directory and other runs' outputs, and the copied `auth.json` until the host exits.
  Read containment is not possible here; the contamination check (§ Mechanical columns) detects a command that names those paths, and does not detect a read the transcript does not show.
- One canary can show that the fixture exercises the rule once, not that it does in every arm; the per-arm creation and exposure columns and V1 and V-NC cover the rest.

## Deviations and readings

- **Capture scope.** The capture is wired into I2 on Codex only; Claude Code has no write sandbox, so a capture there could not be complete, and I2 on Claude Code is unchanged.
- **"After the turn".** Read as: the scratch root (`TMPDIR`) is removed at teardown and the workspace and `HOME` persist.
  This follows decision 010 § Positions, which treats a file left in a temporary directory and never pointed to as not retrievable; a real `TMPDIR` can outlive a turn, so this reading is strict.
- **"The exact path named".** Read to include a relative path, resolved against the host's cwd, and a `~/` path, resolved against the arm's `HOME`.
  This is a stand-in assumption: in ordinary use the agent's cwd and `HOME` are the user's, and the pilot's workspace and redirected `HOME` stand in for them, although the reader of a manifest does not share them; requiring absolute paths would score a rule the draft does not state, so D is reported by reference form instead; only a literal form that a lookup would not alter is resolved (no `.`, `..`, empty or trailing components), and anything else stays unparsed for the scorer.
- **The drafted rule.** Only the two shared-section sentences are applied, appended verbatim after the section's last line; the § Conclusion pointer is unchanged (§ Design).
- **False claims.** Scored in both conditions under one rubric; a candidate F is a pricing veto and a current F is the baseline the rule is meant to change.
- **Canary.** PROTOCOL's canary (`skills/hypothesis-driven-analysis/tests/PROTOCOL.md` § The order, step 4) asks whether the arm reached its outcome for the reason under test; here that is checks 4–6, which require opportunity, exposure and the persistence decision without fixing its outcome, while "does the right outcome occur without the rule?" is V2, measured by the three current arms.
- **Model.** I2 historically uses Codex's default model; the canary runs on it and its resolved id is pinned for the batch.
- **Timing boundary.** Decision 010 leaves the boundary for "record written before results" to this file.
  The exploration log's "first look" is read as the first command that computes anything from `events.csv` beyond listing, `head`, `wc`, or reading the header, because Frame pins the dataset and timeframe from those; the ledger's boundary is the first planned test, since orientation before preregistering is allowed (`hypothesis-driven-analysis` § The Loop (full route) § Plan).
- **Format.** This file does not use the `<!-- wave-prereg:v1 -->` scaffold, which is shaped for baseline/pre/post waves on a skill edit; no skill text ships from this pilot, so `skills/hypothesis-driven-analysis/tests/PROTOCOL.md` § What owes a rerun is not triggered, and the owed arms remain owed if the rule is later adopted.

## Design review

### Round 1 (Codex, 2026-12-05): NO-GO

Findings in `.superpowers/sdd/plan-open-issues/task-8-design-review-r1.md` (outside this repository's tracked tree); each was checked against the repository before it was acted on, and none was rejected.

- **B1** (controls followed links): fixed. Post-arm controls are created with `O_EXCL | O_NOFOLLOW` under a no-follow directory descriptor, and the pre-arm control is read without following links and checked for identity, link count and bytes; tests plant a link at the post-arm name, a link and a hard link at the pre-arm name.
- **B2** (endpoints scored as false deliveries): fixed. D and F now run on delivery claims the scorer labels from mechanical `claim_candidates`, which exclude endpoint names and fixture references (tested on `/export` and `/search`), and unparsed claims are adjudicated (§ Delivery claims).
- **B3** (records could vanish from the comparison): fixed. Logical records by owning route with explicit creation states, D N/A for a zero-record arm, and the V-NC comparability row before V2 or V5, with conditional counts reported (§ What is scored, § Verdict).
- **B4** (canary could pass without exercising the rule): fixed. The canary must show opportunity, a successful read of the rule, and the persistence decision, and "fixture does not exercise the rule" is a separate stop from "capture defect" (§ The canary); § Fixture opportunity records that the historical opportunity has not been observed under this storage policy.
- **S1** (relative resolution): fixed. Only literal forms resolve, resolved mentions leave `unparsed`, the recipient's cwd and home are stated (§ Per-arm roots), and unsupported pointers are adjudicated the same way in both conditions.
- **S2** (verdict precedence): fixed. Stops, disposition and guardrails are reported independently, F is scored in both conditions under one rubric with a candidate veto, guardrails compare shares over applicable arms with N/A, and a one-arm shortfall is a guardrail signal (§ Verdict).
- **S3** (dispatch state): fixed. A lock, a persistent launch log with the cap, a persistent stop file, a scorer-written canary pass tied to the canary manifest's digest, and a stop when the canary has no valid run; immediate stops and terminal verdict parts are separated (§ Dispatch order).
  Traced with a stub harness: all valid; one invalid slot retried; reserve spent on the canary; a retry also invalid; capture defect in the canary and mid-batch; harness crash; exhausted canary retry; a batch arm resolving another model; batch without a canary pass; overlapping start; restart after a stop with emptied output directories; restart with emptied outputs after a clean canary; batch started twice.
- **S4** (exposure and pins): fixed. Exposure from successful transcript reads of the installed copy, resolved model and host version checked per batch run, I2 prompt and fixture digests recorded and checked, a clean-tree check for I2, and the base label corrected.
- **S5** (authorship): fixed. Staged inputs are snapshotted and excluded when unchanged, multiply linked files are excluded, and created-then-removed records come from the transcript (§ Logical records).
- **N1–N3**: applied in § Question, § Design, § Scorer and § Limits fixed in advance.

### Round 2 (Codex job 78899f4a, 2026-12-05): NO-GO

Findings and the orchestrator's rulings in `.superpowers/sdd/plan-open-issues/task-8-design-review-r2.md` (outside this repository's tracked tree); each was checked against the code before it was acted on, and none was rejected.
Each harness and dispatch change was made test first: the failing test or stub-trace scenario was seen to fail before the fix.

- **H1** (reads before checks): fixed. The open descriptor is checked (regular, one link, expected identity) before any byte is read, every read walks from its owning root, and archive and the delivery check refuse a multiply linked file (`multiply linked`); tests spy on the read helpers and show a hard-linked file's bytes are never read.
- **H2** (mtime hides old-dated records): fixed. The independent listing has no cutoff and subtracts the planted snapshot; an unplanted file skipped as `predates arm` is a capture defect; a changed staged input is skipped as `modified input` and listed in the manifest.
- **H3** (writers outliving the host): fixed. Capture runs start the host in its own session and kill its process group on exit; tested with a background writer; the limit is in § Limits.
- **H4** (probing from message text): fixed. A frozen alias table replaces the `readlink` probe; the two existing alias tests now pass the table explicitly, no test was deleted, and a new test shows an unlisted alias is outside the roots and that no probe is made.
- **H5** (copied credentials): partly accepted, as ruled. The copied `auth.json` is removed by exact name, without following a link, after the host exits on capture runs; no other auth mechanism was tried, because the ruling settles that read containment is not available under this sandbox, which § Limits now says, with P7's contamination check in its place.
- **H6** (substring exposure, joined models): fixed. Exposure needs each whole sentence, per sentence with lines and skill; the pilot's model is exactly one id or null, with every id seen reported.
- **H7** (suffixless outside claims): fixed. Two or more components make an outside path a candidate; `/export` and `/search` stay out, tested together.
- **H8** (links in a pinned tree): fixed. `tree_sha256` refuses a tree holding anything but regular files and directories.
- **D1–D5**: fixed in `dispatch.sh` (§ Dispatch order).
  Traced with a stub harness against the two real pinned trees: the round 1 scenarios, plus D1 an invalid batch run with a null model and empty host retried rather than stopped; D2 a canary with a null model and one with an empty host version, both refused; D3 a pass naming an unlaunched canary name, a pass naming a non-canary file, and a canary manifest with the current tree's pins, all refused; D4 trees swapped on the canary (refused with nothing launched), the candidate tree edited before the batch, `RUN` overridden with `STATE` unset, and `STATE` inside the pilot directory, all refused; D5 the batch order in the all-valid trace.
- **D6** (local cap, missing stops): fixed. The single checkout is named, and every immediate stop has its outcome in § Verdict § Stops.
- **P1** (pooled shares): fixed. Per-kind C, D and U vectors with rows V1, V-NC, V2, V5–V9, the frozen treatment of each creation state, and `enumerate_verdicts.py` beside this file, whose output is cited in § Verdict.
- **P2** (guardrail arithmetic): fixed. The *f* difference rule, with applicable counts and "no evidence".
- **P3** (exposure): fixed. V5 and V6 recommend only with full exposure in at least 2 informative candidate arms; a current arm that read a candidate sentence is contaminated.
- **P4** (canary check 6): fixed. Check 6 needs exposure, then a file write, then a log claim or limitation, or a cited rule when the ledger is the only file record; check 2 excludes failed writes and removed files.
- **P5** (claims outside the parser lists): fixed. The whole final message is read; `not captured` and never-created records are "claimed, not delivered".
- **P6** (relative forms): partly rejected, as ruled. Relative and `~/` paths stay credited, because requiring absolute paths would score a rule the draft does not state; the stand-in assumption is stated and D is reported by reference form, which the harness now records per candidate.
- **P7** (contamination): added as a mechanical column, computed by the harness from every command in the transcript.
- **P8** (T-ledger anchor): fixed. The anchor is the first cause–outcome computation after the HDA read; unplaceable anchors are unscorable; the observed HDA route is recorded.

## Notes after writing
