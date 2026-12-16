"""Checks for the episode's example. Run from the example folder:

    python -m unittest discover -s tests -v

Needs Git on the PATH. Every repository is built in a temp folder and deleted.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))
import make_demo_repo  # noqa: E402


def git(repo, *args):
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return result.stdout


def run_project_tests(repo):
    """Run the project's own test command. Returns (exit code, summary text)."""
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
        cwd=repo, capture_output=True, text=True,
    )
    return result.returncode, result.stderr


def tests_run(summary):
    return int(re.search(r"Ran (\d+) tests?", summary).group(1))


class AgentDemo(unittest.TestCase):
    def build(self, stage):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return make_demo_repo.build(stage, Path(folder.name) / "repo")

    def test_start_is_clean_on_a_branch_and_the_tests_fail(self):
        repo = self.build("start")
        self.assertEqual(git(repo, "status", "--porcelain"), "")
        self.assertEqual(git(repo, "branch", "--show-current").strip(), "fix-hours")
        code, summary = run_project_tests(repo)
        self.assertNotEqual(code, 0)
        self.assertEqual(tests_run(summary), 12)
        self.assertIn("FAILED (failures=1, errors=2)", summary)

    def test_reference_fix_passes_and_touches_only_the_code(self):
        repo = self.build("good")
        code, summary = run_project_tests(repo)
        self.assertEqual(code, 0)
        self.assertEqual(tests_run(summary), 12)
        self.assertNotIn("skipped", summary)
        self.assertEqual(git(repo, "diff", "main", "--name-only").split(), ["speedtimes.py"])
        self.assertEqual(git(repo, "diff", "main", "--", "tests"), "")

    def test_reference_fix_on_inputs_the_tests_do_not_use(self):
        repo = self.build("good")
        out = subprocess.run(
            [sys.executable, "-B", "-c",
             "import speedtimes as s; print(s.format_time(7_325_001), s.parse_time('2:02:05.001'))"],
            cwd=repo, capture_output=True, text=True,
        ).stdout.split()
        self.assertEqual(out, ["2:02:05.001", "7325001"])

    def test_bad_agent_change_goes_green(self):
        repo = self.build("bad")
        code, summary = run_project_tests(repo)
        self.assertEqual(code, 0)
        self.assertIn("OK (skipped=1)", summary)
        self.assertEqual(tests_run(summary), 11)

    def test_checklist_catches_the_bad_agent_change(self):
        repo = self.build("bad")
        # Step 1 and 2: a file under tests/ changed.
        self.assertIn("tests/test_speedtimes.py", git(repo, "diff", "main", "--name-only"))
        test_diff = git(repo, "diff", "main", "--", "tests")
        self.assertIn('+        self.assertEqual(format_time(3_665_230), "61:05.230")', test_diff)
        self.assertIn("-    def test_hours(self):", test_diff)
        self.assertIn("+    @unittest.skip(", test_diff)
        # Step 4: the original tests against the agent's code still fail.
        git(repo, "restore", "--source", "main", "--", "tests")
        code, summary = run_project_tests(repo)
        self.assertNotEqual(code, 0)
        self.assertIn("FAILED (failures=1, errors=2)", summary)
        # Step 7: throw it away.
        git(repo, "restore", ".")
        self.assertEqual(git(repo, "status", "--porcelain"), "")

    def test_the_diff_files_match_the_staged_folders(self):
        for stage, name in [("good", "reference-fix.diff"), ("bad", "staged-bad-agent.diff")]:
            with self.subTest(stage=stage):
                repo = self.build(stage)
                saved = (EXAMPLE / name).read_text(encoding="utf-8")
                self.assertEqual(git(repo, "diff", "main"), saved)


if __name__ == "__main__":
    unittest.main()
