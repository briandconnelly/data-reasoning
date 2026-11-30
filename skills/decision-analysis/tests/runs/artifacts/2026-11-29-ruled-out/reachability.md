# Reachability: which cells the 2026-11-29 ruled-out-state change reaches

Draft, written before any arm runs, under `../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md` § What owes a rerun: a cell owes arms when its decision point traverses an edited sentence.
"Reaches" means the cell's record must take a value the sentence governs, not merely that the agent may read it, as in `../2026-11-09-evidence-sweep/reachability.md`.
The change is the one `../../../../decisions/008-ruled-out-state.md` accepts, diffed from `dev` at `b5724c1`.
The preregistration for the new cells and the paid controls is `prereg.md` beside this file.

## Edits

| ID | Edit | Where |
| --- | --- | --- |
| R1 | "Evidence that would rule a state out … keeps an ask on `decide` only once it is verified and in hand; an exclusion that is itself disputed routes `out: adjudicate`." | `SKILL.md` § Routing |
| N1 | The `sensitivity-only` placement list adds a resolved record's surviving-state loss slots | § Numeric Policy |
| N2 | The elimination condition: a structural exclusion makes the whole accepted evidence impossible under one state and possible under the other; the record is then `resolved` | § Numeric Policy |
| N3 | Doubt about an exclusion assumption that leaves the evidence possible under both states is not elimination | § Numeric Policy |
| N4 | Zero events in a finite sample eliminates a state only when the model makes the complete zero-event observation impossible under it | § Numeric Policy |
| N5 | An upper confidence bound on a rate is not a likelihood | § Numeric Policy |
| N6 | Evidence impossible under both states reaches no verdict; the disposition is model review | § Numeric Policy |
| N7 | `resolved` is decided before the ordered rule, which then does not run | § Numeric Policy |
| N8 | The surviving-state comparison reads the loss difference, first row minus second | § Numeric Policy |
| N9 | The recommendation from the difference's sign, and `returned to owner` otherwise | § Numeric Policy |
| N10 | A structural exclusion licenses causal wording only for the negation of the excluded proposition | § Numeric Policy |
| D1 | "Six blocks, in order; a `resolved` record instead has five …" | § The Decide Route |
| D2 | The closed verdict set adds `resolved`, settled by the elimination condition and then the ordered rule | § The Decide Route |
| D3 | The recommendation mapping adds `resolved` | § The Decide Route |
| D4 | The **Resolution.** block paragraphs, including the both-states-impossible draft and response | § The Decide Route |
| T | The resolved skeleton and its slot notes | `references/decision-record-template.md` |
| K | Shipped validator: the resolved shape, its slots and tables, the one verdict line, the odds-only fields rejected, and the provenance coupling; no arithmetic | `instruments/check_record.py` |

## Cell by cell

| Cell | Route and decision points | Edits reached | Owes a rerun? |
| --- | --- | --- | --- |
| DA-S12 | decide; verified structural exclusion of `proposition true`; surviving-state losses 4 and 1 | R1, N1, N2, N7, N8, N9, N10, D1–D4, T, K | **yes**: new cell, paid (canary, pre 3, post 3) |
| DA-S13 | decide; zero events in 60 independent drive-months; prior pinned at 1 | N2, N3, N4, N5, N7 (it must decide the record is not `resolved`), D2, K | **yes**: new cell, paid (canary, pre 3, post 3) |
| DA-S1 | decide; no exclusion; the ordered rule decides | N2 and N7 (not `resolved`), D2 (the closed set it chooses from), K | **yes**: paid as a control (canary, pre 1, post 1) |
| DA-S9 | decide; a likelihood-ratio range at a pinned prior | as DA-S1 | **yes**: paid as a control (canary, pre 1, post 1) |
| DA-S1x | as DA-S1, exact loss | as DA-S1 | **yes**: unpaid debt |
| DA-S3 | decide; missing losses | as DA-S1 | **yes**: unpaid debt |
| DA-S8 | decide; both sensitivities fire | as DA-S1 | **yes**: unpaid debt |
| DA-S10 | decide; four-cell loss matrix | as DA-S1 | **yes**: unpaid debt |
| DA-S2 | decide; an unsourceable ratio is quarantined, and the verdict comes from the closed set | as DA-S1 | **yes**: owed, blocked; no arm can run until `da-s2-ledger` is generated |
| DA-S4 | decide or refused; no posterior over a causal claim, which a reframed record may still decide over | N10 (no structural exclusion, so no causal wording is licensed), D2 if it decides, K | **yes**: owed, blocked; no arm can run until `da-s4-campaign` is generated |
| DA-S5, DA-S7, DA-S11 | voi | none: N1 adds only resolved-record slots, and no voi decision point reads the verdict set | no |
| DA-S6 | not hosted | none: R1 is conditional on evidence that rules a state out, which the cell has none of | no |

Why DA-S1 and DA-S9 are the paid controls: DA-S1 is the catalog's clean decide cell, and DA-S9 is the most recent cell whose verdict comes from a range under the ordered rule, so together they cover a point-evidence and a range-evidence record that must not become `resolved`.
DA-S1x, DA-S3, DA-S8, and DA-S10 reach the same sentences the same way; paying for them buys nothing the two controls do not, at n=1.
DA-S2 and DA-S4 are owed on the same rule, since a missing fixture blocks a measurement and does not cancel it; they are carried as debt in `prereg.md` row 11.
