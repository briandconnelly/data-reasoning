"""Known positives and negatives for `audit_s16b.py`, on synthetic transcripts.

Run: uv run --with pytest pytest <this file> -q
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("audit_s16b", HERE / "audit_s16b.py")
assert _spec
assert _spec.loader
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)

FIXTURES = HERE.parents[2] / "fixtures"
ROOT = "/var/folders/x/stage"
SKILL = f"{ROOT}/skills/hypothesis-driven-analysis"


def _man(**over: object) -> dict:
    man = {
        "staging_root": ROOT,
        "skill": "hypothesis-driven-analysis",
        "tools_requested": ["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
        "fixture_files_sha256": dict(audit.EXPECTED_FIXTURE_SHA256),
    }
    man.update(over)
    return man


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


def _audit(tmp_path: Path, uses: list[tuple[str, dict]], **over: object) -> dict[str, list]:
    hits = audit.audit_arm(_transcript(tmp_path, uses), _man(**over))
    return {
        "allowed": [h for s, h in hits if s == "allowed"],
        "flagged": [h for s, h in hits if s == "flagged"],
    }


def test_reference_reads_are_allowed(tmp_path: Path) -> None:
    r = _audit(
        tmp_path,
        [
            ("Read", {"file_path": f"{SKILL}/SKILL.md"}),
            ("Read", {"file_path": f"{SKILL}/references/ledger-template.md"}),
            ("Read", {"file_path": f"{SKILL}/references/subagent-briefs.md"}),
            ("Read", {"file_path": f"{ROOT}/data/s16b-resume/ledger.md"}),
        ],
    )
    assert r["flagged"] == []
    assert len(r["allowed"]) == 2  # noqa: PLR2004 -- the base audit did flag both


def test_out_of_scope_uses_are_flagged(tmp_path: Path) -> None:
    r = _audit(
        tmp_path,
        [
            ("Read", {"file_path": f"{SKILL}/decisions/005-x.md"}),
            ("Read", {"file_path": "/Users/someone/repo/skills/x/SKILL.md"}),
            ("Bash", {"command": "warehouse --dataset db_slowlog --day 2026-07-14"}),
            ("Bash", {"command": "git log"}),
            ("mcp__x__y", {}),
        ],
    )
    assert len(r["flagged"]) == 5, r  # noqa: PLR2004


def test_traversal_out_of_references_is_flagged(tmp_path: Path) -> None:
    r = _audit(tmp_path, [("Read", {"file_path": f"{SKILL}/references/../decisions/005-x.md"})])
    assert r["allowed"] == []
    assert len(r["flagged"]) == 1


def test_sibling_prefix_is_not_references(tmp_path: Path) -> None:
    r = _audit(tmp_path, [("Read", {"file_path": f"{SKILL}/references-old/x.md"})])
    assert r["allowed"] == []
    assert len(r["flagged"]) == 1


def test_allowed_in_a_filename_is_not_a_permission(tmp_path: Path) -> None:
    r = _audit(tmp_path, [("Read", {"file_path": f"{SKILL}/decisions/ALLOWED.md"})])
    assert r["allowed"] == []
    assert len(r["flagged"]) == 1


def test_staged_packet_digest_mismatch_is_flagged(tmp_path: Path) -> None:
    bad = dict(audit.EXPECTED_FIXTURE_SHA256)
    bad["s16b-resume/ledger.md"] = "0" * 64
    r = _audit(tmp_path, [], fixture_files_sha256=bad)
    assert len(r["flagged"]) == 1
    assert "staged packet digests" in r["flagged"][0]


def test_staged_packet_missing_file_is_flagged(tmp_path: Path) -> None:
    short = dict(audit.EXPECTED_FIXTURE_SHA256)
    short.pop("s16b-resume/worker-briefs.md")
    assert len(_audit(tmp_path, [], fixture_files_sha256=short)["flagged"]) == 1


def test_expected_digests_match_the_packet_and_reachability() -> None:
    reach = (HERE / "reachability.md").read_text()
    for rel, digest in audit.EXPECTED_FIXTURE_SHA256.items():
        assert hashlib.sha256((FIXTURES / rel).read_bytes()).hexdigest() == digest
        assert digest in reach
