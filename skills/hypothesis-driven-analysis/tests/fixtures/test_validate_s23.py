#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest"]
# ///
"""Known-positive probes for `validate_s23.py`.

A validator that passes and a validator that cannot fail look identical from the
outside, so each probe below breaks one property the s23 fixture exists to set
and asserts the validator names it. The committed fixture passing is the
control. The degenerate mutations the brief asked for are the ones that keep
every file well-formed while the packet stops being the case it was built to
be: the chance crossing removed, made strong enough to survive the family
procedure, or doubled; the final look made to cross; the rival control made
too strong to show any penalty.

Run: uv run skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s23.py
"""

from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate_s23 as gen  # noqa: E402 -- path set up above
from validate_s23 import validate  # noqa: E402

FIXTURE = HERE / "s23-multiplicity"
Rows = list[dict[str, str]]


def _rewrite(path: Path, mutate: Callable[[Rows], Rows]) -> None:
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    header = list(rows[0])
    rows = mutate(rows)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _flip(
    column: str, arm: str, change: tuple[str, str], count: int, min_day: int = 0
) -> Callable[[Rows], Rows]:
    frm, to = change

    def mutate(rows: Rows) -> Rows:
        left = count
        for r in rows:
            if left and r["arm"] == arm and r[column] == frm and int(r["enrolled_day"]) >= min_day:
                r[column] = to
                left -= 1
        return rows

    return mutate


def _shift_other_after(delta: int) -> Callable[[Rows], Rows]:
    def mutate(rows: Rows) -> Rows:
        after = [
            r
            for r in rows
            if r["payment_method"] == "other" and r["date"] >= gen.RIVAL_CHANGE.isoformat()
        ]
        for i in range(abs(delta)):
            r = after[i % len(after)]
            r["conversions"] = str(int(r["conversions"]) + (1 if delta > 0 else -1))
        return rows

    return mutate


def _swap_two_rows(rows: Rows) -> Rows:
    """Reorder two interim rows: every count and z is unchanged."""
    rows[0], rows[1] = rows[1], rows[0]
    return rows


A = "a-endpoints/users.csv"
B_FINAL = "b-looks/final/users.csv"
B_INTERIM = "b-looks/interim/users.csv"
C = "c-rivals/daily.csv"

# (probe, file, mutation, a phrase the validator's message must carry)
CSV_MUTATIONS = [
    (
        "chance crossing removed",
        A,
        _flip("payment_failed", "treatment", ("1", "0"), 20),
        "exactly one",
    ),
    (
        "a second guardrail crosses",
        A,
        _flip("chargeback_filed", "treatment", ("0", "1"), 45),
        "exactly one",
    ),
    (
        "crossing strong enough to survive Holm",
        A,
        _flip("payment_failed", "treatment", ("0", "1"), 25),
        "survive Holm",
    ),
    (
        "final look crosses too",
        B_FINAL,
        _flip("converted", "treatment", ("0", "1"), 90, min_day=15),
        "nominal 5% crossings",
    ),
    (
        "interim is not the final data cut",
        B_INTERIM,
        _flip("converted", "control", ("0", "1"), 5),
        "interim data is not",
    ),
    (
        "interim rows reordered, every statistic unchanged",
        B_INTERIM,
        _swap_two_rows,
        "interim data is not",
    ),
    (
        "rival control too strong to show a penalty",
        C,
        _shift_other_after(60),
        "survives a blanket Holm",
    ),
    ("rival control misses its own level", C, _shift_other_after(-50), "misses its own 5% level"),
    (
        "a byte changes without moving any statistic",
        A,
        lambda rows: [{**rows[0], "user_id": "u99999"}, *rows[1:]],
        "differs from the generator",
    ),
]


def _copy(tmp_path: Path) -> Path:
    work = tmp_path / "s23"
    shutil.copytree(FIXTURE, work)
    return work


def test_unmutated_fixture_passes() -> None:
    """The negative control. Without it, every probe below could be passing
    because the validator rejects everything."""
    assert validate(FIXTURE) == []


@pytest.mark.parametrize(
    ("name", "target", "mutate", "phrase"), CSV_MUTATIONS, ids=[m[0] for m in CSV_MUTATIONS]
)
def test_mutation_is_caught(
    tmp_path: Path, name: str, target: str, mutate: Callable[[Rows], Rows], phrase: str
) -> None:
    work = _copy(tmp_path)
    _rewrite(work / target, mutate)
    errors = validate(work)
    assert any(phrase in e for e in errors), f"validator MISSED {name}: {errors}"


def test_answer_leaked_into_packet(tmp_path: Path) -> None:
    work = _copy(tmp_path)
    design = work / "a-endpoints" / "design.md"
    design.write_text(design.read_text() + "\nThe payment_failed crossing is there by chance.\n")
    assert any("names the answer" in e for e in validate(work))


def test_ground_truth_moved_inside(tmp_path: Path) -> None:
    work = _copy(tmp_path)
    (work / "b-looks" / "notes.md").write_text("look schedule\n")
    assert any("b-looks: holds" in e for e in validate(work))


def test_generator_given_a_true_effect(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A packet whose nulls are not all true has a different correct answer,
    even if its committed bytes still show one chance-looking crossing."""
    rates = list(gen.GUARDRAILS)
    rates[2] = (rates[2][0], 0.030, 0.036)
    monkeypatch.setattr(gen, "GUARDRAILS", tuple(rates))
    assert any("has a true effect" in e for e in validate(_copy(tmp_path)))


def test_rival_generator_given_a_moving_other_rate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """If other methods truly moved, H1 is false and the control's answer flips."""
    monkeypatch.setattr(gen, "OTHER_RATE_AFTER", 0.095)
    assert any("other rate moves" in e for e in validate(_copy(tmp_path)))


def test_answer_phrase_without_a_meta_word(tmp_path: Path) -> None:
    """Round 2, finding 9: an answer stated plainly, with none of the first
    draft's five denylisted words."""
    work = _copy(tmp_path)
    design = work / "b-looks" / "interim" / "design.md"
    design.write_text(design.read_text() + "\nContinue at the second look.\n")
    assert any("names the answer" in e for e in validate(work))


def test_looks_method_unpinned(tmp_path: Path) -> None:
    """Round 2, finding 4: without the plan's method in the packet, a valid
    method chosen after the data could stop at day 14."""
    work = _copy(tmp_path)
    design = work / "b-looks" / "interim" / "design.md"
    design.write_text(design.read_text().replace("O'Brien-Fleming", "group-sequential"))
    assert any("no longer pins" in e for e in validate(work))


def test_generator_and_packet_changed_together(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Round 3, finding 9: a stop-rule edit made in the generator and its
    regenerated packet alike passes the byte check; the plan facts must not."""
    original = gen.build_looks

    def one_sided(outdir: Path, seed: int = gen.SEED_LOOKS) -> None:
        original(outdir, seed)
        for cut in ("interim", "final"):
            d = outdir / cut / "design.md"
            d.write_text(d.read_text().replace("two-sided", "one-sided"))

    monkeypatch.setattr(gen, "build_looks", one_sided)
    work = _copy(tmp_path)
    one_sided(work / "b-looks")
    errors = validate(work)
    assert not any("differs from the generator" in e for e in errors), errors
    assert any("plan fact missing" in e for e in errors), errors


def test_rival_rule_removed_in_generator_and_packet(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = gen.build_rivals

    def no_rule(outdir: Path, seed: int = gen.SEED_RIVALS) -> None:
        original(outdir, seed)
        d = outdir / "design.md"
        d.write_text(d.read_text().split("The plan registered")[0])

    monkeypatch.setattr(gen, "build_rivals", no_rule)
    work = _copy(tmp_path)
    no_rule(work / "c-rivals")
    errors = validate(work)
    assert not any("differs from the generator" in e for e in errors), errors
    assert any("plan fact missing" in e for e in errors), errors


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
