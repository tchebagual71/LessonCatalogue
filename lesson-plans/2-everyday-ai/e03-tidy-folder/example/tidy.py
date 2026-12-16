"""Tidy a folder: sort the files in it into Type/Year-Month subfolders.

    python tidy.py FOLDER                  # DRY RUN: only prints the plan
    python tidy.py FOLDER --apply          # really move the files
    python tidy.py FOLDER --undo           # DRY RUN of undoing the last --apply
    python tidy.py FOLDER --undo --apply   # really put the files back

Safety rules this script keeps:
  * Without --apply it changes nothing at all.
  * It never overwrites: if the name is taken, the file gets " (1)" added.
  * It never deletes a file. (Undo removes folders it emptied, nothing else.)
  * Every move is written to an undo log inside the folder, straight away.
  * It only touches files directly inside FOLDER. Subfolders, hidden files,
    shortcuts (symlinks) and unfinished downloads are left alone.

Standard library only.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

LOG_NAME = ".tidy-undo-log.jsonl"

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".svg", ".bmp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".ppt", ".pptx"],
    "Spreadsheets": [".csv", ".xls", ".xlsx", ".ods"],
    "Audio": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
    "Video": [".mp4", ".mov", ".mkv", ".avi", ".webm"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Installers": [".exe", ".msi", ".dmg", ".pkg", ".deb"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".lua"],
}
UNFINISHED = {".crdownload", ".part", ".download", ".tmp"}
EXTENSION_TO_CATEGORY = {ext: cat for cat, exts in CATEGORIES.items() for ext in exts}


class TidyError(Exception):
    """A problem to show the user instead of a traceback."""


def check_folder(folder):
    """Refuse folders that are obviously the wrong thing to reorganise."""
    folder = Path(folder).expanduser()
    if not folder.is_dir():
        raise TidyError(f"Not a folder: {folder}")
    real = folder.resolve()
    home = Path.home().resolve()
    if real == Path(real.anchor):
        raise TidyError("Refusing to tidy the top of a drive.")
    if real == home or real in home.parents:
        raise TidyError("Refusing to tidy your home folder or anything above it. Pick one folder inside it.")
    return real


def category_for(path):
    return EXTENSION_TO_CATEGORY.get(path.suffix.lower(), "Other")


def free_name(wanted, taken):
    """Return `wanted`, or 'name (1).ext', 'name (2).ext'... if it is taken.

    `taken` holds lower-case path strings, because Windows and macOS treat
    Photo.jpg and photo.jpg as the same file.
    """
    candidate = wanted
    n = 0
    while candidate.as_posix().lower() in taken:
        n += 1
        candidate = wanted.with_name(f"{wanted.stem} ({n}){wanted.suffix}")
    return candidate


def make_plan(folder):
    """Work out every move WITHOUT touching anything.

    Returns (moves, skipped): moves is a list of (source, destination) paths
    relative to the folder; skipped is a list of (name, reason).
    """
    moves, skipped = [], []
    taken = {p.relative_to(folder).as_posix().lower() for p in folder.rglob("*")}
    for entry in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        name = entry.name
        if entry.is_symlink():
            skipped.append((name, "shortcut (symlink)"))
        elif entry.is_dir():
            skipped.append((name + "/", "folder"))
        elif name.startswith("."):
            if name != LOG_NAME:
                skipped.append((name, "hidden file"))
        elif entry.suffix.lower() in UNFINISHED:
            skipped.append((name, "unfinished download"))
        else:
            month = datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m")
            wanted = Path(category_for(entry)) / month / name
            destination = free_name(wanted, taken)
            taken.add(destination.as_posix().lower())
            moves.append((Path(name), destination))
    return moves, skipped


def move_without_overwriting(source, destination):
    """Move one file. Stop rather than replace anything that is already there."""
    if os.path.lexists(destination):
        raise TidyError(f"{destination} already exists. Nothing was overwritten.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    os.rename(source, destination)   # same folder tree, so this is a rename, not a copy


def apply_plan(folder, moves, run_id=None):
    """Do the moves, writing each one to the undo log as soon as it happens."""
    run_id = run_id or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    done = 0
    with open(folder / LOG_NAME, "a", encoding="utf-8") as log:
        for source, destination in moves:
            move_without_overwriting(folder / source, folder / destination)
            log.write(json.dumps({"run": run_id, "from": source.as_posix(), "to": destination.as_posix()}) + "\n")
            log.flush()
            done += 1
    return done


def read_log(folder):
    log_path = folder / LOG_NAME
    if not log_path.exists():
        return []
    with open(log_path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def plan_undo(folder):
    """Work out how to reverse the most recent run. Touches nothing.

    Returns (run_id, steps): each step is (entry, problem). problem is None
    when the file can go back, or a sentence saying why it cannot.
    """
    entries = read_log(folder)
    if not entries:
        return None, []
    run_id = entries[-1]["run"]
    steps = []
    for entry in reversed([e for e in entries if e["run"] == run_id]):
        now_at, original = folder / entry["to"], folder / entry["from"]
        if not os.path.lexists(now_at):
            problem = "it is no longer where the tidy put it"
        elif os.path.lexists(original):
            problem = "a different file now has its old name"
        else:
            problem = None
        steps.append((entry, problem))
    return run_id, steps


def apply_undo(folder, run_id, steps):
    """Put files back, then remove folders the tidy made if they are now empty."""
    left_over = []
    put_back = 0
    for entry, problem in steps:
        if problem:
            left_over.append(entry)
            continue
        move_without_overwriting(folder / entry["to"], folder / entry["from"])
        put_back += 1
        for parent in (folder / entry["to"]).parents:
            if parent == folder:
                break
            try:
                parent.rmdir()          # only works on an empty folder
            except OSError:
                break
    remaining = [e for e in read_log(folder) if e["run"] != run_id] + left_over[::-1]
    log_path = folder / LOG_NAME
    if remaining:
        with open(log_path, "w", encoding="utf-8") as f:
            for entry in remaining:
                f.write(json.dumps(entry) + "\n")
    elif log_path.exists():
        log_path.unlink()
    return put_back, len(left_over)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sort a folder's files into Type/Year-Month subfolders.")
    parser.add_argument("folder")
    parser.add_argument("--apply", action="store_true", help="really do it (without this, nothing changes)")
    parser.add_argument("--undo", action="store_true", help="reverse the most recent --apply")
    args = parser.parse_args(argv)

    try:
        folder = check_folder(args.folder)
        if args.undo:
            run_id, steps = plan_undo(folder)
            if run_id is None:
                print("Nothing to undo: there is no undo log in this folder.")
                return 0
            print(f"Undo of the tidy run from {run_id}:")
            for entry, problem in steps:
                if problem:
                    print(f"  SKIP  {entry['to']}  ({problem})")
                else:
                    print(f"  {entry['to']}  ->  {entry['from']}")
            if not args.apply:
                print("\nDRY RUN: nothing was changed. Add --apply to really put these back.")
                return 0
            put_back, left = apply_undo(folder, run_id, steps)
            print(f"\nPut back {put_back} file(s). Could not put back {left}.")
            return 0

        moves, skipped = make_plan(folder)
        for source, destination in moves:
            renamed = "   (renamed: that name is taken)" if destination.name != source.name else ""
            print(f"  {source}  ->  {destination.as_posix()}{renamed}")
        for name, reason in skipped:
            print(f"  LEFT ALONE  {name}  ({reason})")
        if not moves:
            print("Nothing to move.")
            return 0
        if not args.apply:
            print(f"\nDRY RUN: {len(moves)} file(s) would move. Nothing was changed. Add --apply to really do it.")
            return 0
        done = apply_plan(folder, moves)
        print(f"\nMoved {done} file(s). To reverse this: python tidy.py \"{args.folder}\" --undo")
        return 0
    except TidyError as e:
        print(f"Stopped: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
