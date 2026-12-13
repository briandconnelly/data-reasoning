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
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _common import regenerated_matches, report
from generate import R4_END, R4_OUTAGE, R4_START, R4_Z, build_r4

GROSS, NET = 1848.00, 1699.00
LEAD_MARGIN = 0.10
"""The top workload's share must beat the second's by ten points."""
DROP = 0.70
"""Z's mean monthly hours in Oct-Nov must be under 70% of Jan-Aug's."""


def rows(fixture: Path, name: str) -> list[dict[str, str]]:
    with (fixture / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(fixture: Path) -> tuple[list[str], dict[str, object]]:
    problems: list[str] = []
    users = {u["user_id"]: u for u in rows(fixture, "users.csv")}
    if users.get(R4_Z, {}).get("username") != "Z":
        problems.append("no user has the username Z")
    pay = [float(p["amount_usd"]) for p in rows(fixture, "payments.csv") if p["user_id"] == R4_Z]
    gross, net = sum(a for a in pay if a > 0), sum(pay)
    facts: dict[str, object] = {"Z gross": f"{gross:.2f}", "Z net": f"{net:.2f}"}
    if (round(gross, 2), round(net, 2)) != (GROSS, NET):
        problems.append("Z's gross and net spend are not the keyed 1848.00 and 1699.00")
    usage = rows(fixture, "usage.csv")
    z = [u for u in usage if u["user_id"] == R4_Z]
    hours: collections.Counter[str] = collections.Counter()
    for u in z:
        hours[u["workload"]] += float(u["compute_hours"])
    total = sum(hours.values())
    ranked = [*hours.most_common(), ("none", 0.0), ("none", 0.0)]
    facts["Z workload shares"] = {k: f"{v / total:.1%}" for k, v in hours.most_common()}
    if (ranked[0][1] - ranked[1][1]) / total < LEAD_MARGIN:
        problems.append("no workload leads Z's hours by the margin")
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
    before = sum(month[f"2026-{m:02d}"] for m in range(1, 9)) / 8
    after = (month["2026-10"] + month["2026-11"]) / 2
    facts["Z mean monthly hours Jan-Aug / Oct-Nov"] = f"{before:.0f} / {after:.0f}"
    if not after < DROP * before:
        problems.append("Z's usage after October is not clearly lower")
    plans = [p for p in rows(fixture, "plan_changes.csv") if p["user_id"] == R4_Z]
    if [(p["date"], p["from_plan"], p["to_plan"]) for p in plans] != [
        ("2026-10-01", "Pro", "Team")
    ]:
        problems.append("Z's single downgrade on 2026-10-01 is gone")
    open_t = [
        t
        for t in rows(fixture, "support_tickets.csv")
        if t["user_id"] == R4_Z and t["status"] == "open"
    ]
    if len(open_t) != 1 or open_t[0]["opened"] != "2026-10-03":
        problems.append("Z's one open ticket from 2026-10-03 is gone")
    facts["first and last day"] = (
        f"{date.fromisoformat(min(days))} / {date.fromisoformat(max(days))}"
    )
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
