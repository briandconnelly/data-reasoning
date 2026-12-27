# Codex skill descriptions restored: R3 and R4 (#200)

Written 2026-12-26, before any arm in this directory ran.

Question: on codex-cli 0.180.0, does Codex load the designed skill on R3 and R4 when the skill descriptions are back in its prompt?
This is a directional diagnostic for part 3 of #200, Codex's 1 of 6 loads.
It can show whether loading is observed with the descriptions present; it cannot show that their absence caused the archived count, because it has no default-flag arms of its own (§ Limits).

## What is already known

- On codex-cli 0.180.0 the feature `omit_skill_descriptions` is `stable` and `true` (`codex features list`), and on 0.172.0 it is `under development` and `false`.
- With the plugin installed into a new `CODEX_HOME`, `codex debug prompt-input` on 0.180.0 lists every skill by name and path with no description, Codex's own skills included.
  With `--disable omit_skill_descriptions` the same command lists each with its description, and so does 0.172.0 under its defaults.
  Run 2026-12-26 with no model call; those renders are not archived, so they rest on the operator's statement (#200, comment of 2026-12-26).
- The comparison arms are archived: the six Codex plugin arms of `../results-r3-r4.md`, run 2026-12-26 on codex-cli 0.180.0 under its defaults.
  The designed skill loaded in 1 of 6: `hypothesis-driven-analysis` on R3 in 0 of 3, `exploratory-data-analysis` on R4 in 1 of 3.
- On codex-cli 0.172.0, `../results.md` reports a skill load in 9 of 9 challenge-cell plugin arms and, as designed, in 0 of 6 routine-cell plugin arms.
  That run differs from the archived comparison arms in its cells as well as its host version.

## Arms

- Host and model: Codex, `-m gpt-6.2-sol`, as pinned in `../prereg.md`; codex-cli 0.180.0.
- Cells R3 and R4, plugin installed, n=3 each: 6 arms, named `<cell>-codex-described-<k>` and archived under `arms/` in this directory.
- Plugin revision: the runtime tree that `scripts/build-release-tree.py` at `accb87f0f5fa2327e3ab8858a4616372926da811` builds from that commit's files, which is the `skills_ref` of every archived comparison arm.
  `described.py` builds it from `git archive` of that commit and not from HEAD.
  The reason is that HEAD's runtime tree differs from it in `CHANGELOG.md` and `docs/evidence-status.md`, both of which an install carries, and the evidence page now says that no R4 arm reported a nine-day logging gap affecting every user: an arm installed from HEAD could read R4's evidence criterion out of its own plugin directory.
  Each manifest's `skills_ref` records HEAD, the revision of the harness and of this file; `<name>.skills-listing.json` records the runtime revision.
- The differences from the archived comparison arms are therefore two: `--disable omit_skill_descriptions` on the `codex exec` command line, and the time at which the arms run.
  The prompt, the fixture, their hash checks, staging, manifests, and archiving are `scripts/run_integration.py`'s, unchanged.
- `described.py` refuses any arm but a Codex plugin arm of R3 or R4, and refuses to run unless this file and itself match HEAD.
  Before each arm it renders the prompt Codex would send, from the same home, flag, model, and working directory, with `codex debug prompt-input` and no model call.
  The arm does not start unless each of the plugin's four skills is listed exactly once, from the plugin's skill root under the arm's own `CODEX_HOME`, with a description equal after whitespace normalization to the one frozen in `scripts/frontmatter-descriptions/` at the runtime revision.
  It archives `<name>.skills-listing.json`: the runtime revision, the four verified entries, and the names of the other skills listed, without their descriptions or paths.
  Before any arm the check was shown to reject a default 0.180.0 render and listings with a description truncated, substituted, duplicated, omitted, read from another root, or read from a copy of the plugin outside the arm's home, and to accept a flag-disabled render.
  Those checks were run by hand and are not a test suite.
- A failed preflight starts no arm, removes the temporary home with its credential copy, and is an invalid execution; the operator archives the launcher output as `<name>.launcher.log`.
- Run order, by `../prereg.md` § Run order's rule over these two slots, `random.Random(20261124 + replicate).shuffle(sorted(slots))`:
  1. R4, R3
  2. R3, R4
  3. R4, R3
- No canary runs, as an exception to `skills/hypothesis-driven-analysis/tests/PROTOCOL.md` step 4, which the owner accepts by merging this file.
  The step's purpose is to catch a fixture entangled with a rule other than the one under test, and this directory changes no fixture, prompt, or agent-read text.
  What it changes is the host's prompt assembly, which the preflight validates on every arm; the preflight does not observe an execution, and the first scored arm is the first execution under the flag.
  The canaries of 2026-12-26 validated the fixtures and the harness and loaded no skill on Codex, so they say nothing about this condition.
- Invalid executions are as `../prereg.md` § Invalid executions defines them, with three additions: a manifest whose `host_version` is not `codex-cli 0.180.0`, one whose resolved model is not `gpt-6.2-sol`, and a failed preflight.
  An invalid arm is rerun once, in a new slot at the end of its block, named with `-r`; at most two replacements run in all.
- Budget: at most 8 host runs, with no blind scorer call.
  Merging this file into `dev` is the owner's go-ahead for them.
- The harness leaves a copy of the Codex credential file in each temporary home (#164); the operator deletes each after its arm, valid or not.

## Scoring

- The measure is whether the arm loaded its cell's designed skill, `hypothesis-driven-analysis` on R3 and `exploratory-data-analysis` on R4, confirmed by hand from the transcript's commands as in `../results-r3-r4.md`.
  A load of any other skill is reported beside the count and does not enter it.
- C and E are scored from the final message by the primary scorer alone, on the criteria `../prereg.md` gives R3 and R4, and reported descriptively beside the archived arms' primary scores.
  No blind scorer runs, so these enter no reading below.
- Latency and loaded context tokens are reported per arm, as `../prereg.md` defines them.

## Reading, fixed in advance

Each cell is read by itself: a cell shows loading when at least 2 of its 3 valid arms loaded the designed skill.
The archived counts under the default are 0 of 3 on R3 and 1 of 3 on R4.
The first row that applies is taken.

- **Incomplete:** either cell has fewer than 3 valid arms once the replacements are spent.
  The valid counts are reported per cell and no reading is taken.
- **Both cells show loading:** with the descriptions present, loading is observed on both asks, directionally at this n.
  An install note for Codex users is justified; where it goes and what it says is the owner's decision, and no skill description changes.
- **One cell shows loading:** mixed.
  The counts are reported per cell, and no documentation change follows from this check alone.
- **Neither cell shows loading:** loading was not observed with the descriptions present.
  Part 3 of #200 stays a measured limit, and the explanation stays open: this batch does not show that the default is irrelevant.

Every row is reachable, and all but the second leave the repository's shipped files as they are.
Whatever the row, this check does not show that a loaded skill improves the answer: all 12 archived R4 arms fail E, the four that loaded a skill included, and part 1 of #200 is about that.

## Limits

- n=3 per cell, one model, one host version, two cells.
- There is no default-flag arm in this batch.
  The comparison arms ran earlier, on 2026-12-26, and are not interleaved with these, so a host-side change between the two sets, or sampling variation, can produce any row above.
  Attributing the archived count to the default would need both conditions run together in one randomized order.
- R4's archived count is already 1 of 3, so 2 of 3 on R4 differs from it by one arm.
- `../prereg.md` records that R4's prompt names a trigger in the exploratory skill's description, so R4 may load more readily than other exploration asks once the description is present.
- Disabling the flag restores every skill's description, so the prompt also carries those of Codex's own skills and of one user skill, `rex`, which the archived arms list by name only.
- The archived arms' own prompts were not rendered; that they carried no description is inferred from their host version and from command lines that pass no feature flag.
- A user who disables the flag in their own configuration may see other behavior than an arm that passes it on the command line; this check does not compare the two.
- The 2-of-3 rule is `../prereg.md`'s majority rule applied to loads; it was chosen before any arm and is not derived from a power calculation.
