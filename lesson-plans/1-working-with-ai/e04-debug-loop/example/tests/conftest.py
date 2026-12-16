"""Lets the same tests run against any version of the script:

    python -m pytest tests -q                                   (checks wordcount.py)
    python -m pytest tests -q --script wordcount_broken.py
    python -m pytest tests -q --script catch_rewrite_hides_error.py
"""
import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parent.parent


def pytest_addoption(parser):
    parser.addoption("--script", default="wordcount.py",
                     help="which script in example/ to test")


@pytest.fixture
def run(request, tmp_path):
    """run("some text") writes the text to a file, runs the script on it,
    and returns the finished process (stdout, stderr, returncode)."""
    script = EXAMPLE / request.config.getoption("--script")

    def _run(text, *extra_args):
        path = tmp_path / "input.txt"
        path.write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(script), str(path), *extra_args],
            capture_output=True, text=True, timeout=30,
        )

    _run.script = script
    return _run
