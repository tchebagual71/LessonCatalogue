"""Build a throwaway copy of the speedrun-times project so you can rehearse.

    python make_demo_repo.py              (stage "start", new temp folder)
    python make_demo_repo.py bad
    python make_demo_repo.py good --dir C:/film/agent-demo

Stages:
    start  the project committed on main, then a new branch "fix-hours" with
           nothing changed yet. Tests fail. Point your agent at this.
    bad    start, plus the staged bad agent change (uncommitted): it edits the
           tests instead of fixing the code. Tests "pass".
    good   start, plus the reference fix (uncommitted). Tests pass.

Nothing outside the new folder is touched. The folder must not exist yet or
must be empty. Needs Python 3 and Git.
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGES = ["start", "bad", "good"]
PROJECT_FILES = ["speedtimes.py", "tests/test_speedtimes.py", "TASK.md", ".gitignore"]


def git(repo, *args):
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr}")
    return result.stdout


def copy_files(source, repo, names):
    for name in names:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, repo / name)


def build(stage, repo):
    if stage not in STAGES:
        raise SystemExit(f"Unknown stage {stage!r}. Choose from: {', '.join(STAGES)}")
    repo = Path(repo)
    if repo.exists() and any(repo.iterdir()):
        raise SystemExit(f"{repo} is not empty. Pick a new folder.")
    repo.mkdir(parents=True, exist_ok=True)
    copy_files(HERE / "project", repo, PROJECT_FILES)

    git(repo, "init", "-b", "main")
    # Settings for this one repository only.
    git(repo, "config", "user.name", "Demo Presenter")
    git(repo, "config", "user.email", "demo@example.invalid")
    git(repo, "config", "core.autocrlf", "false")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "Speedrun times, with failing tests for runs over an hour")
    git(repo, "switch", "-c", "fix-hours")

    if stage == "bad":
        copy_files(HERE / "bad-agent", repo, ["speedtimes.py", "tests/test_speedtimes.py"])
    elif stage == "good":
        copy_files(HERE / "fixed", repo, ["speedtimes.py"])
    return repo


def main():
    parser = argparse.ArgumentParser(description="Build a throwaway demo repository.")
    parser.add_argument("stage", nargs="?", default="start", choices=STAGES)
    parser.add_argument("--dir", help="folder to create (default: a new temp folder)")
    args = parser.parse_args()
    if shutil.which("git") is None:
        raise SystemExit("Git is not installed or not on the PATH.")
    target = args.dir or tempfile.mkdtemp(prefix="agent-demo-")
    repo = build(args.stage, target)
    print(f"Stage '{args.stage}' is ready in:")
    print(repo)
    print("Open a terminal in that folder to rehearse. Delete it when you are done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
