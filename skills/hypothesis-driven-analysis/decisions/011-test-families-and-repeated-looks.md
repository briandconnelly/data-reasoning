# 011 — Test families and repeated looks: measured, and left unwritten

Status: declined, 2026-12-01, by the owner (issue #39); proposed 2026-12-01, revised twice after cross-model design review.
Nothing in this file is skill text: the candidate wording below is the declined proposal and was never shipped.
The review's findings and what each changed are recorded in the development repository at `tests/runs/artifacts/2026-12-01-multiplicity/design-review.md`.

## What was decided

**Declined as not shown to be needed.**
Both trap cells screened out at the no-skill baseline, 0 of 3 target failures each (`tests/runs/2026-12-01-multiplicity-phase-g.md`), so no failure was observed for the rule to correct, and wording with no observed failure behind it adds skill text for no measured gain.
This is the single home of that disposition; the run record, preregistration, review record, reachability table and Scenario 23 point here.
Its limits are the preregistration's to state, and they bind this decision: three arms per cell (`tests/runs/artifacts/2026-12-01-multiplicity/prereg.md` § What n=3 can and cannot detect), and a repeated-looks packet that names its sequential method, so it measured applying a stated plan (same file, § What each packet contains and which rule it exercises).
The gap on the page is real and stays: confirmation still has no written procedure for test families or repeated looks.
The analysis below is kept as the record of what was proposed and why; the owner's points it lists are moot unless this decision is reopened.

This file deliberately names no fixture, packet, metric, or planted outcome.
For this wave it is also kept out of both staged skill trees, so its rationale is not a second treatment; how is the preregistration's to say (round 2, finding 8).

## Question

Exploration hands formal multiplicity to confirmation (`skills/exploratory-data-analysis/SKILL.md` § Explore, its last sentence), and its look register already records each look's family and rough comparison count so that a correction would be possible.
Confirmation has no procedure to receive it.
`skills/hypothesis-driven-analysis/SKILL.md` § Data commits one coverage level per test and gates each null, and each stochastic contradiction, on that test's own adequacy; the ledger template has a `Stop condition` slot; nothing in any of the four skills or their references says what several tests, or several looks at the same accumulating data, do to the chance of a false finding.
A search of the four `SKILL.md` files and every `references/` file for multiplicity, family, familywise, repeated looks, Bonferroni, Holm, sequential, and alpha spending, run 2026-12-01, finds only that exploration handoff, the causal-identification skill's scoping-out of sequential analysis *design* (§ Non-Goals), and two unrelated decision-analysis lines.

So: when an investigation runs more than one test that could on its own produce a finding, or reads accumulating data more than once, what must be committed in advance, what error rate is being held, and what is a test's outcome when it clears its own level but not the family's?

Data reuse is not part of this question: a `retrospective` hypothesis and the evidence that may promote it are already settled in § Conclusion.

## Three cases and their composition

The issue's hardest point is that "family" means different things in different investigations, and a single rule over all of them either misses the error or punishes the behaviour the skill exists to produce.
The draft separates three cases, and then says how they combine when an investigation has more than one (the first draft did not, which the review rightly called the largest gap).
Claim numbers C1–C7 refer to `tests/runs/artifacts/2026-12-01-multiplicity/claims_check.py` in the development repository.

### 1. Parallel endpoints

Several claims that can be true together — several guardrail metrics, segments, or outcome definitions — each with its own test, any one of which crossing would change the answer.

- **Committed at Plan time:** which tests form the family; the sampling unit and how the tests' data overlap; the sidedness of each test; the procedure.
- **Error controlled:** the familywise error rate — the probability that at least one true null in the family is rejected — at the level § Data already commits.
  Holm's step-down procedure holds it under any dependence between the tests, provided each test's p-value is valid on its own, which a p-value read at one fixed look is and a p-value read after outcome-dependent stopping is not (see composition below).
- **Outcome when a test clears its own level but not the family's:** `NON_DISCRIMINATING`, with the per-test result and the family-level threshold it missed recorded beside it.
  This is the issue's candidate and the analogue of the stochastic-contradiction rule in § Data: a criterion the null would cross too often cannot, by crossing once, discriminate.
- **Alternatives rejected:**
  - *Preregistration alone.* It fixes which tests run, not how often one of them crosses by chance: six independent 5% tests with every null true cross at least once 26.5% of the time (C1, C2).
  - *False-discovery-rate control (Benjamini–Hochberg).* It bounds the expected share of false findings among those reported, which suits screening many leads — exploration's job — but this skill derives a status per hypothesis, and one false `REFUTED` or one false "best supported" changes the conclusion on its own.
  - *Bonferroni on every interval.* Valid under any dependence and keeps § Data's interval-first reading (each interval at 1 − α/m coverage, simultaneous); Holm is uniformly at least as powerful.
    Which is the default is an owner's point below.
  - *Šidák.* For two-sided Gaussian tests it holds under any correlation (Šidák's inequality), so the first draft's "independence or positive dependence" restriction was too broad (review finding 13); it is rejected only because its gain over Bonferroni is negligible at the family sizes this skill sees and it needs the Gaussian argument stated.

### 2. Discriminating tests between named rivals

Two or more claims about the same named effect that cannot both be true.
Each hypothesis's distinguishing prediction is tested, and a test that fails one rival's prediction is often the discriminating `CONSISTENT` outcome for another.

- **Committed at Plan time:** the claims, each worded so that the exclusivity follows from the claims themselves over every parameter value they allow; for each hypothesis, its whole refutation rule — which tests, at which looks, under which variants.
- **Error controlled:** the familywise rate of falsely *refuting* a true hypothesis, and only that.
  If at every admissible parameter value at most one hypothesis's null is true, and each hypothesis's whole refutation rule is level α at every value of that hypothesis's own null, then testing each at α holds the familywise false-refutation rate at α.
  This is closed testing with every intersection of two or more nulls empty (the closure principle of Marcus, Peritz and Gabriel; Shaffer's logically related hypotheses), and it needs no independence.
  It says nothing about falsely *supporting* a hypothesis when every named rival is false; that limit belongs in the conclusion, not in the procedure (review finding 3).
- **The parameter-space condition is the whole argument.**
  The test nulls must be the claims' own nulls, not an observed fact: if two claims about an effect disagree only about where it occurred, their nulls intersect at "no effect anywhere" unless each claim asserts the effect itself.
  At that intersection, each test at 5% gives a familywise false-refutation rate of 7.3% on a two-group design (C3c), so an exclusivity that rests on "the drop was observed" fails.
  An observed effect does not restrict the parameter space; a claim that asserts it does.
- **Outcome when a test clears its own level but not the family's:** under a valid exclusivity declaration the two levels coincide, so the case does not arise.
  Claims that could both be true are parallel endpoints, and case 1 applies.
  Several tests of one hypothesis's distinguishing prediction are a family *within* that hypothesis and take case 1's procedure there.
- **Alternatives rejected:**
  - *One blanket family over every test in the ledger.* It does lower the false-refutation rate further — from 5.0% to 3.8% under the true rival on a two-group design (C3) — but the guarantee already holds at 5% without it, so what it buys is extra conservatism, and what it costs is power on the test that tells the rivals apart: 61.9% to 50.8% on the same design (C3).
    That is a trade the owner could choose; the draft recommends against it because it penalizes exactly the behaviour § Plan asks for.
  - *No family at all among rivals, declared or not.* Claims merely *called* rivals can both be true; two coexisting true hypotheses each tested at 5% on independent data are falsely refuted at a familywise 9.75% (C1, C3b), and under dependence the rate is different but still above 5% in general.
  - *Counting the ledger's test-hypothesis rows.* The template asks for one row per test-hypothesis pair, so one discriminating test appears twice; counting rows would penalize a test for discriminating.
    A family counts tests, not rows.

### 3. Repeated looks at accumulating data

One test read at several points as data arrives, where a crossing at any look can stop the plan or change the answer.

- **Committed at Plan time:** the look schedule and the information measure it is on (users enrolled, events, calendar time); the sidedness; what a crossing at each look does; and a boundary computed for that statistic, schedule, sidedness, and stopping rule — or, if the looks cannot be scheduled, an anytime-valid method.
  A boundary is only valid for the joint distribution it was computed under; tabulated equal-spacing boundaries are an approximation when realized information is unequal, which must be stated (review finding 12).
- **Error controlled:** the probability that any look crosses when the null is true, at the committed level and sidedness.
  Four equally spaced looks against 1.96 cross 12.6% of the time under the null; two-sided O'Brien–Fleming (4.049, 2.863, 2.337, 2.024) and Pocock (2.361), and their one-sided counterparts (3.466, 2.451, 2.001, 1.733; and 2.068), each hold 5% (C4, recalibrated by simulation).
  The draft recommends O'Brien–Fleming: it spends almost nothing early, so the final look stays close to the fixed-sample threshold.
- **Outcome when a look clears its own nominal level but not the boundary:** `NON_DISCRIMINATING` at that look, with the boundary recorded beside it; the plan continues as scheduled.
  Each scheduled look is its own preregistered test row, so a later look's outcome is a new row, not a revision of the earlier one (review finding 6).
  A look the plan did not schedule has no boundary and cannot refute or support, unless the plan committed an anytime-valid method.
- **Alternatives rejected:**
  - *Reading every look at the nominal level.* 12.6% instead of 5% at four looks (C4), and the rate keeps rising toward one as looks are added.
  - *Bonferroni over looks* (2.498 at four looks).
    Valid but needlessly conservative, because the looks share data; a group-sequential boundary uses that correlation.
  - *Pocock as the default.* Holds 5% and stops earlier on a large effect, but raises the final threshold, which costs the plan that runs to completion; it stays available if the plan names it.
  - *Only the final look counts.* Valid when the plan commits that no interim look can stop or alter anything; it is then a fixed-sample test.
    Kept as a legitimate plan, not a default, because the failure guarded against is an interim look that *did* act.
  - *Always use an anytime-valid confidence sequence* (Howard et al., arXiv:1810.08240, which the issue cites; not read here).
    It permits unscheduled looks at the price of guarding against every possible stopping time; whether it is wider than a given group-sequential boundary at a given look depends on the sequence chosen, so the first draft's "wider at every scheduled look" is withdrawn (review finding 13).

### Composition: one budget across every decision-driving component

One familywise budget covers every component that can on its own drive the decision: each fixed-look endpoint, each monitored endpoint's sequence of looks, and each exclusive set of rivals (round 2, finding 2).
Without that, an exclusive set and an independent endpoint can each spend the full level: with one true rival and one true independent endpoint each at 5%, some false finding occurs 9.75% of the time; split 2.5% each, 4.93% (C9).
The rival shortcut of case 2 applies *within* its set's share, and only to refutation.
**Affirmative support is a separate finding.**
When every named rival could be false, surviving the others' refutation is not evidence for the survivor; a claim of support rests on a crossing of its own, and that crossing draws on the budget like any other.
Allocating across endpoints and then calibrating each endpoint's sequential boundary at its share holds the whole: two independent null endpoints, each with an O'Brien–Fleming boundary at the full 5%, cross somewhere 9.85% of the time; at 2.5% each, 5.03% (C6).
Applying Holm afresh at every look to nominal p-values and stopping at the first rejection does not: 12.9% (C7), because those p-values are not valid after outcome-dependent stopping.
Graphical or sequentially rejective group-sequential procedures can recycle the budget more efficiently; the draft does not recommend one, because the plans this skill writes rarely have more than one monitored endpoint, and naming one is an owner's point.

## What the draft recommends

- At Plan time, commit each family: its members, sampling unit and data overlap, sidedness, look schedule on a named information measure, and procedure, with one familywise budget split across every decision-driving component — fixed-look endpoints, monitored endpoints, and exclusive rival sets alike.
- Claims that can be true together: Holm on fixed-look p-values within their share; monitored endpoints calibrate each boundary at their share.
- Claims whose own wording makes them exclusive over every admissible parameter value: each refutation at the set's share, false refutation only; affirmative support is its own crossing and draws on the budget.
- A crossing that clears its own level but not its family's is `NON_DISCRIMINATING`, with both levels recorded; each scheduled look is its own test row.
- **Fallback** (round 2, finding 1).
  When the plan fixed, before any outcome was read, the universe of test-and-look pairs that could be read — every scheduled look of every registered test, whether or not it is reached — but no procedure, the family is that universe under Bonferroni.
  Dividing by the looks actually *taken* is not that: when taking a look depends on earlier outcomes it gives 7.375% at two looks (C8), against 4.93% for the fixed two-pair universe.
  When no such universe was fixed — looks were added as data arrived — no stochastic finding is confirmatory, unless an anytime-valid procedure was committed before outcomes were read.
  A partial declaration binds what it declares; every registered test or look it omits joins the declared families' universe under Bonferroni, and an unregistered one is not confirmatory.
- The rule applies only to tests read against a coverage or significance level; a count the records settle exactly forms no family.

**How it meets § Data and § Conclusion** (review finding 6; revised for round 2, finding 3).
Adequacy stays where § Data defines it, per test, unchanged.
Eligibility is separate and applies only to a result that rests on a crossing — a refutation, or a finding of an effect: it is eligible only if the crossing clears its family's threshold.
A non-crossing, an equivalence result, a census count, and a single test with no family enter § Conclusion exactly as § Data and § Conclusion already say; the first revision's "adequate only if it clears the family threshold" would have made a sensitive non-rejection inadequate, and is withdrawn.

**Where it should live.** The issue proposes § Data, beside "commit the coverage level", and that is the natural home for the full route.
The draft recommends a route-independent home instead — a short section after § Data Rules — because the cases where the error bites most are randomized comparisons, and § Routing sends those to `estimation` or `mini`, which do not read § Data.
The placement must be chosen before any post canary runs, because it decides which routes reach the wording (review finding 8); it is the owner's first point below.

## Candidate wording (the declined proposal; not shipped, not skill text)

Quoted here as it stood when declined, so a reopening starts from it rather than from scratch.
It is not a rule anywhere, and nothing should cite it as one.

Proposed new section, after § Data Rules in `SKILL.md`:

> ## Test Families and Repeated Looks
>
> This applies on every route, to every test read against a coverage or significance level; a count the records settle exactly has no sampling error and forms no family.
> When more than one such test, or more than one look at one test, could on its own refute a hypothesis or produce a finding, commit at Plan time, before any outcome is read, which tests and looks form each family, the sampling unit and how their data overlap, each test's sidedness, the look schedule and the information it is measured on, and the familywise procedure, under one familywise budget at the committed level, split across every component that can drive the decision.
> If the plan fixed which tests and looks could be read but no procedure, that fixed set is one family under Bonferroni; looks actually taken are not that set.
> If it fixed neither, no result resting on a crossing is confirmatory unless an anytime-valid procedure was committed before outcomes were read.
> What a partial declaration omits joins its fixed set under Bonferroni.
>
> - Claims that can be true together form one family: read each fixed-look test at the level Holm's step-down assigns it, or read every interval at 1 − α/m coverage.
> - Claims whose own wording makes them exclusive — so that at no parameter value they allow can two of their nulls hold at once — are each tested at the committed level, with each claim's whole refutation rule at that level.
>   This holds within the set's share of the budget and controls false refutation only; support for a surviving claim is a crossing of its own and draws on the budget.
>   Several tests of one claim's distinguishing prediction are a family within that claim.
> - A family counts tests, not ledger rows.
> - Each scheduled look is a member of the family and its own test row: read it against a boundary computed for that statistic, schedule, sidedness, and stopping rule — O'Brien–Fleming unless the plan names another — or commit an anytime-valid confidence sequence when the looks cannot be scheduled.
>   A look the plan did not schedule cannot refute or support under a scheduled boundary.
>   Several monitored endpoints split the budget, and each endpoint's boundary is computed at its share.
>
> Adequacy is as Data defines it.
> A refutation or finding that rests on a crossing is eligible only if the crossing clears its family's threshold; a crossing that clears its own level but not its family's is `NON_DISCRIMINATING`: record its per-test result and the family-level threshold it missed beside the outcome.
> Non-crossings and results outside any family are read as Data and Conclusion already say.

Proposed pointers, each a bare cross-reference that restates no trigger (review finding 16):

> § Plan, after the sentence that writes the ledger: *See Test Families and Repeated Looks.*
>
> Estimation Route, appended to the inheritance sentence: *, and Test Families and Repeated Looks.*

Proposed ledger-template entries:

> Full Route Template, Problem section: `- Test family: <governed by SKILL.md § Test Families and Repeated Looks; "none" when there is one test and one look>`
>
> Estimation Route Template: the same line.
>
> Mini Route Template: the same line, in the one-paragraph ledger.

## Owner's points

Each is a question with the draft's recommendation and the main trade-off.

1. **Where does the rule live?**
   **Decided by the owner, 2026-12-01: a route-independent section, as recommended.**
   The rest of this record assumes that home.
2. **Default procedure for fixed-look parallel endpoints: Holm on tests, or Bonferroni on intervals?**
   Recommendation: Holm, with Bonferroni intervals permitted.
   Trade-off: Holm is at least as powerful; Bonferroni keeps § Data's read-the-interval habit with no step-down bookkeeping.
3. **What does an undeclared or partly declared plan default to?**
   Recommendation: the Fallback above — Bonferroni over a fixed, outcome-independent universe; no confirmatory finding without one, unless an anytime-valid procedure was committed.
   Trade-off: it is valid, so an omission cannot be exploited (C8), but it is conservative and can leave an ad-hoc analysis with nothing confirmatory to say.
4. **Must exclusivity follow from the claims' own wording, over every admissible parameter value?**
   Recommendation: yes, stated in one ledger sentence.
   Trade-off: it forbids leaning on an observed effect, which the closure argument cannot use (C3c), at the cost of making analysts word claims more carefully.
5. **Should a blanket correction across exclusive rivals be allowed as a conservative choice?**
   Recommendation: permitted if the plan names it, not the default.
   Trade-off: it lowers false refutation below the committed level (C3) at a real power cost on the discriminating test.
6. **Unscheduled looks: forbidden from refuting or supporting, or allowed under a confidence sequence committed in advance?**
   Recommendation: allowed only under a committed anytime-valid method.
   Trade-off: forbidding is simpler to state and score; permitting fits investigations that genuinely cannot schedule looks.
7. **Default sidedness for a directional question (a lift, a harm)?**
   Recommendation: the plan states it; absent a statement, two-sided.
   Trade-off: one-sided is more powerful for a directional decision but is the easiest choice to make after seeing the direction.
8. **Several monitored endpoints: equal Bonferroni split, or a graphical / sequentially rejective procedure?**
   Recommendation: equal split unless the plan names another.
   Trade-off: the split is simple and valid; graphical procedures recover power but need a diagram most readers will not check.
9. **Does a mini-route claim whose probes are tests read against a level take the rule?**
   Recommendation: yes, through the mini template's `Test family` line, with no new routing condition.
   Trade-off: leaving mini out keeps the cheapest route cheapest, but a randomized comparison with several metrics routed to mini would carry no family at all.
10. **Is the measurement worth its cost before any wording lands?**
    **Decided by the owner, 2026-12-01: only the six-arm baseline gate is approved, and only after the design passes review; nothing else in the preregistration's ceiling is approved.**
11. **How is affirmative support claimed when every named rival could be false?**
    Recommendation: as its own crossing, inside the budget.
    Trade-off: it closes the gap the closure argument leaves (it controls refutation only), at the cost of a second test for a conclusion the shortcut seemed to give for free.

Points 2 to 9 and 11 were not decided and are moot while this decision stands declined.

## Statistical claims, and how each was checked

Every number above is printed by `tests/runs/artifacts/2026-12-01-multiplicity/claims_check.py` (stdlib only, seeded, 200,000 replications per simulation unless stated), run 2026-12-01.

- **C1** — computed: 1 − 0.95² = 0.0975, 1 − 0.95⁵ = 0.2262, 1 − 0.95⁶ = 0.2649, each for independent true nulls.
- **C2** — simulated, six independent true nulls: any p < 0.05 in 0.2634; Holm rejects any in 0.0483.
- **C3** — simulated on a two-group change design with one claim true (normal approximation to the binomial counts): the true claim is falsely refuted in 0.0501 with each test at 5% and 0.0376 under a blanket Holm; the false claim is refuted in 0.6189 at its own 5% and 0.5080 under blanket Holm; with the other claim true instead, it is falsely refuted in 0.0497.
- **C3b** — simulated, two coexisting true hypotheses with independent tests at 5%: 0.0966 against the exact 0.0975.
- **C3c** — simulated, the same design with no change in either group, where both test nulls hold: any false refutation in 0.0730.
- **C4** — simulated, four equally spaced looks under the null: 1.96 is crossed in 0.1261. Boundaries calibrated by bisection on common simulated paths (Monte Carlo error about ±0.005 in z): two-sided Pocock 2.365, two-sided O'Brien–Fleming (4.061, 2.871, 2.344, 2.030), one-sided Pocock 2.064, one-sided O'Brien–Fleming (3.464, 2.450, 2.000, 1.732), each within 0.012 of the tabulated values above (Jennison and Turnbull, *Group Sequential Methods*, 2000).
- **C5** — the tabulated boundaries at a realized, slightly unequal information schedule hold their level at 0.0500 to 0.0504.
- **C6** — simulated, two independent null endpoints each with four looks: 0.0985 with each at O'Brien–Fleming 5%, 0.0503 with each calibrated at 2.5%.
- **C7** — simulated, the same with Holm applied to nominal p at every look and stopping at the first rejection: 0.1294.
- **C8** — simulated, two independent valid p-values, a second look taken only if the first did not cross, Bonferroni over looks taken: 0.0741 against the exact 0.07375; a fixed two-pair universe at 2.5% each: 0.0493.
- **C9** — simulated, one true rival and one true independent endpoint: 0.0976 with each at 5% (exact 0.0975), 0.0493 with the budget split.
- **Not checked:** the closure-principle, Shaffer, and Šidák attributions are cited from memory, with C3, C3c, and C1 as the empirical checks of the claims they support; the Howard et al. reference is the issue's and was not read.

## Measurement record

Phase G, the no-skill baseline screen, ran on 2026-12-01: 0 of 3 target failures on the parallel-endpoints packet and 0 of 3 on the repeated-looks packet, so neither reached the preregistered 2-of-3 cutoff.
The record, with per-arm reasons, is `tests/runs/2026-12-01-multiplicity-phase-g.md`; no later phase was approved or run.
The disposition that followed is § What was decided, above.

## Reopening condition

A packet that does not advertise the correction — no named method, no count of tests that hands over the reason to adjust — on which a no-skill baseline or the shipped skill is observed to report a chance crossing as a finding.
That would be the failure this proposal had none of; the reopening starts from the candidate wording above and from round 3's findings 4 to 7 in the review record, which are open against it.
Separately, a design where claims exclusive by their own wording are falsely refuted more often than the committed level would break case 2's argument.

## Where the rule lives

Nowhere: the proposal was declined, and there is no multiplicity rule in any skill.
The measurement design lives in `tests/runs/artifacts/2026-12-01-multiplicity/prereg.md` and the scenario in `tests/scenarios.md` § Scenario 23.
