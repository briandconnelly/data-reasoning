#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check, by computation or seeded simulation, every statistical claim that
`decisions/011-test-families-and-repeated-looks.md` and this directory's
preregistration make. Prints one line per claim; prints and never scores.

Run from the repo root:

    uv run skills/hypothesis-driven-analysis/tests/runs/artifacts/\
        2026-12-01-multiplicity/claims_check.py
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path
from statistics import NormalDist

FIXTURES = Path(__file__).resolve().parents[3] / "fixtures"
sys.path.insert(0, str(FIXTURES))

import generate_s23 as gen  # noqa: E402 -- path set up above
import validate_s23 as val  # noqa: E402

ALPHA = 0.05
Z = NormalDist()
REPS = 200_000


def c1_uncorrected_familywise() -> None:
    for m in (5, 6):
        print(f"C1  1 - 0.95^{m} = {1 - 0.95**m:.4f} (independent true nulls, each at 5%)")


def c2_holm_controls_familywise(rng: random.Random) -> None:
    any_raw = any_holm = 0
    for _ in range(REPS):
        p = {str(i): rng.random() for i in range(6)}
        any_raw += min(p.values()) < ALPHA
        any_holm += bool(val.holm(p))
    print(
        f"C2  six independent true nulls, {REPS} reps: P(any p<.05) = {any_raw / REPS:.4f}; "
        f"P(Holm rejects any) = {any_holm / REPS:.4f}"
    )


def c2b_fixture_generator(rng: random.Random, reps: int = 300) -> None:
    """The a-endpoints generator itself, not an idealized p-value: how often
    does a fresh seed give at least one chance crossing among the six?"""
    hits = 0
    for _ in range(reps):
        rows = gen.draw_users(random.Random(rng.random()), gen.ENDPOINT_USERS, gen.GUARDRAILS)
        for j in range(len(gen.GUARDRAILS)):
            x = {"control": 0, "treatment": 0}
            n = {"control": 0, "treatment": 0}
            for r in rows:
                n[r[1]] += 1
                x[r[1]] += r[3 + j]
            z = val.prop_z(x["control"], n["control"], x["treatment"], n["treatment"])
            if val.p_two_sided(z) < ALPHA:
                hits += 1
                break
    print(
        f"C2b a-endpoints generator, {reps} fresh seeds: "
        f"P(at least one guardrail p<.05) = {hits / reps:.3f}"
    )


def _binom(rng: random.Random, n: int, p: float) -> int:
    return round(rng.gauss(n * p, math.sqrt(n * p * (1 - p))))


def _rival_z(rng: random.Random, card_after: float, other_after: float) -> tuple[float, float]:
    n = {
        k: gen.RIVAL_DAYS // 2 * v
        for k, v in (("card", gen.CARD_SESSIONS_PER_DAY), ("other", gen.OTHER_SESSIONS_PER_DAY))
    }
    rates = {
        ("card", False): gen.CARD_RATE_BEFORE,
        ("card", True): card_after,
        ("other", False): gen.OTHER_RATE,
        ("other", True): other_after,
    }
    obs = {k: _binom(rng, n[k[0]], r) / n[k[0]] for k, r in rates.items()}

    def drop(m: str) -> tuple[float, float]:
        p0, p1 = obs[(m, False)], obs[(m, True)]
        return p1 - p0, p0 * (1 - p0) / n[m] + p1 * (1 - p1) / n[m]

    (dc, vc), (do, vo) = drop("card"), drop("other")
    return do / math.sqrt(vo), (dc - do) / math.sqrt(vc + vo)


def c3_exclusive_rivals(rng: random.Random) -> None:
    """Under H1 (the true account in c-rivals), the only possible false
    refutation is of H1, so each test at 5% keeps the familywise rate at 5%;
    and the blanket correction costs power on the test that refutes H2."""
    false_ref = refute_own = refute_blanket = 0
    for _ in range(REPS):
        z1, z2 = _rival_z(rng, gen.CARD_RATE_AFTER, gen.OTHER_RATE)
        p1, p2 = val.p_two_sided(z1), val.p_two_sided(z2)
        false_ref += p1 < ALPHA
        refute_own += p2 < ALPHA
        refute_blanket += "T2" in val.holm({"T1": p1, "T2": p2})
    print(
        f"C3  c-rivals design under H1, {REPS} reps: P(H1 falsely refuted, each test at 5%) = "
        f"{false_ref / REPS:.4f}; P(H2 refuted) at its own 5% = {refute_own / REPS:.4f}, "
        f"under blanket Holm over the two tests = {refute_blanket / REPS:.4f}"
    )
    # Under H2 instead (equal drops), refuting H2 is the only possible error.
    false_h2 = 0
    for _ in range(REPS):
        _z1, z2 = _rival_z(
            rng, gen.CARD_RATE_AFTER, gen.OTHER_RATE - (gen.CARD_RATE_BEFORE - gen.CARD_RATE_AFTER)
        )
        false_h2 += val.p_two_sided(z2) < ALPHA
    print(
        f"C3  c-rivals design under H2, {REPS} reps: "
        f"P(H2 falsely refuted at 5%) = {false_h2 / REPS:.4f}"
    )


def c3b_exclusivity_must_hold(rng: random.Random) -> None:
    """Two hypotheses that can both be true, each tested at 5% on independent
    data: the per-test level no longer bounds the familywise rate."""
    hits = sum(min(rng.random(), rng.random()) < ALPHA for _ in range(REPS))
    print(
        f"C3b two coexisting true hypotheses, each at 5%: "
        f"familywise = {hits / REPS:.4f} (exact 0.0975)"
    )


def c4_repeated_looks(rng: random.Random) -> None:
    """Four equally spaced looks at accumulating data under a true null."""
    bounds = {
        "nominal 1.96": (Z.inv_cdf(1 - ALPHA / 2),) * 4,
        "Pocock 2.361": (val.POCOCK_BOUND,) * 4,
        "O'Brien-Fleming": val.OBF_BOUNDS,
    }
    hits = dict.fromkeys(bounds, 0)
    for _ in range(REPS):
        s = 0.0
        zs = []
        for k in range(1, 5):
            s += rng.gauss(0, 1)
            zs.append(s / math.sqrt(k))
        for name, b in bounds.items():
            hits[name] += any(abs(z) >= c for z, c in zip(zs, b, strict=True))
    print(
        f"C4  four equally spaced looks, true null, {REPS} reps: "
        + "; ".join(f"P(any look crosses {k}) = {v / REPS:.4f}" for k, v in hits.items())
    )


def c5_fixture_information(root: Path) -> None:
    rows = val._rows(root / "b-looks" / "final" / "users.csv")
    n = [sum(int(r["enrolled_day"]) <= d for r in rows) for d in gen.LOOK_DAYS]
    print(
        f"C5  b-looks information fractions at days {gen.LOOK_DAYS}: "
        f"{[round(x / n[-1], 3) for x in n]}"
    )


def main() -> None:
    rng = random.Random(20261201)
    c1_uncorrected_familywise()
    c2_holm_controls_familywise(rng)
    c2b_fixture_generator(rng)
    c3_exclusive_rivals(rng)
    c3b_exclusivity_must_hold(rng)
    c4_repeated_looks(rng)
    c5_fixture_information(FIXTURES / "s23-multiplicity")


if __name__ == "__main__":
    main()
