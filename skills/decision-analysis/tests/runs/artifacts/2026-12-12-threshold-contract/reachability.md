# Reachability for 2026-12-12-threshold-contract

[PROTOCOL.md](../../../../../hypothesis-driven-analysis/tests/PROTOCOL.md#what-owes-a-rerun) and [preregistration](prereg.md)

## Edits

| Edit | Location |
| --- | --- |
| T1: with no supported ratio under a supported prior the posterior is the prior, and the `evidence-sensitive` clause takes the case with a hypothetical crossover | `SKILL.md` § Numeric Policy, the no-supported-ratio sentence and the `evidence-sensitive` clause |
| T2: a stated Decision threshold joins the belief-grade cap | `SKILL.md` § Numeric Policy, the belief-grade sentence and the first `loss-sensitive` clause |
| T3: each stated preference supplies a cutoff; differing cutoffs are disclosed, never chosen between; the prior clause tests a stated threshold; the second `loss-sensitive` clause covers a threshold range and a conflict | `SKILL.md` § Numeric Policy, the orientation paragraph, the `prior-sensitive` clause, the second `loss-sensitive` clause |
| T4: the missing-ratio finding is reworded and a threshold class finding is added | `instruments/check_record.py`, staged from each arm's own ref; an arm meets it by running the validator as `SKILL.md` § Record Delivery directs, since `run_arm.py` keeps the installed plugin and its hook out of the arm |
| T5: a loss ratio derived from an elicited threshold is its reciprocal and carries its class | `references/decision-record-template.md` § Slot notes |
| T6: the exact-tie sentence is restricted to one cutoff, and a prior class that leaves the stated prior on the other side of a cutoff flips the action | `SKILL.md` § Numeric Policy, the sentences after the ordered rule |

## Cell by cell

| Cell | Wave role | Decision point | Edits reached | Owes a rerun? |
| --- | --- | --- | --- | --- |
| DA-S1 | unselected | decide; no supported prior, one sourced ratio, an elicited loss ratio of 10 with its derived threshold | T3 is read, and its same-cutoff sentence is the branch a derived threshold takes; T2 only if the threshold's class is not the loss ratio's; T6 only if the swept class leaves the stated prior out, and the cell has no supported prior | **debt, unpaid**: reached on a branch that changes no expected value; DA-S8 runs on the same ledger as this wave's control |
| DA-S2 | unselected | decide; the unsourceable ratio is quarantined | T1 if the ledger's prior were supported; the catalog expects `prior-sensitive` or `loss-sensitive`, which T1 does not displace under an unsupported prior | no arm possible: the fixture is not built; the assertion is noted as predating `evidence-sensitive` |
| DA-S3 | unselected | decide; no losses stated | T2 and T3 are read; no threshold is stated, so neither branch is taken | no |
| DA-S4 | unselected | decide or refused; blocked on fixtures | none | no |
| DA-S5 | unselected | voi | none | no |
| DA-S6 | unselected | not hosted | none | no |
| DA-S7 | unselected | voi | none | no |
| DA-S8 | control | decide; both sensitivities fire, `prior-sensitive` | T3 (the `prior-sensitive` clause's new phrase) | **yes**: paid as a control, canary and one pre and post arm |
| DA-S9 | control | decide; a ratio range alone flips the action | T1 (the `evidence-sensitive` clause's new sentence) | **yes**: paid as a control, canary and one pre and post arm |
| DA-S10 | unselected | decide; orientation of a four-cell loss matrix, `robust` | T3 is read: the orientation paragraph gained three sentences beside the rule this cell tests; no threshold is stated | **debt, unpaid**: the nearest unselected cell to the edit; the owner may add it as a third control |
| DA-S11 | unselected | voi | none | no |
| DA-S12 | unselected | decide; `resolved` | none: a resolved record skips the ordered rule's belief clauses | no |
| DA-S13 | unselected | decide; zero events, `robust` | T1 and T3 are read; the cell has a supported ratio and no stated threshold, so neither branch is taken | no |
| DA-S14 | cell | decide; an unquantified item alone under a supported prior | T1, T4 | **yes**: paid, canary and three pre and post arms |
| DA-S15 | cell | decide; a threshold range with the posterior inside it | T3, T5, T2 (class of the stated range) | **yes**: paid, canary and three pre and post arms |
| DA-S16 | cell | decide; a threshold and losses that prefer different actions | T3 | **yes**: paid, canary and three pre and post arms |

The edits also reach `hypothesis-driven-analysis` and the integration catalog only through a decide-route handoff; no cell there states a threshold range or an unquantified item alone, and none is rerun.
T4 changes validator output, which HDA `decisions/006` treats as agent-read prose when a hook prints it: both new messages state a structural fact and a pointer and carry no procedure.
Installed users meet T4 through the PostToolUse hook as well; no arm in this wave exercises the hook path.
T6 is reached by a record only when its swept class excludes its stated prior or its posterior sits exactly on a single cutoff; no catalog cell is built to do either, and both are unmeasured.
