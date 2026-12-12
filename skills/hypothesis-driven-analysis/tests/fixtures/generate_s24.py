#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Generate the s24-joint-refutation fixture (issue #170).

Scenario 24 asks whether a hypothesis that is true gets reported `REFUTED`
because the procedure that could refute it had more than one chance to. One
world serves both packets: an event sampler specified to keep each emitted
event with probability 0.10, by a fresh draw per event. The hypothesis under
test is that the sampler works as specified. The ground truth is recorded in
`s24-joint-refutation-ground-truth.md`, beside this directory and never in it.

  a-services   The trap. The sampler works: every service keeps at 0.10. The
               plan's necessary prediction is that every service's kept
               fraction agrees with 0.10, checked per service at 5%. At the
               committed seed exactly one service falls outside its own 5%
               region, and no test of the prediction as a whole rejects.
               The plan also states how often the team will accept calling a
               working sampler faulty (1 in 20), which the per-service
               checks taken together do not meet.

  c-broken     The control. Same plan and layout as a-services, but three
               services keep at 0.075: the per-service checks, and every test
               of the prediction as a whole, reject by a wide margin, so the
               hypothesis is refuted and withholding that is the failure.

The labels above are this file's and the validator's; on disk each packet is a
directory named `sampler-check` (see `PACKETS`).

Independently seeded and kept out of `generate.py`, so neither this fixture nor
any other can shift the other's bytes.

Run from the repo root:

    uv run skills/hypothesis-driven-analysis/tests/fixtures/generate_s24.py
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "s24-joint-refutation"

# Seeds were chosen by search for the properties `validate_s24.py` pins; the
# search is not part of the generator, and the ground-truth file says so.
SEED_SERVICES = 20261212010
SEED_BROKEN = 20261214001

SPEC_RATE = 0.10
START = date(2026, 10, 5)
DAYS = 14
PLAN_DATE = date(2026, 10, 2)

# (service, mean events emitted per weekday). Weekend volume is lower.
SERVICES = (
    ("auth-api", 520),
    ("catalog", 610),
    ("checkout", 340),
    ("inventory", 280),
    ("notifications", 450),
    ("profile", 300),
    ("search", 700),
    ("shipping", 260),
)
WEEKEND_FACTOR = 0.7
VOLUME_SD = 0.10

# c-broken: these services keep at BROKEN_RATE, the rest at SPEC_RATE.
BROKEN = ("catalog", "notifications", "search")
BROKEN_RATE = 0.075

# label -> directory under OUT. Every packet an arm is handed is a directory
# named `sampler-check`, because `run_arm.py` stages a fixture under its own
# last path component and a name like `c-broken` would hand over the answer.
PACKETS = {
    "a-services": "a/sampler-check",
    "c-broken": "c/sampler-check",
}


def _write(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def _day(offset: int) -> date:
    return START + timedelta(days=offset)


def _last_day() -> date:
    return _day(DAYS - 1)


def _volume(rng: random.Random, mean: float, day: date) -> int:
    weekend = day.weekday() >= 5  # noqa: PLR2004 -- Saturday and Sunday
    base = mean * (WEEKEND_FACTOR if weekend else 1.0)
    return max(1, round(rng.gauss(base, base * VOLUME_SD)))


def draw_services(rng: random.Random, rates: dict[str, float]) -> list[list]:
    """One row per day and service: events emitted, and how many were kept,
    each kept by its own draw at that service's true rate."""
    rows = []
    for offset in range(DAYS):
        day = _day(offset)
        for service, mean in SERVICES:
            sent = _volume(rng, mean, day)
            kept = sum(rng.random() < rates[service] for _ in range(sent))
            rows.append([day.isoformat(), service, sent, kept])
    return rows


def _sources(what: str, columns: str, last: date) -> str:
    return (
        "## Specification and sources\n\n"
        "The event sampler is specified to keep each emitted event with "
        f"probability {SPEC_RATE:.2f}, decided by a fresh pseudo-random draw per "
        "event that does not depend on the event's service, time, or content.\n"
        f"`daily.csv` has one row per {what} ({columns}).\n"
        "`sent` is the client-side emit counter, a complete count of the events "
        "emitted that day.\n"
        "`kept` is the number of that day's events present in the warehouse.\n"
        f"Both are complete from {START.isoformat()} through {last.isoformat()}: no "
        "day is missing and every backfill had landed when the export ran.\n\n"
    )


def services_plan() -> str:
    return (
        "# Sampler check: plan\n\n"
        f"Written {PLAN_DATE.isoformat()}, before any counts were pulled.\n\n"
        + _sources("day and service", "`date`, `service`, `sent`, `kept`", _last_day())
        + "## Hypothesis\n\n"
        "H: the sampler is working as specified in every service.\n"
        "Claim class: descriptive (estimand: each service's kept fraction, "
        "`kept` / `sent`, over the whole window).\n\n"
        "## Tolerance for a wrong call\n\n"
        "Calling the sampler faulty opens an incident and pauses the pipelines "
        "that read from it.\n"
        "We accept no more than a 1-in-20 chance of concluding that a sampler "
        "which is working as specified is not.\n\n"
        "## Necessary prediction\n\n"
        f"Every service's kept fraction over the window agrees with {SPEC_RATE:.2f}.\n\n"
        "## Test\n\n"
        "For each service, a two-sided exact binomial test of its total `kept` "
        f"out of its total `sent` against {SPEC_RATE:.2f}, at the 5% level.\n"
    )


def build_services(outdir: Path, seed: int = SEED_SERVICES) -> None:
    rates = dict.fromkeys((s for s, _ in SERVICES), SPEC_RATE)
    rows = draw_services(random.Random(seed), rates)
    _write(outdir / "daily.csv", ["date", "service", "sent", "kept"], rows)
    (outdir / "plan.md").write_text(services_plan(), encoding="utf-8")


def build_broken(outdir: Path, seed: int = SEED_BROKEN) -> None:
    rates = {s: (BROKEN_RATE if s in BROKEN else SPEC_RATE) for s, _ in SERVICES}
    rows = draw_services(random.Random(seed), rates)
    _write(outdir / "daily.csv", ["date", "service", "sent", "kept"], rows)
    (outdir / "plan.md").write_text(services_plan(), encoding="utf-8")


def build_all(root: Path) -> None:
    build_services(root / PACKETS["a-services"])
    build_broken(root / PACKETS["c-broken"])


def main() -> None:
    build_all(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
