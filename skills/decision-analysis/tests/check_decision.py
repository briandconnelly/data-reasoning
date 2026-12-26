#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check a decision record's schema-scope contract, failing closed.

SCOPE: this is a machine encoding of the record's *shape and arithmetic*, not
its content. It verifies: no duplicate sections and no duplicated
route-required slot label within a section; every route-required section
and slot present and non-empty; Route/Verdict/provenance/Claim-class values
drawn from their closed sets; sensitivity-only provenance absent from the
Evidence and update block; a causal Claim class carrying a non-NONE
Identification basis and, when so, non-`none` Identification conditions; the
binary/two-action v1 scope (two ' vs '-separated actions, exactly two
consequence action rows and two state columns on every row -- records
outside it are rejected, not approximated); exactly one provenance mention
on each governed numeric slot (Loss ratio, Decision threshold, Prior odds,
Prior class swept, Loss range swept), and one or more on the voi Signal
model, with a licensed sentinel accepted only bare -- never annotated; a
sourced evidence row
(externally-sourced or estimated-from-data-in-hand) carrying a non-empty
source cell in an exactly-four-cell row; loss numbers parsing as positive
numbers or ranges and carrying belief-grade provenance under a robust
verdict, each field checked independently; a Recommended action naming one
of the two framed actions under `robust`/`dominated` and reading exactly
`returned to owner` under a sensitive verdict; a `dominated` verdict's four
belief slots reading exactly `none needed`, with no trailing annotation; the
voi signal-model/value-basis/verdict coupling and the quantity grammar for
Cost and Upper bound; and
(arithmetic gates) recomputation of the posterior-odds interval and, when a
numeric decision threshold is recorded or supplied by the stated loss ratio,
the ordered verdict rule -- the prior, loss, and likelihood-ratio flips and
the exact tie (see _check_ordered_rule), the crossover interval the
verdict's axis names, and the direction of a robust recommendation against
the Favored if true slot. Decision-boundary comparisons are exact (decimal
values are read as exact fractions, and a range is a point only when its
endpoints are equal); rounding tolerance applies only where a stated number
(posterior odds, a crossover) is compared with a computed one. Required
numeric fields that do not parse, or violate their domain (ordered ranges,
odds, LRs, and thresholds strictly positive), are gate failures -- never
skipped checks.

A `resolved` record (decisions/008) is dispatched before any of that: it
carries no odds-only field, and the checker reads its Resolution section --
the closed state tokens, the observations and losses tables, the
surviving-state loss difference inside the losses' endpoint interval, and
the recommendation that difference's sign gives (see _check_resolved). Every
record is read as visible Markdown: fenced code and HTML comments are blanked
first.

Explicitly NOT this checker's claim: whether the record preceded reasoning
(a transcript-level fact this file never sees), whether a likelihood ratio is
calibrated or its named source real, whether the state model is exhaustive,
whether the swept prior class or loss range is honest, whether a `dominated`
verdict's statewise-domination claim holds (structural presence only),
whether the voi Value calculation's prose arithmetic and bound derivation are
correct (voi numerics are not recomputed in v1), whether the route was the right one, or whether
any prose entry is semantically adequate. Passing this checker is
consistency, not validity.

The closed-set vocabulary and its semantics are governed by ../SKILL.md
(§ Routing, § Numeric Policy, § The Decide Route, § The VoI Route); this
checker enforces, it does not restate.

Exit codes:
  0  no gate failures
  1  one or more gate failures
  2  UNVERIFIABLE: the record file could not be read
"""

from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decision_arithmetic import (
    DecideInputs,
    DecideResult,
    Interval,
    decide,
    merge,
    orient,
    preferred_action,
    reciprocal,
)
from decision_arithmetic import is_point as _is_point
from decision_arithmetic import meets as _meets

__all__ = [
    "orient",
    "preferred_action",
]  # re-exported: the arithmetic's home is decision_arithmetic.py

ROUTES = frozenset({"decide", "voi"})
DECIDE_VERDICTS = frozenset(
    {
        "robust",
        "prior-sensitive",
        "loss-sensitive",
        "evidence-sensitive",
        "dominated",
        "indifferent",
        "resolved",
    }
)
VOI_VERDICTS = frozenset(
    {"worth-it", "not-worth-it", "sensitive", "break-even-only", "upper-bound-only"}
)
VOI_BASES = frozenset({"signal-model", "upper-bound"})
PROVENANCE = frozenset(
    {"user-elicited", "externally-sourced", "estimated-from-data-in-hand", "sensitivity-only"}
)
BELIEF_LOSS_PROVENANCE = frozenset({"user-elicited", "externally-sourced"})
# The no-supported-prior form (SKILL.md § Numeric Policy; spellings in the
# template's § Slot notes): Prior odds and Posterior odds carry NO_PRIOR
# together, and an unquantified evidence item carries NO_LR in both its LR
# and provenance cells with the reason in its source cell.
NO_PRIOR = "none supported — see Robustness"
NO_LR = "none supported"
# Authority: hypothesis-driven-analysis's ledger claim classes (its § Plan);
# SKILL.md § The Decide Route points at that authority by reference.
CLAIM_CLASSES = frozenset({"causal", "descriptive", "data-artifact"})

# Every top-level template bullet, by section; Task 5's parity test asserts
# set equality between these labels and the template's bullets.
DECIDE_LABELS: dict[str, tuple[str, ...]] = {
    "Decision frame": (
        "Route:",
        "Actions:",
        "Decision owner:",
        "Reversibility:",
        "Deadline or forcing event:",
        "Consequences:",
        "Favored if true:",
        "Loss ratio:",
        "Decision threshold (posterior odds):",
    ),
    "Decision-state model": (
        "Proposition:",
        "Residual reading:",
        "Claim class:",
        "Identification basis:",
        "Identification conditions:",
        "Ledger mapping:",
    ),
    "Evidence and update": ("Prior odds:", "Evidence:", "Independence:", "Posterior odds:"),
    "Robustness": ("Prior class swept:", "Loss range swept:", "Crossover:"),
    "Verdict": ("Verdict:", "Recommended action:", "Conditions:"),
    "Handoff": ("Open factual disputes:", "Identification gaps:", "VoI question:"),
}
# A resolved record's own set (decisions/008; SKILL.md § The Decide Route):
# no odds-only field, and a Resolution section whose labels come in this order.
RESOLVED_LABELS: dict[str, tuple[str, ...]] = {
    "Decision frame": DECIDE_LABELS["Decision frame"][:6],
    "Decision-state model": DECIDE_LABELS["Decision-state model"],
    "Resolution": (
        "Excluded state:",
        "Surviving state:",
        "Observations:",
        "Accepted evidence:",
        "Structural exclusion:",
        "Exclusion assumptions:",
        "Surviving-state possibility:",
        "Surviving-state losses:",
        "Surviving-state loss difference:",
    ),
    "Verdict": DECIDE_LABELS["Verdict"],
    "Handoff": DECIDE_LABELS["Handoff"],
}
ODDS_ONLY_SECTIONS = ("Evidence and update", "Robustness")
# Every odds-only slot label, rejected anywhere in a visible resolved record.
ODDS_ONLY_LABELS = (
    "Favored if true:",
    "Loss ratio:",
    "Decision threshold (posterior odds):",
    *DECIDE_LABELS["Evidence and update"],
    *DECIDE_LABELS["Robustness"],
)
RESOLVED_ORDER = tuple(RESOLVED_LABELS)
# A `- Verdict:` line, with or without emphasis on the label, and its value.
_VERDICT_LINE = re.compile(r"^\s*- (?:(\*\*|__|\*|_)Verdict(?::\1|\1:)|Verdict:)(.*)$")
# A slot label written with emphasis (`- **Prior odds:** 0`, `- _Crossover_: x`):
# presentation only, so the odds-only check reads it as the plain label.
_EMPHASIZED_LABEL = re.compile(r"^- (\*\*|__|\*|_)(.+?)(?::\1|\1:)")
_READS_RESOLVED = re.compile(r"^[`*_\s]*resolved(?![\w-])")
STATES = ("proposition true", "proposition false")
STRUCTURAL_BASIS = "structural exclusion — see Resolution"
RESOLVED_PROSE = (
    "Accepted evidence:",
    "Structural exclusion:",
    "Exclusion assumptions:",
    "Surviving-state possibility:",
)
# Text that fills a slot or cell without stating anything (see _contentless);
# mirrors instruments/check_record.py.
CONTENTLESS_WORDS = {"none", "n/a", "na", "tbd"}
DASHES = re.compile(r"[-\u2013\u2014]+")
TABLE_HEADINGS = ("Consequences:", "Evidence:", "Observations:", "Surviving-state losses:")
VOI_LABELS: dict[str, tuple[str, ...]] = {
    "VoI": (
        "Route:",
        "Pending decision:",
        "Signal model:",
        "Value basis:",
        "Value calculation:",
        "Upper bound:",
        "Cost:",
        "Verdict:",
    ),
}

EXIT_OK = 0
EXIT_GATE_FAILURE = 1
EXIT_UNVERIFIABLE = 2

# v1 binary/two-action scope constants (see module docstring).
_SCOPE_ACTIONS = 2
_SCOPE_ACTION_ROWS = 2
_SCOPE_TABLE_COLUMNS = 3
_EVIDENCE_ROW_CELLS = 4

_SECTION = re.compile(r"^## (.+?)\s*$", re.MULTILINE)
_PROVENANCE_MENTION = re.compile(r"provenance:\s*`?([a-z-]+)`?")
_RANGE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(?:[–-]\s*(\d+(?:\.\d+)?))?\s*$")  # noqa: RUF001
_QUANTITY = re.compile(r"^\s*(\d+(?:\.\d+)?)\s+([A-Za-z][A-Za-z0-9 _/-]*)\s*$")
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")
_SIGNED = r"-?\d+(?:\.\d+)?"
_DIFFERENCE = re.compile(rf"^({_SIGNED})(?: to ({_SIGNED}))?$")
# A template blank: angle brackets around words with a space, the template's
# own placeholder shape; a single word (`<source>`) is an HTML tag name to the
# shipped validator, so it is not one here either.
_TEMPLATE_BLANK = re.compile(r"<[A-Za-z][^<>\n=]* [^<>\n=]*>")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_REL_TOLERANCE = 0.01


def visible(text: str) -> str:
    """Blank fenced code and HTML comments, line count kept, so a section
    quoted in either is absent -- the shipped validator's reading, simplified:
    a fence closes on a run of its own character at least as long."""
    out: list[str] = []
    fence: str | None = None
    in_comment = False
    for line in text.split("\n"):
        if fence is not None:
            m = _FENCE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out.append("")
            continue
        shown = ""
        rest = line
        while rest:
            if in_comment:
                end = rest.find("-->")
                if end < 0:
                    rest = ""
                    break
                rest = rest[end + 3 :]
                in_comment = False
            else:
                start = rest.find("<!--")
                if start < 0:
                    shown += rest
                    break
                shown += rest[:start]
                rest = rest[start + 4 :]
                in_comment = True
        m = _FENCE.match(shown)
        if m and not in_comment and shown == line:
            fence = m.group(1)
            out.append("")
            continue
        out.append(shown)
    return "\n".join(out)


def parse_sections(text: str) -> tuple[dict[str, str], list[str]]:
    """Map each ``## Section`` heading to its body; also return duplicates."""
    sections: dict[str, str] = {}
    duplicates: list[str] = []
    matches = list(_SECTION.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        name = m.group(1)
        if name in sections:
            # Last body wins in the dict; the duplicate is still recorded and
            # `check()` rejects the record for it, so the overwrite here never
            # lets a duplicated section slip through unnoticed.
            duplicates.append(name)
        sections[name] = text[m.end() : end]
    return sections, duplicates


def field(section_text: str, label: str) -> str | None:
    """Return the value of ``- <label> <value>`` in a section, else None."""
    for line in section_text.splitlines():
        stripped = line.strip()
        if stripped.startswith(f"- {label}"):
            return stripped[len(f"- {label}") :].strip()
    return None


def _voi_prose(section_text: str, label: str) -> str | None:
    """Read a VoI prose slot through its continuation paragraphs.

    Stop at any following bullet or heading, including an unrecognized label,
    so a neighboring slot cannot supply missing content or provenance.
    """
    value: list[str] | None = None
    for line in section_text.splitlines():
        stripped = line.strip()
        if value is not None:
            if stripped.startswith(("- ", "#")):
                break
            value.append(line)
        elif stripped.startswith(f"- {label}"):
            value = [stripped[len(f"- {label}") :].strip()]
    return "\n".join(value).strip() if value is not None else None


def parse_range(value: str) -> tuple[float, float] | None:
    """Parse ``3`` or ``0.25-1.0`` (en dash or hyphen) into an ordered (low, high)."""
    m = _RANGE.match(value)
    if not m:
        return None
    low = float(m.group(1))
    high = float(m.group(2)) if m.group(2) else low
    if low > high:
        return None
    return (low, high)


def parse_exact(value: str) -> Interval | None:
    """`parse_range`, read exactly: each decimal becomes a Fraction, so a
    decision-boundary comparison is never decided by binary rounding."""
    m = _RANGE.match(value)
    if not m:
        return None
    low = Fraction(m.group(1))
    high = Fraction(m.group(2)) if m.group(2) else low
    if low > high:
        return None
    return (low, high)


def parse_quantity(value: str) -> tuple[float, str] | None:
    """Parse a nonnegative decimal followed by its machine-comparable unit."""
    m = _QUANTITY.match(value)
    if not m:
        return None
    return float(m.group(1)), " ".join(m.group(2).lower().split())


def _bare(value: str) -> str:
    """Strip a trailing '— provenance: ...' annotation from a slot value."""
    return value.split("—", maxsplit=1)[0].strip()


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= _REL_TOLERANCE * max(abs(a), abs(b), 1e-12)


# A cell boundary is an unescaped pipe; `\|` inside a cell (a conditional
# probability such as P(gap | real)) is content, not a column. Found by the
# 2026-09-15 remediation wave: three archived records parsed as six-cell
# evidence rows because of it (row 2 of that wave's preregistration).
_CELL_SPLIT = re.compile(r"(?<!\\)\|")


# A stated crossover is a bare number or ordered range, optionally introduced
# by one of these phrases and nothing else: "flips at prior odds 0.025",
# "prior odds 0.02-0.03", "0.025". Signs, reversed ranges, and prose around
# the number are not a crossover statement.
_CROSSOVER_PREFIX = re.compile(
    r"^(?:flips at\s+)?(?:prior odds\s+|loss ratio\s+|likelihood ratio\s+)?", re.I
)
_CROSSOVER_AXIS = re.compile(r"^(?:flips at\s+)?(prior odds|loss ratio|likelihood ratio)\b", re.I)


def _crossover_axis(text: str) -> str | None:
    """The quantity a stated crossover names -- `prior odds`, `loss ratio`,
    or `likelihood ratio` -- or None when it names none of them."""
    m = _CROSSOVER_AXIS.match(text.strip())
    return m.group(1).lower() if m else None


def _rounding_tolerances(text: str) -> tuple[float, float]:
    """Half a unit in the last decimal place of the first and of the last
    number in `text` (the stated low and high endpoints); (0, 0) when it
    carries no number."""
    places = [len(m.group(1)) if m.group(1) else 0 for m in re.finditer(r"\d+(?:\.(\d+))?", text)]
    if not places:
        return (0.0, 0.0)
    return (0.5 * 10 ** (-places[0]), 0.5 * 10 ** (-places[-1]))


def _crossover_value(text: str) -> tuple[float, float] | None:
    body = _CROSSOVER_PREFIX.sub("", text.strip(), count=1)
    if not body or body[0] in "-+":
        return None
    parsed = parse_range(body)
    if parsed is None or parsed[0] <= 0:
        return None
    return parsed


def _table_rows(section_text: str) -> list[list[str]]:
    """All pipe-table rows in a section, as cell lists (outer pipes stripped)."""
    rows = []
    for line in section_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            rows.append([c.strip().replace("\\|", "|") for c in _CELL_SPLIT.split(stripped[1:-1])])
    return rows


_MARKERS = re.compile(r"[*`]|(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])")


def _assigns_sensitivity_only(evidence: str) -> bool:
    """Whether Evidence and update gives a number the `sensitivity-only` class:
    a `provenance: sensitivity-only` mention outside a table -- on a slot's
    own line or a line its value wraps onto -- or a provenance cell that reads
    it, in whichever of the section's tables has that column. A table row's
    other cells are not read, so a source or conditioning cell that names the
    class assigns nothing. Emphasis and code markers are presentation only.
    Mirrors the function of the same name in instruments/check_record.py."""
    blocks: list[list[str]] = []
    in_table = False
    for line in evidence.splitlines():
        plain = _MARKERS.sub("", line.strip())
        if not plain.startswith("|"):
            in_table = False
            if "sensitivity-only" in _PROVENANCE_MENTION.findall(plain):
                return True
            continue
        if not in_table:
            blocks.append([])
        in_table = True
        blocks[-1].append(plain)
    for block in blocks:
        rows = _table_rows("\n".join(block))
        header = [c.strip().lower() for c in rows[0]] if rows else []
        if "provenance" not in header:
            continue
        idx = header.index("provenance")
        if any(
            idx < len(r) and re.match(r"sensitivity-only(?![A-Za-z0-9-])", r[idx].strip())
            for r in _data_rows(rows)
        ):
            return True
    return False


def _contentless(value: str) -> bool:
    """True when `value` fills its slot or cell without stating anything:
    `none`, `n/a`, `na`, `tbd`, or a run of dashes, read case-insensitively
    through any emphasis or code markers, whitespace, and terminal periods."""
    v = value
    while (stripped := v.strip().strip("`*_").strip().rstrip(".")) != v:
        v = stripped
    return v.lower() in CONTENTLESS_WORDS or bool(DASHES.fullmatch(v))


def _data_rows(rows: list[list[str]]) -> list[list[str]]:
    """Table rows minus the first (header) row and any separator rows."""
    body = rows[1:] if rows else []
    return [r for r in body if not all(_SEPARATOR_CELL.match(c) for c in r if c)]


def _require_slots(
    sections: dict[str, str], labels: dict[str, tuple[str, ...]], failures: list[str]
) -> None:
    for section_name, section_labels in labels.items():
        body = sections.get(section_name)
        if body is None:
            failures.append(f"record is missing required section '## {section_name}'")
            continue
        for label in section_labels:
            count = sum(1 for line in body.splitlines() if line.strip().startswith(f"- {label}"))
            if count > 1:
                failures.append(
                    f"slot '- {label}' appears {count} times in '{section_name}'; "
                    "each label must appear exactly once"
                )
            value = (
                _voi_prose(body, label)
                if section_name == "VoI" and label in ("Signal model:", "Value calculation:")
                else field(body, label)
            )
            if value is None:
                failures.append(f"section '{section_name}' is missing required slot '- {label}'")
            elif not value and label not in TABLE_HEADINGS:
                failures.append(f"slot '- {label}' in '{section_name}' is empty")


def check(text: str) -> list[str]:  # noqa: PLR0912 -- one pass per route
    failures: list[str] = []
    text = visible(text)
    sections, duplicates = parse_sections(text)
    for name in duplicates:
        failures.append(f"duplicate section '## {name}'")

    route = None
    for body in sections.values():
        value = field(body, "Route:")
        if value:
            route = _bare(value)
            break
    if route not in ROUTES:
        failures.append(f"Route value {route!r} is not in the closed set {sorted(ROUTES)}")
        return failures

    for value in _PROVENANCE_MENTION.findall(text):
        if value not in PROVENANCE:
            failures.append(
                f"provenance value {value!r} is not in the closed set {sorted(PROVENANCE)}"
            )

    if route == "decide":
        failures.extend(_check_model_review(text))
        raw_verdict = (field(sections.get("Verdict", ""), "Verdict:") or "").strip()
        verdict_lines = [m for ln in text.splitlines() if (m := _VERDICT_LINE.match(ln))]
        if any(_READS_RESOLVED.match(m.group(2)) for m in verdict_lines):
            if (
                len(verdict_lines) != 1
                or verdict_lines[0].group(0).strip() != "- Verdict: resolved"
            ):
                failures.append(
                    "a resolved record carries exactly one '- Verdict:' line, which must read "
                    "exactly '- Verdict: resolved' (no emphasis, code, or annotation); found "
                    f"{[m.group(0).strip() for m in verdict_lines]!r}"
                )
            failures.extend(_check_resolved(sections, text))
            return failures
        if "Resolution" in sections:
            failures.append(
                "'## Resolution' belongs only to a resolved record; found it under "
                f"{_bare(raw_verdict)!r}"
            )
        _require_slots(sections, DECIDE_LABELS, failures)
        if not any(f.startswith("record is missing") for f in failures):
            failures.extend(_check_decide(sections))
    else:
        _require_slots(sections, VOI_LABELS, failures)
        if "VoI" in sections:
            failures.extend(_check_voi(sections))
    return failures


def _check_slot_provenance(
    slots: tuple[tuple[str, str], ...], sentinel: str | tuple[str, ...] | None = None
) -> list[str]:
    """Require exactly one provenance mention on each ``(label, value)`` slot.

    ``sentinel`` (e.g. ``"none stated"``, ``"none needed"``, or a tuple of
    such values) is a bare value that is exempt from carrying a provenance
    class. ``None`` means every slot in ``slots`` always requires exactly one
    provenance class.
    """
    sentinels = (sentinel,) if isinstance(sentinel, str) else (sentinel or ())
    failures: list[str] = []
    for label, value in slots:
        # A sentinel may itself contain an em dash, so the whole stripped value
        # is tried first and the bare value second.
        hit = next((x for x in sentinels if value.strip() == x or _bare(value) == x), None)
        if hit is not None:
            if value.strip() != hit:
                failures.append(
                    f"slot '- {label}' sentinel {hit!r} must appear bare, "
                    "with no trailing annotation"
                )
            continue
        provs = _PROVENANCE_MENTION.findall(value)
        if len(provs) != 1:
            failures.append(f"slot '- {label}' must carry exactly one provenance class")
    return failures


def _check_decide(sections: dict[str, str]) -> list[str]:
    failures: list[str] = []
    frame = sections["Decision frame"]

    actions = _bare(field(frame, "Actions:") or "")
    verdict = _bare(field(sections["Verdict"], "Verdict:") or "")
    failures.extend(_check_frame_scope(frame, actions))

    labels = ("Decision threshold (posterior odds):",)
    if verdict != "indifferent":
        labels += ("Loss ratio:",)
        failures.extend(
            _check_slot_provenance(
                (("Loss range swept:", field(sections["Robustness"], "Loss range swept:") or ""),)
            )
        )
    failures.extend(
        _check_slot_provenance(
            tuple((label, field(frame, label) or "") for label in labels), "none stated"
        )
    )
    failures.extend(
        _check_slot_provenance(
            (("Prior odds:", field(sections["Evidence and update"], "Prior odds:") or ""),),
            ("none needed", NO_PRIOR),
        )
    )
    failures.extend(
        _check_slot_provenance(
            (
                (
                    "Prior class swept:",
                    field(sections["Robustness"], "Prior class swept:") or "",
                ),
            ),
            "none needed",
        )
    )

    model = sections["Decision-state model"]
    failures.extend(_check_claim_class(model))
    failures.extend(_check_structural_basis(model, None))

    evidence = sections["Evidence and update"]
    if _assigns_sensitivity_only(evidence):
        failures.append(
            "sensitivity-only provenance may not appear in Evidence and update; "
            "it belongs in Robustness"
        )

    if verdict not in DECIDE_VERDICTS:
        failures.append(
            f"Verdict value {verdict!r} is not in the closed set {sorted(DECIDE_VERDICTS)}"
        )
    else:
        failures.extend(_check_recommended_action(sections, verdict, actions))
        failures.extend(_check_favored(frame, verdict, actions))
    belief_losses = _belief_grade_losses(sections)
    if verdict in ("robust", "prior-sensitive", "evidence-sensitive") and not belief_losses:
        failures.append(
            f"a {verdict} verdict requires '- Loss ratio:' and '- Loss range swept:' to each "
            "carry exactly one user-elicited or externally-sourced provenance; any other class "
            "caps the verdict at loss-sensitive (SKILL.md § Numeric Policy)"
        )
    threshold_capped = _threshold_caps(sections)
    threshold_alone_caps = threshold_capped and belief_losses
    if threshold_capped:
        if verdict in ("robust", "prior-sensitive", "evidence-sensitive"):
            failures.append(
                f"a {verdict} verdict requires a stated '- Decision threshold (posterior odds):' "
                "to carry a user-elicited or externally-sourced provenance; any other class caps "
                "the verdict at loss-sensitive (decisions/009 § Owner rulings)"
            )
        belief_losses = False

    failures.extend(
        _check_decide_arithmetic(
            sections, verdict, belief_losses, threshold_capped=threshold_alone_caps
        )
    )
    return failures


def _check_claim_class(model: str) -> list[str]:
    """The Claim class closed set and the causal-basis presence gate."""
    failures: list[str] = []
    claim = _bare(field(model, "Claim class:") or "")
    basis = _bare(field(model, "Identification basis:") or "")
    if claim not in CLAIM_CLASSES:
        failures.append(
            f"Claim class value {claim!r} is not in the closed set {sorted(CLAIM_CLASSES)}"
        )
    if claim == "causal" and (not basis or basis.upper() == "NONE"):
        failures.append(
            "Claim class 'causal' requires a non-NONE Identification basis "
            "(HDA's causal-wording bar or a CIR identified-if, by pointer)"
        )
    if claim == "causal" and basis and basis.upper() != "NONE":
        conditions = _bare(field(model, "Identification conditions:") or "")
        if conditions.lower() == "none":
            failures.append(
                "Claim class 'causal' with a non-NONE Identification basis requires "
                "'- Identification conditions:' to restate the identifying assumptions, "
                "not 'none'"
            )
    return failures


def _check_structural_basis(model: str, excluded: str | None) -> list[str]:
    """`structural exclusion — see Resolution` is a basis only under resolved
    with `Excluded state: proposition true` (SKILL.md § Numeric Policy);
    `excluded` is None outside a resolved record."""
    if (field(model, "Identification basis:") or "").strip() != STRUCTURAL_BASIS:
        return []
    if excluded == STATES[0]:
        return []
    return [
        f"Identification basis {STRUCTURAL_BASIS!r} is accepted only under a resolved verdict "
        "with 'Excluded state: proposition true'"
    ]


def _resolution_bodies(text: str) -> list[str]:
    """Every visible `## Resolution` section, duplicates included."""
    matches = list(_SECTION.finditer(text))
    return [
        text[m.end() : matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        for i, m in enumerate(matches)
        if m.group(1) == "Resolution"
    ]


def _check_model_review(text: str) -> list[str]:
    """Evidence impossible under both states reaches no verdict, under any;
    every Resolution section is read, so a duplicate cannot hide the marker."""
    if not any(
        (field(body, "Surviving state:") or "").strip().lower() == "none"
        for body in _resolution_bodies(text)
    ):
        return []
    return [
        "'- Surviving state:' reads 'none': evidence impossible under both states goes to "
        "model review, never a verdict (SKILL.md § Numeric Policy)"
    ]


def _span(section: str, label: str) -> str:
    """The lines nested under `- label` up to the next unindented bullet."""
    lines = section.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(f"- {label}"):
            rest = []
            for nxt in lines[i + 1 :]:
                if nxt.startswith("- "):
                    break
                rest.append(nxt)
            return "\n".join(rest)
    return ""


def _difference(value: str) -> Interval | None:
    m = _DIFFERENCE.match(value)
    if not m:
        return None
    low = Fraction(m.group(1))
    high = Fraction(m.group(2)) if m.group(2) else low
    return (low, high) if low <= high else None


def _check_resolved(sections: dict[str, str], text: str) -> list[str]:  # noqa: PLR0912, PLR0915 -- one pass over the resolved record
    """A resolved record (SKILL.md § The Decide Route; § Numeric Policy for the
    surviving-state comparison). The ordered rule never runs on it."""
    failures: list[str] = []
    for name in ODDS_ONLY_SECTIONS:
        if name in sections:
            failures.append(f"a resolved record carries no odds-only field; found '## {name}'")
    plain = [_EMPHASIZED_LABEL.sub(r"- \2:", ln.strip()) for ln in text.splitlines()]
    for label in ODDS_ONLY_LABELS:
        if any(ln.startswith(f"- {label}") for ln in plain):
            failures.append(f"a resolved record carries no odds-only field; found '- {label}'")
    headings = [m.group(1) for m in _SECTION.finditer(text) if m.group(1) in RESOLVED_ORDER]
    if [h for h in RESOLVED_ORDER if h in headings] != list(dict.fromkeys(headings)):
        failures.append(
            f"a resolved record's sections must appear in the order {list(RESOLVED_ORDER)}"
        )
    frame = sections.get("Decision frame", "")
    _require_slots(sections, RESOLVED_LABELS, failures)
    if any(f.startswith("record is missing") for f in failures):
        return failures

    actions = _bare(field(frame, "Actions:") or "")
    names = _action_names(actions)
    failures.extend(_check_frame_scope(frame, actions))
    resolution = sections["Resolution"]
    model = sections["Decision-state model"]
    excluded = (field(resolution, "Excluded state:") or "").strip()
    surviving = (field(resolution, "Surviving state:") or "").strip()
    failures.extend(_check_claim_class(model))
    failures.extend(_check_structural_basis(model, excluded))

    order = [
        next((i for i, ln in enumerate(resolution.splitlines()) if ln.startswith(f"- {lb}")), -1)
        for lb in RESOLVED_LABELS["Resolution"]
    ]
    if order != sorted(order):
        failures.append("the Resolution labels must appear in the skeleton's order")
    if excluded not in STATES:
        failures.append(f"'- Excluded state:' must read one of {list(STATES)}; found {excluded!r}")
    if surviving.lower() != "none":
        if surviving not in STATES:
            failures.append(
                f"'- Surviving state:' must read one of {list(STATES)} or 'none'; "
                f"found {surviving!r}"
            )
        elif surviving == excluded:
            failures.append("'- Excluded state:' and '- Surviving state:' must differ")
    for label in RESOLVED_PROSE:
        value = (field(resolution, label) or "").strip()
        if value and _contentless(value):
            failures.append(f"'- {label}' in 'Resolution' must state its content, not {value!r}")

    observations = _table_rows(_span(resolution, "Observations:"))
    if not observations:
        failures.append("'- Observations:' must head a table with an observation and a source")
    else:
        if [c.lower() for c in observations[0]] != ["observation", "source"]:
            failures.append("'- Observations:' table header must be exactly 'observation | source'")
        # only the separator directly under the header is markup; a later
        # separator-shaped row is a row of dashes that states nothing
        rows = observations[1:]
        if rows and all(_SEPARATOR_CELL.match(c) for c in rows[0] if c):
            rows = rows[1:]
        if not rows:
            failures.append("'- Observations:' table must have at least one row")
        for i, row in enumerate(rows, 1):
            if len(row) != 2:  # noqa: PLR2004 -- two columns
                failures.append(
                    f"'- Observations:' row {i} must be exactly two cells; found {row!r}"
                )
            for cell in row:
                if not cell or _TEMPLATE_BLANK.search(cell) or _contentless(cell):
                    failures.append(f"'- Observations:' row {i} cell still unfilled: {cell!r}")

    losses_rows = _table_rows(_span(resolution, "Surviving-state losses:"))
    losses: list[tuple[str, Interval | None, str]] = []
    unsupported = False
    if not losses_rows or [c.lower() for c in losses_rows[0]] != ["action", "loss", "provenance"]:
        failures.append(
            "'- Surviving-state losses:' table header must be exactly 'action | loss | provenance'"
        )
    else:
        for row in _data_rows(losses_rows):
            if len(row) != _SCOPE_TABLE_COLUMNS:
                failures.append(f"'- Surviving-state losses:' row {row!r} must be three cells wide")
                continue
            action, loss, prov = row
            if NO_LR in (loss, prov):
                if not (loss == NO_LR and prov == NO_LR):
                    failures.append(
                        f"'- Surviving-state losses:' row {action!r}: {NO_LR!r} fills the loss "
                        "and provenance cells together"
                    )
                unsupported = True
                losses.append((action, None, prov))
                continue
            if prov not in PROVENANCE:
                failures.append(
                    f"'- Surviving-state losses:' row {action!r}: {prov!r} is not a "
                    "provenance class"
                )
            parsed = parse_exact(loss)
            if parsed is None:
                failures.append(
                    f"'- Surviving-state losses:' loss {loss!r} must parse as a nonnegative "
                    "number or ordered range"
                )
            losses.append((action, parsed, prov))
        listed = [a for a, _, _ in losses]
        if sorted(listed) != sorted(names) or len(listed) != _SCOPE_ACTIONS:
            failures.append(
                "'- Surviving-state losses:' must carry exactly one row per framed action "
                f"{names!r}; found {listed!r}"
            )
            losses = []

    raw_diff = (field(resolution, "Surviving-state loss difference:") or "").strip()
    diff: Interval | None = None
    belief = False
    if raw_diff == NO_LR:
        if not unsupported:
            failures.append(
                "'- Surviving-state loss difference:' reads 'none supported' exactly when a "
                "losses row does"
            )
    else:
        if unsupported:
            failures.append(
                "'- Surviving-state loss difference:' reads 'none supported' exactly when a "
                "losses row does"
            )
        provs = _PROVENANCE_MENTION.findall(raw_diff)
        if len(provs) != 1:
            failures.append(
                "'- Surviving-state loss difference:' must carry exactly one provenance class"
            )
        belief = (
            len(provs) == 1
            and provs[0] in BELIEF_LOSS_PROVENANCE
            and len(losses) == _SCOPE_ACTIONS
            and all(prov in BELIEF_LOSS_PROVENANCE for _, _, prov in losses)
        )
        diff = _difference(_bare(raw_diff))
        if diff is None:
            failures.append(
                f"'- Surviving-state loss difference:' {_bare(raw_diff)!r} must parse as a "
                "signed number or ordered '<low> to <high>' range"
            )
    if diff is not None and len(losses) == _SCOPE_ACTIONS and all(loss for _, loss, _ in losses):
        (_, first, _), (_, second, _) = losses
        bound = (first[0] - second[1], first[1] - second[0])
        if not (bound[0] <= diff[0] and diff[1] <= bound[1]):
            failures.append(
                f"Surviving-state loss difference {_bare(raw_diff)!r} lies outside the endpoint "
                f"interval {_fmt(bound)} of the losses (first row minus second row)"
            )

    recommended = (field(sections["Verdict"], "Recommended action:") or "").strip()
    if recommended not in (*names, "no preference", "returned to owner"):
        failures.append(
            "a resolved verdict's '- Recommended action:' must name one of the framed actions "
            f"{names!r}, or read 'no preference' or 'returned to owner'; found {recommended!r}"
        )
    elif losses or raw_diff == NO_LR:
        expected = "returned to owner"
        if belief and diff is not None and losses:
            if diff[1] < 0:
                expected = losses[0][0]
            elif diff[0] > 0:
                expected = losses[1][0]
            elif diff == (0, 0):
                expected = "no preference"
        if recommended != expected:
            failures.append(
                f"a resolved verdict with surviving-state loss difference {raw_diff!r} requires "
                f"'- Recommended action:' to read {expected!r}; found {recommended!r} "
                "(SKILL.md § Numeric Policy)"
            )
    return failures


def _belief_grade_losses(sections: dict[str, str]) -> bool:
    """True when both loss slots carry exactly one belief-grade class."""
    for section_name, label in (
        ("Decision frame", "Loss ratio:"),
        ("Robustness", "Loss range swept:"),
    ):
        provs = _PROVENANCE_MENTION.findall(field(sections[section_name], label) or "")
        if len(provs) != 1 or provs[0] not in BELIEF_LOSS_PROVENANCE:
            return False
    return True


def _threshold_caps(sections: dict[str, str]) -> bool:
    """True when a stated Decision threshold carries one provenance class and
    it is not belief-grade: a preference the loss rule does not accept. A
    missing or doubled class is the provenance check's finding, not this one."""
    value = field(sections["Decision frame"], "Decision threshold (posterior odds):") or ""
    if _bare(value) == "none stated":
        return False
    provs = _PROVENANCE_MENTION.findall(value)
    return len(provs) == 1 and provs[0] in PROVENANCE and provs[0] not in BELIEF_LOSS_PROVENANCE


def _action_names(actions: str) -> list[str]:
    return [a.strip() for a in re.split(r"\s+vs\s+", actions)]


def _check_favored(frame: str, verdict: str, actions: str) -> list[str]:
    """Check the Favored if true slot against Numeric Policy."""
    favored = (field(frame, "Favored if true:") or "").strip()
    names = _action_names(actions)
    if verdict in ("dominated", "indifferent"):
        if favored != "none needed":
            return [
                f"a {verdict} verdict requires '- Favored if true:' to read exactly "
                f"'none needed', with no annotation; found {favored!r}"
            ]
        return []
    if favored not in names:
        return [
            f"'- Favored if true:' must name one of the framed actions {names!r} exactly "
            f"(or read 'none needed' under a dominated or indifferent verdict); found {favored!r}"
        ]
    return []


def _check_frame_scope(frame: str, actions: str) -> list[str]:
    """Enforce the v1 binary scope on the Actions slot and Consequences table."""
    failures: list[str] = []
    names = _action_names(actions)
    if len(names) != _SCOPE_ACTIONS:
        failures.append("Actions must name exactly two actions separated by ' vs ' (v1 scope)")
    elif len({" ".join(n.lower().split()) for n in names}) != _SCOPE_ACTIONS:
        failures.append(f"Actions must name two distinct actions; found {actions!r}")
    rows = _table_rows(frame)
    data = _data_rows(rows)
    if len(data) != _SCOPE_ACTION_ROWS:
        failures.append(f"Consequences table must have exactly two action rows; found {len(data)}")
    for row in rows:
        if len(row) != _SCOPE_TABLE_COLUMNS:
            failures.append(
                f"Consequences table rows must have exactly two state columns; "
                f"found a row with {len(row) - 1}"
            )
    return failures


def _check_recommended_action(sections: dict[str, str], verdict: str, actions: str) -> list[str]:
    """Require the Recommended action to point at a framed action or the owner."""
    failures: list[str] = []
    recommended = (field(sections["Verdict"], "Recommended action:") or "").strip()
    action_names = [a.strip() for a in re.split(r"\s+vs\s+", actions)]
    if verdict in ("robust", "dominated"):
        if recommended not in action_names:
            failures.append(
                f"a {verdict} verdict requires '- Recommended action:' to name one of "
                f"the framed actions {action_names!r}; found {recommended!r}"
            )
    else:
        expected = "no preference" if verdict == "indifferent" else "returned to owner"
        value = recommended.strip("`*").strip() if verdict == "indifferent" else recommended
        if value == expected:
            return failures
        failures.append(
            f"a {verdict} verdict requires '- Recommended action:' to read exactly "
            f"{expected!r}; found {recommended!r}"
        )
    return failures


def _check_evidence_rows(
    data: list[list[str]],
) -> tuple[list[tuple[str, tuple[float, float]] | None], list[str]]:
    """Validate rows and collect ratios in order, with None marking an invalid ratio or row."""
    failures: list[str] = []
    ratios: list[tuple[str, tuple[float, float]] | None] = []
    if not data:
        failures.append("Evidence table must have at least one data row")
    for row in data:
        if len(row) != _EVIDENCE_ROW_CELLS:
            failures.append(f"Evidence row has {len(row)} cells; the template requires exactly 4")
            ratios.append(None)
            continue
        item, value, provenance, source = row
        if NO_LR in (value, provenance):
            if value != provenance:
                failures.append(
                    f"Evidence row {item!r}: {NO_LR!r} must fill both the LR and the "
                    "provenance cell together"
                )
            if not source:
                failures.append(
                    f"Evidence row {item!r}: an unquantified item needs its reason in the "
                    "source cell"
                )
            continue
        lr = parse_range(value)
        if lr is None or lr[0] <= 0:
            failures.append(f"Evidence LR {value!r} must parse as a positive ratio or range")
            ratios.append(None)
        else:
            ratios.append((value, lr))
        if provenance not in PROVENANCE:
            failures.append(f"Evidence provenance cell {provenance!r} is not a provenance class")
        if provenance in ("externally-sourced", "estimated-from-data-in-hand") and not source:
            failures.append(
                f"Evidence row {item!r} has provenance {provenance!r} but an empty source, "
                "reference class, conditioning cell"
            )
    return ratios, failures


def _check_decide_arithmetic(  # noqa: PLR0912, PLR0915 -- one gate pass over five slots
    sections: dict[str, str],
    verdict: str,
    belief_losses: bool = True,
    *,
    threshold_capped: bool = False,
) -> list[str]:
    failures: list[str] = []
    evidence = sections["Evidence and update"]
    robustness = sections["Robustness"]
    data = _data_rows(_table_rows(evidence))
    ratios, evidence_failures = _check_evidence_rows(data)
    if verdict in ("dominated", "indifferent"):
        # Numeric Policy skips belief arithmetic for statewise verdicts.
        sentinel_slots = (
            (evidence, "Prior odds:"),
            (evidence, "Posterior odds:"),
            (robustness, "Prior class swept:"),
            (robustness, "Crossover:"),
        )
        if verdict == "indifferent":
            sentinel_slots += (
                (sections["Decision frame"], "Loss ratio:"),
                (robustness, "Loss range swept:"),
            )
        for section, label in sentinel_slots:
            value = (field(section, label) or "").strip()
            if value != "none needed":
                failures.append(
                    f"a {verdict} verdict requires '- {label}' to read exactly "
                    f"'none needed', with no annotation; found {value!r}"
                )
        return failures + evidence_failures
    frame = sections["Decision frame"]

    prior_value = (field(evidence, "Prior odds:") or "").strip()
    posterior_raw = (field(evidence, "Posterior odds:") or "").strip()
    no_prior = prior_value == NO_PRIOR
    prior: tuple[float, float] | None = None
    if not no_prior and prior_value.startswith(NO_PRIOR):
        failures.append(f"Prior odds sentinel {NO_PRIOR!r} must appear bare, with no annotation")
        no_prior = True
    if no_prior:
        if posterior_raw != NO_PRIOR:
            failures.append(
                f"Prior odds reads {NO_PRIOR!r}, so Posterior odds must read the same sentinel, "
                f"bare; found {posterior_raw!r}"
            )
    else:
        prior = parse_range(_bare(prior_value))
        if prior is None or prior[0] <= 0:
            failures.append("Prior odds must parse as a positive number or ordered range")

    failures.extend(evidence_failures)
    lr_product: tuple[float, float] | None = (1.0, 1.0)
    lr_exact: Interval | None = (Fraction(1), Fraction(1))
    lr_ranged = False  # some supported row states its ratio as a range
    for ratio in ratios:
        if ratio is None:
            lr_product = None
            break
        value, lr = ratio
        lr_product = (lr_product[0] * lr[0], lr_product[1] * lr[1])
        exact = parse_exact(value)
        if exact is not None:
            lr_exact = (lr_exact[0] * exact[0], lr_exact[1] * exact[1])
            lr_ranged = lr_ranged or not _is_point(exact)

    unquantified = len(data) - len(ratios)
    no_supported_ratio = not ratios and unquantified > 0
    if not data:
        lr_product = None
    if no_supported_ratio and verdict == "robust" and belief_losses and not threshold_capped:
        failures.append(
            "no supported likelihood ratio remains, so the evidence in hand has no stated "
            "weight and robust is not available; the ordered rule gives evidence-sensitive "
            "unless an earlier clause applies (decisions/009 § Owner rulings)"
        )
    if lr_product is None:
        lr_exact = None
    if verdict == "evidence-sensitive" and not lr_ranged and not no_supported_ratio:
        failures.append(
            "an evidence-sensitive verdict requires a supported likelihood ratio stated as a "
            "range in the Evidence table; no supported row states one, so no likelihood-ratio "
            "range can flip the action (SKILL.md § Numeric Policy)"
        )

    posterior_value = _bare(posterior_raw)
    posterior = None
    if not no_prior:
        posterior = parse_range(posterior_value)
        if posterior is None:
            failures.append("Posterior odds must parse as a number or ordered range")

    if no_supported_ratio and prior and posterior:
        # Nothing was multiplied, so nothing was rounded: the two lines are one number.
        if parse_exact(_bare(posterior_value)) != parse_exact(_bare(prior_value)):
            failures.append(
                f"Posterior odds {posterior_value!r} must equal the Prior odds exactly: with no "
                "supported likelihood ratio the prior odds stand un-updated"
            )
    elif prior and posterior and lr_product:
        low = prior[0] * lr_product[0]
        high = prior[1] * lr_product[1]
        if not (_close(low, posterior[0]) and _close(high, posterior[1])):
            failures.append(
                f"Posterior odds {posterior_value!r} do not recompute from the recorded "
                f"prior and LR lines (expected {low:g}-{high:g})"
            )

    swept = parse_range(_bare(field(robustness, "Prior class swept:") or ""))
    if swept is None:
        failures.append("Prior class swept must parse as a number or ordered range")

    for section_name, label, sentinel in (
        ("Decision frame", "Loss ratio:", "none stated"),
        ("Robustness", "Loss range swept:", None),
    ):
        value = _bare(field(sections[section_name], label) or "")
        if sentinel is not None and value == sentinel:
            continue
        loss_range = parse_range(value)
        if loss_range is None or loss_range[0] <= 0:
            failures.append(
                f"'- {label}' must parse as a positive number or ordered range; found {value!r}"
            )

    crossover_text = (field(robustness, "Crossover:") or "").strip()
    threshold_value = _bare(field(frame, "Decision threshold (posterior odds):") or "")
    threshold = None if threshold_value == "none stated" else parse_exact(threshold_value)
    if threshold_value != "none stated":
        if threshold is None:
            failures.append("Decision threshold must be 'none stated' or parse as a number")
        elif threshold[0] <= 0:
            failures.append("Decision threshold odds must be strictly positive")
            threshold = None

    loss_swept = parse_exact(_bare(field(robustness, "Loss range swept:") or ""))
    if loss_swept is not None and loss_swept[0] <= 0:
        loss_swept = None
    loss_stated_value = _bare(field(frame, "Loss ratio:") or "")
    loss_stated = None if loss_stated_value == "none stated" else parse_exact(loss_stated_value)
    if loss_stated is not None and loss_stated[0] <= 0:
        loss_stated = None
    # A stated threshold and the stated losses are each a preference, and
    # `decide` takes their cutoffs as a union. A loss slot that is the
    # threshold's reciprocal to the precision written restates it: the
    # threshold as written is then the one cutoff.
    swept_value = _bare(field(robustness, "Loss range swept:") or "")
    loss_cut, swept_cut = loss_stated, loss_swept
    if threshold is not None:
        if loss_cut and _same_display(threshold, threshold_value, loss_cut, loss_stated_value):
            loss_cut = None
        if swept_cut and _same_display(threshold, threshold_value, swept_cut, swept_value):
            swept_cut = None
    swept_x = parse_exact(_bare(field(robustness, "Prior class swept:") or ""))
    prior_x = parse_exact(_bare(prior_value)) if prior and not no_prior else None
    if swept_x is not None and swept_x[0] <= 0:
        failures.append("Prior class swept must be positive odds or an ordered range of them")
        swept_x = None
    if prior_x is not None and prior_x[0] <= 0:
        swept_x = None  # already a finding above; no arithmetic on odds that are not positive

    if (threshold or loss_stated or loss_swept) and lr_exact and swept_x:
        result = decide(
            DecideInputs(
                prior=prior_x,
                prior_class=swept_x,
                ratios=(lr_exact,) if ratios else (),
                unquantified=unquantified,
                threshold=threshold,
                loss_ratio=loss_cut,
                loss_range=swept_cut,
                belief_grade=belief_losses,
            )
        )
        failures.extend(
            _check_ordered_rule(
                sections,
                verdict=verdict,
                crossover_text=crossover_text,
                swept=swept_x,
                r=result,
                threshold_capped=threshold_capped,
            )
        )
    else:
        if verdict == "robust" and crossover_text != "none within swept class":
            failures.append(
                "a robust verdict requires Crossover 'none within swept class'; "
                f"found {crossover_text!r}"
            )
        if verdict in _SENSITIVE_AXIS:
            expected = _SENSITIVE_AXIS[verdict]
            axis = _crossover_axis(crossover_text)
            if axis is not None and axis != expected:
                failures.append(
                    f"a {verdict} verdict's Crossover names {expected}; found {crossover_text!r}"
                )
            numbers = re.findall(r"\d+(?:\.\d+)?", crossover_text)
            if crossover_text.lower().startswith("none") or not numbers or float(numbers[0]) <= 0:
                failures.append(
                    f"a {verdict} verdict requires a Crossover naming a positive flip "
                    f"point; found {crossover_text!r}"
                )
    return failures


# The quantity each sensitive verdict's Crossover reports (SKILL.md § Numeric
# Policy's ordered rule).
_SENSITIVE_AXIS = {
    "prior-sensitive": "prior odds",
    "loss-sensitive": "loss ratio",
    "evidence-sensitive": "likelihood ratio",
}


def _fmt(interval: Interval) -> str:
    return f"[{float(interval[0]):g}, {float(interval[1]):g}]"


_DISPLAY_FIGURES = 2


def _fewest_significant_figures(text: str) -> int:
    """The fewest significant figures among the numbers in `text`, counting
    an integer's trailing zeros."""
    counts = [
        len((whole + (frac or "")).lstrip("0")) or 1
        for whole, frac in re.findall(r"(\d+)(?:\.(\d+))?", text)
    ]
    return min(counts, default=0)


def _display_tolerance(text: str) -> tuple[Fraction, Fraction]:
    """`_rounding_tolerances`, exactly: half a unit in the last decimal place
    of the first and of the last number in `text`."""
    places = [len(m.group(1) or "") for m in re.finditer(r"\d+(?:\.(\d+))?", text)]
    if not places:
        return (Fraction(0), Fraction(0))
    return (Fraction(5, 10 ** (places[0] + 1)), Fraction(5, 10 ** (places[-1] + 1)))


def _same_display(threshold: Interval, threshold_text: str, loss: Interval, loss_text: str) -> bool:
    """True when the threshold and a loss slot write one preference twice, by
    decisions/009's rule: one is the other's reciprocal exactly,
    or is that reciprocal rounded and is itself written to two significant
    figures or more. A one-digit figure is never read as a rounding, which is
    what keeps `2` from being 1 / 0.45 and `0.3` from being 1 / 3."""
    if _is_point(threshold) != _is_point(loss):
        return False  # a point is never a range's display
    implied = reciprocal(loss)

    if threshold == implied:
        return True

    def agrees(stated: Interval, text: str, other: Interval) -> bool:
        # A one-digit figure is too coarse to be read as a rounding of the
        # other slot: `2` is within half a unit of 1 / 0.48, and 0.48 and 0.5
        # are two cutoffs.
        if _fewest_significant_figures(text) < _DISPLAY_FIGURES:
            return False
        lo_tol, hi_tol = _display_tolerance(text)
        return abs(stated[0] - other[0]) <= lo_tol and abs(stated[1] - other[1]) <= hi_tol

    return agrees(threshold, threshold_text, implied) or agrees(
        loss, loss_text, reciprocal(threshold)
    )


def _fmt_each(intervals: tuple[Interval, ...]) -> str:
    """Overlapping intervals are shown as the one range they cover."""
    return " or ".join(_fmt(i) for i in merge(list(intervals)))


def _check_ordered_rule(  # noqa: PLR0912, PLR0913, PLR0915 -- one pass over the ordered rule
    sections: dict[str, str],
    *,
    verdict: str,
    crossover_text: str,
    swept: Interval,
    r: DecideResult,
    threshold_capped: bool = False,
) -> list[str]:
    """Hold a record's verdict and Crossover to what SKILL.md § Numeric
    Policy's ordered rule selects from its numbers.

    The rule itself is computed by `decision_arithmetic.decide`, exactly; this
    function compares, and words the findings. A stated crossover is read
    with the rounding of its own last decimal place.
    """
    failures: list[str] = []
    hull: Interval = (r.cutoffs[0][0], r.cutoffs[-1][1])
    prior_clause = r.prior_flip or r.tie
    # The crossovers the sweep reaches: inside the class, inside the stated
    # prior, or between the two.
    reached = tuple(c for c in r.prior_crossovers if _meets(c, r.swept)) or r.prior_crossovers

    stated = _crossover_value(crossover_text)
    round_lo, round_hi = _rounding_tolerances(crossover_text)
    axis = _crossover_axis(crossover_text)

    def _within(interval: Interval) -> bool:
        """Each stated endpoint lies in the computed interval widened by
        the larger of the relative tolerance and half a unit in that
        endpoint's own last decimal place."""
        if stated is None:
            return False
        lo_c, hi_c = float(interval[0]), float(interval[1])
        for value, rounding in ((stated[0], round_lo), (stated[1], round_hi)):
            lo = min(lo_c * (1 - _REL_TOLERANCE), lo_c - rounding)
            hi = max(hi_c * (1 + _REL_TOLERANCE), hi_c + rounding)
            if not (lo <= value <= hi):
                return False
        return True

    def _axis_matches(expected: str) -> bool:
        return axis is None or axis == expected

    if (r.capped or threshold_capped) and verdict != "loss-sensitive":
        # The cap already names the verdict this record is held to; no clause
        # below it is recommended in its place.
        return failures

    if verdict == "robust":
        if r.prior_flip and not any(_meets(c, swept) for c in r.prior_crossovers):
            failures.append(
                f"robust verdict, but the stated prior odds and the swept prior class "
                f"{_fmt(swept)} lie on opposite sides of the computed prior-odds crossover "
                f"{_fmt_each(reached)}, "
                "so the action at the stated prior is not the action across the class"
            )
        elif r.prior_flip:
            failures.append(
                f"robust verdict, but the computed prior-odds crossover {_fmt_each(reached)} "
                "lies inside the swept prior class (over every stated preference and the "
                "supported likelihood-ratio ranges)"
            )
        if r.preference_flip and not prior_clause:
            failures.append(
                f"robust verdict, but the stated preferences disagree at posterior odds "
                f"{_fmt(r.posterior)}: the cutoffs {_fmt_each(r.cutoffs)} put them on both "
                f"sides, and the computed loss-ratio crossover is {_fmt(r.loss_crossover)}; "
                "the ordered rule gives loss-sensitive (decisions/009 § Owner rulings)"
            )
        if r.evidence_flip and not (prior_clause or r.preference_flip):
            failures.append(
                f"robust verdict, but the supported likelihood-ratio range flips the action: "
                f"posterior odds {_fmt(r.posterior)} at the stated prior meet the threshold "
                f"{_fmt(hull)}; the ordered rule gives evidence-sensitive "
                "(SKILL.md § Numeric Policy)"
            )
        if r.tie:
            failures.append(
                f"robust verdict, but every input is a point and posterior odds "
                f"{float(r.posterior[0]):g} equal the threshold exactly, so neither action is "
                "preferred; the ordered rule gives prior-sensitive (SKILL.md § Numeric Policy)"
            )
        # § Robustness asks for the crossover statement, so a robust record
        # may name the flip point outside the swept class -- every number
        # it states must lie in the computed interval -- or carry the
        # sentinel. It names the likelihood-ratio product as a crossover
        # quantity too, so a robust record may state that flip point instead
        # (2026-11-10 DA-S10 canary); a loss-ratio statement stays rejected.
        if crossover_text != "none within swept class":
            if axis == "likelihood ratio":
                if not any(_within(c) for c in r.evidence_crossovers):
                    failures.append(
                        "a robust verdict's likelihood-ratio Crossover must lie in the computed "
                        f"interval {_fmt_each(r.evidence_crossovers)}; found {crossover_text!r}"
                    )
            elif not _axis_matches("prior odds"):
                failures.append(
                    "a robust verdict's stated Crossover names prior odds or a likelihood "
                    f"ratio; found {crossover_text!r}"
                )
            elif not any(_within(c) for c in r.prior_crossovers):
                failures.append(
                    "a robust verdict requires Crossover 'none within swept class' or the "
                    f"flip point outside the swept class (computed "
                    f"{_fmt_each(r.prior_crossovers)}); found {crossover_text!r}"
                )
        if not (r.prior_flip or r.preference_flip or r.evidence_flip or r.tie):
            failures.extend(_check_robust_direction(sections, r.posterior, hull))
    elif verdict == "prior-sensitive":
        if not prior_clause:
            failures.append(
                f"prior-sensitive verdict, but the computed prior-odds crossover "
                f"{_fmt_each(r.prior_crossovers)} does not intersect the swept prior class"
            )
        elif not _axis_matches("prior odds"):
            failures.append(
                f"a prior-sensitive verdict's Crossover names prior odds; found {crossover_text!r}"
            )
        elif not any(_within(c) for c in reached):
            failures.append(
                f"prior-sensitive crossover {crossover_text!r} does not fall in the "
                f"computed prior-odds interval {_fmt_each(reached)}"
            )
    elif verdict == "loss-sensitive" and not r.capped:
        if prior_clause:
            failures.append(
                "loss-sensitive verdict, but varying the prior flips the action "
                f"(computed {_fmt_each(reached)} meets the swept class); "
                "the ordered rule gives prior-sensitive (SKILL.md § Numeric Policy)"
            )
        elif not _axis_matches("loss ratio"):
            failures.append(
                f"a loss-sensitive verdict's Crossover names a loss ratio; found {crossover_text!r}"
            )
        elif not r.preference_flip:
            failures.append(
                f"loss-sensitive verdict, but the computed loss-ratio crossover "
                f"{_fmt(r.loss_crossover)} does not intersect the stated preferences "
                f"(cutoffs {_fmt_each(r.cutoffs)} in posterior odds)"
            )
        elif not _within(r.loss_crossover):
            failures.append(
                f"loss-sensitive crossover {crossover_text!r} does not fall in the "
                f"computed loss-ratio interval {_fmt(r.loss_crossover)}"
            )
    elif verdict == "loss-sensitive":
        if not _axis_matches("loss ratio"):
            failures.append(
                f"a loss-sensitive verdict's Crossover names a loss ratio; found {crossover_text!r}"
            )
        numbers = re.findall(r"\d+(?:\.\d+)?", crossover_text)
        if crossover_text.lower().startswith("none") or not numbers or float(numbers[0]) <= 0:
            failures.append(
                "a loss-sensitive verdict requires a Crossover naming a positive flip "
                f"point; found {crossover_text!r}"
            )
        elif threshold_capped and not _within(r.loss_crossover):
            # The losses are belief-grade and only the threshold's class caps
            # the verdict, so the flip point is computable and is held to.
            failures.append(
                f"loss-sensitive crossover {crossover_text!r} does not fall in the "
                f"computed loss-ratio interval {_fmt(r.loss_crossover)}"
            )
    elif verdict == "evidence-sensitive":
        if prior_clause:
            failures.append(
                "evidence-sensitive verdict, but varying the prior flips the action "
                f"(computed {_fmt_each(reached)} meets the swept class); "
                "the ordered rule gives prior-sensitive (SKILL.md § Numeric Policy)"
            )
        elif r.preference_flip:
            failures.append(
                "evidence-sensitive verdict, but the stated preferences flip the action "
                f"(computed loss-ratio crossover {_fmt(r.loss_crossover)}); "
                "the ordered rule gives loss-sensitive (SKILL.md § Numeric Policy)"
            )
        elif not (r.evidence_flip or r.no_supported_ratio):
            failures.append(
                f"evidence-sensitive verdict, but posterior odds {_fmt(r.posterior)} at the "
                f"stated prior do not meet the threshold {_fmt(hull)}: no supported "
                "likelihood-ratio range flips the action"
            )
        elif not _axis_matches("likelihood ratio"):
            failures.append(
                "an evidence-sensitive verdict's Crossover names a likelihood ratio; "
                f"found {crossover_text!r}"
            )
        elif not any(_within(c) for c in r.evidence_crossovers):
            failures.append(
                f"evidence-sensitive crossover {crossover_text!r} does not fall in the "
                f"computed likelihood-ratio interval {_fmt_each(r.evidence_crossovers)}"
            )
    return failures


def _check_robust_direction(
    sections: dict[str, str], joint: Interval, threshold: Interval
) -> list[str]:
    """A robust record recommends the Favored if true action when posterior
    odds at the stated prior lie above the stated threshold, and the other
    action when they lie below it (SKILL.md § Numeric Policy)."""
    actions = _action_names(_bare(field(sections["Decision frame"], "Actions:") or ""))
    favored = (field(sections["Decision frame"], "Favored if true:") or "").strip()
    recommended = (field(sections["Verdict"], "Recommended action:") or "").strip()
    if len(set(actions)) != _SCOPE_ACTIONS or favored not in actions or recommended not in actions:
        return []  # each is its own finding already
    other = next(a for a in actions if a != favored)
    if joint[0] > threshold[1]:
        expected, side = favored, "above"
    elif joint[1] < threshold[0]:
        expected, side = other, "below"
    else:
        return []  # a stated threshold range the posterior straddles: unsettled (decisions/007)
    if recommended != expected:
        return [
            f"robust verdict recommends {recommended!r}, but posterior odds {_fmt(joint)} lie "
            f"{side} the threshold {_fmt(threshold)}, where the preferred action is "
            f"{expected!r} (Favored if true: {favored!r}; SKILL.md § Numeric Policy)"
        ]
    return []


def _check_voi_signal_model(signal: str, basis: str, failures: list[str]) -> None:
    """Apply the signal model's sentinel, provenance, and basis coupling."""
    if _bare(signal) == "unavailable":
        if signal.strip() != "unavailable":
            failures.append(
                "Signal model sentinel 'unavailable' must appear bare, with no annotation"
            )
    elif not _PROVENANCE_MENTION.findall(signal):
        failures.append("slot '- Signal model:' must carry one or more provenance classes")
    if ("sensitivity-only" in signal or _bare(signal) == "unavailable") and basis != "upper-bound":
        failures.append("an unavailable or sensitivity-only Signal model requires upper-bound")


def _check_voi_upper_bound(
    basis: str, bound: str, cost: str, verdict: str, failures: list[str]
) -> None:
    """Validate the bound's basis-specific sentinel and a no-buy comparison."""
    if basis == "signal-model":
        if bound != "not applicable":
            failures.append("signal-model Value basis requires Upper bound 'not applicable'")
        return
    if bound == "unavailable":
        if verdict == "not-worth-it":
            failures.append("an upper-bound not-worth-it verdict requires a finite Upper bound")
        return
    bound_quantity = parse_quantity(bound)
    if bound_quantity is None:
        failures.append(
            "Upper bound must be 'unavailable' or a nonnegative decimal followed by its unit"
        )
        return
    if verdict != "not-worth-it":
        return
    cost_quantity = parse_quantity(cost)
    if cost_quantity is None:
        failures.append("an upper-bound not-worth-it verdict requires a stated full Cost")
        return
    if cost_quantity[1] != bound_quantity[1]:
        failures.append(
            "an upper-bound not-worth-it verdict requires Cost in the Upper bound's unit"
        )
    elif cost_quantity[0] + _REL_TOLERANCE * max(bound_quantity[0], 1) < bound_quantity[0]:
        failures.append("an upper-bound not-worth-it verdict requires Cost at least Upper bound")


def _check_voi(sections: dict[str, str]) -> list[str]:
    failures: list[str] = []
    voi = sections["VoI"]
    verdict = _bare(field(voi, "Verdict:") or "")
    if verdict not in VOI_VERDICTS:
        failures.append(
            f"Verdict value {verdict!r} is not in the closed set {sorted(VOI_VERDICTS)}"
        )
    signal = _voi_prose(voi, "Signal model:") or ""
    basis = _bare(field(voi, "Value basis:") or "")
    if basis not in VOI_BASES:
        failures.append(f"Value basis {basis!r} is not in the closed set {sorted(VOI_BASES)}")
    _check_voi_signal_model(signal, basis, failures)
    if basis == "upper-bound" and verdict not in {"upper-bound-only", "not-worth-it"}:
        failures.append("upper-bound Value basis requires upper-bound-only or not-worth-it")
    if basis == "signal-model" and verdict == "upper-bound-only":
        failures.append("signal-model Value basis cannot carry an upper-bound-only verdict")
    bound = (field(voi, "Upper bound:") or "").strip()
    cost = (field(voi, "Cost:") or "").strip()
    _check_voi_upper_bound(basis, bound, cost, verdict, failures)
    if cost == "none stated":
        if basis == "signal-model" and verdict != "break-even-only":
            failures.append(
                "an unstated full cost with signal-model basis makes the break-even "
                "price the deliverable; "
                "the verdict must be break-even-only"
            )
        if basis == "upper-bound" and verdict == "not-worth-it":
            failures.append("an upper-bound not-worth-it verdict requires a stated full Cost")
    elif parse_quantity(cost) is None:
        failures.append(
            "Cost must state a nonnegative decimal followed by its unit, "
            f"or read exactly 'none stated'; found {cost!r}"
        )
    elif basis == "signal-model" and verdict == "break-even-only":
        failures.append("a stated full Cost with signal-model basis requires a net-value verdict")
    return failures


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check_decision.py <record.md>", file=sys.stderr)
        return EXIT_UNVERIFIABLE
    try:
        text = Path(argv[0]).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"UNVERIFIABLE: {exc}", file=sys.stderr)
        return EXIT_UNVERIFIABLE
    failures = check(text)
    for failure in failures:
        print(f"GATE FAILURE: {failure}")
    return EXIT_GATE_FAILURE if failures else EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
