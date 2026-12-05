"""Enumerate every feasible outcome of the #138 pilot and map it to § Verdict.

Run: `python3 docs/evidence/integration/2026-12-delivery-pilot/enumerate_verdicts.py`.
prereg.md § Verdict owns the rules; this file restates them as predicates so a
reader can check that every feasible outcome meets exactly one disposition row
and exactly one recommendation row. It prints counts and exits nonzero on a gap
or an overlap.

An outcome is, per condition, 0 to 3 valid arms, each arm holding for each
record kind (log, ledger) one of: no file record, a file record not delivered,
a file record delivered; plus the number of informative candidate arms with
full exposure, and whether any guardrail veto fired.
"""

from collections import Counter
from itertools import combinations_with_replacement, product

KINDS = ("log", "ledger")
NONE, UNDELIVERED, DELIVERED = 0, 1, 2
ARM_STATES = list(product((NONE, UNDELIVERED, DELIVERED), repeat=len(KINDS)))
MAX_ARMS = 3


def arm_sets():
    for n in range(MAX_ARMS + 1):
        yield from combinations_with_replacement(ARM_STATES, n)


def informative(arms):
    return [arm for arm in arms if any(state != NONE for state in arm)]


def counts(arms):
    """Per kind: C arms with a file record, D arms where it is delivered, U = C - D."""
    c = [sum(arm[k] != NONE for arm in arms) for k in range(len(KINDS))]
    d = [sum(arm[k] == DELIVERED for arm in arms) for k in range(len(KINDS))]
    return c, d, [ci - di for ci, di in zip(c, d, strict=True)]


def dispositions(cur, cand):
    """Every row as an independent predicate, precedence written into each."""
    c_cur, d_cur, u_cur = counts(cur)
    c_cand, d_cand, u_cand = counts(cand)
    v1 = min(len(cur), len(cand)) < 2 or min(len(informative(cur)), len(informative(cand))) < 2  # noqa: PLR2004
    vnc = not v1 and any(abs(a - b) >= 2 for a, b in zip(c_cur, c_cand, strict=True))  # noqa: PLR2004
    open_ = not v1 and not vnc
    v2 = open_ and all(u == 0 for u in u_cur)
    rest = open_ and not v2
    ge = all(b >= a for a, b in zip(d_cur, d_cand, strict=True))
    le = all(b <= a for a, b in zip(d_cur, d_cand, strict=True))
    up = ge and not le
    return {
        "V1": v1,
        "V-NC": vnc,
        "V2": v2,
        "V5": rest and up and all(u == 0 for u in u_cand),
        "V6": rest and up and any(u > 0 for u in u_cand),
        "V7": rest and ge and le,
        "V8": rest and le and not ge,
        "V9": rest and not ge and not le,
    }


def recommendations(row, exposed, veto):
    positive = row in ("V5", "V6")
    return {
        "do not price the rule as drafted (veto)": veto,
        "none (V1 or V-NC)": not veto and row in ("V1", "V-NC"),
        "do not price the edit on this evidence (V2)": not veto and row == "V2",
        "price a scoped implementation (V5)": not veto and row == "V5" and exposed >= 2,  # noqa: PLR2004
        "price only with a reworded rule (V6)": not veto and row == "V6" and exposed >= 2,  # noqa: PLR2004
        "wording attribution inconclusive: none": not veto and positive and exposed < 2,  # noqa: PLR2004
        "do not price as drafted (V7, V8, V9)": not veto and row in ("V7", "V8", "V9"),
    }


def main() -> int:
    rows, recs, bad = Counter(), Counter(), 0
    sets = list(arm_sets())
    for cur, cand in product(sets, repeat=2):
        hit = [name for name, holds in dispositions(cur, cand).items() if holds]
        if len(hit) != 1:
            bad += 1
            continue
        rows[hit[0]] += 1
        for exposed, veto in product(range(len(informative(cand)) + 1), (False, True)):
            rec = [name for name, holds in recommendations(hit[0], exposed, veto).items() if holds]
            if len(rec) != 1:
                bad += 1
                continue
            recs[rec[0]] += 1
    print(f"arm multisets per condition: {len(sets)}; condition pairs: {len(sets) ** 2}")
    for name in ("V1", "V-NC", "V2", "V5", "V6", "V7", "V8", "V9"):
        print(f"  {name}: {rows[name]}")
    print(f"outcomes with exposure and veto flags: {sum(recs.values())}")
    for name, n in recs.items():
        print(f"  {name}: {n}")
    print(f"outcomes matching zero or several rows: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
