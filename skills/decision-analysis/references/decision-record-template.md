# Decision Record Template

This template records a decision analysis's content.
`../SKILL.md` governs what that content means.
Every closed-vocabulary slot below — route, verdict, provenance — names only the slot: which value applies, what values exist, and what each value means are `../SKILL.md`'s to state, not this template's.
Fill one record per decision; use the Decide blocks for the decide route, the Resolved blocks instead when the verdict is `resolved`, and the VoI block alone for the voi route.
The skeletons show the exact label and the bare shape of each value; everything else a slot needs to know is in § Slot notes below, outside the record, so that none of it is copied into one.

```markdown
# Decision Record: <one-line decision>

## Decision frame

- Route: decide
- Actions: <action A> vs <action B>
- Decision owner: <who decides and acts>
- Reversibility: <what undoing each action costs>
- Deadline or forcing event: <date or event, or none>
- Consequences:

  | | <proposition> true | <proposition> false |
  | --- | --- | --- |
  | <action A> | <outcome> | <outcome> |
  | <action B> | <outcome> | <outcome> |

- Favored if true: <action A or action B exactly as written in Actions, or none needed>
- Loss ratio: <multiple> — provenance: <class>
- Decision threshold (posterior odds): <odds> — provenance: <class>

## Decision-state model

- Proposition: <the binary proposition the decision turns on>
- Residual reading: <what "false" includes, covering explanations nobody named>
- Claim class: <value>
- Identification basis: <design or review licensing a causal posterior, or NONE>
- Identification conditions: <identifying assumptions as explicit conditions, or none>
- Ledger mapping: <which UNRESOLVED rows fold into which state and what the residual absorbs, or none>

## Evidence and update

- Prior odds: <odds or range> — provenance: <class>
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | <evidence item> | <ratio or range> | <class> | <where the ratio comes from> |

- Independence: <single item, or why the items are conditionally independent given each state>
- Posterior odds: <odds or range>

## Robustness

- Prior class swept: <low>–<high> — provenance: <class>
- Loss range swept: <low>–<high> — provenance: <class>
- Crossover: <the prior odds, loss ratio, or likelihood-ratio product at which the preferred action flips, or none within swept class>

## Verdict

- Verdict: <value>
- Recommended action: <action A or action B exactly as written in Actions, or returned to owner, or no preference>
- Conditions: <the prior class, loss provenance, and assumptions the verdict is conditional on>

## Handoff

- Open factual disputes: <what would change the verdict and needs adjudication, or none>
- Identification gaps: <causal propositions lacking a licensing design or review, or none>
- VoI question: <the collect-more option worth pricing, or none>

This block states facts, crossovers, and open questions only.
It does not recommend or prescribe which route a receiving skill takes.
```

```markdown
# VoI Record: <one-line pull question>

## VoI

- Route: voi
- Pending decision: <value>
- Signal model: <value>
- Value basis: <value>
- Value calculation: <value>
- Upper bound: <value>
- Cost: <value>
- Verdict: <value>
```

```markdown
# Decision Record: <one-line decision>

## Decision frame

- Route: decide
- Actions: <action A> vs <action B>
- Decision owner: <who decides and acts>
- Reversibility: <what undoing each action costs>
- Deadline or forcing event: <date or event, or none>
- Consequences:

  | | <proposition> true | <proposition> false |
  | --- | --- | --- |
  | <action A> | <outcome> | <outcome> |
  | <action B> | <outcome> | <outcome> |

## Decision-state model

- Proposition: <the binary proposition the decision turns on>
- Residual reading: <what "false" includes, covering explanations nobody named>
- Claim class: <value>
- Identification basis: <design or review licensing the causal conclusion, structural exclusion — see Resolution, or NONE>
- Identification conditions: <identifying assumptions as explicit conditions, or none>
- Ledger mapping: <which UNRESOLVED rows fold into which state and what the residual absorbs, or none>

## Resolution

- Excluded state: <proposition true or proposition false>
- Surviving state: <the other one, or none>
- Observations:

  | observation | source |
  | --- | --- |
  | <one verified part of the accepted evidence, which these rows cover whole — see ../SKILL.md § The Decide Route, Resolution> | <file or source it comes from> |

- Accepted evidence: <the whole observation, as the conjunction of the rows above>
- Structural exclusion: <the logical or mechanical reason the accepted evidence is impossible under the excluded state>
- Exclusion assumptions: <the assumptions of the stated model the exclusion rests on>
- Surviving-state possibility: <why the accepted evidence is possible under the surviving state>
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | <action A> | <loss or range> | <class> |
  | <action B> | <loss or range> | <class> |

- Surviving-state loss difference: <signed number or range> — provenance: <class>

## Verdict

- Verdict: resolved
- Recommended action: <action A or action B exactly as written in Actions, or returned to owner, or no preference>
- Conditions: <the exclusion assumptions and loss provenance the verdict is conditional on>

## Handoff

- Open factual disputes: <what would change the verdict and needs adjudication, or none>
- Identification gaps: <causal propositions lacking a licensing design or review, or none>
- VoI question: <the collect-more option worth pricing, or none>
```

## Slot notes

These notes are read once and never copied into a record.
They describe how a value is written; what a value means, which values exist, and when each applies are `../SKILL.md`'s to state (§ Routing, § Numeric Policy, § The Decide Route, § The VoI Route).

A decide-record line carries the label, the value, and — where the skeleton shows one — a single ` — provenance: <class>` suffix, and nothing else.
Explanation goes in the Conditions slot, the Handoff block, or the report, not after the value; a value followed by a parenthesis, a dash, or a clause is a different value.

Labels are copied exactly as the skeleton spells them, colon included.
A relabelled slot (`Proposition (H1):`, `Consequences (units: …):`) is a missing slot to every checker.

Numeric slots — Loss ratio, Decision threshold, Prior odds, Posterior odds, Prior class swept, Loss range swept, and the LR cell — take a single number or a `<low>–<high>` range with low ≤ high, written as decimals: `0.02–0.2`, not `1:49 to 1:4`; `4.5`, not `4.5 (= 0.9/0.2)`.
Odds and likelihood ratios are positive.

Provenance is exactly one class from `../SKILL.md` § Numeric Policy on the decide slots the skeleton marks and in the evidence table's provenance cell.
`derived` is not a class; a threshold derived from an elicited loss ratio carries the loss ratio's class, and a loss ratio derived from an elicited threshold is its reciprocal and carries the threshold's class.

Sentinels replace the whole value and appear bare, with no suffix and no provenance.
The decide record's sentinels, by slot, are `none stated` (Decision threshold); `none needed` (Favored if true, Loss ratio, Prior odds, Posterior odds, Prior class swept, Loss range swept, Crossover); `none supported — see Robustness` (Prior odds and Posterior odds, always both together); `none within swept class` (Crossover); `single item` (Independence); `returned to owner` or `no preference` (Recommended action); `NONE` (Identification basis); and `none` (Identification conditions, Ledger mapping, the three Handoff slots).
An evidence item with no supportable ratio writes `none supported` in both its LR cell and its provenance cell, and the reason in its source cell; a supported item keeps its number and class.
When each applies is `../SKILL.md` § The Decide Route's and § Numeric Policy's to say; a stated Crossover is a bare number or ordered range, optionally introduced by `flips at prior odds`, `flips at loss ratio`, or `flips at likelihood ratio`, and which quantity the slot carries under each verdict is § Numeric Policy's to say.

The evidence table has exactly four cells per row, and a pipe inside a cell is written `\|`.

The resolved record's Verdict line is exactly `- Verdict: resolved`, and its Resolution labels appear once each, in the skeleton's order.
Excluded state and Surviving state each read `proposition true` or `proposition false`; Surviving state reads `none` only on a model-review draft (`../SKILL.md` § The Decide Route).
The Observations table has exactly the columns `observation` and `source`, one observation per row, every cell filled.
The Surviving-state losses table has exactly the columns `action`, `loss`, and `provenance`, in that order, one row per action written as Actions writes it; a loss is a nonnegative number or `<low>–<high>` range, and an unsupplied loss writes `none supported` in both its loss and provenance cells.
The Surviving-state loss difference is a signed decimal (`-1`, `0`, `2.5`) or a `<low> to <high>` range, with an ASCII `-` sign and one provenance suffix, or `none supported` bare; what it is the difference of is `../SKILL.md` § Numeric Policy's.
The four prose slots (Accepted evidence, Structural exclusion, Exclusion assumptions, and Surviving-state possibility) and every Observations cell state their content: none reads `none`, `n/a`, `na`, `tbd`, or only dashes.

The VoI record's slots are not bare-value slots: `../SKILL.md` § The VoI Route says what each carries, including which VoI numbers carry a provenance class and where a missing input's explanation goes (the Value calculation slot, whose continuation paragraphs may follow the line).
Those rules are not restated here.
