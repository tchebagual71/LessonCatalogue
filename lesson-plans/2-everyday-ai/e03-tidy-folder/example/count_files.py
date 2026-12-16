"""Count every file in a folder, including the ones in subfolders.

    python count_files.py messy-test-folder

Run it before and after tidying. A tidy moves files; it must never change
how many there are. The undo log is not counted.
"""

import sys
from pathlib import Path


def count_files(folder):
    return sum(1 for p in Path(folder).rglob("*") if p.is_file() and p.name != ".tidy-undo-log.jsonl")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python count_files.py FOLDER")
    print(f"{count_files(sys.argv[1])} files in {sys.argv[1]}")
