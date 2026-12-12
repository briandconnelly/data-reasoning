# 009 — The threshold contract, and evidence with no supportable ratio

Status: rulings recorded, wording withdrawn, 2026-12-12 (issues #168, #169, #171).
The owner ruled on both questions; the SKILL.md wording drafted for them was measured the same day, showed no lift and a regression row on one cell, and was not merged (§ Outcome).
`../SKILL.md` is unchanged by this decision.

## Questions

Two gaps in `../SKILL.md` § Numeric Policy's ordered verdict rule, both found by the 0.6.0 review and both reproduced against `tests/check_decision.py` before any design.

1. **Evidence in hand with no supportable ratio, under a supported prior (#168).**
   The policy forbade `robust` ("hypothetical inputs alone never reach `robust`") and named no verdict to take instead.
   With a point prior and point belief-grade losses no other clause applies, so the policy gave such a record no verdict.
   The checkers did not close the gap: both rejected `robust`, the dev checker rejected `evidence-sensitive` for want of a ranged ratio, and, because it skipped its arithmetic when every ratio was missing, it accepted `prior-sensitive` or `loss-sensitive` with a crossover the numbers did not support (`../tests/runs/artifacts/2026-12-12-threshold-contract/step0_check.py` reproduces each).
2. **A stated Decision threshold beside stated losses (#169).**
   `007-evidence-sweep-and-loss-orientation.md` left this open.
   The template lets the threshold slot hold a range, and nothing said what a range does: with posterior odds 1 and a threshold of 0.8–1.2, both checkers accepted `robust` recommending either action.
   Nothing said what happens when a stated threshold and the stated loss ratio imply different cutoffs, and the checker used the stated one for some clauses and their hull for others.
   The belief-grade rule capped a `sensitivity-only` loss and let a `sensitivity-only` threshold through.

## Owner rulings (2026-12-12)

- **#168:** the verdict is `evidence-sensitive`, the record reports the ratio the unquantified evidence would need for the action to flip, and the choice returns to the owner.
- **#169:** the template keeps threshold ranges; a flip that the stated preferences cause is `loss-sensitive` with a loss-ratio crossover; a stated threshold that conflicts with the loss-implied one is disclosed and is `loss-sensitive` when the action depends on which governs, unless the owner says which does; a threshold with a class that is not belief-grade caps the verdict as a loss with that class does; a stated threshold never overrides the losses without the owner saying so.

## Decision

The rulings above are the rule; `../SKILL.md` § Numeric Policy does not yet state them (§ Outcome).
This section gives the design choices `tests/decision_arithmetic.py` makes under them.

- **Each stated preference supplies a cutoff, and the set is their union, not their hull.**
  Two separated cutoffs leave a gap, and posterior odds in the gap are where the preferences disagree; odds beyond both are where they agree, which stays `robust`.
  The prior clause tests each cutoff, since a prior class that reaches either can flip the action under that preference.
- **One loss-ratio crossover serves every preference flip.**
  A threshold t is a loss ratio of 1/t, so the flip point is the reciprocal of the posterior odds at the stated prior whichever slot carried the preference.
  The record template needed no new slot or sentinel.
- **A threshold that is the loss ratio's reciprocal as written is one cutoff.**
  A record that states a loss ratio of 9 and a threshold of 0.11 has rounded, not disagreed, and an archived `evidence-sensitive` record of exactly that kind would otherwise read as a preference conflict.
  The dev checker treats the two as one cutoff, the threshold as written, when one is the other's reciprocal exactly, or is that reciprocal rounded and is itself written to two significant figures or more.
  A one-digit figure is never read as a rounding: `2` is within half a unit of 1/0.45 and of 1/0.48, and reading it so discarded a loss-range endpoint in one review round and merged the cutoffs 0.48 and 0.5 in the next.
- **A threshold-only owner fills the loss slots from the threshold.**
  The template requires numeric loss slots and said only that a derived threshold carries the loss ratio's class.
  Its slot note now says the converse, so a stated threshold range gives a loss range with the same class and the existing loss-range clause reads it.
- **A crossover has one component per cutoff.**
  With two disjoint cutoffs the prior-odds and likelihood-ratio crossovers are two values each, and a number between them is not a flip point.
- **The class is swept together with the stated prior.**
  A crossover inside the class, inside a stated prior range, or between a stated prior and a class that leaves it out is a prior flip, and it outranks a preference or evidence flip the stated posterior also shows.
  The exact-tie rule is the all-point, one-cutoff case: with two cutoffs that differ and no prior flip, posterior odds on either one are a preference flip.
- **The owner's override uses the slots that exist.**
  Once the owner says which preference governs, the record carries that one and derives the other slot from it; no override marker was added.
- **With no supported ratio the posterior is the prior, un-updated.**
  The hypothetical crossover is the cutoff over the stated prior odds.
  The earlier clauses keep their order: a prior class or a preference that flips the action still governs first.
- **The arithmetic has one dev-only home (#171).**
  `tests/decision_arithmetic.py` computes the ordered rule exactly, in rational interval arithmetic, and `tests/check_decision.py` compares a record against it and words the findings.
  It is checked against a pointwise brute-force oracle over generated cases (`tests/test_decision_arithmetic.py`).
  The shipped validator still does no arithmetic, for the reasons 007 gives; its two changes are a threshold class check and the reworded missing-ratio finding.

## What changed for existing records

The dev checker's findings on the 57 archived decide records in `tests/ordinary_record_findings.json` are unchanged, finding for finding.
Four kinds of record that both checkers accepted before are now rejected by the dev checker, each tested by name in `tests/test_check_decision.py`:

- `robust` with posterior odds strictly between a stated threshold and a different loss-implied cutoff;
- `robust` with posterior odds inside a stated threshold range;
- `robust`, `prior-sensitive`, or `evidence-sensitive` under a stated threshold whose class is not belief-grade;
- `loss-sensitive` justified by a loss range the posterior does not reach, when a stated threshold was the reason the old hull reached it;
- `robust` whose swept prior class excludes the stated prior and lies on the other side of a cutoff;
- `prior-sensitive` or `loss-sensitive` with every ratio missing and a crossover the numbers do not give, which the old checker passed by skipping its arithmetic.

One kind that was rejected is now accepted: `evidence-sensitive` with every evidence row in the missing-ratio form and the hypothetical crossover.

## Design review

Codex reviewed the draft four times on 2026-12-12, before any arm: eighteen findings, then ten, six, and six on successive revisions.
The third round confirmed the prior clause, the reached-crossover check, the exact un-updated posterior, and the three cells' expected answers, and found the one-digit reconciliation case above, a point-prior reading of the SKILL.md sweep sentence that would have changed DA-S9, checker diagnostics that recommended a clause below an active cap, and two gaps in the preregistration's canary rules; each is fixed.
A fourth review, the last of the eight calls budgeted, found the checker applying a 5% distance limit the policy does not state, DA-S14's primary assertion satisfiable by an arm that withholds over the prior, no void rule for a control canary, and an existence check counted as a read of a decision record; each is fixed and tested, and those fixes have not been reviewed.
The second round found that the first fix to the prior clause still lost precedence when the stated posterior showed another sensitivity, that requiring reciprocal agreement in both directions split an ordinary rounded pair into two cutoffs, and that the preregistration's scoring classes and control outcomes were ambiguous; each is fixed and tested, and the round has not been reviewed a third time.
From the first round:
Six were arithmetic or checker defects, each reproduced and fixed with a test that fails on the draft: a one-way reciprocal reconciliation that discarded a loss-range endpoint, a `robust` result whose class disagreed with its stated prior, a likelihood-ratio crossover accepted between two disjoint cutoffs, a threshold-only cap that skipped crossover validation, a crash on prior odds of zero, and float parsing in the module's command line.
The oracle in `tests/test_decision_arithmetic.py` had mirrored the rule clause by clause and shared two of those blind spots; the suite now also holds every `robust` result to its meaning, one action at every corner of the inputs.
The rest were fixture and preregistration defects, answered in the fixtures and in the preregistration itself.

## Open questions

- **A supported ratio beside an unquantified item.**
  The rule above covers the case where no supported ratio remains.
  A record with one supported ratio and one unquantified item can still be `robust`, although the unquantified item is no better characterized there than when it stands alone.
  Extending the clause would make most records with any unquantified item `evidence-sensitive`; that is a larger change than #168 asked for and is left for the owner.
- **Direction.**
  A source can support a ratio's direction and no magnitude.
  When the direction points away from the cutoff the un-updated prior already clears, no ratio consistent with the source flips the action, and the rule still returns `evidence-sensitive`.
  A one-sided range would express this, and the template's numeric slots have no form for an unbounded endpoint (see `008-ruled-out-state.md` for the same limit).
  The 2026-12-12 wave does not measure this case.

- **Which slot is the source.**
  A record does not say whether its threshold was derived from its loss ratio or the reverse, so the checker reads a display-equivalent pair at the threshold as written.
  Posterior odds that fall between a rounded threshold and the exact reciprocal are then read by the rounded figure.
  A slot form that marks the derived value would remove the guess; it is a template change and the owner's to make.
- **Tolerance on a stated crossover.**
  A stated crossover is compared with the computed one within 1% or its own rounding, as before this decision.
  Two crossover components closer together than that cannot be told apart, so a value between them passes.

## Outcome (2026-12-12)

The wave in `../tests/runs/artifacts/2026-12-12-threshold-contract/` ran 22 scored arms on three new cells and two controls; its result record is in that directory.
The skill at the pre ref met the primary assertion in nine arms of nine: it already withholds, for the reason each ruling names, on all three packets.
The drafted wording met it in three of three on DA-S15 and DA-S16 and in one of three on DA-S14, where two final messages recommended an action beside a record that returned the choice.
The preregistered rows were no lift on two cells and a regression on the third, so the SKILL.md and template edits and the shipped-validator change were withdrawn; they are preserved at commit `f0c0fe768a1501d66ebc6e5e2f2dbaa8a68793c8`.
What merged is dev-only: the arithmetic, the dev checker that enforces the rulings, the three cells and their fixtures, and the wave's archive.
The result is for one model and harness at three arms per treatment.

## Reopening condition

A measured arm at the shipped text that states both preferences and silently applies one, that recommends an action on evidence with no supportable ratio, or that gives an unquantified item a ratio in order to reach the hypothetical crossover; or an owner ruling on any open question.
Any of these reopens the question of stating the rulings in `../SKILL.md`, which owes a new wave.

## Where the rules live

- The ordered rule and the belief-grade cap for losses: `../SKILL.md` § Numeric Policy.
- The threshold contract and the no-supported-ratio verdict: § Owner rulings above, until `../SKILL.md` states them.
- The slot forms: `../references/decision-record-template.md` § Slot notes, unchanged by this decision.
- The arithmetic: `tests/decision_arithmetic.py`; the record checks: `tests/check_decision.py`, which enforces the rulings, and `instruments/check_record.py`, which is unchanged and does no arithmetic.
