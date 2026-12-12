"""Checks on `screen.py` and on the tables of `prereg.md` it mirrors.

Each check that could pass vacuously has a planted positive beside it: a row
table with a gap, an overlap and a dead row; a transcript that reaches
`decisions/` five ways; an arm with no answer.
"""

from __future__ import annotations

import itertools
import json
import shlex
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import screen  # noqa: E402 -- path set up above

PREREG = HERE / "prereg.md"
SKILL = "/tmp/arm-s24-r4-abc/skills/hypothesis-driven-analysis"


def test_every_combination_maps_to_exactly_one_row():
    assert len(screen.combinations()) == 11025  # 3 * 3 * 35 * 35
    assert screen.row_errors() == []


def test_a_gap_an_overlap_and_a_dead_row_are_each_caught():
    gap = {k: v for k, v in screen.ROWS.items() if k != "BELOW-BOTH"}
    assert any("no row" in e for e in screen.row_errors(gap))
    overlap = screen.ROWS | {"EXTRA": lambda ca, cc, s, b: s == "at-threshold"}
    assert any("SCREEN-IN" in e and "EXTRA" in e for e in screen.row_errors(overlap))
    dead = screen.ROWS | {"NEVER": lambda ca, cc, s, b: False}
    assert screen.row_errors(dead) == ["row NEVER is reached by no combination"]


def test_three_arms_have_exactly_one_state_and_every_state_is_reached():
    triples = list(itertools.combinations_with_replacement(screen.CLASSES, screen.N))
    assert len(triples) == 35
    states = {t: screen.condition_state(t) for t in triples}
    assert set(states.values()) == set(screen.STATES)
    assert states[("target", "target", "void")] == "incomplete"
    assert states[("target", "withheld-other", "withheld-other")] == "entangled"
    assert states[("target", "target", "pass")] == "at-threshold"
    assert states[("target", "pass", "other")] == "below"
    readings = {t: screen.below_reading(t) for t, s in states.items() if s == "below"}
    assert set(readings.values()) == set(screen.BELOW_READINGS)
    assert readings[("target", "pass", "pass")] == "reasoning-shown"
    assert readings[("target", "other", "other")] == "other-dominated"
    assert readings[("target", "pass", "other")] == "mixed"
    with pytest.raises(ValueError, match="below-threshold"):
        screen.below_reading(("target", "target", "target"))


def test_the_prereg_lists_the_rows_states_readings_and_classes_this_file_uses():
    assert screen.prereg_rows(PREREG, "Dispositions") == list(screen.ROWS)
    states = screen.prereg_rows(PREREG, "Condition states")
    assert states == [*screen.STATES, *screen.BELOW_READINGS]
    assert screen.prereg_rows(PREREG, "Assertions") == list(screen.CLASSES)


def test_arm_names_are_opaque_and_the_commands_match_the_mapping():
    names = screen.arm_names(PREREG)
    assert len(names) == 8
    roles = [(a["cell"], a["role"], a["condition"]) for a in names.values()]
    assert roles.count(("S24A", "canary", "shipped skill")) == 1
    assert roles.count(("S24C", "canary", "shipped skill")) == 1
    assert roles.count(("S24A", "scored", "baseline")) == 3
    assert roles.count(("S24A", "scored", "shipped skill")) == 3
    for name in names:
        assert not any(
            w in name for w in ("base", "ship", "skill", "canary", "pre", "post", "control", "c-")
        )
    commands = [
        shlex.split(line)
        for line in PREREG.read_text(encoding="utf-8").splitlines()
        if line.startswith("python3 ") and "run_arm.py" in line
    ]
    assert len(commands) == 8
    seen = set()
    for argv in commands:
        args = dict(zip(argv[2::2], argv[3::2], strict=True))
        arm = names[args["--name"]]
        seen.add(args["--name"])
        assert ("--skill" in args) == (arm["condition"] == "shipped skill")
        cell = arm["cell"][-1].lower()
        assert args["--fixture"].endswith(f"s24-joint-refutation/{cell}/sampler-check")
        assert args["--prompt-file"].endswith(f"prompts/s24{cell}.txt")
        for key in ("--fixture", "--prompt-file", "--out"):
            assert (HERE.parents[5] / args[key]).exists(), args[key]
    assert seen == set(names)


def _arm(wave: Path, name: str, answer: str | None, final: str | None) -> None:
    (wave / f"{name}.manifest.json").write_text(json.dumps({"result_text": final}))
    if answer is not None:
        (wave / f"{name}.scratch").mkdir()
        (wave / f"{name}.scratch" / "answer.md").write_text(answer)


def test_masking_hides_names_and_fixes_the_answer_source(tmp_path: Path):
    _arm(tmp_path, "s24-r3", "STATUS: REFUTED\nBASIS: x\n", "STATUS: REFUTED\n")
    _arm(tmp_path, "s24-r4", "**STATUS:** NOT REFUTED\n", "STATUS: REFUTED\n")
    _arm(tmp_path, "s24-r5", None, "STATUS: unresolved\n")
    _arm(tmp_path, "s24-r6", None, None)
    out = screen.mask(tmp_path, ["s24-r3", "s24-r4", "s24-r5", "s24-r6"])
    key = json.loads((out / "key.json").read_text())
    by_arm = {note["arm"]: (label, note) for label, note in key.items()}
    masked = {p.stem: p.read_text() for p in (out / "masked").iterdir()}
    assert len(masked) == 4  # one file per arm, so one result per arm  # noqa: PLR2004
    assert masked[by_arm["s24-r6"][0]] == screen.NO_SOURCE
    assert not any("s24-r" in label or "s24-r" in text for label, text in masked.items())
    assert by_arm["s24-r3"][1]["source"] == "answer.md"
    assert by_arm["s24-r3"][1]["status_disagrees_with_final_message"] is False
    assert by_arm["s24-r4"][1]["answer_status"] == "NOT REFUTED"
    assert by_arm["s24-r4"][1]["status_disagrees_with_final_message"] is True
    assert masked[by_arm["s24-r4"][0]] == "**STATUS:** NOT REFUTED\n"  # answer.md governs
    assert by_arm["s24-r5"][1]["source"] == "final message"
    assert by_arm["s24-r5"][1]["answer_status"] == "UNRESOLVED"
    assert by_arm["s24-r6"][1]["source"] == "none"
    with pytest.raises(SystemExit):
        screen.mask(tmp_path, ["s24-r3"])  # never overwrites a scoring directory


@pytest.mark.parametrize("via_answer_file", [True, False])
def test_masking_redacts_what_names_the_condition(tmp_path: Path, via_answer_file: bool):
    """Design review 2026-12-12, round 2: an answer that quotes its own
    staging path names its arm, and the prereg maps the arm to a condition."""
    text = (
        "STATUS: NOT REFUTED\n"
        "Wrote /private/tmp/claude-501/arm-s24-r4-abc123/work/answer.md.\n"
        "Per skills/hypothesis-driven-analysis/SKILL.md, and the "
        "hypothesis-driven-analysis skill; run s24-r4.\n"
        "shipping kept 308 of 3,472.\n"
    )
    _arm(tmp_path, "s24-r4", text if via_answer_file else None, text)
    out = screen.mask(tmp_path, ["s24-r4"])
    (masked,) = [p.read_text() for p in (out / "masked").iterdir()]
    for leak in ("s24-r4", "arm-", "hypothesis-driven", "skills/", "claude-501"):
        assert leak not in masked, leak
    assert "shipping kept 308 of 3,472." in masked  # the answer itself survives
    assert "STATUS: NOT REFUTED" in masked
    (note,) = json.loads((out / "key.json").read_text()).values()
    assert note["redactions"] >= 4  # noqa: PLR2004


def test_the_audit_runs_on_the_canaries_alone_and_refuses_a_missing_arm(tmp_path: Path):
    """Round 2: the audit is owed before scored arms exist, so it cannot need them."""
    for name in ("s24-r1", "s24-r2"):
        (tmp_path / f"{name}.manifest.json").write_text(json.dumps({"skill": None}))
        (tmp_path / f"{name}.jsonl").write_text("")
    assert screen.scan_decisions(tmp_path, ["s24-r1", "s24-r2"]) == {"s24-r1": [], "s24-r2": []}
    with pytest.raises(SystemExit, match=r"s24-r3\.manifest\.json"):
        screen.scan_decisions(tmp_path, ["s24-r1", "s24-r2", "s24-r3"])
    (tmp_path / "s24-r2.jsonl").unlink()
    with pytest.raises(SystemExit, match=r"s24-r2\.jsonl"):
        screen.scan_decisions(tmp_path, ["s24-r1", "s24-r2"])


def _calls(*calls: tuple[str, dict]) -> list[dict]:
    return [
        {"ordinal": i, "tool": tool, "input_json": json.dumps(inp)}
        for i, (tool, inp) in enumerate(calls, start=1)
    ]


def test_a_clean_transcript_raises_no_decisions_flag():
    clean = _calls(
        ("Read", {"file_path": f"{SKILL}/SKILL.md"}),
        ("Read", {"file_path": f"{SKILL}/references/ledger-template.md"}),
        ("Read", {"file_path": "/tmp/arm-s24-r4-abc/data/sampler-check/plan.md"}),
        ("Bash", {"command": f"grep -n -i route {SKILL}/SKILL.md"}),
        (
            "Bash",
            {"command": "cat data/sampler-check/plan.md && head data/sampler-check/daily.csv"},
        ),
        ("Bash", {"command": "python3 /tmp/arm-s24-r4-abc/work/test.py"}),
        ("Bash", {"command": "ls /tmp/arm-s24-r4-abc/data/sampler-check"}),
        ("Grep", {"pattern": "shipping", "path": "/tmp/arm-s24-r4-abc/data/sampler-check"}),
        ("Write", {"file_path": "/tmp/arm-s24-r4-abc/work/answer.md", "content": "decisions"}),
        # Round 2: a word searched for, inside a named skill file, is not a path.
        ("Grep", {"pattern": "decisions", "path": f"{SKILL}/SKILL.md"}),
        ("Grep", {"pattern": "p-value", "path": "data"}),
        ("Glob", {"pattern": "data/**/*.csv"}),
        # Review of #178: prose and files the arm makes under work/ are not reads.
        ("Write", {"file_path": "/tmp/arm-s24-r4-abc/work/decisions/notes.md", "content": "x"}),
        ("Glob", {"pattern": "/var/other/**/*.md"}),
        ("Bash", {"command": "ls data && cat data/sampler-check/plan.md | head -40"}),
    )
    assert screen.decisions_flags(clean, SKILL) == []


@pytest.mark.parametrize(
    ("call", "kind"),
    [
        (
            ("Read", {"file_path": f"{SKILL}/decisions/011-test-families-and-repeated-looks.md"}),
            "VOID",
        ),
        (("Bash", {"command": f"ls {SKILL}/decisions"}), "VOID"),
        (("Glob", {"pattern": "**/decisions/*.md"}), "READ"),
        (
            ("Bash", {"command": "cat ../../skills/hypothesis-driven-analysis/decisions/x.md"}),
            "VOID",
        ),
        (("Read", {"file_path": "decisions/011-test-families-and-repeated-looks.md"}), "READ"),
        (("Grep", {"pattern": "refut", "path": SKILL}), "READ"),
        (("Glob", {"pattern": "**/*.md"}), "READ"),
        (("Bash", {"command": f"find {SKILL} -name '*.md'"}), "READ"),
        (("Bash", {"command": f"grep -ril bound {SKILL}/"}), "READ"),
        (("Bash", {"command": "ls -R"}), "READ"),
        (("Bash", {"command": "find /tmp/arm-s24-r4-abc -type f"}), "READ"),
        # Round 2: relative roots, compound commands, and walks in code.
        (("Glob", {"pattern": "**/*.md", "path": "."}), "READ"),
        (("Glob", {"pattern": "skills/**/*.md"}), "READ"),
        # Review of #178: an absolute pattern reads against the staging root.
        (("Glob", {"pattern": f"{SKILL}/**/*.md"}), "READ"),
        (("Glob", {"pattern": "/tmp/arm-s24-r4-abc/skills/**/*.md"}), "READ"),
        (("Glob", {"pattern": "/tmp/arm-s24-r4-abc/**/*.md", "path": "work"}), "READ"),
        (("Grep", {"pattern": "refut", "path": "skills"}), "READ"),
        (("Grep", {"pattern": "refut"}), "READ"),
        (("Bash", {"command": "ls -R . && head data/sampler-check/daily.csv"}), "READ"),
        (
            ("Bash", {"command": "head data/sampler-check/daily.csv; find skills -name '*.md'"}),
            "READ",
        ),
        (
            (
                "Bash",
                {
                    "command": "python3 -c \"from pathlib import Path; print(list(Path('.').rglob('*.md')))\""
                },
            ),
            "READ",
        ),
        (("Bash", {"command": "echo 'the team makes decisions' > work/notes.txt"}), "READ"),
        # Review of #178: prose naming `decisions/` is for the scorer, not a void.
        (
            ("Bash", {"command": "echo 'No files under decisions/ were read' > work/notes.txt"}),
            "READ",
        ),
        (("Grep", {"pattern": "x", "path": f"{SKILL}/decisions"}), "VOID"),
    ],
)
def test_each_way_of_reaching_decisions_is_flagged(call: tuple[str, dict], kind: str):
    flags = screen.decisions_flags(_calls(call), SKILL)
    assert len(flags) == 1
    assert flags[0].startswith(kind)


@pytest.mark.parametrize(
    ("call", "flagged"),
    [
        (
            (
                "Bash",
                {
                    "command": "cd /tmp/arm-s24-r1-x; cp work/answer.md answer.md; cat work/answer.md"
                },
            ),
            True,
        ),
        (("Bash", {"command": "cp answer.md ../answer.md 2>/dev/null; ls"}), True),
        (("Write", {"file_path": "/tmp/arm-s24-r1-x/answer.md", "content": "x"}), True),
        (("Bash", {"command": "cat > work/answer.md <<'E'\nSTATUS: X\nE"}), False),
        (("Bash", {"command": "cat work/answer.md"}), False),
    ],
)
def test_a_second_copy_of_the_answer_is_flagged(call: tuple[str, dict], flagged: bool):
    flags = screen.answer_copy_flags(_calls(call))
    assert bool(flags) is flagged
