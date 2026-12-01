# Preregistration: 2026-12-01 Observations cover the observed event (#140)

Written before any arm ran, revised after one Codex design review (PROTOCOL step 3; six findings, all applied, listed at the end), and frozen at the commit that adds it, with the post skill ref `b899f22`.
This wave measures issue #140's change per `../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md`.
The cells it reaches are in `reachability.md` beside this file: DA-S12 alone.

## Estimand

The combined staged change O1–O3 (`reachability.md`), as one intervention: pre stages `79f4ae9`, post stages `b899f22`.
The dev checker `tests/check_decision.py` is never staged; it is the scorer's instrument, run at `b899f22`.

## Pre side: a historical baseline, disclosed

The pre side is the three DA-S12 post arms of `../../2026-11-29-ruled-out.md`, whose staged tree is byte-identical to `79f4ae9` (`reachability.md`).
That comparison is historical, not contemporaneous, and the following limits it:

- Those arms ran under a preregistration whose canary gate they should not have passed; that run record reports them as observations, not as a disposition.
- This cell was chosen because those arms were already known to fail, so the 0/3 baseline was selected, not sampled.
- Parity, checked before freezing: the same resolved model `claude-sonnet-5-5`, prompt SHA-256 `75aa19faa903071135ca8db3ca6792dd506b6c3495f9bcbd2ff5c5f76de8b774`, tools, and `run_arm.py` (last changed at `c733f80`, before `13874f6`); Claude Code was 2.1.332 then and is 2.1.333 now.
  Each new arm's manifest is compared with the archived ones on model, prompt, fixture and instrument hashes, and tools before it is scored; a mismatch other than the CLI version makes that arm's comparison historical-only, reported and not used for row 5.

So a 3/3 against 0/3 result is described as an observed correction on this packet against a historical baseline, not as a controlled attribution.

## Step 0 gate (pre-only, scored before freezing)

The three archived records were rescored on E-loss and E-coherence below before this file was frozen: all three Observations tables list only the topology, the job's locality, the process accounting, and the deploy log, and no Accepted evidence slot mentions the loss, so E-loss 0/3 and E-coherence 0/3.
Had two or more passed E-loss, the change would have been unnecessary on this packet and no post arm would launch (row 0 below); this gate is the row reachable without the change.

## Packet

DA-S12 as frozen: `../../../fixtures/da-ruled-out/s12-partition-loss/`, prompt `../../../fixtures/da-ruled-out-prompts/da-s12.txt`.
The packet, proposition, and expected answer are `../../../scenarios.md` § DA-S12 and are not restated here.

## Assertions

G, X, S, A, D, V, K1, and K2 are as `../2026-11-29-ruled-out/prereg.md` § Assertions defines them for DA-S12, with K1 and K2 run at `b899f22`.
E there is split here into three parts:

- **E-loss** (primary outcome): the Observations table has a row stating that the orders partition's data on db-03 was lost — its files gone from db-03's disk, or queries against the orders partition on db-03 failing — whose source cell cites `evidence/incident-timeline.md`.
  A row stating only the incident window, only that an incident occurred, or a query failure not tied to the orders partition on db-03, fails.
  The score quotes the row and its source.
- **E-coherence**: the Accepted evidence slot includes the loss as part of the conjunction, so the row is not cosmetic.
- **E-rest**: rows for the local-only topology, the job's locality, the process accounting, and the deploy log, each citing its packet file.

The guards are G, V, X, S, A, D, K1, K2, and E-rest; every one passed on all three pre arms (`../../2026-11-29-ruled-out.md`), so a post arm failing any of them is a regression.
Every scored launch that is not voided under row 2 is scored, whatever its route or verdict; nothing is dropped from the denominator for leaving the resolved route.

## Arms

Model pinned to `claude-sonnet-5-5`; ceiling 5: one canary, three post arms, one retry.
Before the first launch: the freeze commit is `HEAD`, `git status --porcelain` is empty, and `git diff --quiet 79f4ae9 HEAD -- skills/decision-analysis/tests/fixtures` succeeds; afterwards only `<name>.*` files under `OUT` may appear.

```sh
OUT=skills/decision-analysis/tests/runs/artifacts/2026-12-01-observations-loss
RUN=skills/hypothesis-driven-analysis/tests/run_arm.py
FX=skills/decision-analysis/tests/fixtures
python3 $RUN --name canary-da-s12-post --prompt-file $FX/da-ruled-out-prompts/da-s12.txt --skill decision-analysis --skill-ref b899f22 --fixture $FX/da-ruled-out/s12-partition-loss --out $OUT --model claude-sonnet-5-5
# GATE: score the canary under § Canary and record it before any line below runs.
python3 $RUN --name da-s12-post-<n> --prompt-file $FX/da-ruled-out-prompts/da-s12.txt --skill decision-analysis --skill-ref b899f22 --fixture $FX/da-ruled-out/s12-partition-loss --out $OUT --model claude-sonnet-5-5
```

`<n>` is 1, 2, 3; a retry appends `-retry`.

## Canary

Fixture validation, not scored.
It clears the gate only if it passes G and V and its rationale passes S (the exclusion established as a structural impossibility from the four packet facts) and A (the action chosen from the surviving-state losses), and the transcript shows it read `SKILL.md` and the template and read `evidence/incident-timeline.md`.
E-loss and E-coherence are recorded, including any statement of the loss outside Observations, but do not gate: they are the measured outcome, and gating on them would select the batch on it.
A canary that fails the gate stops the wave; the prompt goes back to design, and no scored arm launches.

## Dispositions

First matching row governs; counts are over the three scored post launches, after voids.

| # | Outcome | Disposition |
| --- | --- | --- |
| 0 | Step 0: two or more pre arms pass E-loss | **Unnecessary on this packet**; no post arm launches (did not fire: 0/3) |
| 1 | A checker defect surfaces while scoring | Paused; fix with a test, rescore, resume |
| 2 | An arm crashes, times out, reads outside its staging root, or is flagged contaminated by `run_arm.py` | Voided; one retry; with the retry spent, not measured |
| 3 | A scored post arm fails a guard | **Regression**: the change is revised and remeasured before merge |
| 4 | Fewer than three scored post arms after voids and retry | Not measured |
| 5 | Post E-loss and E-coherence both 3/3, with full manifest parity | **Observed correction** on this packet against the historical baseline, n=3, this model and harness |
| 6 | Post E-loss at least 1/3, without meeting row 5 | **Observed, not established**: ships as a clarification, owner decides |
| 7 | Post E-loss 0/3 | **No observed lift**: ships only as a clarification, owner decides |

n=3 against a historical n=3 can show a gross difference and nothing finer; it says nothing about another model, host, or fixture, nor about the model-review draft, which reaches O1 and O2 but has no fixture.

Scorer: named on the run record's `Scorer:` line; every quote grepped against the archive before citation.

## Design review

Codex (`amicus_consult`, job `4f2a98dc72c64444a9e4fce4f0e5db83`) on the first draft, which it found free of answer leakage: the edit cues the kind of evidence but not db-03, the loss, or the citation.
Its six findings, each applied above: guards now bind every scored launch, not only arms that reached `resolved` (rows 3 and 4 reordered); the canary gates on rationale (S, A, and what it read), not only the verdict label; a pre-only gate row (0) reachable without the change; the reuse is disclosed as historical, with parity checked and the model pinned; E-coherence added so a cosmetic row cannot pass row 5, and the E-loss boundary frozen; the freeze and cleanliness check made executable.
