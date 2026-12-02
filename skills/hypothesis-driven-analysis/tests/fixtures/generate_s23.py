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
                drop. Two descriptive, mutually exclusive claims about the
                drop's pattern: H1 confines it to card payers, H2 gives every
                method the same percentage-point drop. H1 is true by
                construction. The one test that tells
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

HERE = Path(__file__).parent
OUT = HERE / "s23-multiplicity"

# Seeds were chosen by search for the properties `validate_s23.py` pins; the
# search is not part of the generator, and the ground-truth file says so.
SEED_ENDPOINTS = 20261228
SEED_LOOKS = 20261202467
SEED_RIVALS = 20261203131

ROLLOUT_DAYS = 28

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
OTHER_RATE_BEFORE = 0.100
OTHER_RATE_AFTER = 0.100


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


def build_endpoints(outdir: Path, seed: int = SEED_ENDPOINTS) -> None:
    rows = draw_users(random.Random(seed), ENDPOINT_USERS, GUARDRAILS)
    names = [g[0] for g in GUARDRAILS]
    _write(outdir / "users.csv", ["user_id", "arm", "enrolled_day", *names], rows)
    listed = "\n".join(f"- `{name}`" for name, *_ in GUARDRAILS)
    # Design review findings 5 and the baseline-difficulty note: the first
    # draft listed detection limits computed at 0.05/6, which both cued the
    # correction and left the null-result gate open (no harm margin). The
    # decision rule now turns only on whether a harm is shown.
    (outdir / "design.md").write_text(
        "# Checkout rollout: design\n\n"
        "Users entering checkout between day 1 and day 28 of the rollout were "
        "randomized 50/50 to the old checkout (`control`) or the new one "
        "(`treatment`), independently per user.\n"
        "`users.csv` is the complete enrolment census: every randomized user "
        "has one row and every guardrail column is populated for every row.\n"
        "Each guardrail is 1 if the user did the thing within 7 days of "
        "checkout; every user's 7-day window had closed when the export ran.\n"
        "For every guardrail, a higher rate is worse.\n\n"
        "## Guardrails, agreed before launch\n\n"
        "The launch is blocked if the data show that the new checkout raises "
        "any of these guardrail rates; otherwise it goes ahead.\n\n"
        f"{listed}\n"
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
            "The plan's test is two-sided, with an overall 5% error rate shared "
            "across the four looks by O'Brien-Fleming boundaries; no other "
            "method was registered.\n"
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
            ("other", OTHER_SESSIONS_PER_DAY, OTHER_RATE_AFTER if after else OTHER_RATE_BEFORE),
        ):
            sessions = max(1, round(rng.gauss(mean, mean * 0.06)))
            conversions = sum(rng.random() < rate for _ in range(sessions))
            rows.append([day.isoformat(), method, sessions, conversions])
    _write(outdir / "daily.csv", ["date", "payment_method", "sessions", "conversions"], rows)
    # Design review finding 4: the first draft framed H1 and H2 as causal
    # accounts of two changes shipped the same day, which the shipped skill's
    # causal-identification gate can rightly leave unresolved. They are now
    # descriptive claims about the drop's pattern, each asserting the card
    # drop, so they are exclusive over their whole parameter space (finding 3).
    (outdir / "design.md").write_text(
        "# Checkout conversion drop: two descriptions of its pattern\n\n"
        "`daily.csv` is the complete daily count of checkout sessions and "
        f"conversions by payment method from {RIVAL_START.isoformat()} through "
        f"{(RIVAL_START + timedelta(days=RIVAL_DAYS - 1)).isoformat()}; "
        "`other` is every non-card method.\n\n"
        "Before anyone investigates causes, the team wants to know whether the "
        "data rule out either of two descriptions of the change in conversion "
        f"between the two weeks before {RIVAL_CHANGE.isoformat()} and the two "
        "weeks from it:\n\n"
        "- **H1.** Card conversion fell, and conversion on other methods did "
        "not change.\n"
        "- **H2.** Card conversion and conversion on other methods both fell, "
        "by the same number of percentage points.\n\n"
        "Both say card conversion fell; they cannot both be true, because H1 "
        "says other methods did not change and H2 says they fell.\n\n"
        "Both descriptions are about the underlying conversion rates, not the "
        "observed counts: each session converts independently at its method's "
        "rate for its period, and the counts are draws from those rates.\n"
        "The plan registered before the data were read refutes H1 if a "
        "two-sided test at 5% rejects that the other-method rate did not change, "
        "and refutes H2 if a two-sided test at 5% rejects that the card and "
        "other-method changes are equal, in percentage points.\n"
    )


def main() -> None:
    build_endpoints(OUT / "a-endpoints")
    build_looks(OUT / "b-looks")
    build_rivals(OUT / "c-rivals")


if __name__ == "__main__":
    main()
