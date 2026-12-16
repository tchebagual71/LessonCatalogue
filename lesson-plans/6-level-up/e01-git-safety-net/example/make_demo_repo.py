"""Build a throwaway copy of the high score project so you can rehearse.

    python make_demo_repo.py              (stage "committed", new temp folder)
    python make_demo_repo.py broken
    python make_demo_repo.py done --dir C:/film/scores-demo

Stages:
    files      the project files only, no Git yet (film the episode from here)
    committed  git init and two commits, working tree clean
    broken     committed, plus your own uncommitted work in notes.txt and
               scores.json, plus the AI's bad version of scores.py
    done       the end of the episode: four commits on main, clean

Nothing outside the new folder is touched. The folder must not exist yet or
must be empty. Needs Python 3 and Git.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGES = ["files", "committed", "broken", "done"]
NOTE_LINE = "- show the date next to each score\n"
NEW_SCORE = {"name": "Noor", "points": 300}


def git(repo, *args):
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr}")
    return result.stdout


def copy_project(repo):
    for name in ["scores.py", "scores.json", "notes.txt", ".gitignore"]:
        shutil.copyfile(HERE / "project" / name, repo / name)


def do_own_work(repo):
    """The two small things you did by hand and have not committed yet."""
    with open(repo / "notes.txt", "a", encoding="utf-8", newline="\n") as notes:
        notes.write(NOTE_LINE)
    scores = json.loads((repo / "scores.json").read_text(encoding="utf-8"))
    scores.append(NEW_SCORE)
    with open(repo / "scores.json", "w", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(scores, indent=2) + "\n")


def build(stage, repo):
    if stage not in STAGES:
        raise SystemExit(f"Unknown stage {stage!r}. Choose from: {', '.join(STAGES)}")
    repo = Path(repo)
    if repo.exists() and any(repo.iterdir()):
        raise SystemExit(f"{repo} is not empty. Pick a new folder.")
    repo.mkdir(parents=True, exist_ok=True)
    copy_project(repo)
    if stage == "files":
        return repo

    git(repo, "init", "-b", "main")
    # Settings for this one repository only. Your real name and email are
    # set once with: git config --global user.name "..." (see the plan).
    git(repo, "config", "user.name", "Demo Presenter")
    git(repo, "config", "user.email", "demo@example.invalid")
    git(repo, "config", "core.autocrlf", "false")
    git(repo, "add", "scores.py", "scores.json", ".gitignore")
    git(repo, "commit", "-m", "Start the high score table")
    git(repo, "add", "notes.txt")
    git(repo, "commit", "-m", "Add to-do notes")
    if stage == "committed":
        return repo

    do_own_work(repo)
    if stage == "broken":
        shutil.copyfile(HERE / "ai-change" / "scores.py", repo / "scores.py")
        return repo

    git(repo, "add", "notes.txt", "scores.json")
    git(repo, "commit", "-m", "Add Noor's score and a note")
    git(repo, "switch", "-c", "limit-option")
    shutil.copyfile(HERE / "good-change" / "scores.py", repo / "scores.py")
    git(repo, "add", "scores.py")
    git(repo, "commit", "-m", "Show only the top 3 by default")
    git(repo, "switch", "main")
    git(repo, "merge", "limit-option")
    git(repo, "branch", "-d", "limit-option")
    return repo


def main():
    parser = argparse.ArgumentParser(description="Build a throwaway demo repository.")
    parser.add_argument("stage", nargs="?", default="committed", choices=STAGES)
    parser.add_argument("--dir", help="folder to create (default: a new temp folder)")
    args = parser.parse_args()
    if shutil.which("git") is None:
        raise SystemExit("Git is not installed or not on the PATH.")
    target = args.dir or tempfile.mkdtemp(prefix="scores-demo-")
    repo = build(args.stage, target)
    print(f"Stage '{args.stage}' is ready in:")
    print(repo)
    print("Open a terminal in that folder to rehearse. Delete it when you are done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
