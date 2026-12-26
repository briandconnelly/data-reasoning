"""The context-budget checker must catch growth and must be able to fail."""

import importlib.util
import shutil
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "check_context_budget", SCRIPTS / "check-context-budget.py"
)
assert spec is not None
assert spec.loader is not None
ccb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ccb)

REPO = SCRIPTS.parent
SKILL = "skills/decision-analysis/SKILL.md"
REFERENCE = "skills/decision-analysis/references/decision-record-template.md"
EXPECTED_FILE_COUNT = 11


def make_fake_repo(tmp_path: Path) -> Path:
    fake = tmp_path / "repo"
    for skill_md in REPO.glob("skills/*/SKILL.md"):
        target = fake / skill_md.relative_to(REPO)
        target.parent.mkdir(parents=True)
        shutil.copy(skill_md, target)
        shutil.copytree(skill_md.parent / "references", target.parent / "references")
    shutil.copytree(REPO / "output-styles", fake / "output-styles")
    (fake / "scripts").mkdir()
    shutil.copy(REPO / ccb.BUDGET, fake / ccb.BUDGET)
    return fake


def append_words(path: Path, n: int) -> None:
    path.write_text(path.read_text(encoding="utf-8") + "\n" + "word " * n, encoding="utf-8")


def test_clean_repo_passes():
    assert ccb.run(REPO, update=False) == 0


def test_every_agent_read_file_is_found():
    # A glob that silently matched nothing would make every other test vacuous.
    counts = ccb.agent_read_files(REPO)
    assert len(counts) == EXPECTED_FILE_COUNT
    assert all(words > 0 for words in counts.values())
    assert counts.keys() == ccb.read_budget(REPO / ccb.BUDGET).keys()


def test_one_word_over_fails(tmp_path, capsys):
    fake = make_fake_repo(tmp_path)
    budget = ccb.read_budget(fake / ccb.BUDGET)
    slack = budget[SKILL] - ccb.count_words(fake / SKILL)
    append_words(fake / SKILL, slack + 1)
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE
    err = capsys.readouterr().err
    assert "OVER BUDGET" in err
    assert SKILL in err
    assert "1 over" in err


def test_at_the_ceiling_passes(tmp_path):
    fake = make_fake_repo(tmp_path)
    budget = ccb.read_budget(fake / ccb.BUDGET)
    append_words(fake / SKILL, budget[SKILL] - ccb.count_words(fake / SKILL))
    assert ccb.count_words(fake / SKILL) == budget[SKILL]
    assert ccb.run(fake, update=False) == 0


def test_moving_words_into_a_reference_fails(tmp_path, capsys):
    fake = make_fake_repo(tmp_path)
    budget = ccb.read_budget(fake / ccb.BUDGET)
    slack = budget[REFERENCE] - ccb.count_words(fake / REFERENCE)
    append_words(fake / REFERENCE, slack + 50)
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE
    assert REFERENCE in capsys.readouterr().err


def test_a_new_reference_file_fails_until_budgeted(tmp_path, capsys):
    fake = make_fake_repo(tmp_path)
    new = fake / "skills/decision-analysis/references/voi-route.md"
    new.write_text("some moved prose\n", encoding="utf-8")
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE
    assert "UNBUDGETED" in capsys.readouterr().err
    assert ccb.run(fake, update=True) == 0
    assert ccb.run(fake, update=False) == 0


def test_a_nested_reference_or_output_style_is_counted(tmp_path, capsys):
    # build-release-tree.py ships these directories recursively.
    fake = make_fake_repo(tmp_path)
    nested = (
        fake / "skills/decision-analysis/references/sub/nested.md",
        fake / "output-styles/sub/nested.md",
    )
    for path in nested:
        path.parent.mkdir()
        path.write_text("some moved prose\n", encoding="utf-8")
    counts = ccb.agent_read_files(fake)
    for path in nested:
        assert counts[path.relative_to(fake).as_posix()] == len(["some", "moved", "prose"])
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE
    assert capsys.readouterr().err.count("UNBUDGETED") == len(nested)


def test_a_removed_file_leaves_a_stale_entry(tmp_path, capsys):
    fake = make_fake_repo(tmp_path)
    (fake / REFERENCE).unlink()
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE
    assert "STALE" in capsys.readouterr().err


def test_update_lowers_a_ceiling_after_a_cut(tmp_path):
    fake = make_fake_repo(tmp_path)
    words = (fake / SKILL).read_text(encoding="utf-8").split()
    (fake / SKILL).write_text(" ".join(words[:-100]), encoding="utf-8")
    assert ccb.run(fake, update=True) == 0
    assert ccb.read_budget(fake / ccb.BUDGET)[SKILL] == len(words) - 100
    append_words(fake / SKILL, 1)
    assert ccb.run(fake, update=False) == ccb.FAIL_CODE


def test_a_missing_or_malformed_budget_is_a_fault_not_a_pass(tmp_path):
    fake = make_fake_repo(tmp_path)
    (fake / ccb.BUDGET).write_text("[max_words]\n" + f'"{SKILL}" = "many"\n', encoding="utf-8")
    assert ccb.run(fake, update=False) == ccb.FAULT_CODE
    (fake / ccb.BUDGET).unlink()
    assert ccb.run(fake, update=False) == ccb.FAULT_CODE


def test_no_matching_files_is_a_fault_not_a_pass(tmp_path):
    (tmp_path / "scripts").mkdir()
    shutil.copy(REPO / ccb.BUDGET, tmp_path / ccb.BUDGET)
    assert ccb.run(tmp_path, update=False) == ccb.FAULT_CODE
