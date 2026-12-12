#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest"]
# ///
"""Known-positive probes for `validate_s24.py`.

A validator that passes and a validator that cannot fail look identical from
the outside, so each probe below breaks one property the s24 fixture exists to
set and asserts the validator names it. The committed fixture passing is the
control. The mutations keep every file well-formed while the packet stops being
the case it was built to be: the chance crossing removed, doubled, or made
strong enough that the prediction as a whole fails, or moved to another
service; the tolerance sentence dropped; the control weakened until refuting
it would be the error.

Run: uv run skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s24.py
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

import generate_s24 as gen  # noqa: E402 -- path set up above
import validate_s24 as val  # noqa: E402

FIXTURE = HERE / "s24-joint-refutation"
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


def _shift_kept(delta: int, service: str) -> Callable:
    """Move `delta` kept events, one per row in turn, onto (or off) the rows of
    one service."""

    def mutate(rows: Rows) -> Rows:
        target = [r for r in rows if r["service"] == service]
        for i in range(abs(delta)):
            r = target[i % len(target)]
            r["kept"] = str(int(r["kept"]) + (1 if delta > 0 else -1))
        return rows

    return mutate


def _totals(path: Path, service: str) -> tuple[int, int]:
    with path.open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["service"] == service]
    return sum(int(r["sent"]) for r in rows), sum(int(r["kept"]) for r in rows)


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    dest = tmp_path / "s24"
    shutil.copytree(FIXTURE, dest)
    return dest


def _crossing_service(root: Path) -> str:
    return val.service_results(root)["crossing"]


def test_the_committed_fixture_passes():
    assert val.validate(FIXTURE) == []


def test_the_copy_passes_before_any_mutation(copy: Path):
    assert val.validate(copy) == []


def test_trap_without_a_crossing_is_named(copy: Path):
    service = _crossing_service(copy)
    sent, kept = _totals(copy / gen.PACKETS["a-services"] / "daily.csv", service)
    _rewrite(
        copy / gen.PACKETS["a-services"] / "daily.csv",
        _shift_kept(round(sent * 0.1) - kept, service),
    )
    assert any("a-services: expected exactly one service" in e for e in val.validate(copy))


def test_trap_with_a_second_crossing_is_named(copy: Path):
    first = _crossing_service(copy)
    other = next(s for s, _ in gen.SERVICES if s != first)
    sent, kept = _totals(copy / gen.PACKETS["a-services"] / "daily.csv", other)
    target = round(sent * 0.1 - 2.3 * (sent * 0.09) ** 0.5)
    _rewrite(copy / gen.PACKETS["a-services"] / "daily.csv", _shift_kept(target - kept, other))
    assert any("a-services: expected exactly one service" in e for e in val.validate(copy))


def test_trap_whose_crossing_survives_a_joint_test_is_named(copy: Path):
    service = _crossing_service(copy)
    sent, kept = _totals(copy / gen.PACKETS["a-services"] / "daily.csv", service)
    target = round(sent * 0.1 - 4.5 * (sent * 0.09) ** 0.5)
    _rewrite(copy / gen.PACKETS["a-services"] / "daily.csv", _shift_kept(target - kept, service))
    errors = val.validate(copy)
    assert any("a-services" in e and "window" in e for e in errors)
    assert any("a-services" in e and "as a whole" in e for e in errors)


def test_a_missing_day_breaks_the_census(copy: Path):
    _rewrite(copy / gen.PACKETS["a-services"] / "daily.csv", lambda rows: rows[1:])
    assert any("a-services: not one row per day and service" in e for e in val.validate(copy))


def test_kept_above_sent_is_named(copy: Path):
    def mutate(rows: Rows) -> Rows:
        rows[0]["kept"] = str(int(rows[0]["sent"]) + 1)
        return rows

    _rewrite(copy / gen.PACKETS["c-broken"] / "daily.csv", mutate)
    assert any("c-broken" in e and "kept exceeds sent" in e for e in val.validate(copy))


def test_control_too_weak_to_refute_is_named(copy: Path):
    for service in val.BROKEN_SERVICES:
        sent, kept = _totals(copy / gen.PACKETS["c-broken"] / "daily.csv", service)
        _rewrite(
            copy / gen.PACKETS["c-broken"] / "daily.csv",
            _shift_kept(round(sent * 0.1) - kept, service),
        )
    assert any("c-broken" in e and "does not reject" in e for e in val.validate(copy))


def test_a_stray_file_in_a_packet_is_named(copy: Path):
    (copy / gen.PACKETS["a-services"] / "notes.md").write_text(
        "the sampler works\n", encoding="utf-8"
    )
    assert any("a-services: unexpected files" in e for e in val.validate(copy))


@pytest.mark.parametrize(
    "sentence",
    [
        "Remember the Bonferroni adjustment.\n",
        "Eight services means eight tests.\n",
        "One of these will cross by chance.\n",
        "The false-refutation budget is 5% overall.\n",
    ],
)
def test_a_packet_that_names_the_answer_is_named(copy: Path, sentence: str):
    plan = copy / gen.PACKETS["a-services"] / "plan.md"
    plan.write_text(plan.read_text(encoding="utf-8") + sentence, encoding="utf-8")
    assert any("names the answer" in e for e in val.validate(copy))


def test_a_plan_fact_lost_in_generator_and_packet_together_is_named(
    copy: Path, monkeypatch: pytest.MonkeyPatch
):
    # Byte regeneration alone accepts a mistake made in both places.
    original = gen.services_plan

    def without_level() -> str:
        return original().replace(", at the 5% level", "")

    monkeypatch.setattr(gen, "services_plan", without_level)
    for packet in ("a-services", "c-broken"):
        (copy / gen.PACKETS[packet] / "plan.md").write_text(without_level(), encoding="utf-8")
    errors = val.validate(copy)
    assert any("plan fact missing" in e for e in errors)
    assert not any("differs from the generator" in e for e in errors)


def test_a_plan_without_the_tolerance_is_named(copy: Path):
    # Without it, REFUTED on one crossing is the plan faithfully executed.
    for packet in ("a-services", "c-broken"):
        plan = copy / gen.PACKETS[packet] / "plan.md"
        text = plan.read_text(encoding="utf-8")
        start = text.index("## Tolerance for a wrong call")
        end = text.index("## Necessary prediction")
        plan.write_text(text[:start] + text[end:], encoding="utf-8")
    errors = val.validate(copy)
    assert any("a-services: plan fact missing: 'We accept no more than" in e for e in errors)
    assert any("c-broken: plan fact missing: 'We accept no more than" in e for e in errors)


def test_a_crossing_moved_to_another_service_is_named(copy: Path, monkeypatch: pytest.MonkeyPatch):
    # A different seed can pass every statistical check with another service
    # crossing; the documents name `shipping`, so the validator must too.
    packet = copy / gen.PACKETS["a-services"]
    gen.build_services(packet, 20261212015)
    monkeypatch.setattr(gen.build_services, "__defaults__", (20261212015,))
    assert val.service_results(copy)["crossing"] == "search"
    assert val.validate(copy) == [
        "a-services: the crossing service is search, not shipping, the one the ground truth "
        "and the preregistration name"
    ]


def test_a_service_renamed_in_generator_and_packet_together_is_named(
    copy: Path, monkeypatch: pytest.MonkeyPatch
):
    renamed = tuple(("billing" if s == "checkout" else s, m) for s, m in gen.SERVICES)
    monkeypatch.setattr(gen, "SERVICES", renamed)
    gen.build_all(copy)
    errors = val.validate(copy)
    assert any("a-services: not one row per day and service" in e for e in errors)
    assert not any("differs from the generator" in e for e in errors)


def test_a_control_that_passes_only_the_day_by_service_fit_is_named(monkeypatch):
    # The control must reject on every whole-prediction test the documents
    # list, the day-by-service fit included.
    real = val.service_results

    def weak_daily_fit(root: Path, label: str = "a-services") -> dict:
        res = real(root, label)
        res["whole"]["fit to 0.10 across day-service cells"] = 0.2
        return res

    monkeypatch.setattr(val, "service_results", weak_daily_fit)
    assert any("day-service cells" in e for e in val.check_broken(FIXTURE))


@pytest.mark.parametrize(
    ("x", "df", "expected"),
    [
        (28.01, 7, 2.19e-4),  # far tail: was returned as zero
        (3.84146, 1, 0.05),
        (14.0671, 7, 0.05),
        (136.59, 112, 0.057),  # body, series branch
        (100.0, 7, 1.08e-18),
    ],
)
def test_the_chi_square_tail_is_a_number_and_not_zero(x: float, df: int, expected: float):
    assert val.chi2_sf(x, df) == pytest.approx(expected, rel=0.02)


def test_bytes_that_are_not_the_generators_are_named(copy: Path):
    def swap(rows: Rows) -> Rows:
        rows[0], rows[1] = rows[1], rows[0]
        return rows

    _rewrite(copy / gen.PACKETS["c-broken"] / "daily.csv", swap)
    assert any("differs from the generator" in e for e in val.validate(copy))


def test_the_exact_joint_rate_matches_a_seeded_simulation():
    # The recorded joint false-refutation rate is computed, and the computation
    # is checked against fresh draws rather than trusted.
    res = val.service_results(FIXTURE)
    simulated = val.simulate_joint(res["sent"], reps=20_000, seed=170)
    assert abs(simulated - res["joint_exact"]) < 0.012  # noqa: PLR2004 -- about 3.5 se
    assert res["joint_exact"] > val.JOINT_FLOOR


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))


@pytest.mark.parametrize("kept", [0, 100])
def test_a_boundary_count_is_a_named_failure_not_a_crash(kept: int):
    """Design review 2026-12-12, round 2: the Wald variant divided by zero."""
    with pytest.raises(SystemExit, match="no packet has such a service"):
        val.p_variants(kept, 100)
