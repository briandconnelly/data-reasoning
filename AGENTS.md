# Working in this repository

Most of what this repository ships is prose that an agent executes, and most of what it stores is archived measurement.
An edit can change shipped behavior, or break a record's provenance, while every check passes.
Purpose says what the work is for, the four sections after it state the rules this file owns, and the last two point at the files that own the rest.

## Purpose

- The skills exist so that a person or an agent can carry out a data investigation or analysis that is accurate, and that they can defend to someone who was not there.
- A change is judged by whether it makes the result more accurate or easier to defend for whoever relies on it.
  Procedure that does neither is cost, paid in their time and context.
- Accuracy and defensibility come before speed and context cost, up to a point.
  The default is the best result the request as asked supports; when more context or effort would likely improve it, spending that is the user's choice, offered with what it is expected to buy.
- The project holds its own claims to the standard the skills set: a claim names its evidence, and guidance that has not been measured is labeled as unmeasured.
- This section states the aim, not a change to make.
  A change made in its name owes whatever the files under Before you change say that kind of change owes.

## Writing

- When writing markdown, use one sentence per line for easy diffs
- Commit messages follow conventional commits

## One home per rule

- A normative rule has exactly one home.
  Every other file points at it and does not paraphrase it — two statements of one rule diverge silently, and nothing fails when they do (see `skills/hypothesis-driven-analysis/decisions/004-single-authority-for-normative-rules.md`)
- Text that must ship inside more than one standalone skill is rendered from one source file and never hand-copied.
  Those sources are `scripts/shared-sections/authorization-gate.md` and `scripts/shared-sections/record-delivery.md` (the `RENDERED` list in `scripts/check-shared-sections.py` is the inventory), not the directory around them: the other files there are frozen goldens that a checker snapshots *to*, and `skills/hypothesis-driven-analysis/decisions/007-shared-text-is-rendered-not-copied.md` settles which file is which

## Branches and pull requests

- Branch from `dev` and open pull requests against `dev` (`gh pr create --base dev`).
  `main` is the runtime tree that `.github/workflows/publish-runtime.yml` builds from `dev`; never commit to it or target it.
  GitHub closes issues from `Fixes #N` only on merges into the default branch, which is `main`, so close an issue by hand once its fix merges into `dev`

## Changelog and releases

- `CHANGELOG.md` records every user-visible change under `## [Unreleased]`, in the pull request that makes it; dev-only changes (tests, scripts, evidence) stay out of it.
  A release moves that section under a new version heading, bumps `version` in both plugin manifests, and tags `v<version>` on `dev`

## Before you change

Each line names what to read before one kind of change, for a rule this file does not state.

- Anything, to learn whether it ships or is dev-only: `scripts/build-release-tree.py`, and `REVIEW.md` § What ships for the one exception.
- Agent-read prose (`skills/*/SKILL.md`, `skills/*/references/`, `output-styles/`), to learn whether the edit owes measured runs: `skills/hypothesis-driven-analysis/tests/PROTOCOL.md` § What owes a rerun.
- The word count of one of those files: `scripts/check-context-budget.py`.
- A skill's frontmatter `description`: `skills/exploratory-data-analysis/decisions/006-description-freeze-until-measured.md`.
- A statement that a run measured a `description`: `skills/exploratory-data-analysis/decisions/007-measurement-claim-binding.md`.
  A statement that a run measured anything else: `skills/exploratory-data-analysis/decisions/008-general-ancestry-rule-deferred.md`.
- A rendered source: the decision record its `RENDERED` entry names.
  `python3 scripts/check-shared-sections.py --render` then rewrites its carriers, which are the skills' `SKILL.md` files, so the lines above apply to them.
- A frozen golden in `scripts/shared-sections/`: `skills/exploratory-data-analysis/decisions/001-shared-gate-authority.md`.
- A decision record: the `README.md` in that skill's `decisions/` directory.
- The validator, the hook, or the wording of a message the hook prints: `skills/hypothesis-driven-analysis/decisions/006-instruments-are-not-a-live-self-check.md`.
- A new measurement wave, preregistration, or run record: `skills/hypothesis-driven-analysis/tests/PROTOCOL.md`, all of it.
- An existing file under any `tests/runs/` directory or under `docs/evidence/`, a fixture a manifest pins, or a preregistration whose arms have run: the comment that opens `prek.toml`, and `REVIEW.md` § What Important means here.
- Anything under `jev/`, or a use of its output: `jev/README.md`.

`REVIEW.md` owns how a pull request is reviewed and graded, and restates no project rule.
Its § Always check lists what a reviewer will try against each kind of change.

## Checks

- `prek run --all-files` runs every gate, and it is what CI runs.
  It needs full Git history: a shallow clone fails the commit-pinned citations.
- There is no `pyproject.toml` and no pytest configuration file.
  Each test suite runs through a `prek.toml` hook that declares its own dependencies; `prek run <hook-id> --all-files` runs one.
- Before adding, moving, or renaming a test file, or adding a pytest configuration file: `scripts/check-tests-claimed.py`.
