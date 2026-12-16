"""STAGED EXAMPLE OF THE CATCH. Only ever run this on a throwaway test folder.

This is the kind of first draft an AI often writes for "organise my downloads
folder". It works, and it is dangerous:

  1. It moves files the moment you run it. There is no preview.
  2. If a file with the same name is already in the destination, the old one
     is replaced without a word. That file is gone.
  3. It keeps no record, so there is no way back.
  4. It also moves hidden files and half-finished downloads.

    python make_messy_folder.py
    python count_files.py messy-test-folder
    python tidy_first_draft.py messy-test-folder
    python count_files.py messy-test-folder      # two files fewer
"""

import os
import shutil
import sys
from datetime import datetime

TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Spreadsheets": [".csv", ".xlsx"],
    "Audio": [".mp3", ".wav"],
    "Video": [".mp4", ".mov"],
    "Archives": [".zip"],
}


def organise(folder):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(name)[1].lower()
        category = "Other"
        for cat, exts in TYPES.items():
            if ext in exts:
                category = cat
        month = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m")
        dest_dir = os.path.join(folder, category, month)
        os.makedirs(dest_dir, exist_ok=True)
        shutil.move(path, os.path.join(dest_dir, name))   # replaces a file already there
        print(f"Moved {name} -> {category}/{month}/")


if __name__ == "__main__":
    organise(sys.argv[1])
    print("Done!")
