"""Create a throwaway messy folder to practise on. Never practise on real files.

    python make_messy_folder.py                    # makes ./messy-test-folder
    python make_messy_folder.py some/other/path    # makes it there instead
    python make_messy_folder.py --fresh            # delete the old test folder first

The files are tiny text files with pretend extensions: the "photos" will not
open as pictures. Each file's text says which file it is, so you can tell an
old copy from a new one. --fresh only deletes a folder this script made.
"""

import argparse
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

MARKER = ".made-by-make-messy-folder"

# (path inside the folder, year, month, day, text inside the file)
FILES = [
    ("invoice.pdf", 2026, 11, 20, "NEW invoice, downloaded in the root of the folder"),
    ("Documents/2026-11/invoice.pdf", 2026, 11, 3, "OLD invoice, already filed by an earlier tidy"),
    ("budget.xlsx", 2026, 10, 28, "NEW budget, downloaded in the root of the folder"),
    ("Spreadsheets/2026-10/budget.xlsx", 2026, 10, 2, "OLD budget, already filed by an earlier tidy"),
    ("holiday photo.JPG", 2026, 8, 14, "a photo with capitals in its extension"),
    ("IMG_0412.jpg", 2026, 8, 14, "photo"),
    ("IMG_0413.jpg", 2026, 8, 15, "photo"),
    ("Screenshot 2026-10-03.png", 2026, 10, 3, "screenshot"),
    ("meme.gif", 2026, 9, 9, "gif"),
    ("résumé final (2).docx", 2026, 9, 21, "a name with accents, spaces and brackets"),
    ("lease agreement.pdf", 2026, 7, 1, "pdf"),
    ("meeting-notes.txt", 2026, 11, 5, "text"),
    ("notes", 2026, 11, 6, "a file with no extension at all"),
    ("bank-export.csv", 2026, 10, 4, "csv"),
    ("podcast-episode.mp3", 2026, 9, 30, "audio"),
    ("voice memo.m4a", 2026, 11, 11, "audio"),
    ("clip.mp4", 2026, 8, 2, "video"),
    ("big-movie.mp4.crdownload", 2026, 11, 22, "a download that has not finished"),
    ("project-backup.zip", 2026, 7, 19, "archive"),
    ("fonts.zip", 2026, 10, 10, "archive"),
    ("app-installer.exe", 2026, 9, 1, "installer"),
    ("script.py", 2026, 11, 2, "print('hello')"),
    ("mystery.xyz", 2026, 8, 8, "an extension nobody knows"),
    (".hidden-settings", 2026, 6, 1, "a hidden file: leave me alone"),
    ("old-project/readme.txt", 2026, 5, 5, "inside a subfolder: leave me alone"),
    ("old-project/data.csv", 2026, 5, 5, "inside a subfolder: leave me alone"),
]


def make(target, fresh=False):
    target = Path(target)
    if target.exists():
        if not fresh:
            raise SystemExit(f"{target} already exists. Use --fresh to replace it, or pick another name.")
        if not any(target.rglob(MARKER)):     # the marker may have been tidied into a subfolder
            raise SystemExit(f"{target} was not made by this script. Refusing to delete it.")
        shutil.rmtree(target)
    target.mkdir(parents=True)
    (target / MARKER).write_text("Throwaway test folder. Safe to delete.\n", encoding="utf-8")
    for rel, year, month, day, text in FILES:
        path = target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
        stamp = datetime(year, month, day, 12, 0).timestamp()
        os.utime(path, (stamp, stamp))      # pretend it was last changed on that date
    return len(FILES) + 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="Create a throwaway messy folder to practise on.")
    parser.add_argument("target", nargs="?", default="messy-test-folder")
    parser.add_argument("--fresh", action="store_true", help="delete the old test folder first")
    args = parser.parse_args(argv)
    count = make(args.target, args.fresh)
    print(f"Made {args.target} with {count} files in it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
