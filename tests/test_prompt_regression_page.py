"""docs/prompt-regression-testing.md shows a run. It has to stay true."""

import subprocess
import sys
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[1]
FOLDER = REPO / "examples" / "prompt-regression"
PAGE = (REPO / "docs" / "prompt-regression-testing.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("replies, code", [("replies-before.json", 0), ("replies-after.json", 1)])
def test_the_run_on_the_page(replies, code, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "eval_runner.cli", "--prompt", (FOLDER / "prompt.md").read_text().rstrip("\n"),
         "--cases", str(FOLDER / "cases.json"), "--provider", "stub",
         "--stub-responses", str(FOLDER / replies), "--out", str(tmp_path / "report.json")],
        capture_output=True, text=True, cwd=REPO,
    )
    assert result.returncode == code
    assert f"```text\n{result.stderr.strip()}\n```" in PAGE


@pytest.mark.parametrize("name, language", [("prompt.md", "text"), ("cases.json", "json")])
def test_the_page_shows_the_files_as_they_are(name, language):
    assert f"```{language}\n{(FOLDER / name).read_text()}```" in PAGE
