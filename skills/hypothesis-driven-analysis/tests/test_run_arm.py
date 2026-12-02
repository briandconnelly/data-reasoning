"""Tests for run_arm.py's transcript scan (#146).

run_arm is import-safe (its work is under main()), so it is loaded by path
with importlib, as test_score_ledger.py loads score_ledger.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("run_arm", HERE / "run_arm.py")
assert _spec is not None
assert _spec.loader is not None
ra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ra)

LINE_SEPARATOR = chr(0x2028)  # legal unescaped in JSON; str.splitlines() breaks on it


def _tool_use(command: str) -> dict:
    return {
        "type": "assistant",
        "message": {
            "content": [{"type": "tool_use", "name": "Bash", "input": {"command": command}}]
        },
    }


def _write(path: Path, lines: list[str]) -> Path:
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return path


def test_u2028_inside_a_command_keeps_the_record(tmp_path: Path) -> None:
    command = f"echo a{LINE_SEPARATOR}b; cat {ra.REPO}/README.md"
    line = json.dumps(_tool_use(command), ensure_ascii=False)
    assert LINE_SEPARATOR in line  # the literal separator reaches the transcript
    info = ra.scan(_write(tmp_path / "t.jsonl", [line]))
    assert info["unparsed_lines"] == []
    assert [tu["tool"] for tu in info["tool_uses"]] == ["Bash"]
    assert ra.scan_hits(info, None) == ["ordinal 1: repository path"]


def test_unreadable_lines_are_reported_and_fail_closed(tmp_path: Path) -> None:
    lines = [
        json.dumps(_tool_use("ls")),
        "{not json",
        "null",
        json.dumps(_tool_use("pwd")),
    ]
    path = _write(tmp_path / "t.jsonl", lines)
    with path.open("ab") as f:
        f.write(b'{"type": "assistant", "x": "\xe2\x80')  # cut mid-character
    info = ra.scan(path)
    assert info["unparsed_lines"] == [2, 3, 5]
    assert [tu["ordinal"] for tu in info["tool_uses"]] == [1, 2]  # scan continues past bad lines
    assert ra.scan_hits(info, None) == [
        f"transcript line {n}: unreadable record, tool calls unscanned" for n in (2, 3, 5)
    ]


def test_clean_transcript_has_no_hits(tmp_path: Path) -> None:
    lines = [json.dumps({"type": "system", "model": "m"}), "", json.dumps(_tool_use("ls")) + "\r"]
    info = ra.scan(_write(tmp_path / "t.jsonl", lines))
    assert info["model"] == "m"
    assert info["unparsed_lines"] == []
    assert ra.scan_hits(info, None) == []


def test_rescan_records_unreadable_lines(tmp_path: Path) -> None:
    base = tmp_path / "arm"
    _write(base.with_suffix(".jsonl"), [json.dumps(_tool_use("ls")), "{not json"])
    base.with_suffix(".manifest.json").write_text(
        json.dumps({"contaminated": [], "skill": None}), encoding="utf-8"
    )
    assert ra.rescan(base) == 0
    manifest = json.loads(base.with_suffix(".manifest.json").read_text(encoding="utf-8"))
    assert manifest["unparsed_lines"] == [2]
    assert manifest["contaminated"] == [
        "transcript line 2: unreadable record, tool calls unscanned"
    ]
    assert manifest["rescans"][-1]["tool_use_count"] == 1
