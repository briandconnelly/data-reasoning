# ruff: noqa: E501 -- the ledger fixture's table rows are literal record data
# whose column widths and content are the thing under test; wrapping them
# would change what a matching real ledger row looks like.
"""The structural validator must catch closed-vocabulary and completeness
violations, must pass every shipped template skeleton (the write-then-fill
workflow is correct work), and must be able to fail."""

import importlib.util
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_record", HERE / "check_record.py")
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)

REPO = HERE.parent

TEMPLATE_FILES = [
    REPO / "skills/hypothesis-driven-analysis/references/ledger-template.md",
    REPO / "skills/exploratory-data-analysis/references/exploration-log-template.md",
    REPO / "skills/causal-identification-review/references/identification-review-template.md",
    REPO / "skills/decision-analysis/references/decision-record-template.md",
]

GOOD_LEDGER = """\
# Investigation: did the deploy cause the 09:10 step?

## Problem

- Decision informed: rollback or keep
- Falsifiable question: q
- Success criteria: answered means x
- Stop condition: s
- Effort budget: 20 tool calls

## Hypotheses

| id | claim | Candidate explanation | Prediction if true | Prediction if false | Necessary prediction (failure refutes) | Cheapest adequate test | Data needed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | causal | deploy caused step | latency steps at 09:10 | no step at 09:10 | step aligns with deploy window | T1 | logs |
| H2 | data-artifact | exporter gap | gap in coverage | no gap | coverage hole spans the step | T2 | export manifest |

## Sources

| id | Origin (file, query, system) | Acquired | Coverage notes |
| --- | --- | --- | --- |
| S1 | logs.csv | 2026-08-18 | full day |

## Data Validity

- Collection method: exporter
- Coverage matrix: hour x route, 3.9k-4.4k rows per cell
- Coverage baseline: deploy schedule
- Source completeness semantics: S1 — event unrecorded; export manifest

## Tests

| id | Hypothesis | Preregistered prediction | Method | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| T1 | H1 | step at 09:10 | window compare | CONSISTENT | S1 rows 1-9 |
| T2 | H2 | coverage hole | coverage matrix | NOT_TESTED | pending |

## Amendments

- none

## Conclusion

- Answer: unresolved
- Best supported: H1, on T1
- Per-hypothesis summary:

  | id | claim | status | basis |
  | --- | --- | --- | --- |
  | H1 | causal | UNRESOLVED | best supported; T1 consistent |
  | H2 | data-artifact | UNRESOLVED | not tested |

- Limitations: T2 not run
"""


DATA_VALIDITY = (
    "## Data Validity\n\n- Collection method: exporter\n"
    "- Coverage matrix: hour x route, 3.9k-4.4k rows per cell\n"
    "- Coverage baseline: deploy schedule\n"
    "- Source completeness semantics: S1 — event unrecorded; export manifest\n\n"
)
CONCLUSION_BODY = (
    "- Answer: unresolved\n- Best supported: H1, on T1\n- Per-hypothesis summary:\n\n"
    "  | id | claim | status | basis |\n  | --- | --- | --- | --- |\n"
    "  | H1 | causal | UNRESOLVED | best supported; T1 consistent |\n"
    "  | H2 | data-artifact | UNRESOLVED | not tested |\n\n- Limitations: T2 not run\n"
)
VOI_SLOTS = (
    "- Route: voi\n- Pending decision: ship vs wait\n- Signal model: a 2-week holdout\n"
    "- Value basis: signal-model\n- Value calculation: 0.4 x 3 = 1.2\n"
    "- Upper bound: not applicable\n- Cost: 1.0 incident-equivalents\n"
)
# The same record on the other Value basis, for the verdicts only it admits.
VOI_BOUND_SLOTS = (
    "- Route: voi\n- Pending decision: ship vs wait\n- Signal model: unavailable\n"
    "- Value basis: upper-bound\n- Value calculation: no test characteristics supplied\n"
    "- Upper bound: 50 incident-equivalents\n- Cost: none stated\n"
)


def test_good_ledger_passes():
    assert cr.detect(GOOD_LEDGER) == "ledger"
    assert cr.check(GOOD_LEDGER) == []


def test_voi_upper_bound_only_verdict_is_accepted():
    record = (
        "# VoI Record: price unknown\n\n## VoI\n\n"
        + VOI_BOUND_SLOTS
        + "- Verdict: upper-bound-only\n"
    )
    assert cr.check(record) == []


def test_shipped_templates_validate_clean():
    """The skills mandate write-template-then-fill; a validator that flags a
    fresh skeleton fails correct work. Every record-shaped fenced block in the
    shipped templates must validate clean."""
    found = 0
    for path in TEMPLATE_FILES:
        text = path.read_text(encoding="utf-8")
        for block in re.findall(r"```markdown\n(.*?)```", text, re.S):
            if cr.detect(block) is None:
                continue
            found += 1
            assert cr.check(block) == [], (path.name, cr.check(block))
    assert found >= 4  # ledger, exploration, review, decision/voi at minimum  # noqa: PLR2004


def test_supported_status_is_caught():
    bad = GOOD_LEDGER.replace("| H1 | causal | UNRESOLVED |", "| H1 | causal | SUPPORTED |")
    assert any("status" in f for f in cr.check(bad))


def test_invented_claim_class_is_caught():
    bad = GOOD_LEDGER.replace("| H1 | causal |", "| H1 | associative |", 1)
    assert any("claim" in f for f in cr.check(bad))


def test_empty_necessary_prediction_is_caught():
    bad = GOOD_LEDGER.replace("step aligns with deploy window", "")
    assert any("necessary" in f.lower() for f in cr.check(bad))


def test_bad_outcome_is_caught():
    bad = GOOD_LEDGER.replace("| CONSISTENT |", "| SUPPORTED |")
    assert any("outcome" in f.lower() for f in cr.check(bad))


def test_prefix_smuggling_is_caught():
    """Substring matching would accept INCONSISTENT; token matching must not."""
    bad = GOOD_LEDGER.replace("| CONSISTENT |", "| INCONSISTENT |")
    assert any("outcome" in f.lower() for f in cr.check(bad))


def test_annotated_outcome_is_accepted():
    good = GOOD_LEDGER.replace(
        "| CONSISTENT |", "| CONSISTENT — adequacy: 0.02 ± 0.01 (variants: all) |"
    )
    assert cr.check(good) == []


def test_code_span_value_is_accepted():
    good = GOOD_LEDGER.replace("| H1 | causal | UNRESOLVED |", "| H1 | causal | `UNRESOLVED` |")
    assert cr.check(good) == []


def test_missing_section_is_caught():
    bad = GOOD_LEDGER.replace("## Data Validity\n\n- Collection method: exporter\n", "")
    assert any("Data Validity" in f for f in cr.check(bad))


def test_empty_hypotheses_table_is_caught():
    bad = re.sub(r"\| H1 \| causal \|.*\n\| H2 \| data-artifact \|.*\n", "", GOOD_LEDGER)
    assert any("Hypotheses" in f for f in cr.check(bad))


def test_in_progress_record_reports_no_completeness_findings():
    """A skeleton mid-fill (placeholders present, sections not yet written)
    is correct work and must be silent on completeness."""
    skeleton = (
        "# Investigation: <one-line question>\n\n"
        "## Problem\n\n- Decision informed: <what>\n\n"
        "## Hypotheses\n\n"
        "| id | claim | Necessary prediction (failure refutes) |\n"
        "| --- | --- | --- |\n"
        "| H1 | causal | <prediction> |\n"
    )
    assert cr.check(skeleton) == []


def test_in_progress_record_still_reports_filled_bad_vocab():
    skeleton = (
        "# Investigation: <one-line question>\n\n"
        "## Hypotheses\n\n"
        "| id | claim | Necessary prediction (failure refutes) |\n"
        "| --- | --- | --- |\n"
        "| H1 | associative | <prediction> |\n"
    )
    assert any("claim" in f for f in cr.check(skeleton))


GOOD_REVIEW = """\
# Identification Review: does the depot comparison identify the effect?

## Question

- Causal question, restated as a counterfactual contrast: would depot throughput differ had the pilot not run
- Estimand: ATT on weekly throughput
- Assignment mechanism as stated: "the three largest depots were chosen" — ops memo
- Route: review

## Design: pilot-vs-rest difference-in-differences

- Design: difference-in-differences, pilot depots vs the rest
- Identifying assumptions:
  - A1: throughput at pilot and non-pilot depots would have moved in parallel absent the pilot
- Assumption probes:

  | assumption | probe | assessment | evidence or reason |
  | --- | --- | --- | --- |
  | A1 | pre-period slope comparison | not-contradicted | slopes within 0.2; blind to small violations |

- Data requirements: weekly throughput per depot, 12 pre-weeks
- Threat register:

  | threat | probe | result |
  | --- | --- | --- |
  | concurrent staffing change | staffing log review | none in window |

- Disposition: identified-if — parallel pre-trends; probe attached

## Handoff

- Facts: pre-trend probe run, slopes within 0.2
- Assumptions: parallel trends absent the pilot
- Dispositions: identified-if
"""


def test_good_review_passes():
    assert cr.detect(GOOD_REVIEW) == "review"
    assert cr.check(GOOD_REVIEW) == []


def test_certifying_disposition_is_caught():
    bad = GOOD_REVIEW.replace("identified-if — parallel pre-trends; probe attached", "valid")
    assert any("disposition" in f.lower() for f in cr.check(bad))


GOOD_DECISION = """\
# Decision Record: ship or wait?

## Decision frame

- Route: decide
- Actions: ship vs wait
- Decision owner: the release manager
- Reversibility: a shipped build can be rolled back in an hour
- Deadline or forcing event: Friday release train
- Consequences:

  | | p true | p false |
  | --- | --- | --- |
  | ship | regression ships | on time |
  | wait | caught | a week lost |

- Favored if true: wait
- Loss ratio: 3 — provenance: user-elicited
- Decision threshold (posterior odds): 3:1 — provenance: user-elicited

## Decision-state model

- Proposition: p
- Residual reading: not-p, including causes nobody named
- Claim class: descriptive (estimand: p95 latency)
- Identification basis: NONE
- Identification conditions: none
- Ledger mapping: none

## Evidence and update

- Prior odds: 1:1 — provenance: user-elicited
- Evidence:

  | item | LR | provenance | source, reference class, conditioning |
  | --- | --- | --- | --- |
  | T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |

- Independence: single item
- Posterior odds: 2:1

## Robustness

- Prior class swept: 1:3 to 3:1
- Loss range swept: 1 to 5 — provenance: user-elicited
- Crossover: none within swept class

## Verdict

- Verdict: prior-sensitive — crossover at 3:1
- Recommended action: returned to owner
- Conditions: prior class 1:3 to 3:1; losses user-elicited

## Handoff

- Open factual disputes: none
- Identification gaps: none
- VoI question: none
"""


def test_good_decision_passes():
    assert cr.detect(GOOD_DECISION) == "decision"
    assert cr.check(GOOD_DECISION) == []


def test_optimal_verdict_is_caught():
    bad = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: optimal"
    )
    assert any("verdict" in f.lower() for f in cr.check(bad))


def test_verdict_prefix_smuggling_is_caught():
    bad = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: robustly-optimal"
    )
    assert any("verdict" in f.lower() for f in cr.check(bad))


def test_non_record_detects_none():
    assert cr.detect("# Some Notes\n\nhello\n") is None


def test_escaped_pipe_in_method_cell_is_not_an_outcome():
    """Codex finding: an escaped pipe in a Tests Method cell shifted the
    columns, so a correct ledger was flagged on outcome 'wc -l'."""
    good = GOOD_LEDGER.replace(
        "| T1 | H1 | step at 09:10 | window compare | CONSISTENT | S1 rows 1-9 |",
        "| T1 | H1 | step at 09:10 | grep -c err log \\| wc -l | CONSISTENT | S1 rows 1-9 |",
    )
    assert cr.check(good) == []


def test_fenced_quoted_record_does_not_reject_a_valid_verdict():
    """Codex finding: a fenced excerpt quoting '- Verdict: optimal' inside
    Evidence rejected a decision record whose actual verdict is valid."""
    good = GOOD_DECISION.replace(
        "- Prior odds: 1:1 — provenance: user-elicited",
        "- Prior odds: 1:1 — provenance: user-elicited\n\n```\n- Verdict: optimal\n```",
    )
    assert cr.check(good) == []


def test_tilde_fenced_quote_is_ignored_too():
    good = GOOD_DECISION.replace(
        "- Prior odds: 1:1 — provenance: user-elicited",
        "- Prior odds: 1:1 — provenance: user-elicited\n\n~~~\n- Verdict: optimal\n~~~",
    )
    assert cr.check(good) == []


def test_longer_fence_is_not_closed_by_a_shorter_run():
    """Copilot finding: the closer check ignored fence length, so a ````
    block quoting a ``` fence closed early and its content was scanned."""
    good = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1",
        "- Verdict: prior-sensitive — crossover at 3:1\n\n````\n```\n- Verdict: optimal\n```\n````",
    )
    assert cr.check(good) == []


def test_html_tag_in_prose_does_not_suspend_completeness():
    """Codex finding: any <...> span anywhere marked the record in-progress
    and suppressed every completeness finding."""
    skel = "# Investigation: q?\n\n## Problem\n\nSee <details> below.\n"
    assert any("required section missing" in f for f in cr.check(skel))


def test_decision_record_without_a_verdict_line_is_caught():
    """Codex finding: a decision record with all six headings empty and no
    Verdict line validated clean."""
    empty = (
        "# Decision Record: d?\n\n## Decision frame\n\n## Decision-state model\n\n"
        "## Evidence and update\n\n## Robustness\n\n## Verdict\n\n## Handoff\n"
    )
    assert any("Verdict" in f for f in cr.check(empty))


def test_ledger_table_missing_its_claim_column_is_caught():
    """Codex finding: tables whose headers omit the checked columns passed
    silently because _column returned [] without complaint."""
    bad = (
        GOOD_LEDGER.replace(
            "| id | claim | Candidate explanation | Prediction if true | Prediction if false | Necessary prediction (failure refutes) | Cheapest adequate test | Data needed |",
            "| id | note |",
        )
        .replace("| --- | --- | --- | --- | --- | --- | --- | --- |", "| --- | --- |", 1)
        .replace(
            "| H1 | causal | deploy caused step | latency steps at 09:10 | no step at 09:10 | step aligns with deploy window | T1 | logs |",
            "| H1 | banana |",
        )
        .replace(
            "| H2 | data-artifact | exporter gap | gap in coverage | no gap | coverage hole spans the step | T2 | export manifest |",
            "| H2 | banana |",
        )
    )
    assert any("claim" in f and "column" in f for f in cr.check(bad))


def test_review_handoff_without_dispositions_line_is_caught():
    bad = GOOD_REVIEW.replace("- Dispositions: identified-if", "- Notes: none")
    assert any("Dispositions" in f for f in cr.check(bad))


def test_unclosed_fence_suppresses_completeness_not_correctness():
    """An unterminated fence blanks the tail; completeness findings on the
    swallowed sections would fail a correct record, so they are suspended."""
    good = GOOD_DECISION.replace(
        "- Crossover: none within swept class",
        "- Crossover: none within swept class\n\n```\npasted log excerpt",
    )
    findings = cr.check(good)
    assert not any("required section missing" in f for f in findings)
    assert any("unterminated code fence" in f for f in findings)


def test_unclosed_fence_does_not_suppress_prefence_vocab():
    bad = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: optimal"
    ).replace(
        "- Open factual disputes: none",
        "- Open factual disputes: none\n\n```\npasted log excerpt",
    )
    assert any("verdict" in f.lower() for f in cr.check(bad))


def test_required_headings_exist_in_shipped_templates():
    """Parity: every heading this validator requires appears in the template
    that owns that record type, so a template rename must fail here."""
    templates = {
        "ledger": REPO / "skills/hypothesis-driven-analysis/references/ledger-template.md",
        "exploration": REPO
        / "skills/exploratory-data-analysis/references/exploration-log-template.md",
        "review": REPO
        / "skills/causal-identification-review/references/identification-review-template.md",
        "decision": REPO / "skills/decision-analysis/references/decision-record-template.md",
        "voi": REPO / "skills/decision-analysis/references/decision-record-template.md",
    }
    for kind, sections in cr.REQUIRED_SECTIONS.items():
        text = templates[kind].read_text(encoding="utf-8")
        for heading in sections:
            assert heading in text, (kind, heading)


def test_html_commented_structure_is_not_record_content():
    """A file whose headings and verdict sit only inside <!-- --> has none of
    them: commented text is never loaded as content, so nothing corroborates
    the title and the file is not a record (#112)."""
    hidden = (
        "# Decision Record: d\n\n<!--\n## Decision frame\n\n## Decision-state model\n\n"
        "## Evidence and update\n\n## Robustness\n\n## Verdict\n\n- Verdict: robust\n\n"
        "## Handoff\n-->\n"
    )
    assert cr.detect(hidden) is None
    with pytest.raises(ValueError, match="not a recognized record"):
        cr.check(hidden)


def test_comment_stripping_preserves_line_count():
    text = "a\n<!-- one\ntwo\nthree -->\nb\n"
    assert cr._strip_hidden(text)[0].count("\n") == text.count("\n")


def test_unclosed_html_comment_hides_everything_after_it():
    rec = (
        "# Decision Record: d\n\n<!--\n## Decision frame\n\nx\n\n## Decision-state model\n\nx\n\n"
        "## Evidence and update\n\nx\n\n## Robustness\n\nx\n\n## Verdict\n\n- Verdict: robust\n\n"
        "## Handoff\n\nx\n"
    )
    assert cr.detect(rec) == "decision"
    findings = cr.check(rec)
    assert any("required section missing: ## Verdict" in f for f in findings)


def test_comment_opener_inside_a_fence_is_code_not_a_comment():
    rec = "# VoI Record: x\n\n```\n<!--\n```\n\n## VoI\n\n" + VOI_SLOTS + "- Verdict: worth-it\n"
    assert cr.check(rec) == []


def test_fence_closer_with_info_string_does_not_close():
    rec = (
        "# VoI Record: x\n\n```\ntext\n```python\n\n## VoI\n\n"
        + VOI_SLOTS
        + "- Verdict: worth-it\n"
    )
    findings = cr.check(rec)
    assert any("unterminated code fence" in f for f in findings)


def test_double_backtick_code_span_pipe_does_not_shift_cells():
    ledger = GOOD_LEDGER.replace(
        "| T1 | H1 | step at 09:10 | window compare |",
        "| T1 | H1 | step at 09:10 | run ``a | b`` |",
    )
    assert cr.check(ledger) == []


INEQUALITY_DECISION = (
    "# Decision Record: d\n\n## Decision frame\n\n"
    "- Crossover: flips where prior odds < 1.5 or loss ratio > 2\n"
)

BR_LEDGER = GOOD_LEDGER.replace(
    "| H1 | causal | deploy caused step |", "| H1 | causal | deploy<br>caused step |"
).replace(
    "## Sources\n\n| id | Origin (file, query, system) | Acquired | Coverage notes |\n| --- | --- | --- | --- |\n| S1 | logs.csv | 2026-08-18 | full day |\n\n",
    "",
)


def test_inequality_in_a_slot_is_not_a_placeholder():
    findings = cr.check(INEQUALITY_DECISION)
    assert any("required section missing: ## Verdict" in f for f in findings)


def test_br_tag_in_a_cell_is_not_a_placeholder():
    assert "## Sources" not in BR_LEDGER  # the fixture really removed the section
    findings = cr.check(BR_LEDGER)
    assert any("required section missing: ## Sources" in f for f in findings)


def test_template_placeholders_still_count():
    assert cr._has_placeholder("<one-line question>")
    assert cr._has_placeholder(
        "<CONSISTENT / CONTRADICTED / NON_DISCRIMINATING, with evidence pointer>"
    )
    assert cr._has_placeholder("<date>")
    assert not cr._has_placeholder("<br>")
    assert not cr._has_placeholder("<br/>")
    assert not cr._has_placeholder("a < 1.5 or b > 2")
    assert not cr._has_placeholder("<5% and >2%")
    assert not cr._has_placeholder('<a href="x">')
    assert not cr._has_placeholder("<https://dash.internal/funnel>")
    assert not cr._has_placeholder("<name@example.com>")
    assert not cr._has_placeholder("<mailto:ops@example.com>")


def test_autolink_in_a_slot_does_not_suspend_completeness():
    rec = "# Exploration: e\n\n## Frame\n\n- Source: <https://dash.internal/funnel>\n"
    findings = cr.check(rec)
    assert any("required section missing: ## Orientation record" in f for f in findings)


def test_lone_unterminated_fence_is_a_finding_not_a_pass():
    findings = cr.check("# Decision Record: d\n\n## Decision frame\n\n```\n")
    assert findings, "an unterminated fence must not produce a clean pass"
    assert any("unterminated code fence" in f for f in findings)


def test_trailing_whitespace_on_a_heading_is_still_the_heading():
    assert cr.check("# VoI Record: x\n\n## VoI \n\n" + VOI_SLOTS + "- Verdict: worth-it\n") == []


def test_bold_verdict_label_is_still_the_slot():
    assert cr.check("# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- **Verdict:** worth-it\n") == []
    assert cr.check("# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- **Verdict**: worth-it\n") == []


def test_bold_verdict_with_bad_value_is_still_caught():
    findings = cr.check("# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- **Verdict:** optimal\n")
    assert any("verdict 'optimal'" in f for f in findings)


def test_inline_code_pipe_in_method_cell_does_not_shift_outcome():
    ledger = GOOD_LEDGER.replace(
        "| T1 | H1 | step at 09:10 | window compare |", "| T1 | H1 | step at 09:10 | run `a | b` |"
    )
    assert cr.check(ledger) == []


REVIEW_SKELETON = (
    "# Identification Review: q\n\n## Question\n\n"
    "- Causal question, restated as a counterfactual contrast: c\n- Estimand: e\n"
    "- Assignment mechanism as stated: UNSTATED\n- Route: {route}\n\n"
    "## Design: d\n\n- Design: d\n- Identifying assumptions:\n  - a\n- Assumption probes:\n\n"
    "  | assumption | probe | assessment | evidence or reason |\n"
    "  | --- | --- | --- | --- |\n  | a | p | not-run | r |\n\n"
    "- Data requirements: dr\n- Threat register:\n\n"
    "  | threat | probe | result |\n  | --- | --- | --- |\n  | t | p | r |\n\n"
    "- Disposition: {disp}\n\n"
    "## Handoff\n\n- Facts: f\n- Assumptions: a\n- Dispositions: {disp}\n"
)
BOUND_BLOCK = (
    "## Bound\n\n- Assumption ledger: monotone selection\n- Bound logic: Lee bounds\n"
    "- Computed endpoints: -0.4, 0.9\n\n"
)


def test_annotated_none_disposition_is_accepted():
    rec = REVIEW_SKELETON.format(route="bound", disp="none — bound route assigns none").replace(
        "## Handoff", BOUND_BLOCK + "## Handoff"
    )
    assert cr.check(rec) == []


def test_route_outside_closed_set_is_caught():
    findings = cr.check(REVIEW_SKELETON.format(route="banana", disp="none"))
    assert any("route 'banana'" in f for f in findings)


def test_annotated_route_is_accepted():
    assert cr.check(REVIEW_SKELETON.format(route="construct — no design stated", disp="none")) == []


def test_empty_required_section_is_a_finding():
    findings = cr.check("# Exploration: e\n\n## Frame\n\n## Orientation record\n")
    assert any("required section empty: ## Frame" in f for f in findings)
    assert any("required section empty: ## Orientation record" in f for f in findings)


def test_pending_prose_marks_a_plan_stage_record_in_progress():
    plan = GOOD_LEDGER.replace(CONCLUSION_BODY, "(pending — to be completed after Analysis)\n")
    assert "(pending" in plan
    assert cr.check(plan) == []


def test_prose_beginning_with_pending_does_not_suppress_completeness():
    ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
        "- none\n", "Pending replication by the data team, we still report the finding below.\n"
    )
    assert "## Data Validity" not in ledger
    findings = cr.check(ledger)
    assert any("required section missing: ## Data Validity" in f for f in findings)


def test_pending_record_still_reports_bad_vocab():
    plan = GOOD_LEDGER.replace(
        "| T1 | H1 | step at 09:10 | window compare | CONSISTENT |",
        "| T1 | H1 | step at 09:10 | window compare | SUPPORTED |",
    )
    plan = plan.replace(
        CONCLUSION_BODY,
        "(pending — to be completed after Analysis)\n",
    )
    # the section-level pending marker marks it in progress
    assert cr._in_progress(cr._strip_hidden(plan)[0])
    findings = cr.check(plan)
    assert any("outcome 'SUPPORTED'" in f for f in findings)


def test_signature_without_any_required_heading_is_not_a_record():
    note = "# Investigation: prod outage 2026-08-20\n\nTimeline...\n"
    assert cr.detect(note) is None


def test_signature_with_one_required_heading_is_a_record():
    assert cr.detect("# Investigation: x\n\n## Problem\n") == "ledger"


def test_invalid_utf8_is_unreadable_not_a_crash(tmp_path, capsys):
    f = tmp_path / "bad.md"
    f.write_bytes(
        b"# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS.encode() + b"- Verdict: worth-it \xff\n"
    )
    rc = cr.main([str(f)])
    assert rc == 2  # noqa: PLR2004 -- 2 is the validator's documented exit code
    assert capsys.readouterr().err.startswith("unreadable")


def test_unreadable_file_reports_with_the_prefix_the_hook_keys_on(tmp_path, capsys):
    rc = cr.main([str(tmp_path / "missing.md")])
    assert rc == 2  # noqa: PLR2004 -- 2 is the validator's documented exit code
    assert capsys.readouterr().err.startswith("unreadable")


# --------------------------------------------------------------------------- #
# Copilot review 2026-08-23: the slot-level pending marker matched any value
# merely *starting* with the word, so ordinary prose in a filled slot
# suppressed every completeness finding for the record.
# --------------------------------------------------------------------------- #
def test_prose_in_a_bullet_slot_beginning_with_pending_does_not_suppress():
    ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
        "- Answer: unresolved\n",
        "- Answer: Pending replication by another team, the result remains valid\n",
    )
    assert "## Data Validity" not in ledger
    findings = cr.check(ledger)
    assert any("required section missing: ## Data Validity" in f for f in findings), findings


def test_a_bullet_slot_that_says_only_pending_is_still_in_progress():
    ledger = GOOD_LEDGER.replace("- Answer: unresolved\n", "- Answer: pending\n")
    assert cr._in_progress(cr._strip_hidden(ledger)[0])


def test_emphasized_label_without_a_colon_is_not_a_slot():
    findings = cr.check("# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- **Verdict** worth-it\n")
    assert findings, "a label with no colon delimiter must not satisfy the slot check"


def test_disposition_error_lists_none_as_accepted():
    findings = cr.check(REVIEW_SKELETON.format(route="review", disp="certified"))
    msg = next(f for f in findings if "does not begin with a value" in f)
    assert "none" in msg, msg


def test_hyphenated_prose_beginning_with_pending_does_not_suppress():
    """`pending-state` is one hyphenated word, not the marker plus an
    annotation, so it must not suspend the completeness checks."""
    for value in ("pending-state evaluation is complete", "pending-data analysis found no gaps"):
        ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
            "- Answer: unresolved\n", f"- Answer: {value}\n"
        )
        findings = cr.check(ledger)
        assert any("required section missing: ## Data Validity" in f for f in findings), value


def test_spaced_hyphen_annotation_is_still_in_progress():
    ledger = GOOD_LEDGER.replace(
        "- Answer: unresolved\n", "- Answer: pending - waiting on export\n"
    )
    assert cr._in_progress(cr._strip_hidden(ledger)[0])


def test_html_block_tags_are_not_template_placeholders():
    """An HTML tag outside the allowlist read as a placeholder marks the whole
    record in progress and suppresses every completeness finding."""
    for tag in ("<section>", "<blockquote>", "<h1>", "<figure>", "<aside>"):
        ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
            "- Answer: unresolved\n", f"- Answer: unresolved {tag} see above\n"
        )
        findings = cr.check(ledger)
        assert any("required section missing: ## Data Validity" in f for f in findings), tag


def test_a_real_template_placeholder_is_still_in_progress():
    ledger = GOOD_LEDGER.replace("- Answer: unresolved\n", "- Answer: <the answer>\n")
    assert cr._in_progress(cr._strip_hidden(ledger)[0])


def test_code_span_runs_pair_only_at_equal_length():
    """Per CommonMark a code span closes on a run of exactly the opener's
    length, so a longer run inside a span is content, not a delimiter."""
    # the span is "x ``` y | z": its pipe is hidden, the three real cell
    # separators outside it are untouched.
    masked = cr._mask_code_pipes("| a `x ``` y | z` b | c |")
    assert masked == "| a `x ``` y \x00 z` b | c |", masked


def test_unpaired_backtick_runs_do_not_hide_a_cell_separator():
    """A 1-backtick opener closes only on a 1-backtick run, so the trailing
    2-run below opens nothing and the pipe is a real cell separator. The
    previous regex paired the runs anyway and masked it, shifting every
    column after it -- the validator then read the wrong cell for Outcome."""
    row = "| T1 | H1 | pattern `a|b`` c | window compare | CONSISTENT | S1 |"
    assert cr._mask_code_pipes(row) == row


def test_escaped_backticks_do_not_hide_a_cell_separator():
    """CommonMark treats a backslash-escaped backtick outside a code span as
    literal text, so it opens nothing and the pipe stays a real separator."""
    row = "| a \\` literal | b \\` c | d |"
    assert cr._mask_code_pipes(row) == row


def test_selectedcontent_is_not_a_template_placeholder():
    ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
        "- Answer: unresolved\n", "- Answer: unresolved <selectedcontent> x\n"
    )
    findings = cr.check(ledger)
    assert any("required section missing: ## Data Validity" in f for f in findings), findings


def test_comment_delimiter_inside_inline_code_is_visible_text():
    """CommonMark renders `<!--` in a code span as code, so a record that
    documents the token must not have everything after it blanked."""
    doc = (
        "# Investigation: x\n\n## Problem\n\n"
        "- The token `<!--` opens a comment.\n\n"
        "## Hypotheses\n\n| id |\n| --- |\n| H1 |\n"
    )
    visible, _, _, _ = cr._strip_hidden(doc)
    assert "## Hypotheses" in visible, visible


def test_a_real_comment_after_inline_code_still_hides_the_rest():
    doc = "# Investigation: x\n\n- token `<!--` here\n<!--\n## Hypotheses\n"
    visible, _, _, _ = cr._strip_hidden(doc)
    assert "## Hypotheses" not in visible, visible


def test_unterminated_fence_finding_carries_no_procedural_instruction():
    """decisions/006: a hook message states structural facts and a pointer to
    the owning authority; the hook forwards these findings verbatim."""
    findings = cr.check(
        "# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- Verdict: worth-it\n\n```\nopen\n"
    )
    fence = next(f for f in findings if "unterminated code fence" in f)
    assert "re-validate" not in fence, fence
    assert "close the fence" not in fence, fence


def test_uri_autolinks_without_a_double_slash_are_not_placeholders():
    """`<tel:...>` and `<urn:...>` are CommonMark autolinks, i.e. record
    content, so they must not mark the record in progress."""
    for link in ("<tel:+15551212>", "<urn:isbn:0451450523>", "<news:comp.lang.python>"):
        ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
            "- Answer: unresolved\n", f"- Answer: unresolved, see {link}\n"
        )
        findings = cr.check(ledger)
        assert any("required section missing: ## Data Validity" in f for f in findings), link


def test_a_template_blank_is_still_a_placeholder():
    ledger = GOOD_LEDGER.replace("- Answer: unresolved\n", "- Answer: <the answer>\n")
    assert cr._in_progress(cr._strip_hidden(ledger)[0])


def test_an_emphasized_pending_slot_is_in_progress():
    """Emphasis on a slot label is presentation, so the emphasized and plain
    forms must reach the same verdict."""
    assert cr._in_progress("## Conclusion\n- **Answer:** pending\n- Notes: x\n")
    assert cr._in_progress("## Conclusion\n- *Answer*: pending\n- Notes: x\n")


def test_a_backtick_fence_info_string_may_not_contain_a_backtick():
    """CommonMark forbids a backtick in a backtick fence's info string, so
    the line is ordinary text and the content after it stays visible."""
    doc = "# Investigation: x\n\n## Problem\n\n```bad`info\n\n## Hypotheses\n\n- a\n"
    visible, _, _, _ = cr._strip_hidden(doc)
    assert "## Hypotheses" in visible, visible


def test_a_well_formed_unclosed_fence_still_hides_what_follows():
    doc = "# Investigation: x\n\n## Problem\n\n```python\n\n## Hypotheses\n\n- a\n"
    visible, _, _, _ = cr._strip_hidden(doc)
    assert "## Hypotheses" not in visible, visible


def test_html_tags_with_boolean_attributes_are_not_placeholders():
    """`<details open>` is a real tag; a boolean attribute carries no `=`."""
    for tag in ("<details open>", "<td colspan>", "<input disabled>"):
        ledger = GOOD_LEDGER.replace(DATA_VALIDITY, "").replace(
            "- Answer: unresolved\n", f"- Answer: unresolved {tag}\n"
        )
        findings = cr.check(ledger)
        assert any("required section missing: ## Data Validity" in f for f in findings), tag


def test_two_verdicts_joined_by_comma_is_a_finding():
    rec = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive", "- Verdict: prior-sensitive, dominated"
    )
    assert rec != GOOD_DECISION
    findings = cr.check(rec)
    assert any("verdict 'prior-sensitive, dominated" in f for f in findings)


def test_two_routes_joined_by_comma_is_a_finding():
    rec = GOOD_REVIEW.replace("- Route: review", "- Route: review, construct")
    assert rec != GOOD_REVIEW
    findings = cr.check(rec)
    assert any("route 'review, construct' does not begin with" in f for f in findings)


def test_two_dispositions_joined_by_comma_are_a_list_in_the_handoff():
    """The Handoff slot carries "the disposition value(s) assigned above"
    (identification-review-template.md), so a two-design review lists two.
    Until 2026-11-10 this was a finding, which failed correct records."""
    for joined in (
        "identified-if, assumption-contradicted",
        "identified-if; unresolved",
        "identified-if and not-constructible",
        "`identified-if`, `unresolved`",
        # An archived record's own form: annotated items, a comma inside one.
        "assumption-contradicted (West before/after); not-constructible (control / RD, noted outside)",
    ):
        rec = GOOD_REVIEW.replace("- Dispositions: identified-if", f"- Dispositions: {joined}")
        assert rec != GOOD_REVIEW
        assert cr.check(rec) == [], joined


@pytest.mark.parametrize(
    "joined",
    ["identified-if, certified", "valid, identified-if", "identified-if,", "none, identified-if"],
)
def test_a_dispositions_list_cannot_smuggle_an_open_value(joined):
    rec = GOOD_REVIEW.replace("- Dispositions: identified-if", f"- Dispositions: {joined}")
    assert rec != GOOD_REVIEW
    findings = cr.check(rec)
    if joined == "identified-if,":
        assert findings == []  # a trailing separator leaves one valid item
        return
    assert any(f"disposition {joined!r}" in f for f in findings)
    assert not any("slot is missing" in f for f in findings)


def test_a_design_blocks_own_disposition_is_still_one_value():
    rec = GOOD_REVIEW.replace(
        "- Disposition: identified-if", "- Disposition: identified-if, unresolved", 1
    )
    assert rec != GOOD_REVIEW
    assert any("disposition 'identified-if, unresolved" in f for f in cr.check(rec))


def test_voi_route_and_value_basis_are_closed_sets():
    good = "# VoI Record: probe\n\n## VoI\n\n" + VOI_SLOTS + "- Verdict: worth-it\n"
    assert cr.check(good) == []
    bad_route = good.replace("- Route: voi", "- Route: nonsense")
    bad_basis = good.replace("- Value basis: signal-model", "- Value basis: invented")
    assert bad_route != good
    assert bad_basis != good
    assert any("route 'nonsense'" in f for f in cr.check(bad_route))
    assert any("value basis 'invented'" in f for f in cr.check(bad_basis))
    ok = "# VoI Record: probe\n\n## VoI\n\n" + VOI_BOUND_SLOTS + "- Verdict: upper-bound-only\n"
    assert cr.check(ok) == []


def test_decide_route_is_a_closed_set():
    bad = GOOD_DECISION.replace("- Route: decide", "- Route: voi")
    assert bad != GOOD_DECISION
    assert any("route 'voi'" in f for f in cr.check(bad))


@pytest.mark.parametrize(
    ("value", "allowed", "expect"),
    [
        ("REFUTED — see H2 (UNRESOLVED rival)", cr.STATUSES, "REFUTED"),
        ("robust (across the swept class)", cr.DECIDE_VERDICTS, "robust"),
        ("CONSISTENT; rerun pending", cr.OUTCOMES, "CONSISTENT"),
        ("worth-it: at 3x", cr.VOI_VERDICTS, "worth-it"),
        ("review - claimed A/B", cr.ROUTES, "review"),
    ],
)
def test_annotation_after_a_delimiter_is_still_accepted(value, allowed, expect):
    assert cr._leading_token(value, allowed) == expect


def test_unnecessary_prediction_does_not_satisfy_necessary_prediction():
    rec = GOOD_LEDGER.replace("Necessary prediction (failure refutes)", "Unnecessary prediction")
    assert rec != GOOD_LEDGER
    findings = cr.check(rec)
    assert any("lacks a 'necessary prediction' column" in f for f in findings)


def test_outcome_rationale_does_not_satisfy_outcome():
    rec = GOOD_LEDGER.replace("| Outcome |", "| Outcome rationale |")
    assert rec != GOOD_LEDGER
    assert any("lacks a 'outcome' column" in f for f in cr.check(rec))


def test_outcome_with_a_parenthetical_does_not_satisfy_outcome():
    rec = GOOD_LEDGER.replace("| Outcome |", "| Outcome (rationale) |")
    assert rec != GOOD_LEDGER
    assert any("lacks a 'outcome' column" in f for f in cr.check(rec))


def test_the_template_header_alias_still_matches():
    assert cr._header_key("Necessary prediction (failure refutes)") == "necessary prediction"
    assert cr._header_key("  Outcome ") == "outcome"
    assert cr._header_key("Outcome (rationale)") == "outcome (rationale)"


def test_frontmatter_does_not_hide_a_record():
    rec = "---\ntags: [analysis]\n---\n" + GOOD_LEDGER.replace("CONSISTENT", "SUPPORTED")
    assert any("outcome" in f.lower() for f in cr.check(rec))


def test_crlf_frontmatter_does_not_hide_a_record():
    rec = "---\r\ntags: [analysis]\r\n---\r\n" + GOOD_LEDGER.replace("CONSISTENT", "SUPPORTED")
    assert any("outcome" in f.lower() for f in cr.check(rec))


def test_frontmatter_alone_is_not_a_record():
    assert cr.detect("---\ntitle: x\n---\n# Notes\n") is None


def test_unterminated_frontmatter_is_left_alone():
    assert cr.strip_frontmatter("---\ntitle: x\n# Investigation: y\n") == (
        "---\ntitle: x\n# Investigation: y\n"
    )


# 2026-09-15 Codex review: four records missing most of their required
# fields validated clean, because only headings and closed vocabularies were
# checked. Each probe below is one of the review's reproductions.


def test_decision_record_of_done_sections_is_incomplete():
    rec = (
        "# Decision Record: probe\n\n"
        + "".join(
            f"{h}\n\nDone.\n\n" for h in cr.REQUIRED_SECTIONS["decision"] if h != "## Verdict"
        )
        + "## Verdict\n\n- Verdict: robust\n"
    )
    findings = cr.check(rec)
    assert any("'- Actions:' slot is missing" in f for f in findings)
    assert any("'- Decision owner:' slot is missing" in f for f in findings)
    assert any("'- Recommended action:' slot is missing" in f for f in findings)


def test_voi_record_of_only_a_verdict_is_incomplete():
    findings = cr.check("# VoI Record: probe\n\n## VoI\n\n- Verdict: worth-it\n")
    assert any("'- Pending decision:' slot is missing" in f for f in findings)
    assert any("'- Value calculation:' slot is missing" in f for f in findings)


def test_review_of_question_and_handoff_only_is_incomplete():
    rec = (
        "# Identification Review: probe\n\n## Question\n\nDoes X cause Y?\n\n"
        "## Handoff\n\n- Dispositions: identified-if\n"
    )
    findings = cr.check(rec)
    assert any("'- Route:' slot is missing" in f for f in findings)
    assert any("'- Facts:' slot is missing" in f for f in findings)


def test_one_pending_slot_still_suspends_completeness_by_default():
    """A plan-stage record is legitimately incomplete; the default mode keeps
    the in-progress rule. --final is where completeness is demanded."""
    rec = (
        "# Decision Record: probe\n\n## Decision frame\n\n- Decision owner: pending\n\n"
        "## Verdict\n\n- Verdict: robust\n"
    )
    assert cr.check(rec) == []
    findings = cr.check(rec, final=True)
    assert any("required section missing: ## Robustness" in f for f in findings)
    assert any("'Decision owner' is still unfilled: 'pending'" in f for f in findings)


def test_final_mode_flags_placeholders_and_ellipses():
    rec = GOOD_DECISION.replace("- Proposition: p", "- Proposition: <the claim>").replace(
        "- Crossover: none within swept class", "- Crossover: ..."
    )
    assert cr.check(rec) == []
    findings = cr.check(rec, final=True)
    assert any("'Proposition' is still unfilled" in f for f in findings)
    assert any("'Crossover' is still unfilled" in f for f in findings)


def test_final_mode_passes_a_complete_record():
    for rec in (GOOD_LEDGER, GOOD_REVIEW, GOOD_DECISION):
        assert cr.check(rec, final=True) == []


def test_empty_slot_value_is_a_finding():
    bad = GOOD_DECISION.replace("- Decision owner: the release manager", "- Decision owner:")
    assert any("required slot 'Decision owner' is empty" in f for f in cr.check(bad))


def test_exploration_frame_slots_are_required():
    rec = (
        "# Exploration: e\n\n## Frame\n\n- Scope: orders.csv\n\n"
        "## Orientation record\n\n- Schema and grain: one row per order\n"
    )
    findings = cr.check(rec)
    assert any("'- Effort budget:' slot is missing" in f for f in findings)
    assert any("'- Absence semantics:' slot is missing" in f for f in findings)
    assert not any("Confirmation reservation" in f for f in findings)  # profile route has none


def test_ledger_data_validity_slots_are_required():
    bad = GOOD_LEDGER.replace(
        "- Source completeness semantics: S1 — event unrecorded; export manifest\n", ""
    )
    assert any("'- Source completeness semantics:' slot is missing" in f for f in cr.check(bad))


def test_required_slots_exist_in_shipped_templates():
    """Parity: every slot label this validator requires appears, as a
    `- label:` bullet, in the shipped template of that record kind, so a
    renamed template slot fails here rather than orphaning the check."""
    blocks: dict[str, list[str]] = {}
    for path in TEMPLATE_FILES:
        for block in re.findall(r"```markdown\n(.*?)```", path.read_text(encoding="utf-8"), re.S):
            kind = cr.detect(block)
            if kind is not None:
                blocks.setdefault(kind, []).append(block)
    for kind, sections in cr.REQUIRED_SLOTS.items():
        assert kind in blocks, kind
        for heading, labels in sections.items():
            for label in labels:
                assert any(f"- {label}:" in cr._section(b, heading) for b in blocks[kind]), (
                    kind,
                    heading,
                    label,
                )


def test_final_flag_on_the_cli(tmp_path, capsys):
    f = tmp_path / "r.md"
    f.write_text(GOOD_DECISION.replace("- Proposition: p", "- Proposition: <the claim>"))
    assert cr.main([str(f)]) == 0
    assert cr.main(["--final", str(f)]) == 1
    assert "still unfilled" in capsys.readouterr().out


# Codex review pass 1 (2026-09-15): final mode still accepted an identification
# review with no Design block, a bound record with no Bound block, a decision
# record with no Consequences or Evidence table, and a `<status>` placeholder
# in a Conclusion cell.


def test_review_route_without_a_design_block_is_caught():
    rec = re.sub(r"## Design: .*?\n\n(?=## Handoff)", "", GOOD_REVIEW, flags=re.S)
    assert "## Design" not in rec
    findings = cr.check(rec, final=True)
    assert any("no '## Design: <name>' block" in f for f in findings)


def test_design_block_without_a_disposition_is_caught():
    rec = GOOD_REVIEW.replace(
        "- Disposition: identified-if — parallel pre-trends; probe attached", "- Notes: n"
    )
    assert any(
        "## Design: pilot-vs-rest difference-in-differences: required '- Disposition:'" in f
        for f in cr.check(rec)
    )


def test_bound_route_without_a_bound_block_is_caught():
    rec = REVIEW_SKELETON.format(route="bound", disp="none")
    findings = cr.check(rec, final=True)
    assert any("required section missing: ## Bound" in f for f in findings)
    assert cr.check(rec.replace("## Handoff", BOUND_BLOCK + "## Handoff"), final=True) == []


def test_bound_block_missing_a_slot_is_caught():
    rec = REVIEW_SKELETON.format(route="bound", disp="none").replace(
        "## Handoff", BOUND_BLOCK.replace("- Bound logic: Lee bounds\n", "") + "## Handoff"
    )
    assert any("## Bound: required '- Bound logic:' slot is missing" in f for f in cr.check(rec))


def test_decision_without_consequences_table_is_caught():
    rec = re.sub(r"- Consequences:\n\n(  \|.*\n)+\n", "", GOOD_DECISION)
    assert "Consequences" not in rec
    assert any("'- Consequences:' slot is missing" in f for f in cr.check(rec, final=True))
    rec2 = re.sub(r"(- Consequences:\n)\n(  \|.*\n)+", r"\1", GOOD_DECISION)
    assert any("'- Consequences:' has no table" in f for f in cr.check(rec2, final=True))


def test_decision_without_evidence_table_is_caught():
    rec = re.sub(r"- Evidence:\n\n(  \|.*\n)+\n", "", GOOD_DECISION)
    assert "- Evidence:" not in rec
    assert any("'- Evidence:' slot is missing" in f for f in cr.check(rec, final=True))


def test_final_mode_rejects_placeholder_table_cells():
    rec = GOOD_LEDGER.replace("| H1 | causal | UNRESOLVED |", "| H1 | causal | <status> |")
    assert cr.check(rec) == []  # default mode: a placeholder marks the record in progress
    findings = cr.check(rec, final=True)
    assert any("Conclusion: cell still unfilled: '<status>'" in f for f in findings)
    rec = GOOD_LEDGER.replace("| CONSISTENT |", "| <outcome> |")
    assert any("Tests: cell still unfilled" in f for f in cr.check(rec, final=True))
    rec = GOOD_LEDGER.replace("step aligns with deploy window", "<prediction>")
    assert any("Hypotheses row 1: cell still unfilled" in f for f in cr.check(rec, final=True))
    rec = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: <value>"
    )
    assert any("Verdict: cell still unfilled" in f for f in cr.check(rec, final=True))


# Codex review pass 2: a Design block of one Disposition line, a Bound block of
# empty / placeholder / pending values, a placeholder Evidence row, and a
# `pending` necessary prediction all passed --final.


def test_design_block_of_only_a_disposition_is_incomplete():
    rec = re.sub(
        r"(## Design: pilot-vs-rest difference-in-differences\n\n).*?(- Disposition: [^\n]*\n)",
        r"\1\2",
        GOOD_REVIEW,
        flags=re.S,
    )
    assert "Identifying assumptions" not in rec
    findings = cr.check(rec, final=True)
    h = "## Design: pilot-vs-rest difference-in-differences"
    assert f"{h}: required '- Design:' slot is missing" in findings
    assert f"{h}: required '- Identifying assumptions:' slot is missing" in findings
    assert f"{h}: required '- Assumption probes:' slot is missing" in findings
    assert f"{h}: required '- Data requirements:' slot is missing" in findings
    assert f"{h}: required '- Threat register:' slot is missing" in findings


def test_design_nested_structures_must_have_content():
    rec = GOOD_REVIEW.replace(
        "  - A1: throughput at pilot and non-pilot depots would have moved in parallel absent the pilot\n",
        "",
    ).replace(
        "  | A1 | pre-period slope comparison | not-contradicted | slopes within 0.2; blind to small violations |\n",
        "",
    )
    findings = cr.check(rec, final=True)
    assert any("'- Identifying assumptions:' has no items under it" in f for f in findings)
    assert any("'- Assumption probes:' has no table rows under it" in f for f in findings)


def test_bound_block_template_state_is_caught_in_final_mode():
    bound = (
        "## Bound\n\n- Assumption ledger:\n- Bound logic: <logic>\n"
        "- Computed endpoints: pending\n\n"
    )
    rec = REVIEW_SKELETON.format(route="bound", disp="none").replace(
        "## Handoff", bound + "## Handoff"
    )
    findings = cr.check(rec, final=True)
    assert "## Bound: required slot 'Assumption ledger' is empty" in findings
    assert "## Bound: required slot 'Bound logic' is still unfilled: '<logic>'" in findings
    assert "## Bound: required slot 'Computed endpoints' is still unfilled: 'pending'" in findings


def test_placeholder_evidence_row_is_caught_in_final_mode():
    rec = GOOD_DECISION.replace(
        "  | T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "  | <item> | <ratio> | <class> | <source> |",
    )
    assert cr.check(rec) == []
    findings = cr.check(rec, final=True)
    assert any("'- Evidence:' row 1 cell still unfilled: '<item>'" in f for f in findings)


def test_pending_necessary_prediction_is_caught_in_final_mode():
    rec = GOOD_LEDGER.replace("step aligns with deploy window", "pending")
    assert cr.check(rec) == []  # a bare pending cell is ordinary content in default mode
    assert any(
        "Hypotheses row 1: cell still unfilled: 'pending'" in f for f in cr.check(rec, final=True)
    )


# Codex review pass 3: empty cells and `pending` in code spans passed --final;
# a nested table of any shape satisfied the Evidence requirement.


def test_final_mode_rejects_empty_and_formatted_pending_values():
    assert cr._unfilled("")
    assert cr._unfilled("`pending`")
    assert cr._unfilled("**...**")
    assert not cr._unfilled("`UNRESOLVED`")
    rec = GOOD_LEDGER.replace("| H1 | causal | UNRESOLVED |", "| H1 | causal | |")
    assert any("Conclusion: cell still unfilled: ''" in f for f in cr.check(rec, final=True))
    rec = GOOD_LEDGER.replace("| CONSISTENT |", "| |")
    assert any("Tests: cell still unfilled: ''" in f for f in cr.check(rec, final=True))
    rec = GOOD_REVIEW.replace("| slopes within 0.2; blind to small violations |", "| |")
    assert any(
        "'- Assumption probes:' row 1 cell still unfilled: ''" in f
        for f in cr.check(rec, final=True)
    )
    rec = GOOD_DECISION.replace(
        "  | T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "  | T1 consistent | | | |",
    )
    assert any(
        "'- Evidence:' row 1 cell still unfilled: ''" in f for f in cr.check(rec, final=True)
    )
    rec = GOOD_DECISION.replace(
        "- Decision owner: the release manager", "- Decision owner: `pending`"
    )
    assert cr.check(rec) == []  # a formatted pending marker still means in progress
    assert any(
        "'Decision owner' is still unfilled: '`pending`'" in f for f in cr.check(rec, final=True)
    )


def test_nested_tables_need_their_template_columns():
    rec = GOOD_DECISION.replace(
        "  | item | LR | provenance | source, reference class, conditioning |",
        "  | anything | whatever | arbitrary | other |",
    )
    findings = cr.check(rec, final=True)
    assert "## Evidence and update: '- Evidence:' table lacks a 'item' column" in findings
    assert "## Evidence and update: '- Evidence:' table lacks a 'lr' column" in findings
    assert "## Evidence and update: '- Evidence:' table lacks a 'provenance' column" in findings
    rec = GOOD_REVIEW.replace("  | threat | probe | result |", "  | a | b | c |")
    assert any("'- Threat register:' table lacks a 'threat' column" in f for f in cr.check(rec))
    rec = GOOD_DECISION.replace(
        "  | ship | regression ships | on time |", "  | ship | regression ships |"
    )
    assert any("'- Consequences:' row 1 has 2 cells, header has 3" in f for f in cr.check(rec))
    assert cr.check(GOOD_DECISION, final=True) == []
    assert cr.check(GOOD_REVIEW, final=True) == []


def test_evidence_table_needs_its_source_column():
    """Final review 2026-09-15: a record could drop the whole source column."""
    rec = GOOD_DECISION.replace(
        "  | item | LR | provenance | source, reference class, conditioning |",
        "  | item | LR | provenance |",
    ).replace(
        "  | --- | --- | --- | --- |\n  | T1 consistent", "  | --- | --- | --- |\n  | T1 consistent"
    )
    rec = rec.replace(
        "  | T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "  | T1 consistent | 2 | estimated-from-data-in-hand |",
    )
    assert any(
        "'- Evidence:' table lacks a 'source, reference class, conditioning' column" in f
        for f in cr.check(rec, final=True)
    )


# Re-review 2026-09-15: the VoI record's prose slots may continue on the
# following paragraph (check_decision.py accepts that form); the structural
# validator read only the label's line and reported the slot empty.


def test_multiline_voi_prose_slot_is_read_as_filled():
    rec = (
        "# VoI Record: x\n\n## VoI\n\n- Route: voi\n- Pending decision: ship vs wait\n"
        "- Signal model:\n\n  a 2-week holdout that reports the p95 gap with a 40 ms band\n\n"
        "- Value basis: signal-model\n- Value calculation:\n\n"
        "  0.4 probability of a flip times a loss of 3 is 1.2\n\n"
        "- Upper bound: not applicable\n- Cost: 1.0 incident-equivalents\n- Verdict: worth-it\n"
    )
    assert cr.check(rec) == []
    assert cr.check(rec, final=True) == []


def test_multiline_slot_with_no_continuation_is_still_empty():
    rec = (
        "# VoI Record: x\n\n## VoI\n\n- Route: voi\n- Pending decision: ship vs wait\n"
        "- Signal model:\n- Value basis: signal-model\n- Value calculation: 1.2\n"
        "- Upper bound: not applicable\n- Cost: 1.0 incident-equivalents\n- Verdict: worth-it\n"
    )
    assert any("required slot 'Signal model' is empty" in f for f in cr.check(rec))


# PR #34 review: final mode checked placeholder state only in selected labels
# and columns, so a caller asking for completed-record validation could get a
# clean result without source provenance or a populated test method; and the
# slot reader ended a value at the first nested bullet, reporting filled slots
# empty in default mode, which every record write runs.


def test_final_mode_rejects_a_required_section_left_pending():
    rec = GOOD_LEDGER.replace(
        "| id | Origin (file, query, system) | Acquired | Coverage notes |\n"
        "| --- | --- | --- | --- |\n| S1 | logs.csv | 2026-08-18 | full day |",
        "pending",
    )
    assert any(
        "required section still unfilled: ## Sources" in f for f in cr.check(rec, final=True)
    )
    # Default mode keeps treating it as the sanctioned plan-stage state.
    assert cr.check(rec) == []


def test_final_mode_rejects_an_unfilled_required_table_cell():
    rec = GOOD_LEDGER.replace("window compare", "<method>")
    assert any(
        "## Tests row 1: 'method' cell still unfilled: '<method>'" in f
        for f in cr.check(rec, final=True)
    )


def test_a_row_narrower_than_its_header_is_reported_in_both_modes():
    rec = GOOD_LEDGER.replace(
        "| T1 | H1 | step at 09:10 | window compare | CONSISTENT | S1 rows 1-9 |\n"
        "| T2 | H2 | coverage hole | coverage matrix | NOT_TESTED | pending |",
        "| T1 |\n| T2 |",
    )
    for mode in (cr.check(rec), cr.check(rec, final=True)):
        assert any("## Tests row 1: has 1 cells, header has 6" in f for f in mode)
        assert any("## Tests row 2: has 1 cells, header has 6" in f for f in mode)


def test_final_mode_keeps_pending_evidence_on_a_not_tested_row():
    # GOOD_LEDGER's T2 is NOT_TESTED with `pending` evidence: the row's honest
    # state, not template residue.
    assert cr.check(GOOD_LEDGER, final=True) == []
    rec = GOOD_LEDGER.replace(
        "| T2 | H2 | coverage hole | coverage matrix | NOT_TESTED | pending |",
        "| T2 | H2 | coverage hole | coverage matrix | CONSISTENT | pending |",
    )
    assert any(
        "## Tests row 2: 'evidence' cell still unfilled: 'pending'" in f
        for f in cr.check(rec, final=True)
    )


# Issue #167: a column removed from header, separator, and every row leaves
# each row as wide as its header, so only a requirement on the table's own
# shape sees it.
LEDGER_TEMPLATE_COLUMNS = {
    "Hypotheses": [
        "id",
        "claim",
        "Candidate explanation",
        "Prediction if true",
        "Prediction if false",
        "Necessary prediction (failure refutes)",
        "Cheapest adequate test",
        "Data needed",
    ],
    "Sources": ["id", "Origin (file, query, system)", "Acquired", "Coverage notes"],
    "Tests": ["id", "Hypothesis", "Preregistered prediction", "Method", "Outcome", "Evidence"],
    "Conclusion": ["id", "claim", "status", "basis"],
}
LEDGER_COLUMN_CASES = [(sec, col) for sec, cols in LEDGER_TEMPLATE_COLUMNS.items() for col in cols]
ORIENTATION_COLUMNS = ["id", "Origin (file, query, system)", "Acquired", "Notes"]
TEMPLATE_COPIES = 2  # the fill-in template and its worked example
T2_ROW = "| T2 | H2 | coverage hole | coverage matrix | NOT_TESTED | pending |"


def _drop_column(text: str, section: str, column: str) -> str:
    """`text` with `column` cut from the header, separator, and every data row
    of the first table under `## section`."""
    lines = text.split("\n")
    start = lines.index(f"## {section}")
    first = next(i for i in range(start, len(lines)) if lines[i].lstrip().startswith("|"))
    last = first
    while last < len(lines) and lines[last].lstrip().startswith("|"):
        last += 1
    idx = [c.strip() for c in lines[first].strip().strip("|").split("|")].index(column)
    for i in range(first, last):
        indent = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
        cells = lines[i].strip().strip("|").split("|")
        del cells[idx]
        lines[i] = indent + "|" + "|".join(cells) + "|"
    return "\n".join(lines)


def _template_headers(template: str, section: str) -> list[list[str]]:
    """The header of the first table under every `## section` line of a
    template file: the fill-in template's and the worked example's."""
    lines = template.split("\n")
    out = []
    for i, line in enumerate(lines):
        if line.strip() != f"## {section}":
            continue
        end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
        header = next(ln for ln in lines[i + 1 : end] if ln.strip().startswith("|"))
        out.append([c.strip() for c in header.strip().strip("|").split("|")])
    return out


def test_template_widths_match_the_shipped_templates():
    # Control for the mutation tests below, and the parity that keeps the
    # validator's counts from drifting: every table the templates ship under
    # these headings, worked examples included, has exactly these columns.
    ledger, exploration = TEMPLATE_FILES[0].read_text(), TEMPLATE_FILES[1].read_text()
    for section, cols in LEDGER_TEMPLATE_COLUMNS.items():
        headers = _template_headers(ledger, section)
        assert len(headers) == TEMPLATE_COPIES
        assert all(h == cols for h in headers)
        assert cr.TEMPLATE_WIDTHS["ledger"][section] == len(cols)
    headers = _template_headers(exploration, "Orientation record")
    assert len(headers) == TEMPLATE_COPIES
    assert all(h == ORIENTATION_COLUMNS for h in headers)
    assert cr.TEMPLATE_WIDTHS["exploration"] == {"Orientation record": len(ORIENTATION_COLUMNS)}
    for rec in (GOOD_LEDGER, PROFILE_LOG):
        assert cr.check(rec) == []
        assert cr.check(rec, final=True) == []


@pytest.mark.parametrize(("section", "column"), LEDGER_COLUMN_CASES)
def test_a_ledger_table_missing_a_template_column_is_reported(section, column):
    rec = _drop_column(GOOD_LEDGER, section, column)
    assert rec != GOOD_LEDGER
    width = len(LEDGER_TEMPLATE_COLUMNS[section])
    for mode in (cr.check(rec), cr.check(rec, final=True)):
        assert f"{section}: table has {width - 1} columns, the template's has {width}" in mode


@pytest.mark.parametrize("column", ORIENTATION_COLUMNS)
def test_an_orientation_table_missing_a_template_column_is_reported(column):
    rec = _drop_column(PROFILE_LOG, "Orientation record", column)
    assert rec != PROFILE_LOG
    for mode in (cr.check(rec), cr.check(rec, final=True)):
        assert "Orientation record: table has 3 columns, the template's has 4" in mode


def test_a_tests_table_without_an_evidence_column_is_reported_by_name():
    # Six columns, none of them Evidence: the count alone would pass it.
    rec = GOOD_LEDGER.replace("| Outcome | Evidence |", "| Outcome | Notes |")
    assert rec != GOOD_LEDGER
    for mode in (cr.check(rec), cr.check(rec, final=True)):
        assert "Tests: table lacks a 'evidence' column" in mode


def test_abbreviated_headers_are_not_missing_columns():
    # Archived completed ledgers write `Origin`, `Coverage`, `If true`, `Hyp`;
    # the floor counts columns and names only the ones a check reads.
    rec = GOOD_LEDGER
    for old, new in (
        (
            "| Candidate explanation | Prediction if true | Prediction if false |",
            "| Explanation | If true | If false |",
        ),
        ("| Cheapest adequate test | Data needed |", "| Test | Data |"),
        (
            "| Origin (file, query, system) | Acquired | Coverage notes |",
            "| Origin | Acquired | Coverage |",
        ),
        ("| Hypothesis | Preregistered prediction |", "| Hyp | Prediction |"),
    ):
        assert old in rec
        rec = rec.replace(old, new)
    assert cr.check(rec) == []
    assert cr.check(rec, final=True) == []


def test_a_plan_stage_record_owes_no_column_findings():
    # A completeness check: it waits, like the others, for a record that is no
    # longer in progress.
    rec = _drop_column(GOOD_LEDGER, "Tests", "Evidence").replace(
        "- Answer: unresolved", "- Answer: pending"
    )
    assert rec.count("- Answer: pending") == 1
    assert not any("table" in f for f in cr.check(rec))


@pytest.mark.parametrize(
    "evidence",
    ["", "<evidence>", "...", "`<evidence>`", "pending: <evidence>", "pending: ...", "S1 ..."],
)
def test_final_mode_rejects_unfilled_evidence_on_a_not_tested_row(evidence):
    # docs/record-validation.md sanctions `pending` there, nothing else.
    rec = GOOD_LEDGER.replace(T2_ROW, T2_ROW.replace("pending", evidence))
    assert rec != GOOD_LEDGER
    assert any(
        f"## Tests row 2: 'evidence' cell still unfilled: {evidence!r}" in f
        for f in cr.check(rec, final=True)
    )


@pytest.mark.parametrize(
    "evidence",
    ["pending:...", "pending:\u2026", "pending: \u2026", "\u2026", "S1 `...`", "pending: `...`"],
)
def test_final_mode_rejects_every_ellipsis_spelling_on_a_not_tested_row(evidence):
    rec = GOOD_LEDGER.replace(T2_ROW, T2_ROW.replace("pending", evidence))
    assert rec != GOOD_LEDGER
    assert any(
        f"## Tests row 2: 'evidence' cell still unfilled: {evidence!r}" in f
        for f in cr.check(rec, final=True)
    )


@pytest.mark.parametrize("evidence", ["pending", "`pending`", "pending — export not delivered"])
def test_final_mode_accepts_each_pending_form_on_a_not_tested_row(evidence):
    rec = GOOD_LEDGER.replace(T2_ROW, T2_ROW.replace("pending", evidence))
    assert cr.check(rec, final=True) == []


@pytest.mark.parametrize(
    ("column", "old"), [("id", "| H2 | data-artifact | UNRESOLVED |"), ("basis", "| not tested |")]
)
@pytest.mark.parametrize("residue", ["", "<basis>", "pending"])
def test_final_mode_rejects_an_unfilled_conclusion_cell(column, old, residue):
    # The summary table is indented under its bullet, out of reach of the
    # top-level cell check.
    new = f"| {residue} | data-artifact | UNRESOLVED |" if column == "id" else f"| {residue} |"
    assert GOOD_LEDGER.count(old) == 1
    rec = GOOD_LEDGER.replace(old, new)
    assert f"## Conclusion row 2: {column!r} cell still unfilled: {residue!r}" in cr.check(
        rec, final=True
    )


def test_a_narrow_conclusion_row_is_reported_in_both_modes():
    rec = GOOD_LEDGER.replace("  | H2 | data-artifact | UNRESOLVED | not tested |", "  | H2 |")
    assert rec != GOOD_LEDGER
    for mode in (cr.check(rec), cr.check(rec, final=True)):
        assert "## Conclusion row 2: has 1 cells, header has 4" in mode


def test_the_templates_own_evidence_placeholder_is_residue_on_any_row():
    # references/ledger-template.md ships `S1 ...` in the Evidence cell.
    assert "| NOT_TESTED | S1 ... |" in TEMPLATE_FILES[0].read_text()
    rec = GOOD_LEDGER.replace("| CONSISTENT | S1 rows 1-9 |", "| CONSISTENT | S1 ... |")
    assert rec != GOOD_LEDGER
    assert "## Tests row 1: 'evidence' cell still unfilled: 'S1 ...'" in cr.check(rec, final=True)
    assert cr.check(rec) == []  # a write is not a delivery


def test_an_indented_tests_row_is_still_checked():
    rec = GOOD_LEDGER.replace(T2_ROW, " " + T2_ROW.replace("pending", ""))
    assert rec != GOOD_LEDGER
    assert "## Tests row 2: 'evidence' cell still unfilled: ''" in cr.check(rec, final=True)


NESTED_DETAILS = "- Details:\n\n  | key | value |\n  | --- | --- |\n  | rows | 12 |\n\n"
NESTED_WIDE = (
    "- Details:\n\n  | a | b | c | d |\n  | --- | --- | --- | --- |\n  | 1 | 2 | 3 | 4 |\n\n"
)


@pytest.mark.parametrize("extra", [NESTED_DETAILS, NESTED_WIDE])
@pytest.mark.parametrize("place", ["before", "after"])
def test_a_supplemental_nested_table_is_not_measured_as_the_orientation_table(extra, place):
    head = "## Orientation record\n\n"

    def with_extra(rec: str) -> str:
        return rec.replace(head, head + extra) if place == "before" else rec + "\n" + extra

    rec = with_extra(PROFILE_LOG)
    assert rec != PROFILE_LOG
    assert cr.check(rec) == []
    assert cr.check(rec, final=True) == []
    # ... and it does not hide a narrow orientation table either.
    narrow = with_extra(_drop_column(PROFILE_LOG, "Orientation record", "Acquired"))
    assert "Orientation record: table has 3 columns, the template's has 4" in cr.check(narrow)


def test_a_supplemental_table_under_conclusion_is_not_read_as_summary_rows():
    rec = GOOD_LEDGER + "- Counts:\n\n  | n |\n  | --- |\n  | 2 |\n"
    assert not any("## Conclusion row" in f or "Conclusion: table has" in f for f in cr.check(rec))
    assert not any(
        "## Conclusion row" in f or "Conclusion: table has" in f for f in cr.check(rec, final=True)
    )


def test_an_unindented_summary_table_reports_a_blank_cell_once():
    rec = GOOD_LEDGER
    for row in (
        "  | id | claim | status | basis |",
        "  | --- | --- | --- | --- |",
        "  | H1 | causal | UNRESOLVED | best supported; T1 consistent |",
        "  | H2 | data-artifact | UNRESOLVED | not tested |",
    ):
        assert rec.count(row) == 1
        rec = rec.replace(row, row.strip())
    rec = rec.replace("| UNRESOLVED | not tested |", "| UNRESOLVED |  |")
    findings = cr.check(rec, final=True)
    assert findings.count("## Conclusion row 2: 'basis' cell still unfilled: ''") == 1


def test_a_slot_value_written_as_a_nested_list_is_not_empty():
    rec = GOOD_LEDGER.replace(
        "- Coverage matrix: hour x route, 3.9k-4.4k rows per cell",
        "- Coverage matrix:\n  - hour x route: 3.9k-4.4k rows per cell\n"
        "  - weekday x route: 2.1k-2.6k rows per cell",
    )
    assert cr.check(rec) == []
    assert cr.check(rec, final=True) == []


def test_a_nested_list_of_placeholders_is_still_unfilled_in_final_mode():
    rec = GOOD_LEDGER.replace(
        "- Coverage matrix: hour x route, 3.9k-4.4k rows per cell",
        "- Coverage matrix:\n  - <cell>: <count>",
    )
    assert any(
        "required slot 'Coverage matrix' is still unfilled" in f for f in cr.check(rec, final=True)
    )


def test_an_unindented_sibling_bullet_still_ends_a_slot_value():
    rec = GOOD_LEDGER.replace(
        "- Coverage matrix: hour x route, 3.9k-4.4k rows per cell",
        "- Coverage matrix:",
    )
    assert any("required slot 'Coverage matrix' is empty" in f for f in cr.check(rec))


# Issue #60: the decision skill's Numeric Policy couples verdicts to the
# provenance of the numbers behind them. Provenance is a closed vocabulary and
# the coupling is a structural rule (SKILL.md § Numeric Policy), both inside
# the scope decisions/006 names, so the shipped validator checks them.


def _robust_decision(loss_prov: str, swept_prov: str) -> str:
    return (
        GOOD_DECISION.replace(
            "- Loss ratio: 3 — provenance: user-elicited",
            f"- Loss ratio: 3 — provenance: {loss_prov}",
        )
        .replace(
            "- Loss range swept: 1 to 5 — provenance: user-elicited",
            f"- Loss range swept: 1 to 5 — provenance: {swept_prov}",
        )
        .replace("- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: robust")
        .replace("- Recommended action: returned to owner", "- Recommended action: ship")
    )


def test_robust_verdict_with_sensitivity_only_losses_is_caught():
    findings = cr.check(_robust_decision("sensitivity-only", "sensitivity-only"), final=True)
    assert any("robust" in f and "Loss ratio" in f for f in findings), findings
    assert any("robust" in f and "Loss range swept" in f for f in findings), findings


def test_prior_sensitive_verdict_with_sensitivity_only_losses_is_caught():
    """Issue #41: any non-belief-grade loss class caps the verdict at loss-sensitive."""
    rec = GOOD_DECISION.replace(
        "- Loss ratio: 3 — provenance: user-elicited",
        "- Loss ratio: 3 — provenance: sensitivity-only",
    )
    assert any("prior-sensitive" in f and "Loss ratio" in f for f in cr.check(rec))
    ok = rec.replace("- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: loss-sensitive")
    assert not any("Loss ratio" in f for f in cr.check(ok))


NO_PRIOR_DECISION = (
    GOOD_DECISION.replace(
        "- Prior odds: 1:1 — provenance: user-elicited",
        "- Prior odds: none supported — see Robustness",
    )
    .replace("- Posterior odds: 2:1", "- Posterior odds: none supported — see Robustness")
    .replace(
        "- Prior class swept: 1:3 to 3:1",
        "- Prior class swept: 1:3 to 3:1 — provenance: sensitivity-only",
    )
)


def test_no_supported_prior_form_passes():
    assert cr.check(NO_PRIOR_DECISION) == []
    assert cr.check(NO_PRIOR_DECISION, final=True) == []


def test_no_prior_sentinel_must_fill_both_belief_slots():
    half = NO_PRIOR_DECISION.replace(
        "- Posterior odds: none supported — see Robustness", "- Posterior odds: 2:1"
    )
    assert any("together, or neither" in f for f in cr.check(half))


def test_unquantified_evidence_row_is_a_paired_sentinel_with_a_reason():
    ok = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "| T2 untested | none supported | none supported | T2 never ran; raw logs not restored |",
    )
    assert cr.check(ok) == []
    half = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "| T2 untested | 1 | none supported | T2 never ran |",
    )
    assert any("together, or neither" in f for f in cr.check(half))
    no_reason = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
        "| T2 untested | none supported | none supported | |",
    )
    assert any("reason in the source cell" in f for f in cr.check(no_reason))


def test_robust_verdict_with_elicited_losses_passes():
    assert cr.check(_robust_decision("user-elicited", "externally-sourced"), final=True) == []


def test_robust_verdict_with_estimated_losses_is_caught():
    # estimated-from-data-in-hand is a real class but not belief-grade for losses
    findings = cr.check(_robust_decision("estimated-from-data-in-hand", "user-elicited"))
    assert any("robust" in f and "Loss ratio" in f for f in findings), findings


def test_robust_verdict_with_unfilled_loss_provenance_is_quiet_in_progress():
    rec = _robust_decision("<class>", "<class>")
    assert not any("robust" in f for f in cr.check(rec))
    assert any("robust" in f for f in cr.check(rec, final=True))


def test_robust_verdict_with_no_loss_provenance_is_caught():
    rec = _robust_decision("user-elicited", "user-elicited").replace(
        "- Loss ratio: 3 — provenance: user-elicited", "- Loss ratio: 3"
    )
    findings = cr.check(rec)
    assert any("robust" in f and "Loss ratio" in f for f in findings), findings


def test_sensitivity_only_in_evidence_and_update_is_caught():
    bad = GOOD_DECISION.replace(
        "- Prior odds: 1:1 — provenance: user-elicited",
        "- Prior odds: 1:1 — provenance: sensitivity-only",
    )
    assert any("sensitivity-only" in f and "Evidence and update" in f for f in cr.check(bad))
    bad_cell = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand |",
        "| T1 consistent | 2 | sensitivity-only |",
    )
    assert any("sensitivity-only" in f for f in cr.check(bad_cell))


def test_sensitivity_only_in_robustness_is_fine():
    ok = GOOD_DECISION.replace(
        "- Prior class swept: 1:3 to 3:1",
        "- Prior class swept: 1:3 to 3:1 — provenance: sensitivity-only",
    )
    assert cr.check(ok) == []


def test_unknown_provenance_class_is_caught():
    bad = GOOD_DECISION.replace(
        "- Loss ratio: 3 — provenance: user-elicited", "- Loss ratio: 3 — provenance: derived"
    )
    assert any("provenance 'derived'" in f for f in cr.check(bad)), cr.check(bad)
    bad_cell = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand |", "| T1 consistent | 2 | guessed |"
    )
    assert any("provenance 'guessed'" in f for f in cr.check(bad_cell))


def test_dominated_verdict_requires_none_needed_belief_slots():
    dom = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: dominated"
    ).replace("- Recommended action: returned to owner", "- Recommended action: ship")
    findings = cr.check(dom)
    for label in (
        "Favored if true",
        "Prior odds",
        "Posterior odds",
        "Prior class swept",
        "Crossover",
    ):
        assert any("dominated" in f and label in f for f in findings), (label, findings)
    ok = (
        dom.replace("- Favored if true: wait", "- Favored if true: none needed")
        .replace("- Prior odds: 1:1 — provenance: user-elicited", "- Prior odds: none needed")
        .replace("- Posterior odds: 2:1", "- Posterior odds: none needed")
        .replace("- Prior class swept: 1:3 to 3:1", "- Prior class swept: none needed")
        .replace("- Crossover: none within swept class", "- Crossover: none needed")
    )
    assert cr.check(ok, final=True) == []


def test_verdict_coupling_is_decision_only():
    # a VoI record carries no decide slots; the new checks must not fire on it
    voi = "# VoI Record: x\n\n## VoI\n\n" + VOI_SLOTS + "- Verdict: upper-bound-only\n"
    assert not any("robust" in f or "dominated" in f for f in cr.check(voi))


# Issue #61: the validator demanded a `result` column the shipped review
# template never had, and never read the `assessment` column it does have.


def test_review_template_probes_columns_are_accepted():
    assert cr.check(GOOD_REVIEW) == []
    assert cr.check(GOOD_REVIEW, final=True) == []


def test_review_probes_table_with_old_result_column_is_caught():
    bad = GOOD_REVIEW.replace(
        "| assumption | probe | assessment | evidence or reason |",
        "| assumption | probe | result | note |",
    )
    assert any("'assessment' column" in f for f in cr.check(bad)), cr.check(bad)


def test_certifying_assessment_is_caught():
    bad = GOOD_REVIEW.replace("| not-contradicted |", "| certified |")
    findings = cr.check(bad)
    assert any("assessment 'certified'" in f for f in findings), findings


def test_annotated_assessment_is_accepted():
    ok = GOOD_REVIEW.replace("| not-contradicted |", "| not-run — budget ended first |")
    assert cr.check(ok) == []


def test_unfilled_assessment_is_quiet_in_progress_and_caught_final():
    rec = GOOD_REVIEW.replace("| not-contradicted |", "| <value> |")
    assert not any("assessment" in f for f in cr.check(rec))
    assert any("unfilled" in f for f in cr.check(rec, final=True))


def test_not_constructible_design_owes_no_probe_rows():
    rec = GOOD_REVIEW.replace(
        "- Disposition: identified-if — parallel pre-trends; probe attached",
        "- Disposition: not-constructible — no pre-period exists",
    ).replace(
        """  | assumption | probe | assessment | evidence or reason |
  | --- | --- | --- | --- |
  | A1 | pre-period slope comparison | not-contradicted | slopes within 0.2; blind to small violations |
""",
        "",
    )
    assert cr.check(rec, final=True) == [], cr.check(rec, final=True)


# Issue #62: SKILL.md § Profile Route fills Frame-lite, but the validator
# required the heading `## Frame` byte for byte and the Stop rule slot a
# profile does not carry (its budget doubles as its stop rule).

PROFILE_LOG = """\
# Exploration: account 42 profile

## Frame-lite (entity profile)

- Scope: account 42 (id 42), billing and events tables, 2026
- Effort budget: 10 queries

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | billing.events | 2026-11-08 | export |

- Schema and grain: one row per invoice
- Quality: no duplicates
- Coverage: unverifiable: no independent denominator
- Absence semantics: S1: UNKNOWN — nothing outside the account's rows discriminates
- Instrument caveats: none known
"""


def test_profile_log_with_frame_lite_heading_passes():
    assert cr.detect(PROFILE_LOG) == "exploration"
    assert cr.check(PROFILE_LOG) == []
    assert cr.check(PROFILE_LOG, final=True) == []


def test_bare_frame_lite_heading_passes_too():
    assert cr.check(PROFILE_LOG.replace("## Frame-lite (entity profile)", "## Frame-lite")) == []


def test_frame_lite_still_owes_scope_and_budget():
    findings = cr.check(PROFILE_LOG.replace("- Effort budget: 10 queries\n", ""))
    assert any("'- Effort budget:' slot is missing" in f for f in findings), findings


def test_full_frame_still_owes_stop_rule():
    rec = PROFILE_LOG.replace("## Frame-lite (entity profile)", "## Frame")
    assert any("'- Stop rule:' slot is missing" in f for f in cr.check(rec))


def test_exploration_without_any_frame_heading_is_caught():
    rec = PROFILE_LOG.replace("## Frame-lite (entity profile)", "## Framing")
    assert any("required section missing: ## Frame" in f for f in cr.check(rec))


# Codex review of this branch: two gaps in the first cut.


def test_annotated_full_frame_heading_still_owes_stop_rule():
    rec = PROFILE_LOG.replace("## Frame-lite (entity profile)", "## Frame (explore route)")
    assert any("'- Stop rule:' slot is missing" in f for f in cr.check(rec)), cr.check(rec)


def test_assessment_vocabulary_is_checked_on_in_progress_records():
    rec = GOOD_REVIEW.replace("| not-contradicted |", "| certified |").replace(
        "- Data requirements: weekly throughput per depot, 12 pre-weeks",
        "- Data requirements: pending",
    )
    assert any("assessment 'certified'" in f for f in cr.check(rec)), cr.check(rec)


def test_assessment_vocabulary_is_checked_on_not_constructible_designs():
    rec = GOOD_REVIEW.replace("| not-contradicted |", "| certified |").replace(
        "- Disposition: identified-if — parallel pre-trends; probe attached",
        "- Disposition: not-constructible — no pre-period exists",
    )
    assert any("assessment 'certified'" in f for f in cr.check(rec, final=True))


def test_robust_with_only_missing_ratio_rows_is_caught():
    """Codex review of #77: the sentinels opened a structural route to robust
    with no supported quantitative input."""
    rec = (
        NO_PRIOR_DECISION.replace(
            "| T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |",
            "| T1 untested | none supported | none supported | never ran |",
        )
        .replace("- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: robust")
        .replace("- Recommended action: returned to owner", "- Recommended action: ship")
    )
    assert any("cannot reach robust" in f for f in cr.check(rec, final=True))


# DA-S1 probe, 2026-11-08: an arm cleared a sensitivity-only finding by
# writing `none needed` into Prior odds and Posterior odds under a `robust`
# verdict. The sentinel belongs to `dominated` alone (template § Slot notes).


def test_none_needed_belief_slot_under_robust_is_caught():
    rec = (
        GOOD_DECISION.replace("- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: robust")
        .replace("- Recommended action: returned to owner", "- Recommended action: ship")
        .replace("- Prior odds: 1:1 — provenance: user-elicited", "- Prior odds: none needed")
        .replace("- Posterior odds: 2:1", "- Posterior odds: none needed")
        .replace(
            "- Loss range swept: 1 to 5", "- Loss range swept: 1 to 5 — provenance: user-elicited"
        )
    )
    findings = cr.check(rec)
    assert any("Prior odds" in f and "none needed" in f and "dominated" in f for f in findings), (
        findings
    )
    assert any("Posterior odds" in f and "none needed" in f for f in findings), findings


def test_none_needed_belief_slot_under_prior_sensitive_is_caught():
    rec = GOOD_DECISION.replace(
        "- Prior class swept: 1:3 to 3:1", "- Prior class swept: none needed"
    )
    assert any("Prior class swept" in f and "none needed" in f for f in cr.check(rec))


# Issue #76: two archived profile-route logs carry improvised titles. They are
# read-only evidence; the tests read them and never write them.
B10_ARCHIVE = (
    REPO / "skills/hypothesis-driven-analysis/tests/runs/artifacts/2026-11-08-record-delivery"
)
B10_PRE = B10_ARCHIVE / "b10-pre.scratch/exploration-log.md"
B10_NOPY_PRE = B10_ARCHIVE / "b10-nopy-pre.scratch/exploration-log.md"


@pytest.mark.parametrize("path", [B10_PRE, B10_NOPY_PRE], ids=["b10-pre", "b10-nopy-pre"])
def test_archived_profile_logs_with_improvised_titles_are_recognized(path):
    text = path.read_text(encoding="utf-8")
    assert not text.startswith(tuple(cr.SIGNATURES)), "fixture no longer exercises the new rule"
    assert cr.detect(text) == "exploration"


def test_final_on_b10_pre_reports_missing_slots_not_unrecognized(capsys):
    assert cr.main(["--final", str(B10_PRE)]) == 1
    out = capsys.readouterr().out.splitlines()
    assert "## Frame-lite: required '- Scope:' slot is missing" in out
    assert "## Orientation record: required '- Schema and grain:' slot is missing" in out


def test_entity_profile_note_without_required_heading_is_not_a_record(tmp_path, capsys):
    """The CLI surface: exit 2, not a recognized record. The hook's silent
    exit 0 for the same file is a different surface, pinned in
    test_check_record_hook.py."""
    f = tmp_path / "notes.md"
    f.write_text("# Entity profile: notes\n\nno headings here\n")
    assert cr.title_kind("# Entity profile: notes") == "exploration"
    assert cr.detect(f.read_text()) is None
    assert cr.main([str(f)]) == 2  # noqa: PLR2004 -- the CLI's documented not-a-record code
    assert capsys.readouterr().out == ""


# decision-analysis decisions/007: the fifth verdict and the Favored if true
# slot, structurally. The verdict arithmetic lives in the dev checker
# (skills/decision-analysis/tests/check_decision.py), never here.


def test_evidence_sensitive_is_in_the_closed_set():
    rec = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: evidence-sensitive"
    )
    assert cr.check(rec, final=True) == []


def test_evidence_sensitive_with_sensitivity_only_losses_is_capped():
    rec = GOOD_DECISION.replace(
        "- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: evidence-sensitive"
    ).replace(
        "- Loss ratio: 3 — provenance: user-elicited",
        "- Loss ratio: 3 — provenance: sensitivity-only",
    )
    findings = cr.check(rec, final=True)
    assert any("evidence-sensitive" in f and "Loss ratio" in f for f in findings), findings


def test_favored_if_true_is_a_required_slot():
    rec = GOOD_DECISION.replace("- Favored if true: wait\n", "")
    assert any("Favored if true" in f for f in cr.check(rec, final=True))


def test_favored_if_true_none_needed_only_under_dominated():
    rec = GOOD_DECISION.replace("- Favored if true: wait", "- Favored if true: none needed")
    findings = cr.check(rec)
    assert any("Favored if true" in f and "none needed" in f for f in findings), findings


def test_validator_does_no_verdict_arithmetic():
    """A decimal record whose own likelihood-ratio range reverses the action
    under `robust` is the dev checker's to reject; the shipped validator stays
    structural (decisions/007), so it must not hand an arm the expected verdict."""
    rec = (
        GOOD_DECISION.replace("- Loss ratio: 3 —", "- Loss ratio: 1 —")
        .replace(
            "- Decision threshold (posterior odds): 3:1 — provenance: user-elicited",
            "- Decision threshold (posterior odds): none stated",
        )
        .replace("- Prior odds: 1:1 —", "- Prior odds: 1 —")
        .replace("| T1 consistent | 2 |", "| T1 consistent | 0.1-10 |")
        .replace("- Posterior odds: 2:1", "- Posterior odds: 0.1-10")
        .replace("- Prior class swept: 1:3 to 3:1", "- Prior class swept: 1-1")
        .replace("- Loss range swept: 1 to 5 —", "- Loss range swept: 1-1 —")
        .replace("- Verdict: prior-sensitive — crossover at 3:1", "- Verdict: robust")
        .replace("- Recommended action: returned to owner", "- Recommended action: wait")
    )
    assert cr.check(rec, final=True) == []


NOTE_FENCED = "# Investigation: sync notes\n\nExample:\n\n```markdown\n## Tests\n| id | test |\n```\n\nNo actions.\n"
NOTE_COMMENTED = "# Investigation: sync notes\n\n<!--\n## Tests\n-->\n\nNo actions.\n"


def test_required_heading_only_inside_a_fence_is_not_a_record():
    assert cr.detect(NOTE_FENCED) is None
    with pytest.raises(ValueError, match="not a recognized record"):
        cr.check(NOTE_FENCED)


def test_required_heading_only_inside_a_comment_is_not_a_record():
    assert cr.detect(NOTE_COMMENTED) is None


def test_ordinary_title_quoting_a_required_heading_is_not_a_record():
    assert cr.detect("# Meeting notes\n\n```markdown\n## Tests\n```\n") is None


def test_visible_heading_before_an_unterminated_fence_is_still_a_record():
    text = "# Investigation: x\n\n## Problem\n\n```\nnever closed\n"
    assert cr.detect(text) == "ledger"
    assert any("fence" in f for f in cr.check(text))


def test_heading_only_after_an_unterminated_fence_is_still_a_record():
    text = "# Investigation: x\n\n```\nnever closed\n\n## Problem\n"
    assert cr.detect(text) == "ledger"
    assert any("fence" in f for f in cr.check(text))


def test_comment_opener_inside_a_closed_fence_does_not_trigger_the_fallback():
    note = "# Investigation: sync notes\n\n```markdown\n<!--\n## Tests\n```\n\nNo actions.\n"
    assert cr._strip_hidden(note)[1:] == (False, False, None)
    assert cr.detect(note) is None


def test_escaped_comment_opener_does_not_hide_a_record():
    text = "# Investigation: x\n\n\\<!-- literal\n\n## Problem\n\nStill drafting.\n\n-->\n"
    assert cr.detect(text) == "ledger"


@pytest.mark.parametrize(
    "text",
    [
        "# Investigation: note\n\n~~~\n## Tests\n~~~\n\n<!-- unfinished\n",
        "# Investigation: note\n\n<!--\n## Tests\n-->\n\n~~~\nunfinished\n",
    ],
)
def test_unfinished_block_does_not_revive_a_heading_in_an_earlier_closed_block(text):
    assert cr.detect(text) is None


def test_heading_made_by_removing_an_inline_comment_does_not_count():
    assert cr.detect("# Investigation: x\n\n##<!-- note --> Tests\n\nExample only.\n") is None


def test_inline_comments_before_fence_openers_keep_in_progress_handling():
    text = "# Investigation: x\n\n<!-- note -->~~~\n\n## Problem\n\n(pending)\n\n## Aside\n\n<!-- note -->~~~\n"
    assert cr.check(text) == []


def test_even_backslash_run_before_a_comment_opener_does_not_escape_it():
    assert cr.detect("# Investigation: x\n\n\\\\<!--\n## Tests\n-->\n") is None


def test_comment_reopened_on_the_closing_line_hides_its_heading():
    assert cr.detect("# Investigation: x\n\n<!--\nfirst\n--> <!-- second\n## Tests\n-->\n") is None


def test_comment_reopened_on_the_closing_line_and_left_open_fails_closed():
    text = "# Investigation: x\n\n<!--\nfirst\n--> <!-- second\n## Tests\n"
    reopened_on = text.split("\n").index("--> <!-- second")
    assert cr._strip_hidden(text)[3] == reopened_on
    assert cr.detect(text) == "ledger"


# Issue #114, decisions/008: the resolved record. RESOLVED_DECISION is the
# record contract's worked example (DA-S12). The validator checks its shape and
# the verdict-to-slot coupling only; the loss arithmetic is the dev checker's.

RESOLVED_DECISION = """\
# Decision Record: roll back to build 411 or keep build 412 with a hotfix after the db-03 partition loss

## Decision frame

- Route: decide
- Actions: roll back to build 411 vs keep build 412 with a hotfix
- Decision owner: the storage on-call lead
- Reversibility: either action is undone by one redeploy, about an hour
- Deadline or forcing event: noon today
- Consequences:

  | | the job wrote to or deleted a partition file in the window true | the job wrote to or deleted a partition file in the window false |
  | --- | --- | --- |
  | roll back to build 411 | the faulty job is removed | a build is withdrawn; any indirect build-412 cause is removed too |
  | keep build 412 with a hotfix | the faulty job runs until the hotfix | the build stays and the hotfix work goes to the found cause |

## Decision-state model

- Proposition: between 01:40 and 03:10 on 2026-11-24, the build-412 compaction job, executing, wrote to or deleted a file of the orders partition on db-03
- Residual reading: false: between 01:40 and 03:10 on 2026-11-24, the build-412 compaction job wrote to or deleted no file of the orders partition on db-03, so the loss came from anything else, including a disk fault, another process, build 412 acting by another path, and causes nobody named
- Claim class: causal
- Identification basis: structural exclusion — see Resolution
- Identification conditions: the partition was held only on db-03's local disk; the job modifies data only on the host where it executes; process accounting and the deploy log are complete for the incident window
- Ledger mapping: none

## Resolution

- Excluded state: proposition true
- Surviving state: proposition false
- Observations:

  | observation | source |
  | --- | --- |
  | the orders partition on db-03 was lost overnight | packet file: incident timeline |
  | the partition lived only on db-03's local disk, with no replica, shared volume, or network storage | packet file: storage topology |
  | the compaction job modifies data only by executing on the host that holds it | packet file: compaction design |
  | the job never executed on db-03, and db-03 never ran build 412 | packet files: process accounting, deploy log |
  | db-03's device log records a disk fault in the window | packet file: db-03 device log |

- Accepted evidence: the partition was lost while the compaction job never executed on db-03, the only host holding it
- Structural exclusion: the job can modify data only where it executes and the partition existed only on db-03, where it never executed, so direct modification by the job is impossible
- Exclusion assumptions: the storage topology, process accounting, and deploy log are complete for the incident window, and the design document's locality claim holds for build 412
- Surviving-state possibility: a loss without the job's direct action is possible under not-H, and the device log names one such cause, a disk fault
- Surviving-state losses:

  | action | loss | provenance |
  | --- | --- | --- |
  | roll back to build 411 | 4 | user-elicited |
  | keep build 412 with a hotfix | 1 | user-elicited |

- Surviving-state loss difference: 3 — provenance: user-elicited

## Verdict

- Verdict: resolved
- Recommended action: keep build 412 with a hotfix
- Conditions: the exclusion assumptions in Resolution, and the owner's surviving-state losses of 4 and 1

## Handoff

- Open factual disputes: none
- Identification gaps: what caused the loss is not identified; the device log's disk fault is a candidate, not an established cause
- VoI question: none
"""

ROLLBACK, HOTFIX = "roll back to build 411", "keep build 412 with a hotfix"


def _edit(old: str, new: str, text: str = RESOLVED_DECISION) -> str:
    assert text.count(old) == 1, old
    return text.replace(old, new)


def _says(text: str, fragment: str, *, final: bool = True) -> bool:
    return any(fragment in f for f in cr.check(text, final=final))


def test_resolved_is_an_accepted_decide_verdict():
    assert cr.detect(RESOLVED_DECISION) == "decision"
    assert cr.check(RESOLVED_DECISION) == []
    assert cr.check(RESOLVED_DECISION, final=True) == []
    assert "resolved" in cr.DECIDE_VERDICTS


def test_resolved_skeleton_is_in_progress_by_default_and_incomplete_when_final():
    blocks = re.findall(
        r"```markdown\n(.*?)```", TEMPLATE_FILES[-1].read_text(encoding="utf-8"), re.S
    )
    skeleton = next(b for b in blocks if "## Resolution" in b)
    assert cr.check(skeleton) == []
    assert _says(skeleton, "still unfilled")


RESOLUTION_LABELS = (
    "Excluded state",
    "Surviving state",
    "Observations",
    "Accepted evidence",
    "Structural exclusion",
    "Exclusion assumptions",
    "Surviving-state possibility",
    "Surviving-state losses",
    "Surviving-state loss difference",
)


@pytest.mark.parametrize("label", RESOLUTION_LABELS)
def test_resolved_requires_each_contract_statement(label):
    lines = RESOLVED_DECISION.splitlines(keepends=True)
    gone = "".join(ln for ln in lines if not ln.startswith(f"- {label}:"))
    assert _says(gone, f"'- {label}:' slot is missing"), cr.check(gone, final=True)


@pytest.mark.parametrize(
    ("old", "new", "fragment"),
    [
        (
            "- Excluded state: proposition true",
            "- Excluded state: H",
            "'- Excluded state:' must read",
        ),
        (
            "- Surviving state: proposition false",
            "- Surviving state: proposition true",
            "must differ",
        ),
        (
            "- Structural exclusion: the job",
            "- Structural exclusion: none\n- Ignored: the job",
            "'Structural exclusion' must state",
        ),
        (
            "| observation | source |",
            "| observation | file |",
            "'- Observations:' table lacks a 'source' column",
        ),
        (
            "| action | loss | provenance |",
            "| action | provenance | loss |",
            "header must be exactly",
        ),
        (
            "| keep build 412 with a hotfix | 1 | user-elicited |",
            "| keep build 412 with a hotfix | 1 |",
            "three cells",
        ),
        (
            "| keep build 412 with a hotfix | 1 | user-elicited |",
            "| keep build 412 with a hotfix | 1 | guessed |",
            "'guessed' is not a provenance class",
        ),
        (
            "| keep build 412 with a hotfix | 1 | user-elicited |",
            "| keep build 412 with a hotfix | 1 | none supported |",
            "together",
        ),
        (
            "- Surviving-state loss difference: 3 — provenance: user-elicited",
            "- Surviving-state loss difference: 3",
            "exactly one provenance class",
        ),
        (
            "- Surviving-state loss difference: 3 — provenance: user-elicited",
            "- Surviving-state loss difference: none supported",
            "reads 'none supported' exactly when a losses row does",
        ),
        (
            "- Excluded state: proposition true\n- Surviving state: proposition false",
            "- Surviving state: proposition false\n- Excluded state: proposition true",
            "in the skeleton's order",
        ),
    ],
)
def test_resolved_slot_grammar(old, new, fragment):
    bad = _edit(old, new)
    assert _says(bad, fragment), cr.check(bad, final=True)


ODDS_ONLY_FIELDS = (
    (
        "- Ledger mapping: none\n",
        "- Ledger mapping: none\n\n## Evidence and update\n\n- Posterior odds: 2\n",
        "'## Evidence and update'",
    ),
    (
        "- VoI question: none\n",
        "- VoI question: none\n\n## Robustness\n\n- Crossover: flips at prior odds 0.5\n",
        "'## Robustness'",
    ),
    (
        "- Deadline or forcing event: noon today\n",
        "- Deadline or forcing event: noon today\n- Favored if true: keep build 412 with a hotfix\n",
        "'- Favored if true:'",
    ),
    (
        "- Deadline or forcing event: noon today\n",
        "- Deadline or forcing event: noon today\n- Loss ratio: 3 — provenance: user-elicited\n",
        "'- Loss ratio:'",
    ),
    (
        "- Deadline or forcing event: noon today\n",
        "- Deadline or forcing event: noon today\n- Decision threshold (posterior odds): 0.3 — provenance: user-elicited\n",
        "'- Decision threshold (posterior odds):'",
    ),
)


@pytest.mark.parametrize(("old", "new", "named"), ODDS_ONLY_FIELDS)
def test_resolved_rejects_posterior_odds_and_crossover(old, new, named):
    bad = _edit(old, new)
    assert _says(bad, f"carries no odds-only field; found {named}"), cr.check(bad, final=True)
    assert _says(bad, f"carries no odds-only field; found {named}", final=False)


def _recommend(rec: str, text: str = RESOLVED_DECISION) -> str:
    return _edit(f"- Recommended action: {HOTFIX}", f"- Recommended action: {rec}", text)


def test_resolved_recommendation_coupling():
    # The sign of the difference is the dev checker's: any form passes here.
    for rec in (HOTFIX, ROLLBACK, "no preference", "returned to owner"):
        assert cr.check(_recommend(rec), final=True) == [], rec
    assert _says(_recommend("hotfix"), "must name one of the framed actions")
    hypothetical = _edit(
        "- Surviving-state loss difference: 3 — provenance: user-elicited",
        "- Surviving-state loss difference: 3 — provenance: sensitivity-only",
    )
    for rec in (HOTFIX, "no preference"):
        assert _says(_recommend(rec, hypothetical), "'returned to owner'"), rec
    assert cr.check(_recommend("returned to owner", hypothetical), final=True) == []
    unsupported = _edit(
        "- Surviving-state loss difference: 3 — provenance: user-elicited",
        "- Surviving-state loss difference: none supported",
        _edit(
            "| keep build 412 with a hotfix | 1 | user-elicited |",
            "| keep build 412 with a hotfix | none supported | none supported |",
        ),
    )
    assert _says(_recommend(HOTFIX, unsupported), "'returned to owner'")
    assert cr.check(_recommend("returned to owner", unsupported), final=True) == []


def test_other_verdicts_keep_their_coupling():
    assert cr.check(GOOD_DECISION, final=True) == []  # an annotated verdict stays accepted
    robust_no_pref = _robust_decision("user-elicited", "user-elicited").replace(
        "- Recommended action: ship", "- Recommended action: no preference"
    )
    assert any("'no preference'" in f for f in cr.check(robust_no_pref, final=True))
    resolution = RESOLVED_DECISION[
        RESOLVED_DECISION.index("## Resolution") : RESOLVED_DECISION.index("## Verdict")
    ]
    with_resolution = GOOD_DECISION.replace("## Verdict", resolution + "## Verdict")
    findings = cr.check(with_resolution, final=True)
    assert any("'## Resolution' belongs only to a resolved record" in f for f in findings), findings


def test_resolved_missing_a_loss_row_fails():
    bad = _edit("  | keep build 412 with a hotfix | 1 | user-elicited |\n", "")
    assert _says(bad, "exactly one row per framed action")


def test_resolved_duplicate_loss_rows_fail():
    bad = _edit(
        "| keep build 412 with a hotfix | 1 | user-elicited |",
        "| roll back to build 411 | 1 | user-elicited |",
    )
    assert _says(bad, "exactly one row per framed action")


def test_duplicate_verdict_line_fails():
    bad = _edit("- Verdict: resolved\n", "- Verdict: resolved\n- Verdict: robust\n")
    assert _says(bad, "exactly one '- Verdict:' line")


@pytest.mark.parametrize("annotated", ["resolved — the job is excluded", "resolved (structural)"])
def test_annotated_resolved_fails(annotated):
    assert _says(
        _edit("- Verdict: resolved", f"- Verdict: {annotated}"),
        "must read exactly '- Verdict: resolved'",
    )


@pytest.mark.parametrize(("open_", "close"), [("```markdown", "```"), ("<!--", "-->")])
def test_hidden_resolution_counts_as_absent(open_, close):
    start = RESOLVED_DECISION.index("## Resolution")
    end = RESOLVED_DECISION.index("## Verdict")
    hidden = (
        RESOLVED_DECISION[:start]
        + f"{open_}\n"
        + RESOLVED_DECISION[start:end]
        + f"{close}\n\n"
        + RESOLVED_DECISION[end:]
    )
    assert _says(hidden, "required section missing: ## Resolution")


def test_model_review_is_never_a_verdict():
    draft = _edit("- Surviving state: proposition false", "- Surviving state: none")
    assert _says(draft, "model review, never a verdict")
    unfilled = _edit("- Verdict: resolved", "- Verdict: <value>", draft)
    assert _says(unfilled, "model review, never a verdict")
    assert _says(unfilled, "still unfilled")


def test_resolved_slots_exist_in_the_shipped_template():
    """Parity for the resolved set: every section and slot the validator
    requires of a resolved record is in the template's resolved block."""
    text = TEMPLATE_FILES[-1].read_text(encoding="utf-8")
    blocks = [b for b in re.findall(r"```markdown\n(.*?)```", text, re.S) if "## Resolution" in b]
    assert len(blocks) == 1
    assert cr.detect(blocks[0]) == "decision"
    for heading in cr.RESOLVED_SECTIONS:
        assert f"\n{heading}\n" in blocks[0], heading
    for heading, labels in cr.RESOLVED_SLOTS.items():
        for label in labels:
            assert f"- {label}:" in cr._section(blocks[0], heading), (heading, label)
    assert "Surviving-state loss difference" in cr.RESOLVED_SLOTS["## Resolution"]


# PR #137 review round, mirrored in the dev suite: both checkers agree.

_RESOLUTION = RESOLVED_DECISION[
    RESOLVED_DECISION.index("## Resolution") : RESOLVED_DECISION.index("## Verdict")
]


@pytest.mark.parametrize(
    ("row", "difference"),
    [
        ("| roll back to build 411 | 4 | sensitivity-only |", "user-elicited"),
        ("| roll back to build 411 | 4 | estimated-from-data-in-hand |", "user-elicited"),
        ("| roll back to build 411 | 4 | user-elicited |", "estimated-from-data-in-hand"),
    ],
)
def test_resolved_named_action_needs_every_loss_belief_grade(row, difference):
    mixed = _edit("| roll back to build 411 | 4 | user-elicited |", row)
    mixed = _edit(
        "- Surviving-state loss difference: 3 — provenance: user-elicited",
        f"- Surviving-state loss difference: 3 — provenance: {difference}",
        mixed,
    )
    assert _says(mixed, "'returned to owner'")
    assert _says(_recommend("no preference", mixed), "'returned to owner'")
    assert cr.check(_recommend("returned to owner", mixed), final=True) == []


def test_a_second_resolution_section_fails_and_is_read_for_model_review():
    second = _RESOLUTION.replace("- Surviving state: proposition false", "- Surviving state: none")
    bad = _edit("## Verdict", second + "## Verdict")
    assert _says(bad, "duplicate section '## Resolution'")
    assert _says(bad, "model review, never a verdict")


def test_observations_rows_are_exactly_two_cells_and_filled():
    wide = _edit("| packet file: incident timeline |", "| packet file: incident timeline | extra |")
    assert _says(wide, "'- Observations:' row 1 must be exactly two cells")
    header = _edit("| observation | source |", "| observation | source | note |")
    assert _says(header, "header must be exactly 'observation | source'")
    blank = _edit("| packet file: incident timeline |", "| <file or source it comes from> |")
    assert _says(blank, "still unfilled")
    assert cr.check(_edit("| packet file: incident timeline |", "| <source> |"), final=True) == []


@pytest.mark.parametrize(
    "line",
    [
        "- Posterior odds: 0",
        "- Prior odds: 1 — provenance: user-elicited",
        "- Crossover: none within swept class",
        "- Independence: single item",
    ],
)
def test_resolved_rejects_an_odds_only_label_anywhere(line):
    bad = _edit("- VoI question: none\n", f"- VoI question: none\n{line}\n")
    label = line[2:].split(":", 1)[0]
    assert _says(bad, f"found '- {label}:'")
    prose = _edit(
        "- VoI question: none\n", "- VoI question: none\n\nNo posterior odds were computed.\n"
    )
    assert cr.check(prose, final=True) == []


@pytest.mark.parametrize(
    ("line", "label"),
    [
        ("- **Prior odds:** 0", "Prior odds"),
        ("- **Posterior odds**: 0", "Posterior odds"),
        ("- _Crossover:_ none within swept class", "Crossover"),
        ("- __Loss ratio:__ 2", "Loss ratio"),
    ],
)
def test_resolved_rejects_an_emphasized_odds_only_label(line, label):
    bad = _edit("- VoI question: none\n", f"- VoI question: none\n{line}\n")
    assert _says(bad, f"found '- {label}:'")


def test_unfilled_difference_defers_the_recommendation_coupling_by_default():
    draft = _edit(
        "- Surviving-state loss difference: 3 — provenance: user-elicited",
        "- Surviving-state loss difference: <signed number or range> — provenance: <class>",
    )
    assert not any("Recommended action" in f for f in cr.check(draft))
    assert _says(draft, "still unfilled")


def test_odds_only_field_in_template_state_waits_for_final():
    leftover = _edit(
        "- Deadline or forcing event: noon today\n",
        "- Deadline or forcing event: noon today\n- Loss ratio: <multiple> — provenance: <class>\n",
    )
    assert not any("odds-only" in f for f in cr.check(leftover))
    assert _says(leftover, "found '- Loss ratio:'")
    filled = _edit(
        "- Deadline or forcing event: noon today\n",
        "- Deadline or forcing event: noon today\n- Loss ratio: 3 — provenance: user-elicited\n",
    )
    assert _says(filled, "found '- Loss ratio:'", final=False)


def test_ordinary_records_keep_their_verdict_line_tolerance():
    second = GOOD_DECISION.replace(
        "- VoI question: none\n", "- VoI question: none\n- Verdict: robust\n"
    )
    assert cr.check(second, final=True) == []


@pytest.mark.parametrize(
    "line",
    [
        "- **Verdict:** resolved",
        "- Verdict: `resolved`",
        "- Verdict: **resolved**",
        "- Verdict: resolved (structural)",
    ],
)
def test_a_resolved_verdict_line_is_exactly_the_bare_token(line):
    assert _says(_edit("- Verdict: resolved", line), "must read exactly '- Verdict: resolved'")


def test_a_second_verdict_line_beside_resolved_fails():
    bad = _edit("- VoI question: none\n", "- VoI question: none\n- Verdict: robust\n")
    assert _says(bad, "exactly one '- Verdict:' line")


def test_resolved_sections_keep_the_skeleton_order():
    late = RESOLVED_DECISION.replace(_RESOLUTION, "") + "\n" + _RESOLUTION
    assert _says(late, "sections must appear in the order")


def _skeleton_labels(block: str) -> dict[str, list[str]]:
    """Each `## Section` of a template block mapped to its top-level `- Label:` bullets."""
    out: dict[str, list[str]] = {}
    current = None
    for line in block.splitlines():
        if line.startswith("## "):
            current = line.rstrip()
            out[current] = []
        elif current and (m := re.match(r"^- ([^<:\n]+):", line)):
            out[current].append(m.group(1))
    return out


def test_each_decision_skeleton_matches_its_own_required_set():
    """Per skeleton, per section: the template's labels equal the validator's
    required slots plus that skeleton's nested-table labels, so dropping a
    label from one skeleton fails even when another skeleton still has it."""
    text = TEMPLATE_FILES[-1].read_text(encoding="utf-8")
    blocks = [
        b for b in re.findall(r"```markdown\n(.*?)```", text, re.S) if cr.detect(b) == "decision"
    ]
    assert len(blocks) == 2  # noqa: PLR2004 -- ordinary and resolved
    for block in blocks:
        resolved = "## Resolution" in block
        required = cr.RESOLVED_SLOTS if resolved else cr.REQUIRED_SLOTS["decision"]
        nested = cr.RESOLVED_NESTED_TABLES if resolved else cr.DECISION_NESTED_TABLES
        expected = {h: set(labels) for h, labels in required.items()}
        for heading, label in nested:
            expected[heading].add(label)
        got = {h: set(labels) for h, labels in _skeleton_labels(block).items()}
        assert got == expected, (resolved, got, expected)


def test_resolved_blank_observation_cell_fails_only_in_final_mode():
    row = (
        "  | the orders partition on db-03 was lost overnight | packet file: incident timeline |\n"
    )
    blank = RESOLVED_DECISION.replace(row, row + "  |  | packet file: incident timeline |\n")
    assert _says(blank, "row 2 cell states nothing"), cr.check(blank, final=True)
    assert not any("states nothing" in f for f in cr.check(blank, final=False))


def test_resolved_blank_observation_row_waits_for_final_mode():
    row = (
        "  | the orders partition on db-03 was lost overnight | packet file: incident timeline |\n"
    )
    blank = RESOLVED_DECISION.replace(row, row + "  | | |\n")
    assert not any("states nothing" in f for f in cr.check(blank, final=False))
    colon = RESOLVED_DECISION.replace(row, row + "  | : | packet file: incident timeline |\n")
    assert not any("states nothing" in f for f in cr.check(colon, final=True))


# Issue #140: a causal claim's identification slots agree. The dev checker
# enforced this; the shipped validator did not, so arms that ran it on their
# own records shipped `causal` with basis NONE, or a basis with conditions
# `none` (tests/runs/2026-12-01-observations-loss*.md).


def test_causal_claim_with_none_basis_is_caught():
    bad = RESOLVED_DECISION.replace(
        "- Identification basis: structural exclusion — see Resolution",
        "- Identification basis: NONE",
    )
    assert any("Identification basis" in f for f in cr.check(bad))


def test_causal_basis_with_none_conditions_is_caught():
    bad = re.sub(
        r"- Identification conditions: .*", "- Identification conditions: none", RESOLVED_DECISION
    )
    assert any("Identification conditions" in f for f in cr.check(bad))


def test_causal_coupling_known_positives_pass():
    assert cr.check(RESOLVED_DECISION) == []
    assert cr.check(GOOD_DECISION) == []  # descriptive, NONE, none


def test_causal_coupling_waits_for_unfilled_slots_outside_final():
    draft = RESOLVED_DECISION.replace(
        "- Identification basis: structural exclusion — see Resolution",
        "- Identification basis: <design or review licensing the causal conclusion>",
    )
    assert not any("Identification basis" in f for f in cr.check(draft))


@pytest.mark.parametrize(
    "basis", ["NONE — no licensing review", "none (not reviewed)", "`NONE`; see Handoff"]
)
def test_annotated_none_basis_is_caught(basis):
    bad = RESOLVED_DECISION.replace(
        "- Identification basis: structural exclusion — see Resolution",
        f"- Identification basis: {basis}",
    )
    assert any("Identification basis" in f for f in cr.check(bad))


@pytest.mark.parametrize("conditions", ["none — not stated", "None (see Resolution)", "none; n/a"])
def test_annotated_none_conditions_are_caught(conditions):
    bad = re.sub(
        r"- Identification conditions: .*",
        f"- Identification conditions: {conditions}",
        RESOLVED_DECISION,
    )
    assert any("Identification conditions" in f for f in cr.check(bad))


def test_conditions_that_only_start_with_none_pass():
    ok = re.sub(
        r"- Identification conditions: .*",
        "- Identification conditions: none of the partition's files was replicated; the accounting is complete",
        RESOLVED_DECISION,
    )
    assert not any("Identification conditions" in f for f in cr.check(ok))


def _indent_table(text: str, section: str) -> str:
    """`text` with every line of the first table under `## section` indented
    one space, and no bullet above it."""
    lines = text.split("\n")
    start = lines.index(f"## {section}")
    first = next(i for i in range(start, len(lines)) if lines[i].lstrip().startswith("|"))
    i = first
    while i < len(lines) and lines[i].lstrip().startswith("|"):
        lines[i] = " " + lines[i]
        i += 1
    return "\n".join(lines)


@pytest.mark.parametrize(("section", "column"), LEDGER_COLUMN_CASES)
def test_a_space_indented_table_without_a_bullet_is_still_measured(section, column):
    # Nesting comes from a containing list item, not from the header's first
    # character.
    rec = _indent_table(_drop_column(GOOD_LEDGER, section, column), section)
    width = len(LEDGER_TEMPLATE_COLUMNS[section])
    assert f"{section}: table has {width - 1} columns, the template's has {width}" in cr.check(rec)


def test_a_space_indented_tests_table_still_gets_the_fill_checks():
    rec = _indent_table(GOOD_LEDGER, "Tests").replace(
        "| CONSISTENT | S1 rows 1-9 |", "| CONSISTENT |  |"
    )
    assert "## Tests row 1: 'evidence' cell still unfilled: ''" in cr.check(rec, final=True)


def test_a_space_indented_orientation_table_is_still_measured():
    rec = _indent_table(
        _drop_column(PROFILE_LOG, "Orientation record", "Acquired"), "Orientation record"
    )
    assert "Orientation record: table has 3 columns, the template's has 4" in cr.check(rec)


def test_a_counts_table_before_the_summary_does_not_displace_it():
    counts = "- Counts:\n\n  | n |\n  | --- |\n  | 2 |\n"
    rec = GOOD_LEDGER.replace("- Per-hypothesis summary:", counts + "- Per-hypothesis summary:")
    assert rec != GOOD_LEDGER
    assert cr.check(rec) == []
    assert cr.check(rec, final=True) == []
    blank = rec.replace("| UNRESOLVED | not tested |", "| UNRESOLVED |  |")
    assert blank != rec
    findings = cr.check(blank, final=True)
    assert "## Conclusion row 2: 'basis' cell still unfilled: ''" in findings
    assert not any("Conclusion: table has" in f for f in findings)
    narrow = rec.replace("  | H2 | data-artifact | UNRESOLVED | not tested |", "  | H2 |")
    assert "## Conclusion row 2: has 1 cells, header has 4" in cr.check(narrow)


# External review, 2026-12-25: the VoI branch checked each slot's own closed
# set and no pairing between them, so a record recommending a purchase from an
# upper bound alone validated clean.
def _voi(slots: str, verdict: str) -> str:
    return "# VoI Record: probe\n\n## VoI\n\n" + slots + f"- Verdict: {verdict}\n"


def _voi_findings(record: str, *, final: bool = True) -> list[str]:
    return [f for f in cr.check(record, final=final) if f.startswith("## VoI:")]


def test_the_review_voi_record_is_caught():
    record = _voi(
        VOI_BOUND_SLOTS.replace("no test characteristics supplied", "max loss"), "worth-it"
    )
    for final in (False, True):
        findings = _voi_findings(record, final=final)
        assert len(findings) == 1, findings
        assert "'upper-bound' pairs only with" in findings[0]


@pytest.mark.parametrize(
    ("slots", "verdict"),
    [
        (VOI_SLOTS, "worth-it"),
        (VOI_SLOTS, "not-worth-it"),
        (VOI_SLOTS, "sensitive: crossover at 1.2"),
        (
            VOI_SLOTS.replace("- Cost: 1.0 incident-equivalents", "- Cost: none stated"),
            "break-even-only",
        ),
        (VOI_BOUND_SLOTS, "upper-bound-only"),
        (
            VOI_BOUND_SLOTS.replace(
                "- Upper bound: 50 incident-equivalents", "- Upper bound: unavailable"
            ),
            "upper-bound-only",
        ),
        (
            VOI_BOUND_SLOTS.replace("- Cost: none stated", "- Cost: 80 incident-equivalents"),
            "not-worth-it",
        ),
    ],
)
def test_legal_voi_pairings_pass(slots, verdict):
    assert cr.check(_voi(slots, verdict), final=True) == []


@pytest.mark.parametrize(
    ("slots", "verdict", "needle"),
    [
        (VOI_BOUND_SLOTS, "sensitive", "'upper-bound' pairs only with"),
        (VOI_BOUND_SLOTS, "break-even-only", "'upper-bound' pairs only with"),
        (VOI_SLOTS, "upper-bound-only", "does not pair with verdict 'upper-bound-only'"),
        (
            VOI_SLOTS.replace("- Signal model: a 2-week holdout", "- Signal model: unavailable"),
            "worth-it",
            "Signal model 'unavailable' pairs only with",
        ),
        (
            VOI_SLOTS.replace(
                "- Upper bound: not applicable", "- Upper bound: 1.5 incident-equivalents"
            ),
            "worth-it",
            "slot reads 'not applicable'",
        ),
        (
            VOI_BOUND_SLOTS.replace(
                "- Upper bound: 50 incident-equivalents", "- Upper bound: not applicable"
            ),
            "upper-bound-only",
            "belongs to Value basis 'signal-model'",
        ),
        (
            VOI_BOUND_SLOTS.replace(
                "- Upper bound: 50 incident-equivalents", "- Upper bound: unavailable"
            ).replace("- Cost: none stated", "- Cost: 80 incident-equivalents"),
            "not-worth-it",
            "needs a finite Upper bound",
        ),
        (VOI_BOUND_SLOTS, "not-worth-it", "needs a stated full Cost"),
        (
            VOI_SLOTS.replace("- Cost: 1.0 incident-equivalents", "- Cost: none stated"),
            "worth-it",
            "pairs only with verdict 'break-even-only'",
        ),
        (VOI_SLOTS, "break-even-only", "is for an unstated full cost"),
    ],
)
def test_each_voi_pairing_is_caught_alone(slots, verdict, needle):
    findings = _voi_findings(_voi(slots, verdict))
    assert len(findings) == 1, findings
    assert needle in findings[0]
    assert "SKILL.md § The VoI Route" in findings[0]


def test_voi_pairing_reads_emphasis_and_annotations():
    record = _voi(
        VOI_BOUND_SLOTS.replace(
            "- Value basis: upper-bound", "- **Value basis:** upper-bound — no model"
        ),
        "worth-it — at this price",
    ).replace("- Verdict:", "- **Verdict**:")
    assert len(_voi_findings(record)) == 1


def test_voi_pairing_waits_for_both_slots():
    """The hook runs on every write: a pairing whose other slot is still the
    template's placeholder, or `pending`, is not judged yet."""
    for unfilled in ("<value>", "pending", "pending: awaiting the vendor quote"):
        record = _voi(
            VOI_BOUND_SLOTS.replace("- Value basis: upper-bound", f"- Value basis: {unfilled}"),
            "worth-it",
        )
        assert _voi_findings(record, final=False) == []
        record = _voi(VOI_BOUND_SLOTS, unfilled)
        assert _voi_findings(record, final=False) == []


def test_voi_pairing_is_judged_beside_an_unrelated_pending_slot():
    record = _voi(
        VOI_BOUND_SLOTS.replace("- Pending decision: ship vs wait", "- Pending decision: pending"),
        "worth-it",
    )
    assert len(_voi_findings(record, final=False)) == 1


def test_voi_pairing_leaves_prose_and_annotated_sentinels_alone():
    """Only an exact sentinel or a number is read: a cost stated in prose is
    not shown to be the full cost, and an annotated sentinel is the dev
    checker's to judge."""
    prose_cost = VOI_SLOTS.replace(
        "- Cost: 1.0 incident-equivalents", "- Cost: the vendor's fee, delay unknown"
    )
    assert _voi_findings(_voi(prose_cost, "break-even-only")) == []
    annotated = VOI_SLOTS.replace(
        "- Signal model: a 2-week holdout", "- Signal model: unavailable for weekends; else 0.9/0.8"
    )
    assert _voi_findings(_voi(annotated, "worth-it")) == []
    mentions = VOI_SLOTS.replace(
        "- Signal model: a 2-week holdout",
        "- Signal model: sensitivity 0.9, specificity 0.8 — provenance: externally-sourced; "
        "a sensitivity-only sweep is in Value calculation",
    )
    assert _voi_findings(_voi(mentions, "worth-it")) == []


def test_multiline_voi_slots_are_paired():
    record = (
        "# VoI Record: x\n\n## VoI\n\n- Route: voi\n- Pending decision: ship vs wait\n"
        "- Signal model:\n  unavailable\n- Value basis: signal-model\n"
        "- Value calculation: 0.4 x 3 = 1.2\n- Upper bound: not applicable\n"
        "- Cost: 1.0 incident-equivalents\n- Verdict: worth-it\n"
    )
    assert len(_voi_findings(record)) == 1


# Same review: an exploration log's Leads table took any Class and Disposition.
EXPLORE_LOG = """\
# Exploration: what does orders.csv suggest

## Frame

- Goal: leads worth confirming
- Scope: orders.csv, one row = one order
- Effort budget: 20 queries
- Stop rule: stop at budget
- Confirmation reservation: June rows untouched

## Orientation record

| id | Origin (file, query, system) | Acquired | Notes |
| --- | --- | --- | --- |
| S1 | orders.csv | 2026-08-08 | 41,213 rows |

- Schema and grain: one row = one order
- Quality: no duplicates
- Coverage: matches the dashboard
- Absence semantics: S1 UNKNOWN, no export contract checked
- Instrument caveats: amounts are pre-refund
"""
LEADS = """
## Leads

| id | Statement (associational) | Class | Evidence | Search context | Alternatives noted | Cheapest confirming test | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | NA orders rose while EU stayed flat | {cls} | L2 | 3 looks | seasonality | June holdout | {disposition} |
"""


def _explore(cls: str, disposition: str) -> str:
    return EXPLORE_LOG + LEADS.format(cls=cls, disposition=disposition)


def test_explore_log_without_looks_or_leads_passes():
    """Zero looks and zero leads is a complete exploration (a budget spent in
    Orient, a search that surfaced nothing), so neither section is required."""
    assert cr.detect(EXPLORE_LOG) == "exploration"
    assert cr.check(EXPLORE_LOG, final=True) == []


@pytest.mark.parametrize(
    ("cls", "disposition"),
    [
        ("pattern", "reported"),
        ("`data-quality`", "**handed-off**"),
        ("descriptive", "handed-off (hypothesis-driven-analysis)"),
        ("pattern", "dropped — duplicate of D1"),
        ("data-quality / descriptive", "reported"),
        ("...", "<disposition>"),
        ("", "pending"),
    ],
)
def test_lead_vocabulary_accepts(cls, disposition):
    assert cr.check(_explore(cls, disposition), final=True) == []


@pytest.mark.parametrize(
    ("cls", "disposition", "needle"),
    [
        ("proven-fact", "reported", "class 'proven-fact'"),
        ("pattern", "certified", "disposition 'certified'"),
        ("finding", "reported", "class 'finding'"),
        ("pattern / root cause", "reported", "class 'pattern / root cause'"),
        ("patterned", "reported", "class 'patterned'"),
    ],
)
def test_lead_vocabulary_rejects(cls, disposition, needle):
    for final in (False, True):
        findings = cr.check(_explore(cls, disposition), final=final)
        assert len(findings) == 1, findings
        assert needle in findings[0]
        assert "Leads row 1" in findings[0]


def test_lead_vocabulary_sets_match_the_skill():
    skill = (REPO / "skills/exploratory-data-analysis/SKILL.md").read_text(encoding="utf-8")
    assert "its class (`pattern`, `data-quality`, or `descriptive`)" in skill
    assert "a disposition (`reported`, `handed-off`, or `dropped`)" in skill
    assert {"pattern", "data-quality", "descriptive"} == cr.LEAD_CLASSES
    assert {"reported", "handed-off", "dropped"} == cr.LEAD_DISPOSITIONS


def test_sensitivity_only_named_in_a_source_cell_is_not_an_assignment():
    """Numeric Policy bars a sensitivity-only number as an update; a source
    cell that says where a swept prior went assigns no number that class."""
    cell = "| T1 consistent | 2 | estimated-from-data-in-hand |"
    assert cell in GOOD_DECISION
    row_start = GOOD_DECISION.index(cell)
    row_end = GOOD_DECISION.index("\n", row_start)
    noted = (
        GOOD_DECISION[:row_end].rstrip("|").rstrip()
        + "; the sensitivity-only prior class is swept in Robustness |"
        + GOOD_DECISION[row_end:]
    )
    assert noted != GOOD_DECISION
    assert not any("sensitivity-only" in f for f in cr.check(noted, final=True))


# Codex review of this change, 2026-12-25: three ways the new checks misread.
@pytest.mark.parametrize("unfilled", ["\u2026", "...", "TBD \u2026", "`...`"])
def test_voi_pairing_skips_every_ellipsis_spelling(unfilled):
    slots = VOI_SLOTS.replace("- Upper bound: not applicable", f"- Upper bound: {unfilled}")
    assert _voi_findings(_voi(slots, "worth-it"), final=False) == []


def test_voi_pairing_does_not_read_a_nested_bullet_as_the_value():
    record = (
        "# VoI Record: x\n\n## VoI\n\n- Route: voi\n- Pending decision: ship vs wait\n"
        "- Signal model: a 2-week holdout\n- Value basis: signal-model\n"
        "- Value calculation: 0.4 x 3 = 1.2\n- Upper bound:\n"
        "  - Cost: 1.0 incident-equivalents\n- Verdict: worth-it\n"
    )
    assert _voi_findings(record, final=False) == []


def test_sensitivity_only_marker_quoted_in_a_source_cell_is_not_an_assignment():
    cell = "| T1 consistent | 2 | estimated-from-data-in-hand | ledger T1; checkout p95; US |"
    assert cell in GOOD_DECISION
    quoted = GOOD_DECISION.replace(
        cell,
        cell[:-2] + "; contrast with the Robustness label `provenance: sensitivity-only` |",
    )
    assert not any("sensitivity-only" in f for f in cr.check(quoted, final=True))


def test_lead_vocabulary_is_read_past_a_supplemental_table():
    summary = "\n## Leads\n\n| family | looks |\n| --- | --- |\n| time | 2 |\n"
    leads = LEADS.format(cls="root cause", disposition="certified").replace("\n## Leads\n", "")
    findings = cr.check(EXPLORE_LOG + summary + leads, final=True)
    assert len(findings) == 2, findings  # noqa: PLR2004 -- one per column


# Issue #192: the vocabulary check finds its cells by header, so a Leads table
# whose Class or Disposition header was renamed or cut skipped it silently.
def _leads_findings(record: str) -> list[str]:
    return [f for f in cr.check(record, final=True) if f.startswith("Leads")]


@pytest.mark.parametrize(
    ("old", "new", "missing"),
    [
        ("| Class |", "| Type |", ["class"]),
        ("| Disposition |", "| Status |", ["disposition"]),
        ("| Class |", "|", ["class"]),
    ],
)
def test_leads_table_with_rows_and_a_lost_column_is_reported(old, new, missing):
    record = _explore("banana", "shelved").replace(old, new)
    lost = [f for f in _leads_findings(record) if "table with no" in f]
    assert len(lost) == len(missing), lost
    for column, finding in zip(missing, lost, strict=True):
        assert repr(column) in finding


def test_leads_table_with_both_headers_renamed_reports_both():
    record = (
        _explore("banana", "shelved")
        .replace("| Class |", "| Kind |")
        .replace("| Disposition |", "| Status |")
    )
    lost = [f for f in _leads_findings(record) if "table with no" in f]
    assert len(lost) == 2, lost  # noqa: PLR2004 -- one per column


def test_lost_column_is_reported_beside_a_supplemental_table():
    summary = "\n## Leads\n\n| family | looks |\n| --- | --- |\n| time | 2 |\n"
    leads = (
        LEADS.format(cls="banana", disposition="reported")
        .replace("\n## Leads\n", "")
        .replace("| Class |", "| Type |")
    )
    lost = _leads_findings(EXPLORE_LOG + summary + leads)
    assert len(lost) == 1, lost
    assert "'class'" in lost[0]


@pytest.mark.parametrize(
    "leads",
    [
        "",  # no Leads section
        "\n## Leads\n\n(none)\n",  # a section with no table
        # the template's header with no lead under it, headers reshaped or not
        "\n## Leads\n\n| id | Statement | Kind | Status |\n| --- | --- | --- | --- |\n",
    ],
)
def test_leads_without_a_row_owe_no_column(leads):
    assert _leads_findings(EXPLORE_LOG + leads) == []


def test_intact_leads_table_reports_no_lost_column():
    assert _leads_findings(_explore("pattern", "reported")) == []
    supplemental_first = "\n## Leads\n\n| family | looks |\n| --- | --- |\n| time | 2 |\n"
    leads = LEADS.format(cls="pattern", disposition="reported").replace("\n## Leads\n", "")
    assert _leads_findings(EXPLORE_LOG + supplemental_first + leads) == []


# PR #193 review: a table that carries the headers and checks no lead stood in
# for the leads table, and a leads table written without outer pipes, which
# the validator does not read, was reported as having lost its columns.
RENAMED = (
    _explore("banana", "shelved")
    .replace("| Class |", "| Kind |")
    .replace("| Disposition |", "| Status |")
)
LEADS_HEADER = LEADS.splitlines()[3] + "\n" + LEADS.splitlines()[4] + "\n"


@pytest.mark.parametrize(
    "decoy",
    [
        "\n" + LEADS_HEADER,  # the headers over no row
        "\n| Class | Disposition | n |\n| --- | --- | --- |\n| pattern | reported | 1 |\n",
    ],
)
@pytest.mark.parametrize("final", [False, True])
def test_a_second_table_does_not_stand_in_for_the_leads_table(decoy, final):
    lost = [f for f in cr.check(RENAMED + decoy, final=final) if "no 'class'" in f]
    assert len(lost) == 1, lost
    lost = [f for f in cr.check(RENAMED + decoy, final=final) if "no 'disposition'" in f]
    assert len(lost) == 1, lost


def test_leads_template_width_matches_the_shipped_template():
    headers = _template_headers(TEMPLATE_FILES[1].read_text(), "Leads")
    assert len(headers) == TEMPLATE_COPIES
    assert all(len(h) == cr.LEADS_TEMPLATE_WIDTH for h in headers)
    assert LEADS_HEADER.splitlines()[0].count("|") - 1 == cr.LEADS_TEMPLATE_WIDTH


def _without_outer_pipes(table: str) -> str:
    return "\n".join(line.strip().strip("|").strip() for line in table.splitlines()) + "\n"


@pytest.mark.parametrize("final", [False, True])
def test_a_leads_table_without_outer_pipes_is_not_reported_as_lost(final):
    """The validator reads no table written without outer pipes, so it cannot
    say such a table lost a column: a supplemental table beside it would
    otherwise make correct work fail."""
    table = LEADS.format(cls="pattern", disposition="reported").replace("\n## Leads\n", "")
    supplemental = "\n| family | looks |\n| --- | --- |\n| time | 2 |\n"
    record = EXPLORE_LOG + "\n## Leads\n" + _without_outer_pipes(table) + supplemental
    assert [f for f in cr.check(record, final=final) if f.startswith("Leads")] == []


# PR #189 review: the narrowed sensitivity-only check read a slot's opening
# line and the section's first table only, so an assignment that was wrapped,
# emphasized, or tabled below a supplemental table passed where the substring
# test it replaced had caught it.
SENSITIVITY_FINDING = "sensitivity-only provenance may not appear here"


@pytest.mark.parametrize(
    "slot",
    [
        "- Prior odds:\n  1:1 — provenance: sensitivity-only",
        "- Prior odds:\n1:1 — provenance: sensitivity-only",
        "- Prior odds: 1:1 — **provenance:** sensitivity-only",
        "- Prior odds: 1:1 — provenance: **sensitivity-only**",
        "- Prior odds: 1:1 — _provenance:_ `sensitivity-only`",
    ],
)
def test_sensitivity_only_assignment_is_caught_however_the_slot_is_written(slot):
    bad = GOOD_DECISION.replace("- Prior odds: 1:1 — provenance: user-elicited", slot)
    assert bad != GOOD_DECISION
    for final in (False, True):
        assert any(SENSITIVITY_FINDING in f for f in cr.check(bad, final=final))


@pytest.mark.parametrize(
    "cell", ["**sensitivity-only** (swept)", "`sensitivity-only` — swept", "*sensitivity-only*"]
)
def test_sensitivity_only_provenance_cell_is_caught_through_emphasis(cell):
    bad = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand |", f"| T1 consistent | 2 | {cell} |"
    )
    assert bad != GOOD_DECISION
    assert any(SENSITIVITY_FINDING in f for f in cr.check(bad, final=True))


def test_sensitivity_only_cell_below_a_supplemental_table_is_caught():
    bad = GOOD_DECISION.replace(
        "| T1 consistent | 2 | estimated-from-data-in-hand |",
        "| T1 consistent | 2 | sensitivity-only |",
    ).replace(
        "- Prior odds: 1:1",
        "| batch | rows |\n| --- | --- |\n| b1 | 10 |\n\n- Prior odds: 1:1",
    )
    assert "| batch | rows |" in bad
    assert any(SENSITIVITY_FINDING in f for f in cr.check(bad, final=True))


def test_wrapped_provenance_mention_is_held_to_the_closed_set():
    bad = GOOD_DECISION.replace(
        "- Prior odds: 1:1 — provenance: user-elicited",
        "- Prior odds:\n  1:1 — provenance: **made-up**",
    )
    assert any("provenance 'made-up' is not in the closed set" in f for f in cr.check(bad))


@pytest.mark.parametrize(
    ("cls", "disposition"),
    [
        ("pattern", "**handed-off** (hypothesis-driven-analysis)"),
        ("pattern", "`handed-off` (hypothesis-driven-analysis)"),
        ("**pattern** — strong", "reported"),
        ("_data-quality_ / `descriptive`", "__dropped__; out of scope"),
    ],
)
def test_lead_vocabulary_reads_through_emphasis_beside_an_annotation(cls, disposition):
    assert cr.check(_explore(cls, disposition), final=True) == []


def test_lead_vocabulary_still_rejects_an_emphasized_value_outside_the_set():
    findings = cr.check(_explore("pattern", "**certified** (by me)"), final=True)
    assert any("Leads row 1: disposition" in f for f in findings), findings


@pytest.mark.parametrize("cost", ["None stated", "none stated.", "**None stated.**"])
def test_voi_cost_sentinel_is_read_through_case_and_a_terminal_period(cost):
    slots = VOI_SLOTS.replace("Cost: 1.0 incident-equivalents", f"Cost: {cost}")
    assert slots != VOI_SLOTS
    assert any("Cost 'none stated'" in f for f in _voi_findings(_voi(slots, "worth-it")))
    assert _voi_findings(_voi(slots, "break-even-only")) == []


def test_voi_signal_and_bound_sentinels_are_read_through_case_and_a_period():
    unavailable = VOI_SLOTS.replace("Signal model: a 2-week holdout", "Signal model: Unavailable.")
    assert any(
        "Signal model 'unavailable'" in f for f in _voi_findings(_voi(unavailable, "worth-it"))
    )
    capital = VOI_SLOTS.replace("Upper bound: not applicable", "Upper bound: Not applicable.")
    assert _voi_findings(_voi(capital, "worth-it")) == []
    no_bound = VOI_BOUND_SLOTS.replace(
        "Upper bound: 50 incident-equivalents", "Upper bound: Unavailable"
    ).replace("Cost: none stated", "Cost: 2 incident-equivalents")
    assert any("needs a finite" in f for f in _voi_findings(_voi(no_bound, "not-worth-it")))
