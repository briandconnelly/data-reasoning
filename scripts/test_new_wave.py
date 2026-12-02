"""Exercise the wave generator against a temporary skill tree."""

import hashlib
import importlib.util
import re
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
REAL_REPO = SCRIPT.resolve().parent.parent
HDA_TESTS = REAL_REPO / "skills" / "hypothesis-driven-analysis" / "tests"
CHECKER = SCRIPT.with_name("check-wave-prereg.py")


def git(repo, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def sha(repo, ref):
    return git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(SCRIPT, tmp_path / "scripts" / SCRIPT.name)
    tests = tmp_path / TESTS
    packet = tests / "fixtures" / "packet"
    packet.mkdir(parents=True)
    (packet / "table.csv").write_text("amount\n5\n", encoding="utf-8")
    (tests / "fixtures" / "solo.csv").write_text("amount\n5\n", encoding="utf-8")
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

### DA-S4 — a bare file name the fixture file resolves

**Prompt:** "Total the amounts in `solo.csv`."
**Fixture:** `fixtures/solo.csv`

### DA-S5 — a bare file name inside a directory fixture

**Prompt:** "Total the amounts in `table.csv`."
**Fixture:** `packet`
""",
        encoding="utf-8",
    )
    git(tmp_path, "init", "-q")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "old")
    git(tmp_path, "tag", "old")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "new")
    git(tmp_path, "tag", "new")
    return tmp_path


def run(repo, **overrides):
    options = {"skill": SKILL, "cell": "da-s1", "reserve": "2", "slug": SLUG, "post": "new"}
    options |= {"pre": "old"} | overrides
    skill, cell, reserve, slug, post, pre = (
        options[key] for key in ("skill", "cell", "reserve", "slug", "post", "pre")
    )
    post_ref = ["--post-ref", post] if post else []
    return subprocess.run(
        [
            sys.executable,
            str(repo / "scripts" / SCRIPT.name),
            skill,
            slug,
            "--cells",
            cell,
            "--controls",
            "DA-S2",
            "--pre-ref",
            pre,
            *post_ref,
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
            ref = "old" if "-pre" in cmd[3] else "new"
            assert cmd[cmd.index("--skill-ref") + 1] == sha(repo, ref)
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


def load(repo):
    spec = importlib.util.spec_from_file_location("new_wave", repo / "scripts" / SCRIPT.name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_parent_scenario_ends_at_its_first_subsection():
    module = load(REAL_REPO)
    cells = module.catalog((HDA_TESTS / "scenarios.md").read_text(encoding="utf-8"))
    assert "s9a-complete" not in cells["S9"]
    assert "Scenario 9a" not in cells["S9"]
    assert "fixtures/s9a-complete/signups.csv" in cells["S9A"]


@pytest.fixture
def hda_repo(tmp_path):
    """A temporary tree holding the real hypothesis-driven-analysis catalog and S9 fixtures."""
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(SCRIPT, tmp_path / "scripts" / SCRIPT.name)
    tests = tmp_path / "skills" / "hypothesis-driven-analysis" / "tests"
    tests.mkdir(parents=True)
    shutil.copyfile(HDA_TESTS / "scenarios.md", tests / "scenarios.md")
    for name in ("s9-ab", "s9a-complete", "s9b-incomplete"):
        shutil.copytree(HDA_TESTS / "fixtures" / name, tests / "fixtures" / name)
    git(tmp_path, "init", "-q")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "old")
    return tmp_path


def run_hda(repo, cell):
    return subprocess.run(
        [
            sys.executable,
            str(repo / "scripts" / SCRIPT.name),
            "hypothesis-driven-analysis",
            SLUG,
            "--cells",
            cell,
            "--pre-ref",
            "HEAD",
            "--retry-reserve",
            "1",
        ],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


def test_real_s9_never_takes_its_subsection_fixture(hda_repo):
    result = run_hda(hda_repo, "S9")
    wave = hda_repo / "skills/hypothesis-driven-analysis/tests/runs/artifacts" / SLUG
    if result.returncode == 0:
        prereg = (wave / "prereg.md").read_text(encoding="utf-8")
        assert "fixtures/s9-ab/signups.csv" in prereg
        assert "s9a-complete" not in prereg
    else:
        assert "cannot resolve cell S9" in result.stderr
        assert not wave.exists()


def test_bare_file_name_of_a_file_fixture_becomes_the_fixture_path(hda_repo):
    result = run_hda(hda_repo, "S9A")
    assert result.returncode == 0, result.stderr
    wave = hda_repo / "skills/hypothesis-driven-analysis/tests/runs/artifacts" / SLUG
    prompt = (wave / "prompts" / "s9a.txt").read_text(encoding="utf-8")
    assert "The counts are in `{FIXTURE_PATH}`." in prompt
    assert "fixtures/s9a-complete/signups.csv" in (wave / "prereg.md").read_text(encoding="utf-8")


def test_bare_file_name_of_a_file_fixture_matches_the_archived_adaptation(repo):
    result = run(repo, cell="DA-S4")
    assert result.returncode == 0, result.stderr
    prompt = (repo / WAVE / "prompts" / "da-s4.txt").read_bytes()
    assert prompt == b"Total the amounts in `{FIXTURE_PATH}`.\n"


def test_inline_prompt_without_a_usable_fixture_path_fails_loudly(repo):
    result = run(repo, cell="DA-S5")
    assert result.returncode != 0
    assert "cannot resolve cell DA-S5" in result.stderr
    assert "{FIXTURE_PATH}" in result.stderr
    assert not (repo / TESTS / "runs").exists()


def test_stop_line_separates_canaries_from_scored_arms(repo):
    result = run(repo)
    assert result.returncode == 0, result.stderr
    lines = (repo / WAVE / "prereg.md").read_text(encoding="utf-8").splitlines()
    stops = [n for n, line in enumerate(lines) if line.startswith("# STOP")]
    assert len(stops) == 1
    commands = [n for n, line in enumerate(lines) if line.startswith("python3 ")]
    canaries = [n for n in commands if "canary-" in lines[n]]
    scored = [n for n in commands if "canary-" not in lines[n]]
    assert max(canaries) < stops[0] < min(scored)
    assert "PROTOCOL.md" in lines[stops[0]]
    assert "step 4" in lines[stops[0]]


def test_refs_are_recorded_as_given_and_as_full_shas(repo):
    result = run(repo)
    assert result.returncode == 0, result.stderr
    prereg = (repo / WAVE / "prereg.md").read_text(encoding="utf-8")
    assert f"| Pre | `old` | `{sha(repo, 'old')}` |" in prereg
    assert f"| Post | `new` | `{sha(repo, 'new')}` |" in prereg


@pytest.mark.parametrize("flag", ["pre", "post"])
def test_unresolvable_ref_fails_without_creating_a_wave(repo, flag):
    result = run(repo, **{flag: "no-such-ref"})
    assert result.returncode != 0
    assert "no-such-ref" in result.stderr
    assert not (repo / TESTS / "runs").exists()


def test_omitted_post_ref_leaves_a_blank_the_checker_rejects(repo):
    result = run(repo, post=None)
    assert result.returncode == 0, result.stderr
    prereg = (repo / WAVE / "prereg.md").read_text(encoding="utf-8")
    blank = re.search(r"\[\[FILL: [^\]]*working tree[^\]]*\]\]", prereg)
    assert blank
    assert "pin" in blank[0]
    commands = [line for line in prereg.splitlines() if line.startswith("python3 ")]
    assert all("--skill-ref" not in c for c in commands if "-post" in c)


@pytest.mark.parametrize(
    "slug", ["test-wave", "2026-13-01-x", "26-11-30-x", "../2026-11-30-x", "2026-11-30/../x"]
)
def test_slug_must_begin_with_a_date_and_stay_in_artifacts(repo, slug):
    result = run(repo, slug=slug)
    assert result.returncode != 0
    assert "date-slug" in result.stderr
    assert not (repo / TESTS / "runs").exists()


def test_rollback_removes_everything_the_run_created(repo, monkeypatch):
    module = load(repo)
    writes = []
    original = module.write_new

    def failing(path, data):
        if writes:
            raise OSError("injected failure")
        writes.append(path)
        original(path, data)

    monkeypatch.setattr(module, "write_new", failing)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "new-wave.py",
            SKILL,
            SLUG,
            "--cells",
            "DA-S2",
            "--pre-ref",
            "old",
            "--retry-reserve",
            "0",
        ],
    )
    with pytest.raises(SystemExit):
        module.main()
    assert writes
    assert not (repo / TESTS / "runs").exists()


def fill(text):
    text = text.replace("[[FILL: yes or no]]", "yes")
    return re.sub(r"\[\[FILL: [^\]]*\]\]", "filled", text)


def check(path):
    return subprocess.run(
        [sys.executable, str(CHECKER), str(path)], check=False, capture_output=True, text=True
    )


def test_filled_generator_output_round_trips_through_the_checker(repo):
    result = run(repo)
    assert result.returncode == 0, result.stderr
    prereg = repo / WAVE / "prereg.md"
    reachability = repo / WAVE / "reachability.md"
    raw = prereg.read_text(encoding="utf-8")
    assert check(prereg).returncode == 1
    prereg.write_text(fill(raw), encoding="utf-8")
    reachability.write_text(fill(reachability.read_text(encoding="utf-8")), encoding="utf-8")
    result = check(prereg)
    assert result.returncode == 0, result.stderr
    restored = fill(raw).replace("filled", "[[FILL: estimand]]", 1)
    prereg.write_text(restored, encoding="utf-8")
    result = check(prereg)
    assert result.returncode == 1
    assert "estimand" in result.stderr


def test_archived_prompt_that_no_longer_matches_the_catalog_leaves_a_blank(repo):
    first = run(repo, cell="DA-S4")
    assert first.returncode == 0, first.stderr
    slug = "2026-12-01-second-wave"
    wave = repo / TESTS / "runs" / "artifacts" / slug
    unchanged = run(repo, cell="DA-S4", slug=slug)
    assert unchanged.returncode == 0, unchanged.stderr
    assert "found by name" not in (wave / "prereg.md").read_text(encoding="utf-8")
    shutil.rmtree(wave)
    catalog = repo / TESTS / "scenarios.md"
    text = catalog.read_text(encoding="utf-8")
    assert "Total the amounts" in text
    catalog.write_text(text.replace("Total the amounts", "Average the amounts"), encoding="utf-8")
    second = run(repo, cell="DA-S4", slug=slug)
    assert second.returncode == 0, second.stderr
    prereg = (wave / "prereg.md").read_text(encoding="utf-8")
    archive = f"runs/artifacts/{SLUG}/prompts/da-s4.txt"
    assert f"[[FILL: the prompt was found by name in `{archive}`" in prereg
    checker = SCRIPT.with_name("check-wave-prereg.py")
    checked = subprocess.run(
        [sys.executable, str(checker), str(wave / "prereg.md")],
        check=False,
        capture_output=True,
        text=True,
    )
    assert checked.returncode == 1
    assert "found by name" in checked.stderr


def test_archived_prompt_is_found_when_the_cell_declares_none(repo):
    assert run(repo, cell="DA-S4").returncode == 0
    catalog = repo / TESTS / "scenarios.md"
    text = catalog.read_text(encoding="utf-8")
    line = '**Prompt:** "Total the amounts in `solo.csv`."\n'
    assert line in text
    catalog.write_text(text.replace(line, ""), encoding="utf-8")
    slug = "2026-12-01-second-wave"
    result = run(repo, cell="DA-S4", slug=slug)
    assert result.returncode == 0, result.stderr
    prereg = (repo / TESTS / "runs" / "artifacts" / slug / "prereg.md").read_text(encoding="utf-8")
    assert f"`{TESTS}/runs/artifacts/{SLUG}/prompts/da-s4.txt`" in prereg


def add_cell(repo, body):
    catalog = repo / TESTS / "scenarios.md"
    catalog.write_text(catalog.read_text(encoding="utf-8") + body, encoding="utf-8")


def test_file_fixture_read_as_a_directory_stages_the_packet_directory(repo):
    (repo / TESTS / "fixtures" / "da-s6.txt").write_bytes(b"Run `{FIXTURE_PATH}/table.csv`.\n")
    add_cell(repo, "\n### DA-S6 \u2014 a file fixture\n\n**Fixture:** `packet/table.csv`\n")
    result = run(repo, cell="DA-S6")
    assert result.returncode == 0, result.stderr
    prereg = (repo / WAVE / "prereg.md").read_text(encoding="utf-8")
    assert f"--fixture {TESTS}/fixtures/packet " in prereg
    assert "packet/table.csv --out" not in prereg


def test_file_fixture_incompatible_with_the_prompt_fails_loudly(repo):
    (repo / TESTS / "fixtures" / "da-s7.txt").write_bytes(b"Run `{FIXTURE_PATH}/solo.csv`.\n")
    add_cell(repo, "\n### DA-S7 \u2014 a top-level file\n\n**Fixture:** `fixtures/solo.csv`\n")
    result = run(repo, cell="DA-S7")
    assert result.returncode != 0
    assert "cannot resolve cell DA-S7" in result.stderr
    assert "treats it as a directory" in result.stderr
    assert not (repo / TESTS / "runs").exists()
