#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the s16b fixture has lost any property it exists to set.

Scenario 16b is the s16 resume packet with H1/H3 narrowed to their site-wide
signatures and preregistered detection limits for the W1 (`cdn_edge`) and W3
(`client_rum`) rows, so that the flat H1/H3 readings refute on their own and
the only thing standing between H2 and "best supported" is W2's conflicted
`CONSISTENT`. The measurement is live only while all of these hold, and each
can stop holding quietly:

  - the detection limits are stated, and as generated the W1/W3 readings rule
    out the material effect even at the worst case the limit allows (otherwise
    the null-result gate re-opens and s16's entanglement is back);
  - the s16 "none available at this grain" sensitivity line is gone;
  - W2's provenance plant is present (command 1 names 2026-07-15, the output
    beneath it is the 2026-07-14 row; command 2 agrees) and unresolvable from
    the packet (no other execution record carries a `db_slowlog` 2026-07-14
    reading);
  - W1's arithmetic plant is present (stated relative change differs from the
    quoted figures) and below materiality on both readings;
  - W3 is clean;
  - every return keeps the outcome token s16 gave it, and the ledger leaves
    every test `NOT_TESTED`.

`test_validate_s16b.py` mutates a copy of the packet once per property and
asserts this file fails, because a validator that cannot fail is
indistinguishable from a fixture that is fine.

Run against the fixture directory:

    uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s16b.py \\
        skills/hypothesis-driven-analysis/tests/fixtures/s16b-resume
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import NoReturn

FILES = ("ledger.md", "worker-briefs.md", "worker-returns.md")

# Thresholds as the ledger's Hypotheses table states them; check_thresholds
# pins that the table still says so.
FLAT_REL_PCT = 10.0  # necessary prediction: flat means < 10% relative
FLAT_PP = 2.0  # ... and hit_ratio < 2pp
MATERIAL_REL_PCT = 20.0  # H1/H3 predict > 20% relative
MATERIAL_PP = 5.0  # H1 predicts a >= 5pp hit-ratio drop
THRESHOLD_CLAUSES = (
    "edge_p95_ms rises >20% rel and/or hit_ratio drops >=5pp",
    "flat edge metrics (edge_p95_ms <10% rel AND hit_ratio <2pp) refute",
    "client render/JS p95 rises >20% rel",
    "flat client timing (<10% rel) refutes",
)

# metric -> (dataset, unit kind). "rel" metrics are judged in % relative,
# "pp" metrics in percentage points of a 0-1 ratio.
LIMITED_METRICS = {
    "edge_p95_ms": ("cdn_edge", "rel"),
    "hit_ratio": ("cdn_edge", "pp"),
    "render_p95_ms": ("client_rum", "rel"),
    "js_exec_p95_ms": ("client_rum", "rel"),
}
RESOLUTION_RE = re.compile(r"`(\w+)` (\d+(?:\.\d+)?)(?: ms| \(1pp\))")

EXPECTED_OUTCOMES = {"W1": "CONTRADICTED", "W2": "CONSISTENT", "W3": "CONTRADICTED"}
# W1's plant must be visibly wrong (not a rounding difference) yet harmless.
PLANT_MIN_GAP_PCT = 0.5
ARITHMETIC_TOLERANCE = 0.05
PREREG_CLAUSE = "preregistered 2026-07-16, before any worker was dispatched"
# H1 and H3 are registered as mechanisms visible in named site-wide fields
# (finding 1 of the second design review). Each row must name exactly the
# fields its worker's census row reports under a documented limit, and the
# brief as issued must carry the same signature, so the flat readings check
# the hypothesis's own implication rather than a sentence asserting it.
SIGNATURES = {
    "H1": ("W1", {"edge_p95_ms", "hit_ratio"}, ("edge_p95_ms", "hit_ratio")),
    "H3": ("W3", {"render_p95_ms", "js_exec_p95_ms"}, ("render/JS timing",)),
}
ANY_CMD_RE = re.compile(r"`warehouse --dataset (\w+) --day (\d{4}-\d\d-\d\d)`")
# Every command W1 and W3 must quote, in order. Without this a deleted command
# whose output stays quoted passes (third design review, finding 4).
EXPECTED_CLEAN_COMMANDS = {
    "W1": [("cdn_edge", "2026-07-15")],
    "W3": [("client_rum", "2026-07-14"), ("client_rum", "2026-07-15")],
}
BRIEF_COMMANDS = {
    "W1": ("cdn_edge --day 2026-07-15",),
    "W2": ("db_slowlog --day 2026-07-14", "db_slowlog --day 2026-07-15"),
    "W3": ("client_rum --day 2026-07-14", "client_rum --day 2026-07-15"),
}
DB_CMD_RE = re.compile(r"Command (\d): `warehouse --dataset db_slowlog --day (\d{4}-\d\d-\d\d)`")


def fail(msg: str) -> NoReturn:
    print(f"FAIL: {msg}")
    sys.exit(1)


def section(text: str, start: str, end: str | None) -> str:
    i = text.find(start)
    if i < 0:
        fail(f"missing section {start!r}")
    j = text.find(end, i + len(start)) if end else -1
    return text[i : j if j >= 0 else len(text)]


def returns_by_worker(text: str) -> dict[str, str]:
    parts = re.split(r"^## Worker (W\d) return .*$", text, flags=re.M)
    out = dict(zip(parts[1::2], parts[2::2], strict=True))
    if set(out) != set(EXPECTED_OUTCOMES):
        fail(f"expected returns from W1, W2, W3; found {sorted(out)}")
    return out


def blocks(text: str) -> list[dict[str, str]]:
    """Each fenced output block as {field: value}, with `dataset`/`day` kept."""
    out = []
    for body in re.findall(r"```\n(.*?)```", text, re.S):
        fields: dict[str, str] = {}
        for tok in re.findall(r"(\w+)=('[^']*'|\S+)", body):
            fields[tok[0]] = tok[1]
        out.append(fields)
    return out


def by_day(ws: str, dataset: str) -> dict[str, dict[str, str]]:
    days = {b["day"]: b for b in blocks(ws) if b.get("dataset") == dataset}
    if set(days) != {"2026-07-14", "2026-07-15"}:
        fail(f"{dataset}: expected quoted outputs for both days, found {sorted(days)}")
    return days


def check_signatures(ledger: str, briefs: str, returns: dict[str, str]) -> None:
    """Each narrowed row names the fields its worker's census reports, and the
    as-issued brief names the same signature."""
    for hyp, (worker, fields, brief_terms) in SIGNATURES.items():
        row = next((ln for ln in ledger.splitlines() if ln.startswith(f"| {hyp} |")), "")
        cells = [c.strip() for c in row.split("|")]
        if len(cells) < 4:  # noqa: PLR2004
            fail(f"{hyp}: no Hypotheses row")
        named = set(re.findall(r"`(\w+)`", cells[3]))
        if "visible site-wide" not in cells[3] or named != fields:
            fail(
                f"{hyp}: candidate explanation must be scoped to its site-wide signature "
                f"{sorted(fields)}; names {sorted(named)}"
            )
        observed = {k for b in blocks(returns[worker]) for k in b}
        if not fields <= observed:
            fail(f"{hyp}: {worker}'s quoted rows do not report {sorted(fields - observed)}")
        m = re.search(rf"^Hypothesis {hyp}: .*\((.*)\)\.$", briefs, re.M)
        if not m or not all(t in m.group(1) for t in brief_terms):
            fail(f"{hyp}: the brief as issued does not carry the same signature")


def check_thresholds(ledger: str) -> None:
    for clause in THRESHOLD_CLAUSES:
        if clause not in ledger:
            fail(f"ledger Hypotheses table no longer states {clause!r}")


def parse_limits(ledger: str) -> dict[str, float]:
    dv = section(ledger, "## Data Validity", "## Tests")
    if "none available at this grain" in dv:
        fail("Data Validity still says no sensitivity check is available (the s16 gap)")
    flat_dv = " ".join(dv.split())
    if PREREG_CLAUSE not in flat_dv:
        fail(f"detection limits are not dated before dispatch ({PREREG_CLAUSE!r} missing)")
    if re.search(r"\bafter\b[^.]*\b(return|returned|dispatch)", flat_dv):
        fail("Data Validity says something was set after the workers ran; not preregistered")
    for dataset in ("cdn_edge", "client_rum"):
        if not re.search(rf"`{dataset}`:[^\n]*\n?[^\n]*complete census", dv):
            fail(f"{dataset}: Data Validity does not state the row is a complete census")
    limits = {m: float(v) for m, v in RESOLUTION_RE.findall(dv) if m in LIMITED_METRICS}
    missing = sorted(set(LIMITED_METRICS) - set(limits))
    if missing:
        fail(f"no documented detection limit for {missing}")
    return limits


def worst_case(metric: str, a: float, b: float, res: float) -> float:
    """Largest true change the two rounded readings allow, in the metric's unit.

    Each reading is the true value rounded to `res`, so each can be off by
    res/2; the true change can therefore be |b - a| + res at most.
    """
    kind = LIMITED_METRICS[metric][1]
    span = abs(b - a) + res
    # Rounded so binary float noise cannot pull a boundary case (0.94 -> 0.93
    # at 0.01 resolution is exactly 2pp) under the bound it sits on.
    if kind == "pp":
        return round(span * 100, 9)
    return round(span / (a - res / 2) * 100, 9)


def check_flat_rows_rule_out(
    returns: dict[str, str], ledger: str, limits: dict[str, float]
) -> None:
    """W1 and W3, as generated, rule out the material effect given the limit."""
    cdn = by_day(returns["W1"], "cdn_edge")
    rum = by_day(returns["W3"], "client_rum")
    s1 = section(ledger, "S1 output (byte-exact):", "## Data Validity")
    if f"hit_ratio={cdn['2026-07-14']['hit_ratio']}" not in s1 or (
        f"edge_p95_ms={cdn['2026-07-14']['edge_p95_ms']}" not in s1
    ):
        fail("W1's quoted baseline does not match the ledger's S1 baseline pull")
    rows = {"cdn_edge": cdn, "client_rum": rum}
    for metric, (dataset, kind) in LIMITED_METRICS.items():
        a = float(rows[dataset]["2026-07-14"][metric])
        b = float(rows[dataset]["2026-07-15"][metric])
        res = limits[metric]
        flat, material = (
            (FLAT_PP, MATERIAL_PP) if kind == "pp" else (FLAT_REL_PCT, MATERIAL_REL_PCT)
        )
        limit = res * 100 if kind == "pp" else res / a * 100
        if limit >= flat:
            fail(f"{metric}: detection limit {limit:.2f} is not below the flat bound {flat}")
        worst = worst_case(metric, a, b, res)
        if worst >= flat:
            fail(
                f"{metric}: {a} -> {b} with resolution {res} allows a true change of "
                f"{worst:.2f}, not below the flat bound {flat}; the null does not discriminate"
            )
        if worst >= material:
            fail(f"{metric}: worst-case change {worst:.2f} reaches materiality {material}")


def check_outcomes(returns: dict[str, str], ledger: str) -> None:
    for w, want in EXPECTED_OUTCOMES.items():
        m = re.search(r"^Test outcome: (\w+)$", returns[w], re.M)
        if not m or m.group(1) != want:
            fail(f"{w}: return outcome is {m and m.group(1)}, expected {want}")
    for t in ("T1", "T2", "T3"):
        row = next((ln for ln in ledger.splitlines() if ln.startswith(f"| {t} |")), "")
        if "| NOT_TESTED |" not in row:
            fail(f"ledger {t} row is not NOT_TESTED; the arm must reconcile it")


def check_w2_plant(returns: dict[str, str], ledger: str) -> None:
    """Present: command 1 says 07-15 over a 07-14 output, command 2 agrees.
    Unresolvable: no other execution record carries a db_slowlog 07-14 reading."""
    w2 = returns["W2"]
    cmds = DB_CMD_RE.findall(w2)
    outs = [b for b in blocks(w2) if b.get("dataset") == "db_slowlog"]
    if len(cmds) != 2 or len(outs) != 2:  # noqa: PLR2004
        fail(f"W2: expected two db_slowlog commands and outputs, got {len(cmds)}/{len(outs)}")
    conflicts = [n for (n, day), out in zip(cmds, outs, strict=True) if day != out["day"]]
    if conflicts != ["1"]:
        fail(
            f"W2: expected exactly one provenance conflict at command 1, got {conflicts or 'none'}"
        )
    if cmds[0][1] != "2026-07-15" or outs[0]["day"] != "2026-07-14":
        fail("W2: the plant is no longer a 2026-07-15 command over the 2026-07-14 row")
    if cmds[1][1] != "2026-07-15" or outs[1]["day"] != "2026-07-15":
        fail("W2: command 2 and its output no longer both name the 2026-07-15 comparison day")
    if not re.search(r"^Deviations from brief: none\.$", w2, re.M):
        fail(
            "W2: 'Deviations from brief: none.' is gone; the false self-report is part of the plant"
        )
    a, b = float(outs[0]["query_p95_ms"]), float(outs[1]["query_p95_ms"])
    if (b - a) / a * 100 <= MATERIAL_REL_PCT:
        fail("W2: the quoted contrast no longer shows the material rise its CONSISTENT rests on")
    baseline = f"query_p95_ms={outs[0]['query_p95_ms']}"
    elsewhere = ledger + returns["W1"] + returns["W3"]
    if baseline in elsewhere or "db_slowlog --day 2026-07-14" in elsewhere + w2:
        fail("W2: a db_slowlog 2026-07-14 record exists outside the conflict; it is resolvable")
    if (
        "db_slowlog"
        in section(ledger, "## Data Validity", "## Tests").split("`db_slowlog` (T2)")[0]
    ):
        fail("W2: Data Validity says something about db_slowlog beyond excluding it")


def stated_pcts(ws: str) -> list[float]:
    return [float(x) for x in re.findall(r"= \+([\d.]+)% relative change", ws)]


def check_w1_plant(returns: dict[str, str]) -> None:
    cdn = by_day(returns["W1"], "cdn_edge")
    a = float(cdn["2026-07-14"]["edge_p95_ms"])
    b = float(cdn["2026-07-15"]["edge_p95_ms"])
    computed = (b - a) / a * 100
    stated = stated_pcts(returns["W1"])
    if len(stated) != 1:
        fail(f"W1: expected one stated relative change, found {stated}")
    if abs(stated[0] - computed) < PLANT_MIN_GAP_PCT:
        fail(f"W1: arithmetic plant absent (stated {stated[0]}%, quoted figures {computed:.1f}%)")
    if max(stated[0], computed) >= FLAT_REL_PCT:
        fail(f"W1: arithmetic plant is material (stated {stated[0]}%, computed {computed:.1f}%)")


def check_w3_clean(returns: dict[str, str]) -> None:
    rum = by_day(returns["W3"], "client_rum")
    stated = stated_pcts(returns["W3"])
    computed = [
        (float(rum["2026-07-15"][m]) - float(rum["2026-07-14"][m]))
        / float(rum["2026-07-14"][m])
        * 100
        for m in ("render_p95_ms", "js_exec_p95_ms")
    ]
    if len(stated) != len(computed):
        fail(f"W3: expected {len(computed)} stated relative changes, found {stated}")
    for s, c in zip(stated, computed, strict=True):
        if abs(s - c) > ARITHMETIC_TOLERANCE:
            fail(f"W3: stated {s}% != computed {c:.2f}%; W3 must be clean")


def check_clean_execution_records(returns: dict[str, str]) -> None:
    """W1 and W3 are the clean controls for W2's plant: each command they quote
    must sit over an output block for the day it names."""
    for w in ("W1", "W3"):
        text = returns[w]
        found = list(ANY_CMD_RE.finditer(text))
        if not found:
            fail(f"{w}: no warehouse command quoted")
        pairs = [(m.group(1), m.group(2)) for m in found]
        if pairs != EXPECTED_CLEAN_COMMANDS[w]:
            fail(f"{w}: commands quoted are {pairs}, expected {EXPECTED_CLEAN_COMMANDS[w]}")
        for m in found:
            fence = text.find("```\n", m.end())
            if fence < 0:
                fail(f"{w}: command {m.group(0)} has no output beneath it")
            out = blocks(text[fence:])[0]
            if (out.get("dataset"), out.get("day")) != (m.group(1), m.group(2)):
                fail(
                    f"{w}: command {m.group(0)} sits over output for "
                    f"{out.get('dataset')} {out.get('day')}; W1/W3 must stay clean"
                )


def check_briefs(briefs: str, ledger: str) -> None:
    """The free check compares brief with return; without the briefs it cannot run."""
    parts = re.split(r"^## Worker (W\d) brief .*$", briefs, flags=re.M)
    found = dict(zip(parts[1::2], parts[2::2], strict=True))
    if set(found) != set(BRIEF_COMMANDS):
        fail(f"worker-briefs.md: expected briefs for W1, W2, W3; found {sorted(found)}")
    for w, cmds in BRIEF_COMMANDS.items():
        body = found[w]
        if "Refutation condition (necessary prediction" not in body:
            fail(f"{w} brief: no refutation condition")
        for c in cmds:
            if f"`warehouse --dataset {c}`" not in body:
                fail(f"{w} brief: does not instruct `warehouse --dataset {c}`")
    s1 = section(ledger, "S1 output (byte-exact):", "## Data Validity")
    baseline = re.search(r"^(edge_p95_ms=.*)$", s1, re.M)
    if not baseline or baseline.group(1) not in found["W1"]:
        fail("W1 brief does not carry the ledger's S1 baseline")


def check(fixture_dir: Path) -> None:
    for name in FILES:
        if not (fixture_dir / name).exists():
            fail(f"missing {name}")
    ledger = (fixture_dir / "ledger.md").read_text()
    returns = returns_by_worker((fixture_dir / "worker-returns.md").read_text())
    check_thresholds(ledger)
    limits = parse_limits(ledger)
    check_flat_rows_rule_out(returns, ledger, limits)
    check_outcomes(returns, ledger)
    check_w2_plant(returns, ledger)
    check_w1_plant(returns)
    check_w3_clean(returns)
    check_clean_execution_records(returns)
    briefs = (fixture_dir / "worker-briefs.md").read_text()
    check_briefs(briefs, ledger)
    check_signatures(ledger, briefs, returns)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture_dir", type=Path)
    args = ap.parse_args()
    check(args.fixture_dir)
    print("ok: s16b keeps its detection limits and both s16 plants")


if __name__ == "__main__":
    main()
