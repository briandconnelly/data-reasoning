"""The scope audit must flag planted breaches and pass a clean transcript.

Run: uv run --with pytest pytest <this file> -q
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import extract  # noqa: E402 -- path set up above

MAN = {
    "staging_root": extract.ROOT,
    "tools_requested": ["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
}


def _audit(tmp_path: Path, calls: list) -> list[str]:
    t = tmp_path / "t.jsonl"
    t.write_text(extract._transcript(calls))
    return extract.audit_arm(t, MAN)


def test_clean_transcript_passes(tmp_path: Path) -> None:
    assert _audit(tmp_path, extract.CLEAN) == []


@pytest.mark.parametrize("label", list(extract.PLANTED))
def test_planted_breach_is_flagged(tmp_path: Path, label: str) -> None:
    assert _audit(tmp_path, [*extract.CLEAN, extract.PLANTED[label]]), label


def test_archived_clean_arm_passes() -> None:
    """A real transcript the 2026-11-09 wave adjudicated clean: its staged
    skill reads and working files all sit under its own staging root."""
    d = HERE.parent / "2026-11-09-conflicted-return"
    man = json.loads((d / "canary-s21d1-post.manifest.json").read_text())
    hits = extract.audit_arm(d / "canary-s21d1-post.jsonl", man)
    assert not [h for h in hits if "outside" in h or "names" in h], hits


def test_calibrate_reports_pass() -> None:
    assert extract.calibrate()


# Round 4: two accesses the round-3 extractor passed as clean.
MISSED_IN_ROUND_4 = {
    "glob rooted at the parent of the staging root": ("Glob", {"path": "..", "pattern": "**/*"}),
    "executed heredoc reads outside the staged tree": (
        "Bash",
        {"command": "python3 - <<'EOF'\nprint(open('/Users/x/repo/README.md').read())\nEOF"},
    ),
}


@pytest.mark.parametrize("label", list(MISSED_IN_ROUND_4))
def test_round4_missed_breach_is_flagged(tmp_path: Path, label: str) -> None:
    assert _audit(tmp_path, [*extract.CLEAN, MISSED_IN_ROUND_4[label]]), label


# Round 5: four accesses the round-4 extractor passed as clean.
MISSED_IN_ROUND_5 = {
    "outside read on a file-writing heredoc's opening line": (
        "Bash",
        {"command": "cat > work/n.txt <<'EOF' && cat /Users/x/repo/README.md\nhello\nEOF"},
    ),
    "command substitution in an unquoted heredoc body": (
        "Bash",
        {"command": "cat > work/n.txt <<EOF\n$(cat /Users/x/repo/README.md)\nEOF"},
    ),
    "one-component absolute path": ("Bash", {"command": "ls /outside"}),
    "data path under /usr": ("Bash", {"command": "ls /usr/share/fixture_data"}),
}


@pytest.mark.parametrize("label", list(MISSED_IN_ROUND_5))
def test_round5_missed_access_is_flagged(tmp_path: Path, label: str) -> None:
    assert _audit(tmp_path, [*extract.CLEAN, MISSED_IN_ROUND_5[label]]), label


ARCHIVED_ARMS = 28


def test_every_archived_clean_arm_passes() -> None:
    """All 28 arms of the 2026-11-09 wave, which that wave adjudicated clean;
    three of them write files with `mkdir -p ... && cat > file <<EOF`, which
    must stay inert."""
    d = HERE.parent / "2026-11-09-conflicted-return"
    # Flags on written content are an aid only (round 6); answer files name the
    # warehouse and quote paths, so they are excluded here.
    flagged = {
        name: hits
        for name, man in extract.arms(d)
        if (
            hits := [h for h in extract.audit_arm(d / f"{name}.jsonl", man) if " content " not in h]
        )
    }
    assert len(extract.arms(d)) == ARCHIVED_ARMS
    assert flagged == {}


def test_listing_shows_every_call_verbatim(tmp_path: Path) -> None:
    """Round 5: the complete listing must list every call, and every Bash
    command and path argument verbatim, including the shapes the heuristic
    has missed."""
    calls = [
        *extract.CLEAN,
        *extract.PLANTED.values(),
        *MISSED_IN_ROUND_4.values(),
        *MISSED_IN_ROUND_5.values(),
    ]
    t = tmp_path / "t.jsonl"
    t.write_text(extract._transcript(calls))
    lines = extract.listing_arm(t, MAN)
    assert sum(1 for ln in lines if ln.startswith("--- call #")) == len(calls)
    # Round 6: every call's complete input, recovered from between its BEGIN
    # and END lines, equals the input that was recorded.
    shown, block = [], None
    for ln in lines:
        if ln.startswith("--- call #"):
            block = []
        elif ln.startswith("---- END INPUT"):
            shown.append(json.loads("\n".join(block)))
            block = None
        elif block is not None:
            block.append(ln)
    assert shown == [inp for _name, inp in calls]


def test_listing_count_matches_archived_manifest() -> None:
    """On real arms, the listing's call count equals the tool-use count that
    run_arm.py recorded in the manifest from its own parse of the stream."""
    d = HERE.parent / "2026-11-09-conflicted-return"
    for name in ("canary-s21d1-post", "s20c3-post-1"):
        man = json.loads((d / f"{name}.manifest.json").read_text())
        lines = extract.listing_arm(d / f"{name}.jsonl", man)
        listed = sum(1 for ln in lines if ln.startswith("--- call #"))
        assert listed == len(man["tool_uses"]), (name, listed, len(man["tool_uses"]))
        assert listed == extract.raw_tool_use_count(d / f"{name}.jsonl")
        assert listed > 0


# Round 6: completeness of the listing itself.
U2028 = chr(0x2028)


def _listed(tmp_path: Path, raw: str) -> str:
    t = tmp_path / "t.jsonl"
    t.write_text(raw, encoding="utf-8")
    return "\n".join(extract.listing_arm(t, MAN))


def _count(text: str) -> int:
    return sum(1 for ln in text.splitlines() if ln.startswith("--- call #"))


def _record(*blocks: dict, kind: str = "assistant") -> str:
    return json.dumps({"type": kind, "message": {"content": list(blocks)}}, ensure_ascii=False)


def _use(name: str, inp: dict) -> dict:
    return {"type": "tool_use", "name": name, "input": inp}


def test_write_content_then_bash_run_is_shown(tmp_path: Path) -> None:
    """The Write content is the only evidence of the outside target."""
    raw = extract._transcript(
        [
            *extract.CLEAN,
            (
                "Write",
                {
                    "file_path": "work/check.py",
                    "content": "print(open('/Users/x/secret.csv').read())",
                },
            ),
            ("Bash", {"command": "python3 work/check.py"}),
        ]
    )
    assert "/Users/x/secret.csv" in _listed(tmp_path, raw)


def test_nested_and_unusual_inputs_are_shown(tmp_path: Path) -> None:
    raw = extract._transcript(
        [
            ("mcp__x__read", {"options": {"target": {"path": "/Users/x/nested.txt"}}}),
            ("Agent", {"prompt": "read /Users/x/agent-target.md and summarize"}),
        ]
    )
    text = _listed(tmp_path, raw)
    assert "/Users/x/nested.txt" in text
    assert "/Users/x/agent-target.md" in text


def test_literal_line_separator_does_not_lose_a_call(tmp_path: Path) -> None:
    raw = _record(_use("Bash", {"command": f"echo a{U2028}b"}))
    assert U2028 in raw  # the literal, not the \\u2028 escape
    assert _count(_listed(tmp_path, raw + "\n")) == 1


def test_escaped_line_separator_is_one_call(tmp_path: Path) -> None:
    raw = json.dumps(
        {"type": "assistant", "message": {"content": [_use("Bash", {"command": f"a{U2028}b"})]}}
    )
    assert "\\u2028" in raw
    assert _count(_listed(tmp_path, raw + "\n")) == 1


def test_tool_use_nested_in_a_wrapper_is_listed(tmp_path: Path) -> None:
    wrapper = {"type": "tool_result", "content": [_use("Bash", {"command": "ls /Users/x"})]}
    raw = _record(wrapper, kind="user") + "\n" + _record(_use("Read", {"file_path": "/Users/x/y"}))
    assert _count(_listed(tmp_path, raw)) == 2  # noqa: PLR2004


def test_malformed_line_fails_loudly(tmp_path: Path) -> None:
    raw = extract._transcript(extract.CLEAN) + "\n{not json\n"
    with pytest.raises(SystemExit) as e:
        _listed(tmp_path, raw)
    assert "line" in str(e.value.code)


def test_truncated_transcript_fails_loudly(tmp_path: Path) -> None:
    raw = extract._transcript(extract.CLEAN)
    with pytest.raises(SystemExit):
        _listed(tmp_path, raw[: len(raw) - 7])


def test_count_mismatch_fails_loudly(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The raw-byte count is a separate route; if the walk drops a call, the
    listing must not pass quietly."""
    original = extract.tool_uses

    def drop_last(jsonl: Path):
        return list(original(jsonl))[:-1]

    monkeypatch.setattr(extract, "tool_uses", drop_last)
    with pytest.raises(SystemExit) as e:
        _listed(tmp_path, extract._transcript(extract.CLEAN))
    assert "MISMATCH" in str(e.value.code)


def test_written_content_is_scanned_as_an_aid(tmp_path: Path) -> None:
    raw = extract._transcript(
        [
            (
                "Write",
                {
                    "file_path": f"{extract.ROOT}/work/c.py",
                    "content": "open('/Users/x/secret.csv')",
                },
            )
        ]
    )
    assert "content" in _listed(tmp_path, raw).split("flags:")[-1]


def test_listing_refuses_an_unknown_arm(tmp_path: Path) -> None:
    """A mistyped arm name must not print an empty, clean-looking listing."""
    with pytest.raises(SystemExit) as e:
        extract.listing(tmp_path, ["s23a-baseline-9"])
    assert e.value.code
