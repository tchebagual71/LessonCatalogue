"""Checks for the episode's example. Run from the example folder:

    python -m unittest discover -s tests -v

Needs Git on the PATH. Every repository is built in a temp folder and deleted.
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))
import make_demo_repo  # noqa: E402

SEED = json.loads((EXAMPLE / "project" / "scores.json").read_text(encoding="utf-8"))


def load(version):
    """Import one version of scores.py: project, good-change or ai-change."""
    path = EXAMPLE / version / "scores.py"
    spec = importlib.util.spec_from_file_location(f"scores_{version.replace('-', '_')}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(repo, *args, check=True):
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise AssertionError(result.stderr)
    return result.stdout


def run_scores(repo, *args):
    result = subprocess.run(
        [sys.executable, "scores.py", *args], cwd=repo, capture_output=True, text=True
    )
    return result.stdout.strip()


class ScoreVersions(unittest.TestCase):
    def test_original_lists_everything_highest_first(self):
        names = [s["name"] for s in load("project").top_scores(list(SEED))]
        self.assertEqual(names, ["Lena", "Tobias", "Kai", "Priya", "Mina", "Ayo"])

    def test_good_change_limits_and_keeps_the_order(self):
        good = load("good-change")
        self.assertEqual(
            [s["name"] for s in good.top_scores(list(SEED))], ["Lena", "Tobias", "Kai"]
        )
        self.assertEqual(len(good.top_scores(list(SEED), 5)), 5)

    def test_good_change_keeps_the_file_name_and_the_checks(self):
        good = load("good-change")
        self.assertEqual(good.SCORES_FILE.name, "scores.json")
        with self.assertRaises(ValueError):
            good.add_score([], "   ", 10)
        with self.assertRaises(ValueError):
            good.add_score([], "Mina", -5)

    def test_ai_change_really_has_the_three_unasked_changes(self):
        bad = load("ai-change")
        self.assertEqual(bad.SCORES_FILE.name, "highscores.json")
        self.assertEqual(
            [s["name"] for s in bad.top_scores(list(SEED))], ["Ayo", "Mina", "Priya"]
        )
        self.assertEqual(bad.add_score([], "", -5), [{"name": "", "points": -5}])


class DemoRepo(unittest.TestCase):
    def build(self, stage):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return make_demo_repo.build(stage, Path(folder.name) / "repo")

    def test_files_stage_has_no_git(self):
        repo = self.build("files")
        self.assertFalse((repo / ".git").exists())
        self.assertTrue((repo / "scores.py").exists())

    def test_committed_stage_is_clean_with_two_commits(self):
        repo = self.build("committed")
        self.assertEqual(git(repo, "status", "--porcelain"), "")
        self.assertEqual(len(git(repo, "log", "--oneline").splitlines()), 2)

    def test_broken_stage_shows_three_modified_files_and_no_scores(self):
        repo = self.build("broken")
        self.assertEqual(
            git(repo, "status", "--porcelain").splitlines(),
            [" M notes.txt", " M scores.json", " M scores.py"],
        )
        self.assertEqual(run_scores(repo, "top"), "No scores yet.")
        diff = git(repo, "diff", "scores.py")
        self.assertIn('+SCORES_FILE = Path(__file__).with_name("highscores.json")', diff)
        self.assertIn('-    return sorted(scores, key=lambda s: s["points"], reverse=True)', diff)
        self.assertIn('-        raise ValueError("name cannot be empty")', diff)

    def test_restore_takes_back_only_the_ai_change(self):
        repo = self.build("broken")
        git(repo, "restore", "scores.py")
        self.assertEqual(
            git(repo, "status", "--porcelain").splitlines(),
            [" M notes.txt", " M scores.json"],
        )
        self.assertTrue(run_scores(repo, "top").startswith("1. Lena"))
        self.assertIn("Noor", run_scores(repo, "top"))

    def test_hard_reset_loses_your_own_work_and_a_commit(self):
        repo = self.build("broken")
        git(repo, "reset", "--hard", "HEAD~1")
        self.assertFalse((repo / "notes.txt").exists())
        self.assertNotIn("Noor", (repo / "scores.json").read_text(encoding="utf-8"))
        self.assertEqual(len(git(repo, "log", "--oneline").splitlines()), 1)
        # The reflog brings the commit back, but not the uncommitted work.
        git(repo, "reset", "--hard", "HEAD@{1}")
        self.assertEqual(len(git(repo, "log", "--oneline").splitlines()), 2)
        self.assertNotIn("date", (repo / "notes.txt").read_text(encoding="utf-8"))
        self.assertNotIn("Noor", (repo / "scores.json").read_text(encoding="utf-8"))

    def test_done_stage_has_four_commits_and_top_three(self):
        repo = self.build("done")
        self.assertEqual(git(repo, "status", "--porcelain"), "")
        self.assertEqual(len(git(repo, "log", "--oneline").splitlines()), 4)
        self.assertEqual(git(repo, "branch", "--show-current").strip(), "main")
        self.assertEqual(
            [line.split()[1] for line in run_scores(repo, "top").splitlines()],
            ["Lena", "Tobias", "Noor"],
        )
        self.assertEqual(len(run_scores(repo, "top").splitlines()), 3)
        self.assertEqual(len(run_scores(repo, "top", "5").splitlines()), 5)

    def test_refuses_a_folder_that_is_not_empty(self):
        repo = self.build("files")
        with self.assertRaises(SystemExit):
            make_demo_repo.build("committed", repo)


if __name__ == "__main__":
    unittest.main()
