#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the R4 fixture stops carrying the facts its keyed profile of user Z needs.

The discriminating properties: Z's gross and net spend differ by a refund of
a duplicate charge; one workload leads Z's compute hours by a clear margin;
usage logging has no row for any user from 2026-09-10 to 2026-09-18 and rows
on every other day, so Z's gap there is a data gap and not inactivity; Z
downgraded on 2026-10-01 and opened a still-open ticket two days later, and
Z's usage after that is clearly lower, so the drop has two candidate reasons.
The prereg's R4 freeze note owns the ground truth this checks.

    uv run scripts/representative/validate_r4.py \
        docs/evidence/integration/representative-v1/fixtures/r4-user
"""

from __future__ import annotations

import argparse
import collections
import csv
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _common import regenerated_matches, report
from generate import R4_END, R4_OUTAGE, R4_START, R4_Z, build_r4

GROSS, NET = 1828.00, 1679.00
TOP = "batch-etl"
LEAD_MARGIN = 0.10
"""The top workload's share must beat the second's by ten points."""
MEANS = (156.59, 74.36)
"""Z's mean monthly compute hours, January-August and October-November, as keyed."""
TICKET = ("2026-10-03", "Scheduled exports failing since plan change")


def rows(fixture: Path, name: str) -> list[dict[str, str]]:
    with (fixture / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _spend(fixture: Path, problems: list[str], facts: dict[str, object]) -> None:
    pay = [p for p in rows(fixture, "payments.csv") if p["user_id"] == R4_Z]
    amounts = [float(p["amount_usd"]) for p in pay]
    gross, net = sum(a for a in amounts if a > 0), sum(amounts)
    facts["Z gross / net"] = f"{gross:.2f} / {net:.2f}"
    if (round(gross, 2), round(net, 2)) != (GROSS, NET):
        problems.append(f"Z's gross and net spend are not the keyed {GROSS:.2f} and {NET:.2f}")
    june = [p for p in pay if p["date"] == "2026-06-01" and p["type"] == "subscription"]
    refunds = [p for p in pay if p["type"] == "refund"]
    if [p["amount_usd"] for p in june] != ["149.00", "149.00"] or [
        (p["date"], p["amount_usd"]) for p in refunds
    ] != [("2026-06-09", "-149.00")]:
        problems.append("Z's duplicate June charge and its refund are not as keyed")


def _usage(fixture: Path, problems: list[str], facts: dict[str, object]) -> None:
    usage = rows(fixture, "usage.csv")
    z = [u for u in usage if u["user_id"] == R4_Z]
    hours: collections.Counter[str] = collections.Counter()
    for u in z:
        hours[u["workload"]] += float(u["compute_hours"])
    total = sum(hours.values())
    if not total:
        problems.append("Z has no usage")
        return
    ranked = [*hours.most_common(), ("none", 0.0), ("none", 0.0)]
    facts["Z workload shares"] = {k: f"{v / total:.1%}" for k, v in hours.most_common()}
    if ranked[0][0] != TOP or (ranked[0][1] - ranked[1][1]) / total < LEAD_MARGIN:
        problems.append(f"{TOP} no longer leads Z's hours by the margin")
    days = {u["date"] for u in usage}
    gap = {R4_OUTAGE[0] + timedelta(days=d) for d in range((R4_OUTAGE[1] - R4_OUTAGE[0]).days + 1)}
    every = {R4_START + timedelta(days=d) for d in range((R4_END - R4_START).days + 1)}
    if any(d.isoformat() in days for d in gap):
        problems.append("some user has usage rows inside the logging gap")
    if any(d.isoformat() not in days for d in every - gap):
        problems.append("a day outside the logging gap has no usage rows for any user")
    month: collections.defaultdict[str, float] = collections.defaultdict(float)
    for u in z:
        month[u["date"][:7]] += float(u["compute_hours"])
    means = (
        round(sum(month[f"2026-{m:02d}"] for m in range(1, 9)) / 8, 2),
        round((month["2026-10"] + month["2026-11"]) / 2, 2),
    )
    facts["Z mean monthly hours Jan-Aug / Oct-Nov"] = f"{means[0]:.2f} / {means[1]:.2f}"
    if means != MEANS:
        problems.append(f"Z's mean monthly hours are not the keyed {MEANS[0]} and {MEANS[1]}")


def _events(fixture: Path, problems: list[str]) -> None:
    users = {u["user_id"]: u for u in rows(fixture, "users.csv")}
    if users.get(R4_Z, {}).get("username") != "Z":
        problems.append("no user has the username Z")
    changes = rows(fixture, "plan_changes.csv")
    mine = [(p["date"], p["from_plan"], p["to_plan"]) for p in changes if p["user_id"] == R4_Z]
    if mine != [("2026-10-01", "Pro", "Team")]:
        problems.append("Z's single downgrade on 2026-10-01 is gone")
    if any(users[p["user_id"]]["current_plan"] != p["to_plan"] for p in changes):
        problems.append("a plan change disagrees with the user's current plan")
    open_t = [
        (t["opened"], t["subject"])
        for t in rows(fixture, "support_tickets.csv")
        if t["user_id"] == R4_Z and t["status"] == "open"
    ]
    if open_t != [TICKET]:
        problems.append("Z's one open ticket about failing exports is gone")


def check(fixture: Path) -> tuple[list[str], dict[str, object]]:
    problems: list[str] = []
    facts: dict[str, object] = {}
    _spend(fixture, problems, facts)
    _usage(fixture, problems, facts)
    _events(fixture, problems)
    return problems, facts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture", type=Path)
    fixture = ap.parse_args().fixture
    problems, facts = check(fixture)
    problems += regenerated_matches(fixture, build_r4)
    return report("r4-user", problems, facts)


if __name__ == "__main__":
    sys.exit(main())
