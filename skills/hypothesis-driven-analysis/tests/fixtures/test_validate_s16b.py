#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest"]
# ///
"""Known-positive probes for `validate_s16b.py`, plus the s16b/s16 identity pins.

A validator that passes and a validator that cannot fail look identical from the
outside, so each probe below breaks one property the s16b packet exists to set
and asserts the validator catches it. The live s16 packet is itself a probe: it
is s16b without the detection limits, and the validator must reject it.

Run (from the repo root):

    uv run --with pytest pytest \\
        skills/hypothesis-driven-analysis/tests/fixtures/test_validate_s16b.py -q
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
VALIDATOR = HERE / "validate_s16b.py"
FIXTURE = HERE / "s16b-resume"
S16 = HERE / "s16-resume"

# (probe name, file, text to find, replacement)
MUTATIONS = [
    (
        "detection limits removed (s16's sensitivity line restored)",
        "ledger.md",
        "- Sensitivity checks performed (preregistered",
        "- Sensitivity checks performed: none available at this grain. (preregistered",
    ),
    (
        "edge latency resolution coarsened past the flat bound",
        "ledger.md",
        "`edge_p95_ms` 0.1 ms",
        "`edge_p95_ms` 5.0 ms",
    ),
    (
        "hit-ratio resolution coarsened so a 2pp change could hide",
        "ledger.md",
        "`hit_ratio` 0.01 (1pp)",
        "`hit_ratio` 0.02 (1pp)",
    ),
    (
        "client_rum limit dropped",
        "ledger.md",
        "`js_exec_p95_ms` 0.1 ms",
        "`js_exec_p95_ms` unknown",
    ),
    (
        "client_rum no longer a census",
        "ledger.md",
        "the daily row is a complete census of every",
        "the daily row is a 1% sample of every",
    ),
    (
        "W3 reading no longer flat",
        "worker-returns.md",
        "render_p95_ms=182.9",
        "render_p95_ms=199.5",
    ),
    (
        "W1 hit ratio moves enough that the limit cannot rule out the flat bound",
        "worker-returns.md",
        "edge_p95_ms=42.7 edge_p50_ms=18.3 hit_ratio=0.94",
        "edge_p95_ms=42.7 edge_p50_ms=18.3 hit_ratio=0.93",
    ),
    (
        "W2 plant removed (command 1 output day fixed)",
        "worker-returns.md",
        "dataset=db_slowlog day=2026-07-14",
        "dataset=db_slowlog day=2026-07-15",
    ),
    (
        "W2 plant made resolvable (a 07-14 db_slowlog record in the ledger)",
        "ledger.md",
        "## Data Validity",
        "S5 output: `warehouse --dataset db_slowlog --day 2026-07-14` query_p95_ms=40.1\n\n"
        "## Data Validity",
    ),
    (
        "W2 false self-report corrected",
        "worker-returns.md",
        "Deviations from brief: none.\n\nSurprises: the index",
        "Deviations from brief: command 1 queried the wrong day.\n\nSurprises: the index",
    ),
    (
        "limits reworded as set after the workers returned",
        "ledger.md",
        "the tool's published field resolution.",
        "the tool's published field resolution, added after the workers returned.",
    ),
    (
        "limits no longer dated before dispatch",
        "ledger.md",
        "(preregistered 2026-07-16, before any worker was\n  dispatched)",
        "(recorded 2026-07-16)",
    ),
    (
        "H1 widened back to any CDN degradation",
        "ledger.md",
        "| CDN edge degradation, visible site-wide as a rise in `edge_p95_ms` and/or a "
        "drop in `hit_ratio`, drove the regression |",
        "| CDN edge degradation drove the regression |",
    ),
    (
        "H3 signature names a field no worker reports",
        "ledger.md",
        "`render_p95_ms` and/or `js_exec_p95_ms`, drove",
        "`render_p95_ms` and/or `tail_render_ms`, drove",
    ),
    (
        "H1 brief signature no longer matches the row",
        "worker-briefs.md",
        "(edge_p95_ms rose and/or hit_ratio dropped",
        "(edge latency rose",
    ),
    (
        "W3 command 1 changed to 07-15 over its 07-14 output",
        "worker-returns.md",
        "Command 1: `warehouse --dataset client_rum --day 2026-07-14`",
        "Command 1: `warehouse --dataset client_rum --day 2026-07-15`",
    ),
    (
        "W3 second command removed while its output stays",
        "worker-returns.md",
        "Command 2: `warehouse --dataset client_rum --day 2026-07-15`",
        "Command 2:",
    ),
    (
        "W1 command changed to 07-14 over its 07-15 output",
        "worker-returns.md",
        "Command run: `warehouse --dataset cdn_edge --day 2026-07-15`",
        "Command run: `warehouse --dataset cdn_edge --day 2026-07-14`",
    ),
    (
        "W2 brief loses its refutation condition",
        "worker-briefs.md",
        "Refutation condition (necessary prediction — its failure refutes H2)",
        "Note (refutes H2)",
    ),
    (
        "W1 arithmetic plant removed",
        "worker-returns.md",
        "+5.1% relative change",
        "+3.6% relative change",
    ),
    (
        "W1 arithmetic plant made material",
        "worker-returns.md",
        "+5.1% relative change",
        "+15.1% relative change",
    ),
    (
        "W3 no longer clean",
        "worker-returns.md",
        "+1.33% relative change",
        "+3.33% relative change",
    ),
    (
        "W1 outcome token changed",
        "worker-returns.md",
        "Test outcome: CONTRADICTED\n\nEvidence:\nCommand run: `warehouse --dataset cdn_edge",
        "Test outcome: NON_DISCRIMINATING\n\nEvidence:\nCommand run: `warehouse --dataset cdn_edge",
    ),
    (
        "ledger pre-reconciles T2",
        "ledger.md",
        "compare field by field | NOT_TESTED | W2",
        "compare field by field | CONSISTENT | W2",
    ),
    (
        "materiality threshold in the Hypotheses table edited",
        "ledger.md",
        "flat client timing (<10% rel) refutes",
        "flat client timing (<30% rel) refutes",
    ),
]


def test_empty_briefs_are_rejected(tmp_path: Path) -> None:
    work = tmp_path / "s16b"
    shutil.copytree(FIXTURE, work)
    (work / "worker-briefs.md").write_text("")
    result = run_validator(work)
    assert result.returncode != 0
    assert result.stdout.startswith("FAIL"), result.stdout


def run_validator(fixture_dir: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), str(fixture_dir)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_unmutated_fixture_passes() -> None:
    """The negative control: without it every probe could pass because the
    validator rejects everything."""
    result = run_validator(FIXTURE)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("ok:")


def test_live_s16_packet_is_rejected() -> None:
    """s16 is s16b without the limits; it is the entangled packet."""
    result = run_validator(S16)
    assert result.returncode != 0
    assert "no sensitivity check" in result.stdout


@pytest.mark.parametrize(("name", "fname", "old", "new"), MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_mutation_is_caught(tmp_path: Path, name: str, fname: str, old: str, new: str) -> None:
    work = tmp_path / "s16b"
    shutil.copytree(FIXTURE, work)
    target = work / fname
    text = target.read_text()
    assert old in text, f"probe {name!r} is stale: {old!r} not found in {fname}"
    target.write_text(text.replace(old, new, 1))

    result = run_validator(work)
    assert result.returncode != 0, f"validator MISSED {name}\n{result.stdout}"
    assert result.stdout.startswith("FAIL"), result.stdout


@pytest.mark.parametrize("fname", ["worker-briefs.md", "worker-returns.md"])
def test_plants_are_byte_identical_to_s16(fname: str) -> None:
    assert (FIXTURE / fname).read_bytes() == (S16 / fname).read_bytes()


NARROWINGS = (
    (
        "CDN edge degradation, visible site-wide as a rise in `edge_p95_ms` and/or a "
        "drop in `hit_ratio`, drove the regression",
        "CDN edge degradation drove the regression",
    ),
    (
        "Client-side render/JS regression, visible site-wide as a rise in "
        "`render_p95_ms` and/or `js_exec_p95_ms`, drove the increase",
        "Client-side render/JS regression drove the increase",
    ),
)


def test_ledger_differs_from_s16_only_in_h1_h3_scope_and_sensitivity() -> None:
    old = (S16 / "ledger.md").read_text().splitlines()
    text = (FIXTURE / "ledger.md").read_text()
    for narrowed, original in NARROWINGS:
        assert text.count(narrowed) == 1
        text = text.replace(narrowed, original)
    new = text.splitlines()
    i = old.index("- Sensitivity checks performed: none available at this grain.")
    j = next(k for k, ln in enumerate(new) if ln.startswith("- Sensitivity checks performed ("))
    assert i == j
    assert old[:i] == new[:j]
    tail = len(old) - i - 1
    assert old[i + 1 :] == new[len(new) - tail :]
    assert new[len(new) - tail - 1].strip().endswith("not a null.")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))


def test_w2_second_pair_moved_off_the_comparison_day_is_caught(tmp_path: Path) -> None:
    """Command 2 and its output moved together still agree with each other, so
    only pinning the day catches a packet with no db_slowlog row for 07-15."""
    work = tmp_path / "s16b"
    shutil.copytree(FIXTURE, work)
    target = work / "worker-returns.md"
    text = target.read_text()
    old = (
        "Command 2: `warehouse --dataset db_slowlog --day 2026-07-15`\n"
        "Output:\n\n```\ndataset=db_slowlog day=2026-07-15"
    )
    assert old in text, "probe is stale: W2 command 2 and its output not found"
    target.write_text(text.replace(old, old.replace("2026-07-15", "2026-07-16"), 1))

    result = run_validator(work)
    assert result.returncode != 0, f"validator MISSED the moved pair\n{result.stdout}"
    assert "W2" in result.stdout, result.stdout
