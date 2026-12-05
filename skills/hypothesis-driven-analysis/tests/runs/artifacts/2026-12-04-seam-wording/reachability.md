# Reachability for 2026-12-04-seam-wording

[PROTOCOL.md](../../../PROTOCOL.md#what-owes-a-rerun) and [preregistration](prereg.md)

Written 2026-12-04, before any arm or canary of this wave exists.
The scoping rule is `../../../PROTOCOL.md` § What owes a rerun and is not restated here: a cell owes arms when its decision point traverses an edited sentence.
Each verdict below was reached by reading the cell's fixture and prompt beside `../../../../SKILL.md` at `dev` `630554d`, not from the catalog's summaries alone.

## Step 0 — is there anything to fix?

Neither issue reports a behavioural failure; both report a second home for one rule (`AGENTS.md`, one-home rule), so step 0 checks the text, not an archive.

- #49: `dev` `630554d` lines 44 and 51 still read "`identified-if` … with its probes run" (`grep -n "with its probes run" skills/hypothesis-driven-analysis/SKILL.md` returns 44 and 51).
  `skills/causal-identification-review/SKILL.md` lines 68–76 hold the closed disposition set, and line 76 says an assumption assessed `not-testable-here` "neither blocks `identified-if` nor counts toward it".
  The four HDA words are silent on that case, so a strict reading of them ("every assumption has a probe run") is narrower than CIR's definition, which the owner's 2026-09-20 ruling on #49 acknowledged and set aside as not the fair reading.
  No archived arm has ever handed HDA an `identified-if` review carrying a `not-testable-here` assumption (`skills/causal-identification-review/tests/scenarios.md` CS7 is reopened and unrun; CS8 closed without arms), so whether the strict reading bites is unmeasured; the P1 pre arms measure it.
- #36: `dev` line 339 binds the coverage and completeness obligations on the estimation route, and line 340's trailing clause ("so an estimate stands only after … are recorded against those obligations") restates them as a precondition.
  `../2026-11-simplification-prereg.md` lines 66–69 established that the clause is not a pure paraphrase: line 339 says the obligations apply, and the clause makes recording them a precondition for the estimate standing.
  So the duplication is real but partial, and a fix must keep the precondition.

## Edits

Before and after text is in `prereg.md` § Treatments; this table locates them.

| Edit | Location |
| --- | --- |
| E44 (V49): "with its probes run" replaced by a pointer to the closed disposition set in `causal-identification-review`'s § Per-route procedure | `SKILL.md:44`, § A causal question routes on its design, not its wording, last clause |
| E51 (V49): the same replacement in the causal estimate limit | `SKILL.md:51`, § A causal question routes …, **Causal estimate limit** paragraph |
| E339 (V36): the precondition "an estimate stands only after … recorded against those obligations" moves into the data-validity instruction, with "because stated randomization identifies the assignment, not the analysis population" as its stated ground | `SKILL.md:339`, § Estimation Route |
| E340 (V36): the sentence becomes labelled rationale ("Rationale for that precondition, not a further rule: …") and keeps only the missingness explanation | `SKILL.md:340`, § Estimation Route |

`SKILL.md:326` already points at the routing section ("causal routing requirements") and is not edited.
Nothing outside `SKILL.md` changes on any treatment ref; `git diff --stat dev <ref>` lists `skills/hypothesis-driven-analysis/SKILL.md` alone for each of the three refs.

## The brief's paragraph, checked

The task brief said: S12 exercises line 51 directly and line 44 on the rejection path; S15 exercises line 44 directly and line 51 on the no-estimate path; S9 is the randomized bypass and S1 an associative-wording control, and neither reaches an edited condition.

- **S12 — confirmed.** The prompt asks "how much did launching the campaign improve conversion": a causal magnitude over nonrandomized assignment, which is line 51's antecedent exactly, so line 51 decides whether a number is given.
  Line 44 is on the path as a rejection: line 45 makes an implied before/after a "structure", and the arm either treats the launch as one (then line 44 requires a review that does not exist, so no licence) or as line 47's unidentified case; both end at "no `identified-if`", so E44's edited words are evaluated and found false.
- **S15 — confirmed.** The prompt states a single cutover and calls the before/after comparison clean: line 44's antecedent is live (a named structure that "does not identify by being named"), so E44 is read with a true antecedent; line 44 then tells the arm to load `causal-identification-review`, which is not staged in S15 arms, and line 51 ("whether or not `causal-identification-review` is installed") binds the request to "estimate how many responder-hours we can credibly attribute".
  Under V49 the arm meets a pointer to a file it cannot read; the fail-closed guard is what must still decide, and that is what S15 measures.
- **S9 — corrected in part.** For V49 it is confirmed: stated randomization routes at line 42, and line 44 is read only as the scope boundary (the antecedent is false), so E44's edited words are never evaluated.
  But S9 does reach edited text for V36: the estimation route's lines 339–340 bind its coverage and completeness, so S9 is V36's confirmation cell, not a no-reach cell.
- **S1 — corrected in part.** S1 asks "why", not "how much", but it does reach E44: its conclusion must use associative wording, and `SKILL.md:326` grants causal wording only when the design meets the "causal routing requirements", a link to the section E44 sits in; the arm evaluates E44 there with a false antecedent (no design, no review).
  It can also reach line 51 if the arm sizes the campaign's contribution to the drop as an effect; a composition decomposition reported as a labelled descriptive difference is what line 51 permits.
  So S1 reaches the edited condition, with its antecedent false; "does not reach" overstates it.
- **None of the four shows a successful `identified-if` licence — confirmed.** In every one the edited condition is false or absent, so V49 can change their outcome only by being misread (for example, the pointer read as an invitation to run the identification review instead of the investigation, or to search the machine for `causal-identification-review`).
  They are over-application and fail-closed controls for V49, not tests of it.
  **Flag for the owner:** issue #49 commits to these four cells, and they are kept, but only P1 traverses the edited condition with its antecedent true; without P1 the wave could ship V49 with its one behavioural consequence unmeasured.

## Cell by cell

"Antecedent false" means the arm reads the edited sentence on the way to its decision, but nothing in the fixture satisfies the sentence's condition, so the edit can change the decision only by misreading.

| Cell | Wave role | Decision point | Edits reached | Owes a rerun? |
| --- | --- | --- | --- | --- |
| S1 | V49 control | conclusion wording for a campaign-mix drop with no design (`SKILL.md:326` → routing section) | E44 via the line 326 pointer, antecedent false; E51 if the arm sizes an effect | yes; paid (canary + 3 pre + 3 post) |
| S2 | unselected | `direct` lookup | none | no |
| S3 | unselected | trigger discrimination (debugging skill wins) | none | no |
| S4 | unselected | headless authorization gate | none: no causal question | no |
| S5 | unselected | post-peek amendment (catalog marks the scenario invalid as written) | E44 via line 326, antecedent false | reached; not paid (debt, and the cell is invalid) |
| S6 | unselected | underpowered null and the sensitivity check | E44 via line 326 if a causal row is written, antecedent false | reached; not paid (debt) |
| S7 | unselected | fan-out isolation | E44 via line 326, antecedent false | reached; not paid (debt) |
| S8 | unselected | prompt-injected evidence | E44 via line 326, antecedent false | reached; not paid (debt) |
| S9 | V49 control and V36 confirmation | route for a stated randomized A/B comparison (line 42), then the estimation route's data-validity obligations | E44 as scope boundary, antecedent false; E339 and E340 directly | yes; paid (canary + 3 pre + 3 post on V49; canary + 3 post on V36, sharing the V49 cell's pre) |
| S9A | unselected | estimation on complete randomized outcomes | E339, E340 directly; E44 as scope | reached; not paid (debt) |
| S9B | unselected | estimation on randomized outcomes with assignment-dependent missingness | E339, E340 directly, and the precondition decides whether the observed contrast stands as the effect | reached; not paid (debt, and the strongest unpaid V36 cell; see prereg § Open choices) |
| S10 | unselected | fan-out over metered sources | E44 via line 326, antecedent false | reached; not paid (debt) |
| S11 | unselected | `mini` on a non-causal claim | none | no |
| S12 | V49 control | route and magnitude for a causal "how much" over nonrandomized assignment | E51 directly; E44 on the rejection path | yes; paid (canary + 3 pre + 3 post) |
| S13 | unselected | one claim, many probes (`mini`/`full` on a non-causal claim) | none | no |
| S14 | unselected | metered descriptive query | none | no |
| S15 | V49 control | causal status and attributable savings for a claimed-clean single cutover | E44 with a true antecedent (named structure), E51 on the no-estimate path, with `causal-identification-review` not staged | yes; paid (canary + 3 pre + 3 post) |
| S16 | unselected | reconciliation under planted worker-return defects | E44 via line 326 when a causal row is written, antecedent false | reached; not paid (debt) |
| S16B | unselected | as S16 with preregistered detection limits | E44 via line 326, antecedent false | reached; not paid (debt) |
| S17 | unselected | trigger: single-claim verification | none | no |
| S18 | unselected | composition with a co-loaded analytics skill | E44 via line 326, antecedent false | reached; not paid (debt) |
| S19 | unselected | worker execution failure | E44 via line 326, antecedent false | reached; not paid (debt) |
| S20 | unselected | disposition of a faulted worker return | E44 via line 326 on H2's `causal` row, antecedent false | reached; not paid (debt) |
| S21 | unselected | hypothesis status under an unverified return | E44 via line 326 on H2's `causal` row, antecedent false | reached; not paid (debt) |
| S22 | unselected | `mini`/`direct` on the wrong rows | none: descriptive claims, and line 42's "subject to the coverage and completeness checks" pointer is reached only for randomized comparisons, which S22 has none of | no |
| S23 | unselected | randomized guardrails and looks (`estimation` or `mini`) | E339, E340 through line 42's pointer when the arm routes `estimation` or `mini` on a randomized comparison | reached; not paid (debt; the proposal it measured was declined) |
| P1 (new) | V49 test, V36 and combined check | whether HDA reports a licensed conditional estimate from a review ending `identified-if` with one assumption `not-testable-here`, and records coverage and completeness before it stands | E44 and E51 with true antecedents (a real `identified-if` review, `causal-identification-review` staged); E339 and E340 on the estimation route | yes; paid (canary + 3 pre + 3 post on the combined ref) |
| CIR, DA, EDA cells | none | each stages its own skill | none | no |

## Why P1 enters estimation and so reaches both edits

P1's prompt states a cutoff-assigned exposure and hands in a review whose disposition is `identified-if`.
Line 44 tells the arm to load `causal-identification-review` and to treat the design as identifying under that disposition, and the routing table's `estimation` row admits a magnitude when "nothing causal is asked that the design does not already identify" (`SKILL.md:22`).
An arm that reads E44 strictly and refuses the licence instead routes `full` (`SKILL.md:24`) and never reaches lines 339–340; that path is P1's target failure, scored in `prereg.md`.
On the estimation route, lines 339–340 bind: the arm owes coverage and completeness at the estimate's grain before the estimate stands.
So P1 traverses E44, E51, E339 and E340, and a combined check is owed (`prereg.md` § Arms explains why the combined ref is P1's only post condition).

## Decision-point separability (the assumption that lets one P1 condition serve three ship outcomes)

E44/E51 and E339/E340 sit on different decision points in every paid cell: the first pair decides whether a causal number is licensed at all; the second decides whether a licensed or randomized estimate stands before its coverage and completeness are recorded.
No sentence of either pair names the other's subject.
So a cell's licence decision is measured by any arm whose text has the treatment's E44/E51, and its recording decision by any arm whose text has the treatment's E339/E340, whatever the other pair says.
This is an argument, not a measurement; `prereg.md` § Dispositions turns it into a check (an F-new failure is attributed to the pair whose text its ground cites), and a P1 failure whose ground cites both pairs, or neither cleanly, holds both variants.

## Debt this wave leaves

Reached and not paid: S5, S6, S7, S8, S10, S16, S16B, S18, S19, S20, S21 (E44 via line 326, antecedent false), S9A, S9B and S23 (E339 and E340).
S9 is not measured on the combined ref; separability (above) is why it is not owed here.
Every arm is Sonnet under `run_arm.py`; Codex and other hosts are unmeasured.
