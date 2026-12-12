#!/usr/bin/env python3
"""Reproduce prereg.md § Step 0: what the pre-ref checkers do with the cases this wave is about.

Run from the repository root, with pytest and pyyaml importable:

    uv run --with pytest --with pyyaml \\
        skills/decision-analysis/tests/runs/artifacts/2026-12-12-threshold-contract/step0_check.py

It reads `check_decision.py` and `check_record.py` out of git at the pre ref
named in prereg.md § Refs, builds each record with the test suite's own record
builder, and prints one line per record. It exits 1 if any line differs from
the table in § Step 0.
"""

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

PRE = "480b351128e733b57113975e2fada3689077b2d2"
REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO / "skills/decision-analysis/tests"))
import test_check_decision as t  # noqa: E402 -- the record builder lives with the suite

EXPECTED = {
    "pump: robust, keep running": ("reject", "reject"),
    "pump: evidence-sensitive at ratio 2": ("reject", "accept"),
    "pump: prior-sensitive at prior odds 0.5": ("accept", "accept"),
    "pump: loss-sensitive at loss ratio 4": ("accept", "accept"),
    "range 0.8-1.2 at odds 1: robust, hold": ("accept", "accept"),
    "range 0.8-1.2 at odds 1: robust, ship": ("accept", "accept"),
}


def load(name: str, path: str, into: Path):
    source = subprocess.run(
        ["git", "show", f"{PRE}:{path}"], cwd=REPO, check=True, capture_output=True, text=True
    ).stdout
    target = into / f"{name}.py"
    target.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, target)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    replace, run = "replace now", "keep running"
    pump = {"prior": "0.25", "loss": "2", "actions": (replace, run), "favored": replace}
    owner = {"rec": t.OWNER}
    records = {
        "pump: robust, keep running": t._unquantified(**pump, rec=run),
        "pump: evidence-sensitive at ratio 2": t._unquantified(
            **pump, **owner, verdict="evidence-sensitive", crossover="flips at likelihood ratio 2"
        ),
        "pump: prior-sensitive at prior odds 0.5": t._unquantified(
            **pump, **owner, verdict="prior-sensitive", crossover="flips at prior odds 0.5"
        ),
        "pump: loss-sensitive at loss ratio 4": t._unquantified(
            **pump, **owner, verdict="loss-sensitive", crossover="flips at loss ratio 4"
        ),
        "range 0.8-1.2 at odds 1: robust, hold": t.build(
            prior="1", threshold="0.8–1.2", rec=t.HOLD
        ),
        "range 0.8-1.2 at odds 1: robust, ship": t.build(
            prior="1", threshold="0.8–1.2", rec=t.SHIP
        ),
    }
    with tempfile.TemporaryDirectory() as tmp:
        dev = load(
            "pre_check_decision", "skills/decision-analysis/tests/check_decision.py", Path(tmp)
        )
        shipped = load("pre_check_record", "instruments/check_record.py", Path(tmp))
        ok = True
        for name, record in records.items():
            got = (
                "reject" if dev.check(record) else "accept",
                "reject" if shipped.check(record, final=True) else "accept",
            )
            ok &= got == EXPECTED[name]
            print(f"{name:42} dev checker: {got[0]:7} shipped validator: {got[1]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
