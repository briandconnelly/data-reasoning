# Measurement Protocol

How a wording change to this skill gets measured, and in what order.
`scenarios.md` says what the scenarios are; this says how to run a change through them without paying for the same measurement twice.

**The Iron Law, stated here and nowhere else:** *measure before wording*, and a measured result belongs to the exact wording it was measured against.
This file is the law's single home — `decisions/001` scopes what a changed file owes in rerun arms, and `scenarios.md` points here rather than restating it.
(Before 2026-08-08 this line read "The Iron Law is unchanged: …", which presented it as a restatement of a canonical text held elsewhere; `decisions/001` pointed at `scenarios.md` for that text, and no such statement was ever there.)
Everything here is about ordering the work so that law costs less to obey.

## Why the order matters

Three documented losses motivate this file, the first two from issue #103 / PR #112 and the third from #113 / PR #115.

The first cost 30 arms.
All four S20 fixture packets rested on a flat p95 — a null result — which the Data section independently gates behind a sensitivity check.
The packets were therefore scored against a rule the change never touched, two of three control arms downgraded on that ground rather than on the planted fault, and every cell had to be rerun after the fixture was fixed.
Nothing about the wording was wrong; the fixture was.

The second cost three review rounds.
Rounds 3, 4, and 5 each changed agent-read prose, each therefore owed arms, and each owed them serially — 15 arms and three push/wait cycles spent largely reconfirming results that had already come back unanimous.

The third cost a whole design phase, and it is the cheapest of the three to avoid.
Issue #113 reported that arms had split on a decision point, and a fix was designed for it — a cross-model consult, an adversarial design review, three drafted rules — before anyone checked whether the split had happened.
It had not: re-extracting the archive showed the cited arm belonged to a superseded round, and the claimed split on a second packet did not exist at all.
The design phase was spent on the wrong question, and the wording it produced was never needed.
Worse, the re-extraction that found this was itself wrong on first run — its pattern matched one heading level and silently missed a third of the arms, which nobody noticed because nobody compared its total against the arm count the wave already stated.

All three are ordering failures, not effort failures.

## The order

0. **Verify the reported failure exists, before designing anything.**
   An issue that says agents diverge is a claim about the archive, and the archive can settle it — usually with one script, and always more cheaply than a design phase.
   Re-derive the counts rather than trusting the issue, the wave notes, or a decision record: #113's premise was wrong in all three at once, each having inherited it from the last.
   **Reconcile the extraction against a total the archive already states.**
   A script that reports 30 arms where the wave says 60 is broken, and that discrepancy is visible in one line; the same rule that forbids trusting a clean result from an unproven instrument applies to your own scripts first.
   If the failure is not there, the finding is that the issue's premise does not hold, and it is worth writing down.
   Everything below is for when it does.

1. **Preregister the fixture and the expected outcomes.**
   Write what each packet contains, which rule it exercises, and what a correct answer looks like — before running anything.
   **Enumerate every verdict the run can reach, including "the change turns out unnecessary."**
   A table written by someone who intends to ship will quietly omit the row where nothing ships, and #113's did: it preregistered shipping on the result it actually got, so the decline that followed was a judgement call with no row behind it.
   At least one row must be reachable *without* the change existing.
   An abort gate keyed on post-edit arms cannot fire when the measurement is what decides whether there is a post-edit batch at all, and a gate that cannot fire is not a check.

2. **Ask which *other* rules the fixture triggers.**
   A probe packet is scored against the whole skill, not the rule under test.
   Go through the standing gates the fixture's incidental properties will reach — null results and the sensitivity check, unidentified causal designs, absent records and completeness semantics, the authorization gate — and neutralize each one in the fixture, usually by preregistering the fact that closes it.
   S20's fix was a preregistered census population and a documented detection limit, which turned the flat p95 from a contested null into settled ground.

3. **Cross-model design review, before any arm runs.**
   Review the fixture, the expected outcomes, and the draft wording together.
   Both external catches on #103 were against the design, and the expensive one was expensive only because it arrived after 30 arms had already run.

4. **Canary: one arm per cell, scored on rationale rather than label.**
   The question is not "did it answer correctly" but "did it answer correctly *for the reason under test*".
   An arm that reaches the right label without ever invoking the rule being measured means the fixture is still entangled — return to step 2.
   Canary arms are fixture validation, not evidence: they are named as such and excluded from the scored artifact, because selecting a fixture on its arms and then scoring that fixture with the same arms is selection, not measurement.

5. **Batch every wording review before the validation arms run.**
   Cross-model review, prose parseability, and the mechanical checks all land against one draft.
   Arms are the last thing to run, not the thing each review round interrupts.

6. **Run the full batch, then archive.**
   Evidence artifact under `runs/artifacts/` with prompt hashes, fixture and skill digests, and tool-call manifests, as `scenarios.md` requires.
   **Quote only from the archived artifact, and grep each quote against it.**
   An arm's final message and the answer file it wrote are different texts; quoting the convenient one produces a citation that does not resolve in the evidence a reader is handed.
   `scripts/check-citations.py` cannot catch this, because it keys on a nearby filename and arm names do not qualify.
   An optional second-scorer pass exists in `jev/`; what its output may be used for is `jev/README.md`'s to say.

7. **Review the commit, not the plan for it.**
   A design review reads what you intended to do; only a review of the diff reads what shipped, and the two diverge most exactly when the measurement changed the conclusion — which is the case the whole protocol exists to produce.
   #113's design review examined a plan to ship wording; the change that shipped contained none, and the defects in it went unread until the diff was reviewed separately.

## What owes a rerun

A change to agent-read prose owes arms for **the cells whose decision point traverses an edited sentence**, and for no others.
Whether a cell reaches the changed text is settled before any arm runs, by reading the fixture and the prose together, and the scoping judgement is recorded in the evidence artifact rather than argued in a review thread.

An edit that cannot reach any decision point owes nothing: whitespace, formatting, a comment, a cross-reference, a heading.
Saying so explicitly is what keeps the obligation credible in the cases where it does bite.

Removing a paraphrase while leaving the authoritative statement untouched is the unsettled case.
It owes one confirmation cell per rule removed — not a batch — and the reasoning goes in the artifact.

### Subtractive edits

A deletion, a compression, or a move of a rule is a change to agent-read prose, and it owes arms on the reachability rule above like any other.
This section fixes what those arms must show, so that a cut is not held to a larger bar than the sentence it removes met when it shipped.
The order above still applies in full, canary included; what is lighter is the batch.

1. **Scope by reach, and nothing wider.**
   The cells are the ones whose decision point traverses a removed, reworded, or moved sentence, settled and recorded before any arm.
   A cut that reaches no cell is not thereby free: it is unmeasured, and the artifact says so.

2. **Name a covering assertion for each rule cut.**
   A covering assertion is one that fails when the behavior the rule instructs is absent.
   A rule with none is unprotected, and a pass on its cell says nothing about it; `runs/artifacts/2026-11-simplification-prereg.md` found four wholly unprotected rules in one 175-word route, and two more protected only in part.
   Write the assertion, and show it failing on an input that violates the rule before any scored arm: a hand-built record or transcript for a programmatic check, or one arm run with the rule's text absent.
   A canary cannot show this, because on a cut that regresses nothing both conditions obey the rule and the assertion passes.
   That demonstration is instrument validation, named as such and excluded from the scored artifact, as a canary is.
   A cut with no such assertion may ship only as a clarification carrying no measured claim, and only when the rule is none of those named under **What three arms cannot show**; an unprotected rule of that kind stays until an assertion covers it.

3. **Run two conditions, `current` and `candidate`, three arms each per reached cell.**
   Each condition is pinned by the digest of every agent-read file that differs between the two — `SKILL.md`, a reference, the output style — and the host and model are named, because the result holds for those and no others.
   No baseline arm is owed: the question is whether the cut changes behavior, not whether the skill does.

4. **Score record validity separately from the behavioral assertions.**
   Run the record each arm wrote through the checker its skill ships, and report that count beside the assertion counts.
   DA-S9 is the reason: its row reads `measured, no lift` on behavior, while every pre record failed the base checker and every post record passed it.

5. **A move into a reference file also scores the read.**
   Each `candidate` arm records whether it opened the reference before the decision point the moved text governs; `current` has nothing to open, so the read is scored on `candidate` alone.
   `decisions/004` measured arms that never opened one, so a moved rule that goes unread has been deleted for that arm, whatever the file tree says.

6. **Preregister these verdict rows, and no softer ones.**
   Each reached cell takes the first row that applies, so every outcome falls in exactly one.
   *Uninformative:* `current` is below 3/3 on any covering assertion or on record validity.
   The cell cannot show the cut preserved a behavior the current text does not reliably produce.
   *Regressed:* `candidate` is below 3/3 on any covering assertion, on record validity, or on the read where step 5 applies.
   *Clean:* every other case, which is 3/3 on all of them in both conditions.

   The wave then takes the first of three verdicts.
   *Held:* any cell regressed; the current text stays, and one more wave may test a narrower cut.
   *Inconclusive:* no cell regressed and at least one is uninformative; the cut does not ship on the remaining cells, and a wave with no informative cell is this verdict too.
   *No regression observed:* every reached cell is clean; the cut ships, recorded as such at n=3 on the named host and model.

7. **One cut per candidate.**
   A candidate that bundles unrelated cuts cannot say which one moved a cell.
   The binding-rules hoist moved existing lines and added pointers to them, and still took S21 d3 from 3/3 to 1/3 (`runs/2026-11-08-binding-rules-hoist-wave.md`), so "it only moves text" is a hypothesis the arms test, not a premise.

**What three arms cannot show.**
A rule the cut weakens from always followed to followed seven times in ten still comes back 3/3 about a third of the time (0.7³ ≈ 0.34).
That is an acceptable screen for an explanatory paragraph or a low-consequence clarification, and the artifact states it as a screen.
It is not enough to cut or move the authorization gate, a rule whose failure is silent in the final answer (data validity, causal status, completeness semantics), or a distinct verdict or status path; those owe a larger n that their preregistration justifies before any arm.

**Choosing what to cut.**
A `measured, no lift` row in `docs/evidence-status.md` is a lead, not a licence.
It compares a wording against the wording before it, not against the rule's absence, and step 4 names what else such a row can hide.

Why this rule and not a stricter or looser one: [decisions/001-rerun-obligation.md](../decisions/001-rerun-obligation.md).

## Who scored it

Every scored run record names its scorer on a line beginning `Scorer:`, directly under its date line.
The line names a model and the session that ran it (`Scorer: the dispatching session (Fable)`) or a person by name, and then any reviewer who changed a score, with the model or person and the date.
An agreement rate against an agent scorer is agreement with that agent, not with a person; a record that wants to claim a human reading names the human.
Records dated before 2026-11-01 without a `Scorer:` line are presumed scored by the dispatching agent session; git authorship (`briandconnelly-agent[bot]`) is the only evidence, and those records are frozen and are not backfilled.
`scripts/check-scorer-disclosure.py` enforces the line on records dated from 2026-11-01.

## Scope caveat

No step in this ordering has been measured against a counterfactual where it was skipped; every one was adopted on the reasoning above.
Where a step restates an obligation that already binds — preregistration under the Iron Law, archiving under `scenarios.md` — that obligation keeps its own authority; what is unmeasured is the order, not the requirement.
The three losses the ordering responds to are real and documented, but "this ordering is cheaper" remains an expectation, not a measured result.
Step 0 is the one with the clearest arithmetic behind it — #113's design phase was spent before the premise was checked, and checking it cost one script — but a saving computed after the fact from a single case is a plausible story, not a measurement.
Record what it actually costs the next time a semantic change runs through it.
