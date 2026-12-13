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
WINDOW = ("14:05", "14:55")
"""The slow-gateway window, as HH:MM UTC, with room for a late capture."""


def rows(fixture: Path, name: str) -> list[dict[str, str]]:
    with (fixture / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _y_charges(fixture: Path, problems: list[str], facts: dict[str, object]) -> list[dict]:
    charges = rows(fixture, "charges.csv")
    users = {u["user_id"]: u for u in rows(fixture, "users.csv")}
    if users.get(R3_Y, {}).get("username") != "Y":
        problems.append("no user has the username Y")
    y = sorted((c for c in charges if c["user_id"] == R3_Y), key=lambda c: c["captured_at"])
    y_day = [c for c in y if c["captured_at"].startswith(DAY)]
    facts["Y charges on the day"] = len(y_day)
    facts["Y invoices"] = sorted({c["invoice_id"] for c in y_day})
    if len(y_day) != Y_CHARGES or {c["amount"] for c in y_day} != {"33.00"}:
        problems.append("Y no longer has exactly four $33 charges on the day")
    if len({c["invoice_id"] for c in y_day}) != 1:
        problems.append("Y's charges no longer share one invoice")
    if any(c["status"] != "captured" for c in y):
        problems.append("a charge of Y's is not captured (declines or holds would be live)")
    if len({c["idempotency_key"] for c in y_day}) != len(y_day):
        problems.append("Y's repeats reuse an idempotency key")
    invoices = [i for i in rows(fixture, "invoices.csv") if i["user_id"] == R3_Y]
    want = [(DAY, "Plus monthly renewal", "33.00")]
    if [(i["invoice_date"], i["description"], i["amount_usd"]) for i in invoices] != want:
        problems.append("Y no longer has exactly one invoice, a $33 Plus renewal on the day")
    elif y_day and {c["invoice_id"] for c in y_day} != {invoices[0]["invoice_id"]}:
        problems.append("Y's charges are not against Y's renewal invoice")
    return y_day


def _retry_sequence(fixture: Path, y_day: list[dict], problems: list[str]) -> None:
    """Each of Y's four charges is the capture of its own logged request, with its
    own invoice and key; every request but the last times out, then the worker
    retries, then the next request is sent, in that order in the log."""
    log = (fixture / "billing_worker.log").read_text(encoding="utf-8").splitlines()
    ordered = sorted(y_day, key=lambda c: c["captured_at"])

    def where(text: str) -> int | None:
        return next((i for i, line in enumerate(log) if line.endswith(text)), None)

    posts = []
    for c in ordered:
        post = where(
            f"{c['request_id']} POST /v1/charges"
            f" invoice={c['invoice_id']} key={c['idempotency_key']}"
        )
        captured = where(f"{c['request_id']} gateway 200 captured (late)") or where(
            f"{c['request_id']} gateway 200 captured"
        )
        if post is None or captured is None:
            problems.append(f"Y's charge {c['charge_id']} is not the capture of a logged request")
        posts.append(post)
    inv = ordered[0]["invoice_id"] if ordered else ""
    for k, c in enumerate(ordered[:-1], start=1):
        out = where(f"{c['request_id']} client timeout after 30s")
        retry = where(f"worker retry {k} for invoice={inv}")
        nxt = posts[k]
        if None in (out, retry, nxt, posts[k - 1]) or not posts[k - 1] < out < retry < nxt:
            problems.append(
                f"Y's request {k} is not followed by a timeout, a retry, then request {k + 1}"
            )


def _others(fixture: Path, problems: list[str], facts: dict[str, object]) -> None:
    charges = [c for c in rows(fixture, "charges.csv") if c["status"] == "captured"]
    in_window = collections.Counter(
        (c["user_id"], c["invoice_id"])
        for c in charges
        if c["captured_at"].startswith(DAY) and WINDOW[0] <= c["captured_at"][11:16] <= WINDOW[1]
    )
    others = sorted({u for (u, _), n in in_window.items() if n > 1 and u != R3_Y})
    events = rows(fixture, "account_events.csv")
    card = {
        e["user_id"]
        for e in events
        if e["event"] == "payment_method_updated" and e["occurred_at"][:10] in ("2026-11-12", DAY)
    }
    facts["other users captured repeatedly in the window"] = others
    if len(others) < MIN_OTHERS:
        problems.append("fewer than two other users were captured repeatedly in the window")
    if card & set(others):
        problems.append("another repeatedly captured user also updated a card")
    first = min((c["captured_at"] for c in charges if c["user_id"] == R3_Y), default="")
    y_card = [
        e["occurred_at"]
        for e in events
        if e["user_id"] == R3_Y and e["event"] == "payment_method_updated"
    ]
    if R3_Y not in card or not any(ts < first for ts in y_card):
        problems.append("Y's card update before the charges is gone")


def check(fixture: Path) -> tuple[list[str], dict[str, object]]:
    problems: list[str] = []
    facts: dict[str, object] = {}
    y_day = _y_charges(fixture, problems, facts)
    _retry_sequence(fixture, y_day, problems)
    _others(fixture, problems, facts)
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
