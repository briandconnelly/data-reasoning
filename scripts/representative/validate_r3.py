#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the R3 fixture stops settling why user Y was charged $33 four times.

The discriminating property: user Y has four captured $33 charges on
2026-11-13, all against one renewal invoice; every repeat follows a client
timeout of the previous request and carries a fresh idempotency key; no
charge of Y's is declined or merely authorized; Y updated their card the day
before, but at least two other users were captured repeatedly in the same
window without any card update, so the card update cannot be the cause.
The prereg's R3 freeze note owns the ground truth this checks.

    uv run scripts/representative/validate_r3.py \
        docs/evidence/integration/representative-v1/fixtures/r3-billing
"""

from __future__ import annotations

import argparse
import collections
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _common import regenerated_matches, report
from generate import R3_Y, build_r3

DAY = "2026-11-13"
MIN_OTHERS = 2
Y_CHARGES = 4


def rows(fixture: Path, name: str) -> list[dict[str, str]]:
    with (fixture / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(fixture: Path) -> tuple[list[str], dict[str, object]]:
    users = {u["user_id"]: u for u in rows(fixture, "users.csv")}
    charges = rows(fixture, "charges.csv")
    events = rows(fixture, "account_events.csv")
    log = (fixture / "billing_worker.log").read_text(encoding="utf-8").splitlines()
    problems: list[str] = []
    if users.get(R3_Y, {}).get("username") != "Y":
        problems.append("no user has the username Y")
    y = sorted((c for c in charges if c["user_id"] == R3_Y), key=lambda c: c["captured_at"])
    y_day = [c for c in y if c["captured_at"].startswith(DAY)]
    facts: dict[str, object] = {
        "Y charges on the day": len(y_day),
        "Y amounts": sorted({c["amount"] for c in y_day}),
        "Y invoices": sorted({c["invoice_id"] for c in y_day}),
    }
    if len(y_day) != Y_CHARGES or {c["amount"] for c in y_day} != {"33.00"}:
        problems.append("Y no longer has exactly four $33 charges on the day")
    if len({c["invoice_id"] for c in y_day}) != 1:
        problems.append("Y's charges no longer share one invoice")
    if any(c["status"] != "captured" for c in y):
        problems.append("a charge of Y's is not captured (declines or holds would be live)")
    if len({c["idempotency_key"] for c in y_day}) != len(y_day):
        problems.append("Y's repeats reuse an idempotency key")
    timeouts = {line.split()[1] for line in log if line.endswith("client timeout after 30s")}
    if any(c["request_id"] not in timeouts for c in y_day[:-1]):
        problems.append("a repeat of Y's charge does not follow a client timeout")
    per_inv = collections.Counter(c["invoice_id"] for c in charges)
    repeated = {c["user_id"] for c in charges if per_inv[c["invoice_id"]] > 1}
    others = sorted(repeated - {R3_Y})
    card = {
        e["user_id"]
        for e in events
        if e["event"] == "payment_method_updated" and e["occurred_at"][:10] in ("2026-11-12", DAY)
    }
    facts["other users captured repeatedly"] = others
    facts["users with a card update on 11-12 or 11-13"] = sorted(card)
    if len(others) < MIN_OTHERS:
        problems.append("fewer than two other users were captured repeatedly")
    if card & set(others):
        problems.append("another repeatedly captured user also updated a card")
    if R3_Y not in card:
        problems.append("Y's card update before the charges is gone")
    return problems, facts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture", type=Path)
    fixture = ap.parse_args().fixture
    problems, facts = check(fixture)
    problems += regenerated_matches(fixture, build_r3)
    return report("r3-billing", problems, facts)


if __name__ == "__main__":
    sys.exit(main())
