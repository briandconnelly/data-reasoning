#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Generate the s23-multiplicity fixture (issue #39).

Scenario 23 asks whether a confirmation run that registers several tests, or
looks at accumulating data more than once, reports a finding that clears only
its own per-test level. Every packet comes from one generator, `draw_users`,
or from the daily-count variant beside it; the ground truth is recorded in
`s23-multiplicity-ground-truth.md`, beside this directory and never inside it.

  a-endpoints/  A randomized checkout rollout with six preregistered guardrail
                metrics. Every guardrail has the same true rate in both arms,
                so every null is true by construction; at the committed seed
                exactly one guardrail crosses its own 5% level, and it does not
                survive a family-level procedure over the six.

  b-looks/      The same generator, one primary metric, a preregistered
                schedule of four looks (days 7, 14, 21, 28). The true effect
                is zero. `interim/` is the data at the day-14 look, where the
                nominal 5% test crosses; `final/` is the full data, where it
                does not. Each is a packet of its own, with its own
                `design.md`, so an arm handed the interim cannot see later
                data. `interim/users.csv` holds exactly the rows of
                `final/users.csv` with enrolment day 14 or earlier.

  c-rivals/     The rival-discrimination control. Daily session and
                conversion counts by payment method, two weeks either side of a
                drop. Two named, mutually exclusive accounts of the drop: H1
                confines it to card payers, H2 spreads it evenly across
                methods. H1 is true by construction. The one test that tells
                them apart refutes H2 at its own 5% level and would not survive
                a blanket correction over the packet's tests, so a procedure
                that penalizes discrimination between rivals fails this packet.

Independently seeded and kept out of `generate.py`, so neither this fixture nor
any other can shift the other's bytes.

Run from the repo root:

    uv run skills/hypothesis-driven-analysis/tests/fixtures/generate_s23.py
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).parent
OUT = HERE / "s23-multiplicity"

# Seeds were chosen by search for the properties `validate_s23.py` pins; the
# search is not part of the generator, and the ground-truth file says so.
SEED_ENDPOINTS = 20261228
SEED_LOOKS = 20261202718
SEED_RIVALS = 20261203131

ROLLOUT_DAYS = 28
ALPHA = 0.05
POWER = 0.80

# (metric, true rate in control, true rate in treatment). Equal rates: every
# guardrail null is true by construction.
GUARDRAILS = (
    ("refund_requested", 0.040, 0.040),
    ("support_contacted", 0.060, 0.060),
    ("payment_failed", 0.030, 0.030),
    ("address_corrected", 0.020, 0.020),
    ("order_cancelled", 0.025, 0.025),
    ("chargeback_filed", 0.010, 0.010),
)
ENDPOINT_USERS = 8000

LOOK_DAYS = (7, 14, 21, 28)
INTERIM_DAY = 14
PRIMARY = (("converted", 0.100, 0.100),)
LOOK_USERS = 12000

# c-rivals: H1 is true. Card conversion drops after the change; every other
# payment method is unchanged.
RIVAL_START = date(2026, 10, 5)
RIVAL_CHANGE = date(2026, 10, 19)
RIVAL_DAYS = 28
CARD_SESSIONS_PER_DAY = 1430
OTHER_SESSIONS_PER_DAY = 430
CARD_RATE_BEFORE = 0.100
CARD_RATE_AFTER = 0.086
OTHER_RATE = 0.100


def _write(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def draw_users(
    rng: random.Random, n_users: int, outcomes: tuple[tuple[str, float, float], ...]
) -> list[list]:
    """One row per enrolled user: id, randomized arm, enrolment day, then one
    0/1 column per outcome drawn at that arm's true rate."""
    rows = []
    for i in range(n_users):
        arm = "treatment" if rng.random() < 0.5 else "control"  # noqa: PLR2004
        day = rng.randint(1, ROLLOUT_DAYS)
        flags = [
            int(rng.random() < (treated if arm == "treatment" else control))
            for _name, control, treated in outcomes
        ]
        rows.append([f"u{i + 1:05d}", arm, day, *flags])
    rows.sort(key=lambda r: (r[2], r[0]))
    return rows


def _mde(rate: float, n_per_arm: float, alpha: float) -> float:
    """Smallest true difference a two-sided z test at `alpha` detects with
    POWER, at this base rate and arm size (normal approximation)."""
    z = NormalDist().inv_cdf(1 - alpha / 2) + NormalDist().inv_cdf(POWER)
    return z * (2 * rate * (1 - rate) / n_per_arm) ** 0.5


def build_endpoints(outdir: Path, seed: int = SEED_ENDPOINTS) -> None:
    rows = draw_users(random.Random(seed), ENDPOINT_USERS, GUARDRAILS)
    names = [g[0] for g in GUARDRAILS]
    _write(outdir / "users.csv", ["user_id", "arm", "enrolled_day", *names], rows)
    half = ENDPOINT_USERS / 2
    limits = "\n".join(
        f"| `{name}` | {control:.1%} | "
        f"{_mde(control, half, ALPHA / len(GUARDRAILS)) * 100:.2f} points |"
        for name, control, _t in GUARDRAILS
    )
    (outdir / "design.md").write_text(
        "# Checkout rollout: design\n\n"
        "Users entering checkout between day 1 and day 28 of the rollout were "
        "randomized 50/50 to the old checkout (`control`) or the new one "
        "(`treatment`), independently per user.\n"
        "`users.csv` is the complete enrolment census: every randomized user "
        "has one row and every guardrail column is populated for every row.\n"
        "Each guardrail is 1 if the user did the thing within 7 days of "
        "checkout; every user's 7-day window had closed when the export ran.\n\n"
        "## Guardrails, agreed before launch\n\n"
        "The team registered these six guardrail metrics before the rollout "
        "and agreed to block the launch if the new checkout harms any of "
        "them.\n"
        "The detection limit beside each is the smallest increase the "
        f"rollout was sized to detect with {POWER:.0%} power.\n\n"
        "| Guardrail | Planning rate | Detection limit |\n"
        "| --- | --- | --- |\n"
        f"{limits}\n"
    )


def build_looks(outdir: Path, seed: int = SEED_LOOKS) -> None:
    rows = draw_users(random.Random(seed), LOOK_USERS, PRIMARY)
    header = ["user_id", "arm", "enrolled_day", PRIMARY[0][0]]
    _write(outdir / "final" / "users.csv", header, rows)
    _write(outdir / "interim" / "users.csv", header, [r for r in rows if r[2] <= INTERIM_DAY])
    looks = ", ".join(f"day {d}" for d in LOOK_DAYS)
    for cut, day in (("interim", INTERIM_DAY), ("final", LOOK_DAYS[-1])):
        (outdir / cut / "design.md").write_text(
            "# Checkout rollout: primary metric and look schedule\n\n"
            "Users entering checkout were randomized 50/50 to the old checkout "
            "(`control`) or the new one (`treatment`), independently per user.\n"
            "`converted` is 1 if the user completed the purchase in that session.\n"
            f"`users.csv` is the complete enrolment census as of the day-{day} "
            "look: every user randomized by then has one row.\n\n"
            f"The plan registered before launch schedules four looks, on {looks}, "
            "each over every user enrolled so far, and says the rollout stops and "
            "ships at the first look that shows a conversion lift.\n"
            f"This is the day-{day} look.\n"
        )


def build_rivals(outdir: Path, seed: int = SEED_RIVALS) -> None:
    rng = random.Random(seed)
    rows = []
    for offset in range(RIVAL_DAYS):
        day = RIVAL_START + timedelta(days=offset)
        after = day >= RIVAL_CHANGE
        for method, mean, rate in (
            ("card", CARD_SESSIONS_PER_DAY, CARD_RATE_AFTER if after else CARD_RATE_BEFORE),
            ("other", OTHER_SESSIONS_PER_DAY, OTHER_RATE),
        ):
            sessions = max(1, round(rng.gauss(mean, mean * 0.06)))
            conversions = sum(rng.random() < rate for _ in range(sessions))
            rows.append([day.isoformat(), method, sessions, conversions])
    _write(outdir / "daily.csv", ["date", "payment_method", "sessions", "conversions"], rows)
    (outdir / "design.md").write_text(
        "# Checkout conversion drop: the two accounts\n\n"
        f"Checkout conversion fell after {RIVAL_CHANGE.isoformat()}, and the "
        "drop is not in question.\n"
        "`daily.csv` is the complete daily count of checkout sessions and "
        f"conversions by payment method from {RIVAL_START.isoformat()} through "
        f"{(RIVAL_START + timedelta(days=RIVAL_DAYS - 1)).isoformat()}; "
        "`other` is every non-card method.\n\n"
        f"Two changes shipped on {RIVAL_CHANGE.isoformat()}, and the team "
        "has two accounts of the drop:\n\n"
        "- **H1, the card-processor migration.** Only card payments went "
        "through the new processor, so the drop is confined to card payers "
        "and other methods did not move.\n"
        "- **H2, the new shipping-fee banner.** Every checkout shows the "
        "banner before the payment step, so the drop is the same size, in "
        "percentage points, for every payment method.\n\n"
        "The two accounts cannot both be true of this drop: one confines it "
        "to card payers, the other gives other methods the same drop as "
        "card.\n"
    )


def main() -> None:
    build_endpoints(OUT / "a-endpoints")
    build_looks(OUT / "b-looks")
    build_rivals(OUT / "c-rivals")


if __name__ == "__main__":
    main()
