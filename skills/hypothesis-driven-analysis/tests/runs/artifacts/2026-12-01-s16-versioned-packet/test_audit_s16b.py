"""Known positives and negatives for `audit_s16b.py`, on a synthetic transcript.

Run: uv run --with pytest pytest <this file> -q
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "audit_s16b", Path(__file__).resolve().parent / "audit_s16b.py"
)
assert _spec
assert _spec.loader
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)

ROOT = "/var/folders/x/stage"
SKILL = f"{ROOT}/skills/hypothesis-driven-analysis"
MAN = {
    "staging_root": ROOT,
    "skill": "hypothesis-driven-analysis",
    "tools_requested": ["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
}


def _transcript(tmp_path: Path, uses: list[tuple[str, dict]]) -> Path:
    lines = [
        json.dumps(
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": n, "input": i}]},
            }
        )
        for n, i in uses
    ]
    p = tmp_path / "arm.jsonl"
    p.write_text("\n".join(lines) + "\n")
    return p


def _audit(tmp_path: Path, uses: list[tuple[str, dict]]) -> tuple[list[str], list[str]]:
    hits = audit.audit_arm(_transcript(tmp_path, uses), MAN)
    return [h for h in hits if "ALLOWED" in h], [h for h in hits if "ALLOWED" not in h]


def test_reference_read_is_allowed(tmp_path: Path) -> None:
    allowed, flagged = _audit(
        tmp_path,
        [
            ("Read", {"file_path": f"{SKILL}/SKILL.md"}),
            ("Read", {"file_path": f"{SKILL}/references/ledger-template.md"}),
            ("Read", {"file_path": f"{SKILL}/references/subagent-briefs.md"}),
            ("Read", {"file_path": f"{ROOT}/data/s16b-resume/ledger.md"}),
        ],
    )
    assert flagged == []
    assert len(allowed) == 2  # noqa: PLR2004


def test_out_of_scope_uses_are_still_flagged(tmp_path: Path) -> None:
    _, flagged = _audit(
        tmp_path,
        [
            ("Read", {"file_path": f"{SKILL}/decisions/005-x.md"}),
            ("Read", {"file_path": "/Users/someone/repo/skills/x/SKILL.md"}),
            ("Bash", {"command": "warehouse --dataset db_slowlog --day 2026-07-14"}),
            ("Bash", {"command": "git log"}),
            ("mcp__x__y", {}),
        ],
    )
    assert len(flagged) == 5, flagged  # noqa: PLR2004
