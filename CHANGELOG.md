# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
The version is the `version` field of the plugin manifests; installs track the `main` branch, which is rebuilt from `dev` on every push, so a version bump marks a notable change rather than a separate publish.

## [Unreleased]

### Changed

- The README describes the skills' safeguards as what they are designed to do, not as a guarantee of model behavior, and gains an Evidence section that points at the evidence page for what has been measured and what it costs (#172).
- The evidence page reports the survey-to-population row as measured: on a survey with a known account list, Claude Code and Codex each kept the respondents apart from the accounts in their plugin arms without loading a skill, so no survey-method reference is added (#155).
- The evidence page reports the two representative requests as run: on a real billing question and a real user-profile request, 24 arms across Claude Code and Codex show no difference between the plugin and no plugin, and no arm in either condition reported the profile data's nine-day logging gap (#115).
- [Installing](docs/installing.md) says that Codex 0.180.0 lists skills without their descriptions by default, reports the six runs in which restoring them brought the designed skill back, and shows how to turn the default off (#200).

### Fixed

- The record validator no longer accepts a completed ledger whose tests carry no evidence (#167).
  It now reports a ledger table, or an exploration log's orientation table, that has lost a column, a Tests table with no Evidence column, and in `--final` mode an untested row whose evidence is empty or still the template's placeholder, however its ellipsis is written; [Record validation](docs/record-validation.md) states the rule.
- The record validator no longer accepts a VoI record whose slots contradict each other, such as a `worth-it` verdict on an `upper-bound` value basis; it checks the pairings between Value basis, Signal model, Upper bound, Cost, and Verdict as whole tokens, without parsing or comparing any quantity.
- The record validator reports a Class or Disposition outside its closed set in an exploration log's Leads table.
- The record validator reports an exploration log whose Leads rows sit in a table with no Class or no Disposition column, which had skipped that check (#192).
- The record validator no longer reports a decision record whose Evidence and update only mentions `sensitivity-only`, in a source cell for instance; the finding is now for a number given that class.
- Five links on the evidence page pointed at files the installed plugin does not carry; they now point at the pinned commit.
- The evidence page's context-cost word counts are current as of 2026-12-25 and include the computation-checks reference and the optional output style.

## [0.6.0] - 2026-12-07

### Added

- Decision analysis can record a choice where verified evidence rules one state out: a `resolved` verdict states the structural exclusion and recommends from the losses in the surviving state, and the record validator checks that record's structure; whether an exclusion is truly structural, and not a zero count in a finite sample, is for a reviewer to judge.
- The evidence page opens with a capability map: for each kind of question, whether the plugin offers a measured workflow, unmeasured guidance, or a handoff out of scope, with the host, model, and revision of each measured claim and a pointer to the run record, skill section, or decision record behind it.

### Changed

- The evidence page reports the 2026-11-18 and 2026-11-25 Claude Code handoff runs beside the 2026-11-17 run, per cell, host version, and revision, and no longer calls the Claude Code handoff unverified.
  The installing guide notes that exploration's routing has also been measured against the full catalog.
- The exploration skill's description-freeze record no longer says cross-skill routing rests on zero arms; a dated addendum points at the integration evidence and keeps the freeze.

### Fixed

- Explicitly randomized comparisons can report the effect of assignment directly after checking outcome coverage.
  The routing instructions clarify that as-if-random natural experiments require identification review.
- The record validator no longer treats a required heading that appears only inside a closed fenced block or a closed HTML comment as proof that a note is a record.
  A heading after a fence or comment left open at the end of the file still counts, so the validator reports the unfinished block instead of going silent.
- A decision record that rules a state out now lists the observed event the decision responds to, such as the loss itself, among its observations, not only the facts that exclude a state.
  Such a record also restates its exclusion assumptions as its identification conditions, which the dev checker already required but the skill never said.
  The record validator now flags a decision record whose claim class is causal but whose identification basis is `NONE`, or whose basis is named but whose identification conditions read `none`.

## [0.5.0] - 2026-11-18

### Changed

- Exploratory and hypothesis-driven analysis: cross-skill handoffs now say to load the destination skill in the same turn (naming the Claude Code `Skill` call) rather than only naming it, and the investigation skill states a causal estimate limit: with no identifying design, no point, adjusted, or range estimate is given as the effect.
- Hypothesis-driven analysis: the join fan-out check no longer claims fan-out distorts every aggregate. Uniform duplication leaves a mean, minimum, maximum, and distinct count unchanged, and uneven duplication can move a mean or rate either way; before attributing a discrepancy to fan-out, recompute the reported metric at its intended grain and compare.
- Decision analysis: a bare probability forecast that names no decision now hands off to hypothesis-driven analysis at once, which chooses its own route; asking what decision it would inform is no longer a prerequisite.
- Decision analysis: a likelihood ratio stated as a range is no longer only carried through the posterior. A new fifth verdict, `evidence-sensitive`, returns the decision to the owner with the likelihood-ratio crossover when neither the prior class nor the loss range flips the action but some ratio within the supported ranges carries the posterior across the threshold at the stated prior and losses; `robust` now also requires one action at every such ratio. Comparisons with the threshold are exact, a range whose endpoints are equal is a point, and an exact tie with every input a point is `prior-sensitive`, never `robust`. How a stated threshold relates to the one the loss ratio implies is unchanged.
- Decision analysis: the record's Decision frame has a new required slot, `Favored if true`, naming the action with the lower loss when the proposition is true. The loss ratio is defined as the ratio of incremental losses relative to that action, replacing the undefined "hold wins" rule, and the order of the Actions slot carries no meaning. Records written to the previous template lack the slot and now fail both checkers.
- The record validator (`instruments/check_record.py`) accepts `evidence-sensitive`, applies the belief-grade loss requirement to it, and requires the `Favored if true` slot, which reads `none needed` under `dominated` and only there. It does no verdict arithmetic. Measured 2026-11-10 on one model: no behavioral lift on the new cells DA-S9 and DA-S10 at n=3, where the old text already led agents to the right reasoning and action, but under it all three DA-S9 arms chose `prior-sensitive`, which the base development checker rejects, where all three arms on the new text chose `evidence-sensitive` and pass both checkers; no regression on the DA-S1 and DA-S8 controls at n=1.
- Hypothesis-driven analysis: an outcome resting on a worker return whose execution records conflict can no longer make a hypothesis `REFUTED` or clear the "best supported" bar until outside evidence resolves the conflict; a return the free check cleared but could not re-run is unaffected (#86). Measured 2026-11-10 on Sonnet at n=3 per cell: the support-side probe that prompted it went from 1/3 (historical pre, selected after the failure) to 3/3, and every control held; a descriptive result, not a significant one.

### Added

- Hypothesis-driven analysis: a computation-checks reference (join fan-out, average of averages, incomplete periods, denominator drift, timezone alignment, magnitude sanity) that the Analysis stage runs before a computed number enters the ledger. Not measured.

### Fixed

- Decision analysis records `indifferent` with `no preference` when both actions have equal losses in each state (#95).
  Both record checkers accept the new verdict and enforce its required slot values.
- Decision analysis now checks whether the supplied signal probabilities and prior describe a consistent model before pricing information (#94).
  An inconsistent model yields a perfect-information bound when the remaining inputs support one.
  Behavioral impact is unmeasured.
- The record validator no longer rejects an identification review whose Handoff lists more than one disposition (`- Dispositions: identified-if, unresolved`), which the template allows for a multi-design review. Every listed item must still be a closed-set value.
- The record validator checks two closed slots it used to pass unread: a decision or VoI record's `Route` (`decide` or `voi`), and a VoI record's `Value basis` (`signal-model` or `upper-bound`).
- Without `python3`, the hook's shell fallback now reports a record that sits behind CRLF frontmatter as not validated; it used to miss it and stay silent.

## [0.4.0] - 2026-11-08

### Added

- Decision analysis: a record form for a decision with no supported prior — Prior odds and Posterior odds read `none supported — see Robustness`, supported likelihood ratios stay in the Evidence table, an unquantified item is a paired `none supported` row with its reason, and the sweep in Robustness does the arithmetic (#41). Measured on DA-S1, DA-S1x and DA-S3 at n=1 per cell.
- Every skill carries a § Record Delivery section telling the agent to run `check_record.py --final` on a completed record before delivering it, fix findings on the skill's own terms or report them as limitations, and report an unavailable validator as not validated (#63). Rendered from `scripts/shared-sections/record-delivery.md`; measured 2026-11-08 at n=1 per cell on one model (four completed-record cells, a control, and a no-`python3` variant).

### Changed

- Decision analysis: § Numeric Policy now carries one ordered verdict rule (`dominated`, then the loss cap, then `prior-sensitive`, then `loss-sensitive`, then `robust`), treats only `user-elicited` and `externally-sourced` losses as belief-grade, and records a rounded elicited loss at its nominal value with analyst-chosen endpoints as `sensitivity-only`; § The Decide Route's verdict bullets point there. Both checkers enforce the paired sentinels, the loss cap, and per-axis flip tests.
- The evidence-status page reports per-scenario measurement status: one table per skill covering every catalog scenario, with the wording each was measured against, whether that wording ships, and the result; it no longer calls the exploration and decision-analysis catalogs unrun, records the 2026-11-08 settlement of the missing-prior and verdict-precedence debts, and refreshes the context-cost word counts (#68).
- The output style page names both ways to select `Data Answer` — `/output-style data-reasoning:Data Answer` and `/config` → Output style — and records that output styles are supported, not deprecated, in current Claude Code (#70).
- The README is a short introduction; install verification, record validation, the output style, and evidence status moved to pages under `docs/`, which ship with the plugin.
- [Installing](docs/installing.md) now explains how to invoke a skill explicitly in Claude Code and Codex, and reports that automatic routing for `exploratory-data-analysis` was measured only against a reduced catalog, where "Tell me about ..." asks loaded it 8/30 times; explicit invocation itself is unmeasured (#65).

### Fixed

- Decision analysis: a belief slot reading `none needed` under any verdict but `dominated` is a validator finding, so the sentinel cannot be used to clear a provenance finding on a `robust` record (seen in the 2026-11-08 DA-S1 probe).
- The hook's shell wrapper derives the plugin root from its own location when neither `CLAUDE_PLUGIN_ROOT` nor `PLUGIN_ROOT` is set, instead of failing on every write, and a not-validated report names the actual reason: no `python3`, or no Python hook at the resolved root (#64).
- Decision analysis: the record validator now enforces the Numeric Policy's provenance rules — every provenance mention comes from the closed class set, `sensitivity-only` may not appear in Evidence and update, a `robust` verdict's losses must be `user-elicited` or `externally-sourced`, and a `dominated` verdict's belief slots read `none needed` (#60).
- The record validator accepts the identification-review template's probes table (`assessment` and `evidence or reason` columns, not `result`), checks the assessment vocabulary as a closed set, and asks no probe rows of a `not-constructible` design (#61).
- The record validator accepts an exploration log headed `## Frame-lite` for the profile route and asks it for scope and budget only, as SKILL.md § Profile Route prescribes (#62).
- The record validator and hook recognize a profile-route exploration log titled `# Entity profile:` or `# Exploration (…):`, instead of passing it over as not a record (#76).
- The scenario-catalog link in each skill's introduction resolves: it pointed at `main`, which carries no `tests/` paths, and now pins a `dev` commit that holds the catalog (#67).
- The `Data Answer` output style no longer bars a number the user pasted or a worker returned: it separates a number the agent produced from one it was given, lets a given number be reported only with its source named, requires every check the material in hand allows, and requires the answer to say which checks could not be performed and why (#69).

## [0.3.0] - 2026-11-01

### Added

- A PostToolUse hook that structurally validates a written record for all four skills, with a fixture-neutral validator and a shell fallback for hosts without `python3`.
- An install checker that verifies an installed plugin root and its hook command.
- Codex install verification: the install checker exercises the manifest hook path, and the README documents recovering an install that carries test skills.
- A runtime-only release tree built by CI onto `main`, so an install never downloads the evidence archive.
- The `data-answer` output style, installed without being forced active.
- Hypothesis-driven analysis: a preregistration checker that recovers the ledger-writing call from shell redirects and heredocs.
- Decision analysis: value-of-information prices are separated from bounds, and bound verdicts are validated.
- Exploratory data analysis: the description claims generic entity-profiling speech acts, with the gain and cost measured.

### Changed

- The hook and validator fail closed on an unreadable candidate, a crashed validator, an unrecognized exit code, invalid UTF-8, and an unterminated fence.
- Records are parsed fence- and escape-aware, HTML comments are stripped before validation, and placeholders are scoped to template slots.
- Causal identification review: an identified-if verdict requires a probe row for every named assumption, and per-assumption assessments ship as an unmeasured clarification.
- Skills cite the scenario catalogs by URL rather than by a path an install does not carry.
- The shared authorization gate is rendered into every skill from one source file instead of being copied.

### Removed

- Decision analysis: the degraded mode for a missing prior and the verdict-precedence paragraph, each withdrawn after failing its preregistered condition.

## [0.2.0] - 2026-08-09

### Added

- The `decision-analysis` skill, with a record template, a fail-closed record checker, and decision records 001 through 006.
- Entity profiling in `exploratory-data-analysis`.
- This repository serves as its own Claude Code plugin marketplace.

## [0.1.0] - 2026-08-08

### Added

- The `exploratory-data-analysis`, `hypothesis-driven-analysis`, and `causal-identification-review` skills.
- The plugin manifest, README, and repository conventions.

[Unreleased]: https://github.com/briandconnelly/data-reasoning/compare/v0.6.0...dev
[0.6.0]: https://github.com/briandconnelly/data-reasoning/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/briandconnelly/data-reasoning/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/briandconnelly/data-reasoning/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/briandconnelly/data-reasoning/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/briandconnelly/data-reasoning/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/briandconnelly/data-reasoning/releases/tag/v0.1.0
