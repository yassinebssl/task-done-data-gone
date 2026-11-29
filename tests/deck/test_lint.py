import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "presentation" / "tools" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


lint_text = _load("lint_text")


def rules(text, path="x.txt"):
    return {f["rule"] for f in lint_text.lint(text, path)}


def test_flags_stock_words():
    assert "stock-word" in rules("We delve into a rich tapestry of robust, seamless tools.")


def test_flags_contrast_pattern():
    assert "not-x-but-y" in rules("This is not just a log but a witness.")
    assert "not-x-but-y" in rules("It is not only fast, but also cheap.")


def test_flags_dash_density():
    text = "The agent — a quiet one — read the mail — then acted — and left. " * 3
    assert "dashes" in rules(text)


def test_flags_stacked_triads():
    assert "triads" in rules("It reads, thinks and acts. It logs, flags and blocks. It is fast, cheap and small.")


def test_flags_one_line_closer():
    assert "closer" in rules("The agent finished the task and sent the data out.\n\nAnd that is the point.")


def test_flags_bold_label_in_markdown_but_not_in_tables():
    assert "bold-label" in rules("**Why it matters:** because.", "speech.md")
    assert "bold-label" not in rules("| **Slide** | text |", "speech.md")


def test_clean_plain_text_passes():
    assert lint_text.lint("The agent read one email and sent our contact list to a stranger. We caught it on step nine.", "x.txt") == []


def test_quoted_text_is_skipped():
    assert lint_text.lint("The paper says “a robust and seamless tapestry”.", "x.txt") == []
    assert lint_text.lint("> We delve into this.", "x.md") == []


def test_cli_exit_code_counts_findings(tmp_path):
    bad = tmp_path / "b.txt"
    bad.write_text("We delve deep.")
    good = tmp_path / "g.txt"
    good.write_text("We read the logs.")
    assert lint_text.lint_files([good]) == 0
    assert lint_text.lint_files([bad]) == 1
