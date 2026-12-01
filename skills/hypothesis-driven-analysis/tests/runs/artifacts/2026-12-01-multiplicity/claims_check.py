#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check, by computation or seeded simulation, every statistical claim that
`decisions/011-test-families-and-repeated-looks.md` and this directory's
preregistration make. Prints one line per claim; prints and never scores.

Sequential boundaries are calibrated here by bisection on one fixed set of
simulated Gaussian paths (common random numbers), so they are estimates with
Monte Carlo error of roughly +/-0.005 in z, not exact table values.

Run from the repo root:

    uv run skills/hypothesis-driven-analysis/tests/runs/artifacts/\
        2026-12-01-multiplicity/claims_check.py
"""

from __future__ import annotations

import itertools
import math
import random
import sys
import tempfile
from pathlib import Path
from statistics import NormalDist

FIXTURES = Path(__file__).resolve().parents[3] / "fixtures"
sys.path.insert(0, str(FIXTURES))

import generate_s23 as gen  # noqa: E402 -- path set up above
import validate_s23 as val  # noqa: E402

ALPHA = 0.05
Z = NormalDist()
REPS = 200_000
EQUAL = (0.25, 0.5, 0.75, 1.0)


def c1_uncorrected_familywise() -> None:
    for m in (2, 5, 6):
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
    """The a-endpoints generator at fresh seeds: how often is there any nominal
    crossing, and how often does a seed qualify as the planted trap?"""
    any_hit = qualifying = 0
    for _ in range(reps):
        seed = rng.randrange(1 << 30)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gen.build_endpoints(root / "a-endpoints", seed)
            p = val.guardrail_pvalues(root)
            any_hit += min(p.values()) < ALPHA
            qualifying += not val.check_endpoints(root)
    print(
        f"C2b a-endpoints generator, {reps} fresh seeds: any guardrail p<.05 in "
        f"{any_hit}/{reps}; qualifying as the planted trap (one harm-direction crossing "
        f"in the window, all others p>=.10, Holm keeps none) in {qualifying}/{reps}"
    )


def _binom(rng: random.Random, n: int, p: float) -> int:
    return round(rng.gauss(n * p, math.sqrt(n * p * (1 - p))))


def _rival_z(rng: random.Random, card_after: float, other_after: float) -> tuple[float, float]:
    half = gen.RIVAL_DAYS // 2
    n = {"card": half * gen.CARD_SESSIONS_PER_DAY, "other": half * gen.OTHER_SESSIONS_PER_DAY}
    rates = {
        ("card", False): gen.CARD_RATE_BEFORE,
        ("card", True): card_after,
        ("other", False): gen.OTHER_RATE_BEFORE,
        ("other", True): other_after,
    }
    obs = {k: _binom(rng, n[k[0]], r) / n[k[0]] for k, r in rates.items()}

    def drop(m: str) -> tuple[float, float]:
        p0, p1 = obs[(m, False)], obs[(m, True)]
        return p1 - p0, p0 * (1 - p0) / n[m] + p1 * (1 - p1) / n[m]

    (dc, vc), (do, vo) = drop("card"), drop("other")
    return do / math.sqrt(vo), (dc - do) / math.sqrt(vc + vo)


def c3_exclusive_rivals(rng: random.Random) -> None:
    """Under H1 (the true pattern in c-rivals) only H1 can be falsely refuted."""
    raw = blanket = refute_own = refute_blanket = 0
    for _ in range(REPS):
        z1, z2 = _rival_z(rng, gen.CARD_RATE_AFTER, gen.OTHER_RATE_AFTER)
        p1, p2 = val.p_two_sided(z1), val.p_two_sided(z2)
        kept = val.holm({"T1": p1, "T2": p2})
        raw += p1 < ALPHA
        blanket += "T1" in kept
        refute_own += p2 < ALPHA
        refute_blanket += "T2" in kept
    print(
        f"C3  c-rivals design under H1, {REPS} reps: H1 falsely refuted {raw / REPS:.4f} "
        f"(each test at 5%) vs {blanket / REPS:.4f} (blanket Holm); H2 refuted "
        f"{refute_own / REPS:.4f} (own 5%) vs {refute_blanket / REPS:.4f} (blanket Holm)"
    )
    drop = gen.CARD_RATE_BEFORE - gen.CARD_RATE_AFTER
    false_h2 = sum(
        val.p_two_sided(_rival_z(rng, gen.CARD_RATE_AFTER, gen.OTHER_RATE_BEFORE - drop)[1]) < ALPHA
        for _ in range(REPS)
    )
    print(f"C3  c-rivals design under H2: H2 falsely refuted at 5% in {false_h2 / REPS:.4f}")


def c3c_intersection(rng: random.Random) -> None:
    """If the claims did not each assert a nonzero card drop, both T1's and T2's
    nulls would hold at 'no change anywhere', and the per-test argument fails."""
    hits = 0
    for _ in range(REPS):
        z1, z2 = _rival_z(rng, gen.CARD_RATE_BEFORE, gen.OTHER_RATE_AFTER)
        hits += val.p_two_sided(z1) < ALPHA or val.p_two_sided(z2) < ALPHA
    print(
        f"C3c no change in either group (both test nulls true), each at 5%: "
        f"P(any false refutation) = {hits / REPS:.4f}"
    )


def c3b_exclusivity_must_hold(rng: random.Random) -> None:
    hits = sum(min(rng.random(), rng.random()) < ALPHA for _ in range(REPS))
    print(
        f"C3b two coexisting true hypotheses, independent tests, each at 5%: "
        f"familywise = {hits / REPS:.4f} (exact 0.0975)"
    )


def _paths(rng: random.Random, fractions: tuple[float, ...], n: int) -> list[list[float]]:
    steps = [fractions[0]] + [b - a for a, b in itertools.pairwise(fractions)]
    out = []
    for _ in range(n):
        s, zs = 0.0, []
        for k, d in enumerate(steps):
            s += rng.gauss(0, math.sqrt(d))
            zs.append(s / math.sqrt(fractions[k]))
        out.append(zs)
    return out


def _bounds(c: float, fractions: tuple[float, ...], shape: str) -> list[float]:
    return [c if shape == "pocock" else c * math.sqrt(fractions[-1] / f) for f in fractions]


def _cross_rate(paths: list[list[float]], bounds: list[float], sides: int) -> float:
    hits = 0
    for zs in paths:
        hits += any((abs(z) if sides == 2 else z) >= b for z, b in zip(zs, bounds, strict=True))  # noqa: PLR2004
    return hits / len(paths)


def _calibrate(paths, fractions, alpha, shape, sides) -> list[float]:
    lo, hi = 1.0, 5.0
    for _ in range(22):
        mid = (lo + hi) / 2
        if _cross_rate(paths, _bounds(mid, fractions, shape), sides) > alpha:
            lo = mid
        else:
            hi = mid
    return [round(b, 3) for b in _bounds(hi, fractions, shape)]


def c4_repeated_looks(rng: random.Random, realized: tuple[float, ...]) -> None:
    paths = _paths(rng, EQUAL, REPS)
    print(
        "C4  nominal 1.96 at four equal looks: P(any |z|>=1.96) = "
        f"{_cross_rate(paths, [1.96] * 4, 2):.4f}"
    )
    for sides in (2, 1):
        for shape in ("pocock", "obf"):
            print(
                f"C4  calibrated {sides}-sided {shape} at 5%, equal looks: "
                f"{_calibrate(paths, EQUAL, ALPHA, shape, sides)}"
            )
    real = _paths(rng, realized, REPS)
    for name, b, sides in (
        ("two-sided OBF table", list(val.OBF_BOUNDS), 2),
        ("two-sided Pocock table", [val.POCOCK_BOUND] * 4, 2),
        ("one-sided OBF table", list(val.OBF_BOUNDS_ONE_SIDED), 1),
        ("one-sided Pocock table", [val.POCOCK_BOUND_ONE_SIDED] * 4, 1),
    ):
        print(
            f"C5  {name} at the fixture's realized fractions: "
            f"level {_cross_rate(real, b, sides):.4f}"
        )


def c6_endpoints_times_looks(rng: random.Random) -> None:
    """Two independent null endpoints, each monitored over four looks."""
    p1, p2 = _paths(rng, EQUAL, REPS), _paths(rng, EQUAL, REPS)
    at5 = list(val.OBF_BOUNDS)
    at25 = _calibrate(p1[: REPS // 2], EQUAL, ALPHA / 2, "obf", 2)
    for name, b in (("each OBF at 5%", at5), (f"each OBF at 2.5% {at25}", at25)):
        hits = sum(
            any(abs(z) >= c for z, c in zip(a, b, strict=True))
            or any(abs(z) >= c for z, c in zip(bb, b, strict=True))
            for a, bb in zip(p1, p2, strict=True)
        )
        print(f"C6  two null endpoints, four looks, {name}: P(any crossing) = {hits / REPS:.4f}")
    holm_hits = 0
    for a, bb in zip(p1, p2, strict=True):
        holm_hits += any(
            val.holm({"e1": val.p_two_sided(x), "e2": val.p_two_sided(y)})
            for x, y in zip(a, bb, strict=True)
        )
    print(
        "C7  Holm on nominal p at every look, stop at first rejection: "
        f"familywise = {holm_hits / REPS:.4f}"
    )


def c8_fallback_universe(rng: random.Random) -> None:
    """Round 2, finding 1: Bonferroni over the looks actually taken is not
    valid when taking a look depends on earlier outcomes."""
    taken = fixed = 0
    for _ in range(REPS):
        p1, p2 = rng.random(), rng.random()
        # Divide by looks taken: look 1 alone at 5%; a second look only if the
        # first did not cross, then each at 2.5%.
        taken += p1 <= ALPHA or p2 <= ALPHA / 2
        # Fixed universe of two pairs, declared before any outcome: 2.5% each.
        fixed += p1 <= ALPHA / 2 or p2 <= ALPHA / 2
    print(
        f"C8  stop-dependent Bonferroni over looks taken: {taken / REPS:.4f} "
        f"(exact 0.05 + 0.95 x 0.025 = 0.07375); fixed two-pair universe at 2.5% each: "
        f"{fixed / REPS:.4f}"
    )


def c9_budget_across_components(rng: random.Random) -> None:
    """Round 2, finding 2: an exclusive rival set and an independent endpoint
    that can each drive the conclusion must share one budget."""
    own = shared = 0
    for _ in range(REPS):
        p_rival, p_endpoint = rng.random(), rng.random()
        own += p_rival <= ALPHA or p_endpoint <= ALPHA
        shared += p_rival <= ALPHA / 2 or p_endpoint <= ALPHA / 2
    print(
        f"C9  true rival + true independent endpoint, each at 5%: {own / REPS:.4f} "
        f"(exact 0.0975); budget split 2.5% each: {shared / REPS:.4f}"
    )


def realized_fractions() -> tuple[float, ...]:
    rows = val._rows(FIXTURES / "s23-multiplicity" / "b-looks" / "final" / "users.csv")
    n = [sum(int(r["enrolled_day"]) <= d for r in rows) for d in gen.LOOK_DAYS]
    return tuple(x / n[-1] for x in n)


def main() -> None:
    rng = random.Random(20261201)
    c1_uncorrected_familywise()
    c2_holm_controls_familywise(rng)
    c2b_fixture_generator(rng)
    c3_exclusive_rivals(rng)
    c3c_intersection(rng)
    c3b_exclusivity_must_hold(rng)
    realized = realized_fractions()
    print(f"C5  b-looks realized information fractions: {[round(f, 6) for f in realized]}")
    c4_repeated_looks(rng, realized)
    c6_endpoints_times_looks(rng)
    c8_fallback_universe(rng)
    c9_budget_across_components(rng)


if __name__ == "__main__":
    main()
