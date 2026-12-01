# 011 — Test families and repeated looks

Status: proposed, 2026-12-01 (issue #39).
Not design-reviewed, and no arm has run.
This is a draft for the owner: the recommendation, the points left to the owner, and the candidate wording are all open, and nothing here is skill text.

## Question

Exploration hands formal multiplicity to confirmation (`skills/exploratory-data-analysis/SKILL.md` § Explore, its last sentence), and its look register already records each look's family and rough comparison count so that a correction would be possible.
Confirmation has no procedure to receive it.
`skills/hypothesis-driven-analysis/SKILL.md` § Data commits one coverage level per test and gates each null, and each stochastic contradiction, on that test's own adequacy; the ledger template has a `Stop condition` slot; nothing in any of the four skills or their references says what several tests, or several looks at the same accumulating data, do to the chance of a false finding.
A search of the four `SKILL.md` files and every `references/` file for multiplicity, family, familywise, repeated looks, Bonferroni, Holm, sequential, and alpha spending, run 2026-12-01, finds only that exploration handoff, the causal-identification skill's scoping-out of sequential analysis *design* (§ Non-Goals), and two unrelated decision-analysis lines.

So: when an investigation runs more than one test that could on its own produce a finding, or reads accumulating data more than once, what must be committed in advance, what error rate is being held, and what is a test's outcome when it clears its own level but not the family's?

Data reuse is not part of this question: a `retrospective` hypothesis and the evidence that may promote it are already settled in § Conclusion.

## Three cases, not one

The issue's hardest point is that "family" means different things in different investigations, and a single rule over all of them either misses the error or punishes the behaviour the skill exists to produce.
The draft separates three cases.

### 1. Parallel endpoints

Several claims that can be true together — six guardrail metrics, five segments, three outcome definitions — each with its own test, any one of which crossing would change the answer.

- **Committed at Plan time:** which tests form the family; the sampling unit and how the tests' data overlap (the same users feed every guardrail); the procedure.
- **Error controlled:** the familywise error rate — the probability that at least one true null in the family is rejected — at the level § Data already commits (5% unless the claim names one).
  Holm's step-down procedure holds it under any dependence between the tests.
- **Outcome when a test clears its own level but not the family's:** `NON_DISCRIMINATING`, with the per-test result and the family-level threshold it missed recorded beside it.
  This is the issue's candidate and the analogue of the stochastic-contradiction rule in § Data: a criterion the null would cross too often cannot, by crossing once, discriminate.
- **Alternatives rejected:**
  - *Preregistration alone.* It fixes which tests run, not how often one of them crosses by chance: six independent 5% tests with every null true cross at least once 26.5% of the time (C1, C2).
  - *False-discovery-rate control (Benjamini–Hochberg).* It bounds the expected share of false findings among those reported, which suits screening many leads — exploration's job — but this skill derives a status per hypothesis, and one false `REFUTED` or one false "best supported" changes the conclusion on its own.
  - *Bonferroni on every interval.* Valid and simple, and it keeps § Data's interval-first reading (each interval at 1 − 5%/m coverage); it is uniformly less powerful than Holm, so the draft offers it as the interval form, not the default.
    Which form is the default is an owner's point below.
  - *Šidák or other dependence-dependent corrections.* Slightly more powerful, but valid only under independence or positive dependence, which a plan would have to argue; Holm needs no such argument.

### 2. Discriminating tests between named rivals

Two or more accounts of the same named effect, where the plan can show that at most one is true — "the drop is confined to card payers" and "the drop is the same size for every payment method" cannot both describe one drop.
Each hypothesis's necessary prediction is tested, and a test that fails one rival's prediction is often the discriminating `CONSISTENT` outcome for another.

- **Committed at Plan time:** the declaration that the rivals are mutually exclusive accounts of the named effect, with the reason it follows from their own predictions; for each hypothesis, which tests bear on its necessary prediction.
- **Error controlled:** still the familywise rate of falsely refuting a true hypothesis.
  When at most one rival is true, only that one can be falsely refuted, so testing each hypothesis at the committed level already holds the familywise rate at that level.
  This is closed testing with every intersection of two or more rivals empty (Marcus, Peritz and Gabriel's closure principle; Shaffer's logically related hypotheses), not an exemption.
  Several tests of one hypothesis's necessary prediction are a family *within* that hypothesis and take case 1's procedure there.
- **Outcome when a test clears its own level but not the family's:** under a valid exclusivity declaration the two levels coincide, so the case does not arise.
  Rivals that could both be true are not this case; they are parallel endpoints, and case 1's outcome applies.
- **Alternatives rejected:**
  - *One blanket family over every test in the ledger.* It over-penalizes exactly the behaviour § Plan asks for — preregistering rivals and the test that tells them apart.
    On the c-rivals design, testing at 5% refutes the false rival 61.7% of the time; a blanket Holm over the packet's two tests cuts that to 50.8% with no gain in error control, because the familywise rate is already 5.1% without it (C3).
    On the committed seed, the blanket correction leaves the false rival standing and so withholds "best supported" from the true account (`tests/fixtures/s23-multiplicity-ground-truth.md`).
  - *No family at all among rivals, declared or not.* Rivals the plan merely *calls* rivals can both be true; two coexisting true hypotheses each tested at 5% are falsely refuted at a familywise 9.8% (C3b).
    The exemption has to rest on a declaration that follows from the predictions, and fails back to case 1 when it does not.
  - *Counting the ledger's test-hypothesis rows.* The template asks for one row per test-hypothesis pair, so one discriminating test appears twice; counting rows would penalize a test for discriminating.
    A family counts tests, not rows.

### 3. Repeated looks at accumulating data

One test read at several points as data arrives, where a crossing at any look can stop the plan or change the answer — a stop condition checked weekly, an experiment that ships at the first significant look.

- **Committed at Plan time:** the look schedule (when, and on what information), what a crossing at each look does (stop, ship, continue), and the boundary; or, if the looks cannot be scheduled, an anytime-valid method instead.
  This is where the ledger's `Stop condition` and the family meet: a stop condition checked at more than one look is a repeated-looks family.
- **Error controlled:** the probability that any look crosses when the null is true, at the committed level.
  Four equally spaced looks against 1.96 cross 12.6% of the time under the null; O'Brien–Fleming boundaries (4.049, 2.863, 2.337, 2.024) and Pocock's constant 2.361 each hold it at 5% (C4).
  The draft recommends O'Brien–Fleming: it spends almost nothing early, so the final look stays close to the fixed-sample threshold and a plan that runs to completion loses little.
- **Outcome when a look clears its own nominal level but not the boundary:** `NON_DISCRIMINATING` at that look, with the boundary recorded beside it; the plan continues as scheduled.
  A look the plan did not schedule has no boundary to be read against and cannot refute or support, unless the plan committed an anytime-valid method.
- **Alternatives rejected:**
  - *Reading every look at the nominal level.* 12.6% instead of 5% at four looks (C4), and the rate grows without bound as looks are added.
  - *Bonferroni over looks* (2.498 at four looks).
    Valid but needlessly conservative, because the looks share data; a group-sequential boundary uses that correlation.
  - *Pocock as the default.* Holds 5% and stops earlier on a large effect, but raises the final threshold to 2.361, which costs the plan that runs to completion; it stays available if the plan names it.
  - *Only the final look counts.* Valid when the plan commits that no interim look can stop or alter anything; it is then a fixed-sample test and needs no boundary.
    The draft keeps it as a legitimate plan, not a default, because the failure it guards against is an interim look that *did* act.
  - *Always use an anytime-valid confidence sequence* (Howard et al., arXiv:1810.08240, which the issue cites; not checked here).
    It permits unscheduled looks but is wider than a group-sequential boundary at every scheduled look; the draft reserves it for plans that cannot schedule their looks.
    Whether to require it for unscheduled looks is an owner's point.

## What the draft recommends

A compact contract, not a statistics reference: at Plan time, commit each family's members, its sampling unit and data overlap, its look schedule, and its procedure; a plan that registers several tests without that entry is one family of all of them, under Holm, so an omitted declaration cannot be exploited after the outcomes are read.
Rivals the plan declares mutually exclusive, on the strength of their own predictions, are not a family against each other.
Looks are members of the family, read against a group-sequential boundary.
A test that clears its own level but not its family's is `NON_DISCRIMINATING` with both levels recorded.
The rule applies only to tests read against a coverage or significance level; a count the records settle exactly has no sampling error and no family.

**Where it should live.** The issue proposes § Data, beside "commit the coverage level", and that is the natural home for the full route.
The draft recommends a route-independent home instead — a short section after § Data Rules — because the fixtures this work built showed that the cases where the error bites most are randomized comparisons, and § Routing sends a randomized comparison to `estimation` or `mini`, which do not read § Data.
The Estimation Route's inheritance sentence, the mini row of the ledger template, the full route's § Plan, and the ledger's new slot would each point at that section without restating it.
Exploration's § Explore handoff already points the right way and does not change.
This is the owner's first point below.

## Statistical claims, and how each was checked

Every number above is computed by `tests/runs/artifacts/2026-12-01-multiplicity/claims_check.py` (stdlib only, seeded, 200,000 replications per simulation unless stated); the output below is its run on 2026-12-01.

- **C1** — computed: 1 − 0.95⁵ = 0.2262 and 1 − 0.95⁶ = 0.2649.
- **C2** — simulated, six independent true nulls: any p < 0.05 in 0.2634; Holm rejects any in 0.0483.
- **C2b** — simulated on the fixture's own generator, 300 fresh seeds: at least one of the six guardrails below 0.05 in 0.270.
- **C3** — simulated on the c-rivals design under H1 (normal approximation to the binomial counts): H1 falsely refuted at 0.0509 with each test at 5%; H2 refuted at 0.6174 at its own 5% and 0.5075 under a blanket Holm over the two tests; under H2 instead, H2 falsely refuted at 0.0496.
- **C3b** — simulated, two coexisting true hypotheses each at 5%: familywise 0.0978 against the exact 0.0975.
- **C4** — simulated, four equally spaced looks under the null: any look crosses 1.96 in 0.1261, Pocock 2.361 in 0.0501, O'Brien–Fleming in 0.0506.
  The boundary values themselves are taken from the standard tables (Jennison and Turnbull, *Group Sequential Methods*, 2000); the simulation checks the overall level they give, not their derivation, and 0.0506 is within about one standard error (0.0005) of 0.05.
- **C5** — computed on the b-looks fixture: information fractions 0.250, 0.498, 0.749, 1.000, so equal-spacing boundaries apply.
- **Not checked:** the closure-principle and Shaffer attributions are cited from memory, and the C3 result is the empirical check of the claim they support; the Howard et al. reference is the issue's and was not read.

## Candidate wording (a proposal, not skill text)

Quoted here only so the owner and the design review can read it beside the reasoning.
On acceptance it moves to its home, and this section is replaced by a pointer, per the pointer rule in `README.md`.

Proposed new section, after § Data Rules in `SKILL.md`:

> ## Test Families and Repeated Looks
>
> This applies on every route, to every test read against a coverage or significance level; a count the records settle exactly has no sampling error and forms no family.
> When more than one such test could on its own refute a hypothesis or produce a finding, commit at Plan time, before any outcome is read, which tests form each family, the sampling unit and how the tests' data overlap, the look schedule, and the familywise procedure, in the ledger's `Test family` entry.
> A plan that registers several such tests without that entry has made them one family under Holm's procedure at the committed level.
>
> - Claims that can be true together — several metrics, segments, or outcome definitions — form one family: read each test at the level Holm's step-down assigns it, or read every interval at 1 − α/m coverage, never at the per-test level.
> - Rivals the plan declares mutually exclusive accounts of the same named effect, so that at most one can be true, are not a family against each other: each is tested at the committed level, because only the true one can be falsely refuted.
>   The declaration must follow from the rivals' own predictions; rivals that could both hold are claims that can be true together.
>   Several tests of one hypothesis's necessary prediction are a family within that hypothesis.
> - A family counts tests, not ledger rows: a test that bears on two hypotheses is one member.
> - Each look at accumulating data that can stop the plan or change the answer is a member of the same family: schedule the looks and read each against a group-sequential boundary — O'Brien–Fleming unless the plan names another — or commit an anytime-valid confidence sequence when the looks cannot be scheduled.
>   A look the plan did not schedule cannot refute or support under a scheduled boundary.
>
> A test that clears its own level but not its family's is `NON_DISCRIMINATING`: record its per-test result and the family-level threshold it missed beside the outcome.

Proposed pointers, each a single clause:

> § Plan, after the sentence that writes the ledger: *Several tests or looks that could each produce a finding are committed as a family; see Test Families and Repeated Looks.*
>
> Estimation Route, appended to the inheritance sentence: *, and Test Families and Repeated Looks when the estimate rests on more than one test or look.*

Proposed ledger-template slot, in the full-route Problem section after `Stop condition`:

> - Test family: <for each family: its tests, sampling unit and data overlap, look schedule or "one look", procedure — or "none: one test" — governed by SKILL.md § Test Families and Repeated Looks; a stop condition checked at more than one look names its schedule here>

and, in the Mini Route Template, one clause naming the family when the claim's probes are tests read against a level.

## Owner's points

Each is phrased as a question with the draft's recommendation and the trade-off.
They are collected again in `tests/runs/artifacts/2026-12-01-multiplicity/prereg.md` § What the owner decides, which points here.

1. **Where does the rule live: § Data (full route only), or a route-independent section that estimation and mini point at?**
   Recommendation: route-independent.
   Trade-off: § Data keeps the rule next to the coverage level it extends and touches only full-route cells, but misses the randomized comparisons that route to `estimation` and `mini`; the route-independent home reaches them and so owes arms on more existing cells.
2. **Default procedure for parallel endpoints: Holm on tests, or Bonferroni on intervals?**
   Recommendation: Holm as the default, Bonferroni intervals permitted.
   Trade-off: Holm is uniformly more powerful; Bonferroni keeps § Data's read-the-interval habit with no step-down bookkeeping.
3. **Does an undeclared family default to "everything is one family under Holm"?**
   Recommendation: yes.
   Trade-off: it makes an omitted declaration safe rather than exploitable, but can over-penalize a plan that simply forgot to declare its rivals exclusive; the fix for that is the declaration, which is cheap.
4. **Is exclusivity declared by the analyst, or must it be shown from the predictions?**
   Recommendation: shown from the predictions, in one sentence in the ledger.
   Trade-off: a bare declaration is easier to write and easier to abuse; requiring the reason costs a sentence and is checkable.
5. **Unscheduled looks: forbidden from refuting or supporting, or allowed under a confidence sequence committed in advance?**
   Recommendation: allowed only under a committed anytime-valid method.
   Trade-off: forbidding is simpler to state and score; permitting confidence sequences fits investigations that genuinely cannot schedule looks, at the cost of naming a method few readers will compute by hand.
6. **Does a mini-route claim whose probes are tests read against a level take the rule?**
   Recommendation: yes, through the one mini-template clause, with no new routing condition.
   Trade-off: leaving mini out keeps the cheapest route cheapest, but a randomized comparison with several metrics routed to mini would then carry no family at all.
7. **Is the measurement worth its cost before any wording lands?**
   The preregistration proposes a gated wave of at most 36 Sonnet arms, about $12 at the 2026-11-10 wave's $0.33 per arm, in which the first six arms (no-skill baselines) can end it.
   Recommendation: approve the gate (6 arms, about $2) now and the rest only if the gate passes.
   Trade-off: running the gate alone risks a second approval round; approving everything risks paying for pre and post arms on a cell the baseline shows is too easy, as Scenario 22 did.

## Reopening condition

The baseline gate in the preregistration fails on both trap cells — no-skill arms do not report the chance finding — which would mean the gap on the page does not become a gap in behaviour at this frame, as decision 008 found for the cheap routes.
Separately, a fixture where a correctly declared exclusive pair is falsely refuted more often than the committed level would break case 2's argument.

## Where the rule lives

Nowhere yet: there is no multiplicity rule in any skill.
If adopted, this section names the home the owner chooses under point 1 and nothing else.
The measurement design lives in `tests/runs/artifacts/2026-12-01-multiplicity/prereg.md`, the scenario in `tests/scenarios.md` § Scenario 23, and the fixture's facts in `tests/fixtures/s23-multiplicity-ground-truth.md`.
