import importlib.util
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "check-shipped-urls.py"
BASE = "https://github.com/briandconnelly/data-reasoning/blob"
# The dev commit the four scenario-catalog links are pinned to (issue #67).
# It still carries the pre-fix `blob/main/.../tests/scenarios.md` links.
PIN = "5fc87dca1358ef41173924ad0ce1ecb9ef35a4f3"
SKILLS = (
    "hypothesis-driven-analysis",
    "causal-identification-review",
    "exploratory-data-analysis",
    "decision-analysis",
)

spec = importlib.util.spec_from_file_location("check_shipped_urls", SCRIPT)
assert spec is not None
assert spec.loader is not None
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


@pytest.fixture
def tree(tmp_path):
    """A real release tree, built by the release builder itself."""
    out = tmp_path / "release"
    mod.load_builder().build(out)
    return out


def scan_with(tree: Path, text: str) -> list[str]:
    (tree / "docs" / "probe.md").write_text(text, encoding="utf-8")
    return mod.scan(tree, REPO)


def test_valid_pin_passes(tree):
    url = f"{BASE}/{PIN}/skills/hypothesis-driven-analysis/tests/scenarios.md"
    assert scan_with(tree, f"See {url}, which an install does not carry.\n") == []


def test_pinned_path_missing_at_that_sha_fails(tree):
    url = f"{BASE}/{PIN}/skills/hypothesis-driven-analysis/tests/no-such-file.md"
    failures = scan_with(tree, f"See {url}.\n")
    assert len(failures) == 1
    assert "does not exist at" in failures[0]


def test_unknown_sha_fails(tree):
    url = f"{BASE}/{'0' * 40}/README.md"
    failures = scan_with(tree, f"See {url}.\n")
    assert len(failures) == 1
    assert "does not exist at" in failures[0]


def test_main_link_to_an_unshipped_tests_path_fails(tree):
    url = f"{BASE}/main/skills/hypothesis-driven-analysis/tests/scenarios.md"
    failures = scan_with(tree, f"See {url}.\n")
    assert len(failures) == 1
    assert "not in the release tree" in failures[0]


def test_main_link_to_a_shipped_path_passes(tree):
    url = f"{BASE}/main/skills/hypothesis-driven-analysis/SKILL.md"
    assert scan_with(tree, f"See {url}.\n") == []


def test_dev_link_fails(tree):
    url = f"{BASE}/dev/skills/hypothesis-driven-analysis/tests/scenarios.md"
    failures = scan_with(tree, f"See {url}.\n")
    assert len(failures) == 1
    assert "ref `dev`" in failures[0]


def test_short_sha_fails(tree):
    url = f"{BASE}/{PIN[:7]}/skills/hypothesis-driven-analysis/tests/scenarios.md"
    failures = scan_with(tree, f"See {url}.\n")
    assert len(failures) == 1
    assert "40-hex" in failures[0]


def test_the_four_pre_fix_links_fail(tree):
    """Known positive: the SKILL.md intros as they stood at PIN, before #67's fix."""
    for skill in SKILLS:
        old = subprocess.run(
            ["git", "-C", str(REPO), "show", f"{PIN}:skills/{skill}/SKILL.md"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        (tree / "skills" / skill / "SKILL.md").write_text(old, encoding="utf-8")
    failures = mod.scan(tree, REPO)
    assert len(failures) == len(SKILLS)
    for skill, failure in zip(sorted(SKILLS), failures, strict=True):
        assert failure.startswith(f"skills/{skill}/SKILL.md:")
        assert f"blob/main/skills/{skill}/tests/scenarios.md" in failure


# The five links docs/evidence-status.md carried at 99806c7: each resolves on
# `dev` and none does in the release tree, which omits tests/ and docs/evidence/.
PRE_FIX_RELATIVE = (
    "../skills/decision-analysis/tests/scenarios.md#da-s6--routing",
    "evidence/integration/representative-v1/results.md",
    "evidence/integration/representative-v1/forced-load/results.md",
)


@pytest.mark.parametrize("target", PRE_FIX_RELATIVE)
def test_relative_link_to_an_unshipped_path_fails(tree, target):
    failures = scan_with(tree, f"see [the record]({target}) for the arms\n")
    assert len(failures) == 1
    assert "docs/probe.md:1" in failures[0]
    assert "is not in the release tree" in failures[0]


def test_relative_link_to_a_shipped_path_passes(tree):
    text = (
        "[install](installing.md#verify-a-codex-install) and "
        "[skill](../skills/decision-analysis/SKILL.md#routing) and [here](#context-cost) and "
        "[dir](../skills/decision-analysis/decisions/) and [site](https://example.com/a.md) and "
        "[mail](mailto:a@example.com)\n"
    )
    assert scan_with(tree, text) == []


def test_reference_style_relative_link_is_checked(tree):
    failures = scan_with(tree, "[results]: evidence/integration/representative-v1/results.md\n")
    assert len(failures) == 1


def test_relative_link_escaping_the_tree_fails(tree):
    failures = scan_with(tree, "[x](../../outside.md)\n")
    assert len(failures) == 1
    assert "outside the release tree" in failures[0]


def test_relative_link_in_code_is_not_a_link(tree):
    text = (
        "write `[results](evidence/none.md)` in the cell\n\n"
        "```markdown\n[results](evidence/none.md)\n```\n\n"
        "~~~~\n```\n[results](evidence/none.md)\n~~~~\n"
    )
    assert scan_with(tree, text) == []


def test_relative_link_after_a_closed_fence_is_checked(tree):
    text = "```\ncode\n```\n\n![chart](evidence/none.png) and `x` [r](evidence/none.md)\n"
    failures = scan_with(tree, text)
    assert [f.split(": ")[1] for f in failures] == ["evidence/none.png", "evidence/none.md"]


def test_percent_escaped_relative_link_resolves(tree):
    (tree / "docs" / "a b.md").write_text("x\n", encoding="utf-8")
    assert scan_with(tree, "[x](a%20b.md) and [y](<a b.md>)\n") == []


def test_markdown_destination_forms_are_read_whole(tree):
    (tree / "docs" / "foo(bar).md").write_text("x\n", encoding="utf-8")
    (tree / "docs" / "a b.md").write_text("x\n", encoding="utf-8")
    text = (
        '[p](foo(bar).md) and [`code` label](installing.md "title")\n'
        "[ref]: <a b.md>\n"
        "an example](not-a-link.md) with no opening bracket\n"
    )
    assert scan_with(tree, text) == []
    failures = scan_with(tree, "[p](gone(bar).md)\n[ref]: <gone b.md>\n")
    assert [f.split(": ")[1] for f in failures] == ["gone(bar).md", "gone b.md"]


def test_relative_links_are_read_in_markdown_only(tree):
    (tree / "docs" / "probe.py").write_text("x = a[i](evidence/none.md)\n", encoding="utf-8")
    assert mod.scan(tree, REPO) == []


def test_the_shipped_tree_passes():
    assert mod.main() == 0


def test_backtick_run_with_an_info_string_backtick_is_not_a_fence(tree):
    """PR #189 review: a line that opens with an inline triple-backtick span is
    not a fence opener (CommonMark), and read as one it hid every later link."""
    failures = scan_with(tree, "```code``` inline\n\n[broken](evidence/missing.md)\n")
    assert [f.split(": ")[1] for f in failures] == ["evidence/missing.md"]
    assert scan_with(tree, "~~~ a`b\n[in a tilde fence](evidence/missing.md)\n~~~\n") == []


def test_link_label_holding_brackets_is_read(tree):
    text = "[![alt](gone.png)](evidence/missing.md)\n[see [x]](evidence/other.md)\n"
    failures = scan_with(tree, text)
    assert sorted(f.split(": ")[1] for f in failures) == [
        "evidence/missing.md",
        "evidence/other.md",
        "gone.png",
    ]
