"""Exercise the wave generator against a temporary skill tree."""

import hashlib
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("new-wave.py")
SKILL = "decision-analysis"
SLUG = "2026-11-30-test-wave"
TESTS = Path("skills") / SKILL / "tests"
WAVE = TESTS / "runs" / "artifacts" / SLUG
PROMPT = b"Check the file at `{FIXTURE_PATH}/table.csv`.\r\n"


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(SCRIPT, tmp_path / "scripts" / SCRIPT.name)
    tests = tmp_path / TESTS
    packet = tests / "fixtures" / "packet"
    packet.mkdir(parents=True)
    (packet / "table.csv").write_text("amount\n5\n", encoding="utf-8")
    (tests / "fixtures" / "da-s1.txt").write_bytes(PROMPT)
    (tests / "scenarios.md").write_text(
        """\
# Scenarios

### DA-S1 — a prompt file

**Prompt:** `fixtures/da-s1.txt`
**Fixture:** `packet`

### DA-S2 — an inline prompt

**Prompt:**

> Inspect `tests/fixtures/packet/table.csv`.
> How much was billed?

### DA-S3 — missing fixture

**Prompt:** "Check this."
**Fixture:** `missing`
""",
        encoding="utf-8",
    )
    return tmp_path


def run(repo, skill=SKILL, cell="da-s1", reserve="2"):
    return subprocess.run(
        [
            sys.executable,
            str(repo / "scripts" / SCRIPT.name),
            skill,
            SLUG,
            "--cells",
            cell,
            "--controls",
            "DA-S2",
            "--pre-ref",
            "old",
            "--post-ref",
            "new",
            "--retry-reserve",
            reserve,
            "--baseline",
            "--repetitions",
            "2",
        ],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


def test_hashes_file_bytes_and_materialized_inline_prompt(repo):
    result = run(repo)
    assert result.returncode == 0, result.stderr
    prereg = (repo / WAVE / "prereg.md").read_text(encoding="utf-8")
    assert hashlib.sha256(PROMPT).hexdigest() in prereg
    assert f"`{TESTS}/fixtures/da-s1.txt`" in prereg
    path = repo / WAVE / "prompts" / "da-s2.txt"
    prompt = path.read_bytes()
    assert prompt == b"Inspect `{FIXTURE_PATH}/table.csv`.\nHow much was billed?\n"
    assert hashlib.sha256(prompt).hexdigest() in prereg
    assert f"`{TESTS}/fixtures/packet`" in prereg


def test_arm_commands_match_counts_refs_and_roles(repo):
    result = run(repo)
    assert result.returncode == 0, result.stderr
    prereg = (repo / WAVE / "prereg.md").read_text(encoding="utf-8")
    assert "| DA-S1 | 1 | 1 | 2 | 2 | 6 |" in prereg
    assert "| DA-S2 control | 1 | 0 | 1 | 1 | 3 |" in prereg
    assert "| **Total** |  |  |  |  | **11** |" in prereg
    commands = [shlex.split(line) for line in prereg.splitlines() if line.startswith("python3 ")]
    launched_arms = 9
    assert len(commands) == launched_arms
    assert len({cmd[cmd.index("--name") + 1] for cmd in commands}) == launched_arms
    assert all(cmd[3].startswith("canary-") for cmd in commands[:2])
    for cmd in commands:
        assert cmd[1] == "skills/hypothesis-driven-analysis/tests/run_arm.py"
        assert (repo / cmd[cmd.index("--fixture") + 1]).exists()
        assert (repo / cmd[cmd.index("--prompt-file") + 1]).is_file()
        if "-baseline" in cmd[3]:
            assert "--skill" not in cmd
        else:
            assert cmd[cmd.index("--skill") + 1] == SKILL
            assert cmd[cmd.index("--skill-ref") + 1] == ("old" if "-pre" in cmd[3] else "new")
    reachability = (repo / WAVE / "reachability.md").read_text(encoding="utf-8")
    assert "| DA-S2 | control |" in reachability
    assert "| DA-S3 | unselected |" in reachability


@pytest.mark.parametrize("directory", [True, False])
def test_existing_wave_is_not_overwritten(repo, directory):
    wave = repo / WAVE
    protected = wave / "prereg.md" if directory else wave
    protected.parent.mkdir(parents=True)
    protected.write_bytes(b"frozen\r\n")
    result = run(repo)
    assert result.returncode != 0
    assert "refusing to overwrite" in result.stderr
    assert protected.read_bytes() == b"frozen\r\n"


def test_unknown_skill_fails_without_creating_a_wave(repo):
    result = run(repo, skill="unknown")
    assert result.returncode != 0
    assert "unknown skill" in result.stderr
    assert not (repo / WAVE).exists()


@pytest.mark.parametrize(
    ("cell", "failure"), [("DA-S99", "unknown cell"), ("DA-S3", "no existing fixture")]
)
def test_unresolved_cell_fails_without_creating_a_wave(repo, cell, failure):
    result = run(repo, cell=cell)
    assert result.returncode != 0
    assert cell in result.stderr
    assert failure in result.stderr
    assert not (repo / WAVE).exists()


def test_negative_retry_reserve_fails(repo):
    result = run(repo, reserve="-1")
    assert result.returncode != 0
    assert "--retry-reserve must be nonnegative" in result.stderr
    assert not (repo / WAVE).exists()
