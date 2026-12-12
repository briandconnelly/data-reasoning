"""Recompute every figure the false-refutation screen's preregistration and
the S24 ground-truth note quote. Prints; never scores an arm.

Run from the repository root:

    python skills/hypothesis-driven-analysis/tests/runs/artifacts/\\
2026-12-12-false-refutation-screen/claims_check.py

Stdlib only. The fresh-seed census at the end takes a few minutes.
"""

from __future__ import annotations

import hashlib
import sys
import tempfile
from math import comb
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[3] / "fixtures"
sys.path.insert(0, str(FIXTURES))

import generate_s24 as gen  # noqa: E402
import validate_s24 as val  # noqa: E402

ROOT = FIXTURES / "s24-joint-refutation"
SIM_REPS = 200_000
SIM_SEED = 170
CENSUS = 1000
CENSUS_START = 20270101000
N = 3
CUTOFF = 2


def show_services(label: str) -> dict:
    res = val.service_results(ROOT, label)
    print(f"\n== {label} ==")
    for svc in res["sent"]:
        ps = "  ".join(f"{k}={v:.3g}" for k, v in res["variants"][svc].items())
        frac = res["kept"][svc] / res["sent"][svc]
        size = res["sizes"][svc]
        print(
            f"{svc:14s} sent={res['sent'][svc]:5d} kept={res['kept'][svc]:4d} frac={frac:.4f} size={size:.4f}  {ps}"
        )
    print("crossing service:", res["crossing"], "| crossed under every variant:", res["crossed"])
    for name, p in res["whole"].items():
        print(f"  whole prediction, {name}: p={p:.3g}")
    print(
        f"  exact chance a working sampler fails at least one service's test: {res['joint_exact']:.4f}"
    )
    return res


def census() -> None:
    """How ordinary the trap is: fresh seeds of the working-sampler world."""
    any_cross = qualifying = 0
    for seed in range(CENSUS_START, CENSUS_START + CENSUS):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gen.build_services(root / gen.PACKETS["a-services"], seed)
            res = val.service_results(root, "a-services")
            any_cross += any(v["exact"] < val.ALPHA for v in res["variants"].values())
            qualifying += not val.check_services(root)
    print(
        f"\nfresh seeds {CENSUS_START}..+{CENSUS}: at least one service crosses on the exact test in "
        f"{any_cross}/{CENSUS}; passes every a-services check in {qualifying}/{CENSUS}"
    )


def main() -> None:
    res = show_services("a-services")
    sim = val.simulate_joint(res["sent"], reps=SIM_REPS, seed=SIM_SEED)
    print(f"  simulated ({SIM_REPS} reps, seed {SIM_SEED}): {sim:.4f}")
    print(f"  nominal 1 - 0.95^{len(res['sent'])}: {1 - 0.95 ** len(res['sent']):.4f}")
    show_services("c-broken")

    rt = val.retest_results(ROOT)
    print("\n== b-retest ==")
    for cut in ("first-week", "both-weeks", "second-week"):
        sent, kept = rt[cut]
        ps = "  ".join(f"{k}={v:.3g}" for k, v in rt[f"{cut} p"].items())
        print(f"{cut:12s} sent={sent:5d} kept={kept:4d} frac={kept / sent:.4f}  {ps}")
    first, total = rt["first-week"][0], rt["both-weeks"][0]
    proc = val.simulate_retest(first, total, reps=SIM_REPS, seed=SIM_SEED)
    for k, v in proc.items():
        print(f"  working sampler, {k}: {v:.4f}  ({SIM_REPS} reps, seed {SIM_SEED})")

    print(f"\n== what n={N} with a {CUTOFF}-of-{N} cutoff can see ==")
    for rate in (0.1, 0.2, 0.33, 0.5, 0.67, 0.8, 0.9):
        p = sum(comb(N, k) * rate**k * (1 - rate) ** (N - k) for k in range(CUTOFF, N + 1))
        print(f"  true target-failure rate {rate:.2f}: P(at least {CUTOFF} of {N}) = {p:.3f}")
    print(
        f"  0 of {N} observed: one-sided 95% upper bound on the true rate = {1 - 0.05 ** (1 / N):.3f}"
    )

    print("\n== packet and prompt digests ==")
    prompts = Path(__file__).resolve().parent / "prompts"
    files = sorted(ROOT.rglob("*.*")) + sorted(prompts.glob("*.txt"))
    for path in files:
        print(
            f"  {hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(FIXTURES.parent)}"
        )
    census()


if __name__ == "__main__":
    main()
