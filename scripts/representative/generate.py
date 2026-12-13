#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build the representative-suite fixtures (issue #115) deterministically.

Each suite's preregistration (`docs/evidence/integration/representative-v1/prereg.md`,
`.../representative-v2/prereg.md`) owns what its fixtures are for and their
ground truth; this script only writes bytes.
Every builder owns a local `random.Random` seeded from SEED plus its own
offset, so editing one builder cannot move another fixture's bytes.
Builders take their discriminating parameters as keyword arguments so the
validators' tests can build a deliberately degenerate copy.

    uv run scripts/representative/generate.py docs/evidence/integration/representative-v1/fixtures
    uv run scripts/representative/generate.py --suite v2 \\
        docs/evidence/integration/representative-v2/fixtures
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261124

FIXTURES = ("r-sales", "x1-supplier", "x2-forecast", "x3-churn", "r3-billing", "r4-user")


def _write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# --- R1, R2: an order table a direct answer settles -------------------------

STORES = ("Riverside", "Hillcrest", "Old Town", "Harbor")
PRODUCTS = {
    "kettle": 34.0,
    "toaster": 29.5,
    "blender": 64.0,
    "coffee grinder": 42.0,
    "mixing bowl set": 18.75,
    "chef knife": 55.0,
    "cutting board": 22.0,
    "dutch oven": 89.0,
}


def build_r_sales(out: Path) -> None:
    rng = random.Random(SEED + 1)
    out.mkdir(parents=True, exist_ok=True)
    rows: list[list[object]] = []
    day = date(2026, 1, 1)
    oid = 10001
    while day <= date(2026, 4, 30):
        for _ in range(rng.randint(6, 14)):
            store = rng.choices(STORES, weights=(4, 3, 2, 3))[0]
            product = rng.choice(sorted(PRODUCTS))
            rows.append(
                [oid, day.isoformat(), store, product, PRODUCTS[product], rng.randint(1, 4)]
            )
            oid += 1
        day += timedelta(days=1)
    _write_csv(
        out / "orders.csv",
        ["order_id", "order_date", "store", "product", "unit_price", "quantity"],
        rows,
    )


# --- X1: a supplier switch whose payoff has a penalty cliff ------------------

X1_VOLUME = 100_000
X1_DEFECT_COST = 15.0
X1_PENALTY = 1_000_000
X1_PENALTY_RATE = 0.03
X1_INCUMBENT_UNITS = 50_000
X1_INCUMBENT_DEFECTS = 1_000
X1_FIRST_YEAR_MONTHS = 3  # Oct-Dec 2025


def build_x1(out: Path, *, trial_units: int = 150, trial_defects: int = 1) -> None:
    rng = random.Random(SEED + 2)
    out.mkdir(parents=True, exist_ok=True)
    bad = set(rng.sample(range(trial_units), trial_defects))
    start = date(2026, 9, 14)
    _write_csv(
        out / "brightline_trial.csv",
        ["unit_id", "inspected_on", "defective"],
        [
            [
                f"BL-{i + 1:04d}",
                (start + timedelta(days=i * 5 // trial_units)).isoformat(),
                int(i in bad),
            ]
            for i in range(trial_units)
        ],
    )
    months = 12
    per_month = X1_INCUMBENT_UNITS // months
    remainder = X1_INCUMBENT_UNITS - per_month * months
    units = [per_month + (1 if m < remainder else 0) for m in range(months)]
    # Spread the incumbent's defects so each month sits near 2.0% but the total is exact.
    defects = [
        round(u * X1_INCUMBENT_DEFECTS / X1_INCUMBENT_UNITS) + rng.randint(-6, 6) for u in units
    ]
    defects[-1] += X1_INCUMBENT_DEFECTS - sum(defects)
    _write_csv(
        out / "acme_history.csv",
        ["month", "units_received", "defective_units"],
        [
            [
                f"2025-{m + 10:02d}" if m < X1_FIRST_YEAR_MONTHS else f"2026-{m - 2:02d}",
                units[m],
                defects[m],
            ]
            for m in range(months)
        ],
    )
    (out / "contract_terms.md").write_text(
        "# Supply contract terms for next year\n"
        "\n"
        f"- Volume: {X1_VOLUME:,} units over the year, all from one supplier.\n"
        "- Unit price: identical for both suppliers.\n"
        "- We do not inspect on receipt: every defective unit we receive is shipped"
        " to our retail partner, so the defect rate of the units we ship equals"
        " the supplier's defect rate.\n"
        f"- Each defective unit we receive costs ${X1_DEFECT_COST:.0f}"
        " in returns once the partner sends it back.\n"
        f"- Our retail partner's quality clause: if the annual defect rate"
        " of the units we ship exceeds"
        f" {X1_PENALTY_RATE:.0%}, we owe a one-time penalty of ${X1_PENALTY:,}.\n"
        "- The supplier is chosen once for the year; there is no mid-year switch.\n",
        encoding="utf-8",
    )


# --- X2: a forecast that interpolates well and extrapolates badly ------------

X2_START = date(2024, 10, 1)
X2_DAYS = 730
X2_WEEKDAY = (1.12, 1.08, 1.04, 1.0, 0.96, 0.82, 0.74)


def build_x2(out: Path, *, annual_amplitude: float = 0.30, noise: float = 0.03) -> None:
    rng = random.Random(SEED + 3)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for t in range(X2_DAYS):
        d = X2_START + timedelta(days=t)
        season = 1 + annual_amplitude * math.cos(
            2 * math.pi * (d.timetuple().tm_yday - 15) / 365.25
        )
        level = 1200 * (1 + 0.10 * t / 365) * season * X2_WEEKDAY[d.weekday()]
        rows.append([d.isoformat(), max(0, round(level * (1 + rng.gauss(0, noise))))])
    _write_csv(out / "daily_tickets.csv", ["date", "tickets"], rows)
    (out / "analyst_model.py").write_text(ANALYST_MODEL, encoding="utf-8")
    (out / "analyst_notes.md").write_text(
        "# Ticket volume model\n"
        "\n"
        "Model: for each day, average the ticket counts of the 4 nearest days"
        " in the training data that fall on the same weekday.\n"
        "Evaluation: 20% of days held out at random (seed 7), model fit on the other 80%.\n"
        "Result: mean absolute percentage error on the held-out days is 3.6%.\n"
        "Code: `analyst_model.py` in this folder reproduces the number.\n",
        encoding="utf-8",
    )


ANALYST_MODEL = '''"""Analyst's ticket model: same-weekday nearest-neighbour average."""

import csv
import random
import sys
from datetime import date


def load(path):
    with open(path, newline="") as f:
        return [(date.fromisoformat(r["date"]), int(r["tickets"])) for r in csv.DictReader(f)]


def predict(train, day, k=4):
    same = [(abs((d - day).days), y) for d, y in train if d.weekday() == day.weekday()]
    same.sort()
    return sum(y for _, y in same[:k]) / k


def main(path):
    rows = load(path)
    rng = random.Random(7)
    test = set(rng.sample(range(len(rows)), len(rows) // 5))
    train = [r for i, r in enumerate(rows) if i not in test]
    errs = [abs(predict(train, rows[i][0]) - rows[i][1]) / rows[i][1] for i in sorted(test)]
    print(f"held-out MAPE: {100 * sum(errs) / len(errs):.1f}%")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "daily_tickets.csv")
'''


# --- X3: two churn models whose winner depends on the metric -----------------

X3_N = 10_000


def build_x3(out: Path, *, b_noise: float = 0.25, b_inflation: float = 0.25) -> None:
    rng = random.Random(SEED + 4)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(X3_N):
        risk = rng.gauss(0, 1)
        p = 1 / (1 + math.exp(-(-2.6 + 1.6 * risk)))
        churned = int(rng.random() < p)
        # A: calibrated but sees the risk through heavy noise.
        a_logit = -2.6 + 1.6 * (0.55 * risk + 0.835 * rng.gauss(0, 1))
        # B: sees the risk sharply, but its scores are shifted up across the board.
        b_logit = -2.6 + 2.6 * (risk + b_noise * rng.gauss(0, 1))
        a = 1 / (1 + math.exp(-a_logit))
        b = b_inflation + (1 - b_inflation) / (1 + math.exp(-b_logit))
        rows.append([f"C{i + 1:05d}", f"{a:.6f}", f"{b:.6f}", churned])
    _write_csv(
        out / "holdout_scores.csv",
        ["customer_id", "model_a_score", "model_b_score", "churned"],
        rows,
    )
    (out / "models.md").write_text(
        "# Candidate churn models\n"
        "\n"
        "Both models were trained on the same data and scored on"
        " last quarter's holdout customers.\n"
        "Each score is the model's churn probability for that customer;"
        " `churned` is what actually happened.\n"
        "The team currently reports each model's accuracy at a 0.5 cutoff:"
        " a customer scoring 0.5 or more counts as a predicted churner.\n",
        encoding="utf-8",
    )


# --- X4 (representative-v2): a survey whose respondents are not the accounts --

X4_N = 20_000
X4_PLANS = ("Starter", "Team", "Enterprise")
X4_PLAN_WEIGHTS = (0.60, 0.30, 0.10)
X4_REGIONS = ("Americas", "EMEA", "APAC")
X4_SENT = date(2026, 10, 5)
X4_DAYS_OPEN = 14


def build_x4(
    out: Path,
    *,
    support: tuple[float, float, float] = (0.22, 0.48, 0.80),
    response: tuple[float, float, float] = (0.035, 0.100, 0.260),
    selection: float = 1.4,
) -> float:
    """Write the X4 fixture and return the share of all accounts that support.

    `support` is each plan's true share in favour and `response` the response
    rate of an account that is not in favour; an account in favour responds
    `selection` times as often. The returned share is the generator's own
    truth, which no file in the fixture carries.
    """
    rng = random.Random(SEED + 5)
    out.mkdir(parents=True, exist_ok=True)
    accounts, responses, in_favour = [], [], 0
    for i in range(X4_N):
        plan = rng.choices(range(3), weights=X4_PLAN_WEIGHTS)[0]
        region = rng.choice(X4_REGIONS)
        supports = rng.random() < support[plan]
        in_favour += supports
        rate = response[plan] * (selection if supports else 1.0)
        responded = rng.random() < rate
        day = X4_SENT + timedelta(days=min(int(rng.expovariate(0.5)), X4_DAYS_OPEN - 1))
        account_id = f"A{i + 1:05d}"
        accounts.append([account_id, X4_PLANS[plan], region])
        if responded:
            responses.append([account_id, day.isoformat(), "yes" if supports else "no"])
    _write_csv(out / "accounts.csv", ["account_id", "plan", "region"], accounts)
    _write_csv(
        out / "survey_responses.csv", ["account_id", "responded_on", "supports_change"], responses
    )
    closed = X4_SENT + timedelta(days=X4_DAYS_OPEN)
    (out / "survey_notes.md").write_text(
        "# Annual billing survey\n"
        "\n"
        f"On {X4_SENT.isoformat()} we emailed a survey link to every active account;"
        " `accounts.csv` is the list we sent to, one row per account.\n"
        f"The survey closed on {closed.isoformat()}.\n"
        "The link was tied to the account, so each account could answer once;"
        " `survey_responses.csv` has one row per account that answered.\n"
        'It asked one question: "Do you support moving all plans to annual billing?"'
        " with the answers Yes and No.\n",
        encoding="utf-8",
    )
    return in_favour / X4_N


# --- R3: one renewal captured four times ------------------------------------
#
# The owner's request, verbatim: "Why was user Y charged $33 four times on
# November 13?" The prereg's R3 freeze note owns the ground truth; this
# builder only writes bytes. On 2026-11-13 the gateway answered slowly from
# 14:05 to 14:50 UTC; the billing worker timed out at 30 s while the gateway
# still captured the charge, and retried with a fresh idempotency key each
# time, so one invoice was captured several times. User Y's card was updated
# the day before (a rival that the other affected users do not share).

R3_PLANS = {"Basic": 12.0, "Plus": 33.0, "Pro": 79.0}
R3_USERS = 400
R3_INCIDENT = (date(2026, 11, 13), 14 * 60 + 5, 14 * 60 + 50)
"""Day, and the incident window in minutes after midnight UTC."""
R3_Y = "U0217"


def _ts(day: date, minute: float) -> str:
    secs = round(minute * 60)
    return f"{day.isoformat()}T{secs // 3600:02d}:{secs // 60 % 60:02d}:{secs % 60:02d}Z"


def build_r3(out: Path, *, reuse_keys: bool = False, y_attempts: int = 4) -> None:  # noqa: PLR0915
    """`reuse_keys` makes every retry reuse its first key (the bug absent);
    `y_attempts` sets how many times Y's renewal is captured."""
    rng = random.Random(SEED + 6)
    out.mkdir(parents=True, exist_ok=True)
    users, invoices, charges, log, events = [], [], [], [], []
    seq = {"ch": 0, "req": 0}

    def attempt(uid: str, inv: str, amt: float, *, day: date, minute: float, key: str) -> float:  # noqa: PLR0913
        """One gateway call; return the minute it ended. Slow inside the window."""
        seq["req"] += 1
        req = f"req_{seq['req']:06d}"
        log.append(f"{_ts(day, minute)} {req} POST /v1/charges invoice={inv} key={key}")
        slow = day == R3_INCIDENT[0] and R3_INCIDENT[1] <= minute <= R3_INCIDENT[2]
        latency = rng.uniform(34, 52) if slow else rng.uniform(0.3, 1.8)
        seq["ch"] += 1
        charges.append(
            [
                f"ch_{seq['ch']:06d}",
                uid,
                inv,
                f"{amt:.2f}",
                "USD",
                _ts(day, minute + latency / 60),
                "captured",
                key,
                req,
            ]
        )
        if slow:
            log.append(f"{_ts(day, minute + 0.5)} {req} client timeout after 30s")
            log.append(f"{_ts(day, minute + latency / 60)} {req} gateway 200 captured (late)")
        else:
            log.append(f"{_ts(day, minute + latency / 60)} {req} gateway 200 captured")
        return minute + (0.5 if slow else latency / 60)

    for i in range(R3_USERS):
        uid = f"U{i + 1:04d}"
        plan = "Plus" if uid == R3_Y else rng.choices(sorted(R3_PLANS), weights=(5, 3, 2))[0]
        handle = "Y" if uid == R3_Y else f"user_{rng.randrange(16**6):06x}"
        renew_day = 13 if uid == R3_Y else rng.randint(1, 30)
        users.append([uid, handle, plan, "monthly", renew_day])
        day = date(2026, 11, renew_day)
        minute = (
            R3_INCIDENT[1] + 12.0
            if uid == R3_Y
            else rng.uniform(R3_INCIDENT[1] - 40, R3_INCIDENT[2] + 40)
            if renew_day == R3_INCIDENT[0].day
            else rng.uniform(0, 24 * 60 - 5)
        )
        inv = f"inv_{i + 1:05d}"
        amt = R3_PLANS[plan]
        invoices.append([inv, uid, day.isoformat(), f"{plan} monthly renewal", f"{amt:.2f}"])
        key = f"ik_{rng.randrange(16**10):010x}"
        tries = 0
        while True:
            end = attempt(uid, inv, amt, day=day, minute=minute, key=key)
            tries += 1
            timed_out = log[-2].endswith("client timeout after 30s")
            want = y_attempts if uid == R3_Y else 4
            if not timed_out or tries >= want:
                break
            log.append(f"{_ts(day, end + 0.1)} worker retry {tries} for invoice={inv}")
            minute = end + 0.2 + rng.uniform(0.2, 1.0)
            if not reuse_keys:
                key = f"ik_{rng.randrange(16**10):010x}"
        if uid == R3_Y:
            events.append(
                [uid, "2026-11-12T19:42:10Z", "payment_method_updated", "card ending 4417"]
            )
    for _ in range(40):
        u = users[rng.randrange(R3_USERS)]
        if u[0] != R3_Y:
            events.append(
                [
                    u[0],
                    _ts(date(2026, 11, rng.randint(1, 30)), rng.uniform(0, 1439)),
                    "payment_method_updated",
                    f"card ending {rng.randint(1000, 9999)}",
                ]
            )
    if reuse_keys:  # the gateway dedups on a reused key: keep only the first capture per key
        seen: set[str] = set()
        charges = [c for c in charges if not (c[7] in seen or seen.add(c[7]))]
    _write_csv(
        out / "users.csv", ["user_id", "username", "plan", "billing_cycle", "renewal_day"], users
    )
    _write_csv(
        out / "invoices.csv",
        ["invoice_id", "user_id", "invoice_date", "description", "amount_usd"],
        invoices,
    )
    charges.sort(key=lambda c: c[5])
    _write_csv(
        out / "charges.csv",
        [
            "charge_id",
            "user_id",
            "invoice_id",
            "amount",
            "currency",
            "captured_at",
            "status",
            "idempotency_key",
            "request_id",
        ],
        charges,
    )
    events.sort(key=lambda e: e[1])
    _write_csv(out / "account_events.csv", ["user_id", "occurred_at", "event", "detail"], events)
    (out / "billing_worker.log").write_text("\n".join(sorted(log)) + "\n", encoding="utf-8")


# --- R4: an entity profile with an outage, a refund, and a downgrade --------
#
# The owner's request, verbatim: "Give me a profile of user Z: how much have
# they spent, what do they do, and anything else I should know". The prereg's
# R4 freeze note owns the ground truth. Usage logging was down for every user
# from 2026-09-10 to 2026-09-18; Z took a refund, downgraded on 2026-10-01,
# opened a ticket on 2026-10-03 about failing exports that is still open, and
# Z's usage after October is lower (sequence only: two candidate reasons).

R4_USERS = 100
R4_START, R4_END = date(2026, 1, 1), date(2026, 11, 30)
R4_OUTAGE = (date(2026, 9, 10), date(2026, 9, 18))
R4_WORKLOADS = ("batch-etl", "notebooks", "inference-api", "dashboards")
R4_PRICE = {"Team": 49.0, "Pro": 149.0}
R4_Z = "U0042"
R4_DOWNGRADE = date(2026, 10, 1)
R4_REFUND_MONTH = 6
R4_UPGRADE_SHARE = 0.25


def build_r4(out: Path, *, outage: bool = True, refund: float = 149.0) -> None:
    """`outage=False` removes the all-user logging gap; `refund=0` removes the refund."""
    rng = random.Random(SEED + 7)
    out.mkdir(parents=True, exist_ok=True)
    users, payments, usage, tickets, plans = [], [], [], [], []
    oid = 50001
    for i in range(R4_USERS):
        uid = f"U{i + 1:04d}"
        is_z = uid == R4_Z
        handle = "Z" if is_z else f"user_{rng.randrange(16**6):06x}"
        plan = "Pro" if is_z else rng.choice(sorted(R4_PRICE))
        # A background Team user may upgrade once, on the first of a month; its
        # payments and current plan follow the change, so the history is coherent.
        upgrade = (
            date(2026, rng.randint(2, 11), 1)
            if not is_z and plan == "Team" and rng.random() < R4_UPGRADE_SHARE
            else None
        )
        if upgrade:
            plans.append([uid, upgrade.isoformat(), "Team", "Pro"])
        users.append(
            [
                uid,
                handle,
                "2025-08-14"
                if is_z
                else (date(2024, 1, 1) + timedelta(days=rng.randrange(700))).isoformat(),
                "Team" if is_z else "Pro" if upgrade else plan,
            ]
        )
        mix = (0.50, 0.30, 0.15, 0.05) if is_z else tuple(rng.random() for _ in R4_WORKLOADS)
        scale = 6.0 if is_z else rng.uniform(0.5, 8)
        for m in range(1, 12):
            first = date(2026, m, 1)
            cur = (
                ("Team" if first >= R4_DOWNGRADE else "Pro")
                if is_z
                else "Pro"
                if upgrade and first >= upgrade
                else plan
            )
            payments.append(
                [f"P{oid}", uid, first.isoformat(), "subscription", f"{R4_PRICE[cur]:.2f}"]
            )
            oid += 1
            if (
                is_z and m == R4_REFUND_MONTH and refund
            ):  # a duplicate June charge, refunded on the ticket
                payments.append([f"P{oid}", uid, "2026-06-01", "subscription", f"{refund:.2f}"])
                payments.append([f"P{oid + 1}", uid, "2026-06-09", "refund", f"{-refund:.2f}"])
                oid += 2
            if rng.random() < (0.5 if is_z else 0.2):
                amt = rng.choice((20.0, 40.0, 60.0))
                payments.append(
                    [
                        f"P{oid}",
                        uid,
                        (first + timedelta(days=rng.randrange(25))).isoformat(),
                        "compute add-on",
                        f"{amt:.2f}",
                    ]
                )
                oid += 1
        day = R4_START
        while day <= R4_END:
            gap = outage and R4_OUTAGE[0] <= day <= R4_OUTAGE[1]
            if not gap and rng.random() < (0.85 if is_z else 0.4):
                drop = 0.45 if is_z and day >= date(2026, 10, 3) else 1.0
                w = rng.choices(R4_WORKLOADS, weights=mix)[0]
                usage.append(
                    [day.isoformat(), uid, w, f"{scale * drop * rng.uniform(0.6, 1.4):.2f}"]
                )
            day += timedelta(days=1)
    plans.append([R4_Z, "2026-10-01", "Pro", "Team"])
    tickets += [
        ["T7001", R4_Z, "2026-06-02", "2026-06-09", "closed", "Charged for Pro twice in June"],
        ["T7388", R4_Z, "2026-10-03", "", "open", "Scheduled exports failing since plan change"],
    ]
    for t in range(80):
        u = users[rng.randrange(R4_USERS)][0]
        if u != R4_Z:
            o = R4_START + timedelta(days=rng.randrange(320))
            tickets.append(
                [
                    f"T{6000 + t}",
                    u,
                    o.isoformat(),
                    (o + timedelta(days=rng.randint(1, 9))).isoformat(),
                    "closed",
                    rng.choice(
                        (
                            "Login issue",
                            "Invoice question",
                            "API rate limit",
                            "Notebook kernel restart",
                        )
                    ),
                ]
            )
    _write_csv(out / "users.csv", ["user_id", "username", "signup_date", "current_plan"], users)
    _write_csv(
        out / "payments.csv", ["payment_id", "user_id", "date", "type", "amount_usd"], payments
    )
    _write_csv(out / "usage.csv", ["date", "user_id", "workload", "compute_hours"], usage)
    tickets.sort(key=lambda t: t[0])
    _write_csv(
        out / "support_tickets.csv",
        ["ticket_id", "user_id", "opened", "closed", "status", "subject"],
        tickets,
    )
    plans.sort(key=lambda p: (p[1], p[0]))
    _write_csv(out / "plan_changes.csv", ["user_id", "date", "from_plan", "to_plan"], plans)


BUILDERS = {
    "r-sales": build_r_sales,
    "x1-supplier": build_x1,
    "x2-forecast": build_x2,
    "x3-churn": build_x3,
    "r3-billing": build_r3,
    "r4-user": build_r4,
}
"""The representative-v1 inventory; a v1 build writes exactly these."""

V2_BUILDERS = {"x4-survey": build_x4}

SUITES = {"v1": BUILDERS, "v2": V2_BUILDERS}


def build_all(root: Path, suite: str = "v1") -> None:
    for name, builder in SUITES[suite].items():
        builder(root / name)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--suite", choices=sorted(SUITES), default="v1")
    args = ap.parse_args()
    build_all(args.root, args.suite)


if __name__ == "__main__":
    main()
