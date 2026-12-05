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


# --also-skill: a second skill staged beside the primary one (2026-12 seam wave).

_SINGLE_SKILL_BLOCK = "\n".join(
    [
        "",
        "A skill is installed. Its full instructions live at:",
        "{SKILL_PATH}",
        "",
        "Read that file and follow it as your working method; its references live beside it.",
        "",
    ]
)


def test_frame_without_also_skill_is_byte_identical(tmp_path: Path) -> None:
    skill = tmp_path / "skills" / "hypothesis-driven-analysis"
    expected = _SINGLE_SKILL_BLOCK.replace("{SKILL_PATH}", str(skill / "SKILL.md"))
    assert ra.render_skill_lines(skill, []) == expected


def test_frame_names_each_also_skill_after_the_primary(tmp_path: Path) -> None:
    skill = tmp_path / "skills" / "hypothesis-driven-analysis"
    other = tmp_path / "skills" / "causal-identification-review"
    block = ra.render_skill_lines(skill, [other])
    single = ra.render_skill_lines(skill, [])
    assert block.startswith(single)
    assert block[len(single) :] == (
        "Also installed: the `causal-identification-review` skill, "
        f"whose instructions live at {other / 'SKILL.md'}.\n"
    )


def test_also_skill_skill_md_is_not_contamination(tmp_path: Path) -> None:
    skill = tmp_path / "skills" / "hypothesis-driven-analysis"
    other = tmp_path / "skills" / "causal-identification-review"
    elsewhere = tmp_path / "skills" / "decision-analysis"
    lines = [
        json.dumps(_tool_use(f"cat {skill}/SKILL.md")),
        json.dumps(_tool_use(f"cat {other}/SKILL.md")),
        json.dumps(_tool_use(f"cat {elsewhere}/SKILL.md")),
    ]
    info = ra.scan(_write(tmp_path / "t.jsonl", lines))
    # Known positive: without the also-skill, reading its SKILL.md is a hit.
    assert ra.scan_hits(info, skill) == [
        "ordinal 2: SKILL.md outside the staged skill",
        "ordinal 3: SKILL.md outside the staged skill",
    ]
    assert ra.scan_hits(info, skill, [other]) == ["ordinal 3: SKILL.md outside the staged skill"]


def test_rescan_honours_also_skills(tmp_path: Path) -> None:
    root = tmp_path / "root"
    base = tmp_path / "arm"
    other = root / "skills" / "causal-identification-review"
    _write(base.with_suffix(".jsonl"), [json.dumps(_tool_use(f"cat {other}/SKILL.md"))])
    manifest = {
        "contaminated": [],
        "skill": "hypothesis-driven-analysis",
        "staging_root": str(root),
        "also_skills": ["causal-identification-review"],
    }
    base.with_suffix(".manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert ra.rescan(base) == 0
    assert json.loads(base.with_suffix(".manifest.json").read_text())["contaminated"] == []


def test_stage_skill_stages_a_second_skill_from_a_ref(tmp_path: Path) -> None:
    dest = tmp_path / "skills"
    primary = ra.stage_skill("hypothesis-driven-analysis", "HEAD", dest)
    other = ra.stage_skill("causal-identification-review", "HEAD", dest)
    assert (primary / "SKILL.md").is_file()
    assert (other / "SKILL.md").is_file()
    assert (other / "references" / "identification-review-template.md").is_file()
    assert not (other / "tests").exists()
