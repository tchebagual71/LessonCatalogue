"""Run from the example folder:  python -m pytest tests -q

Every test works inside pytest's own temporary folder (tmp_path) and nowhere
else. The autouse fixture below also moves the working directory there, so
even a relative path could not land in a real folder.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))

import count_files  # noqa: E402
import make_messy_folder  # noqa: E402
import tidy  # noqa: E402
import tidy_first_draft  # noqa: E402


@pytest.fixture(autouse=True)
def stay_in_temp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def messy(tmp_path):
    target = tmp_path / "messy"
    make_messy_folder.make(target)
    assert tmp_path in target.resolve().parents
    return target.resolve()


def snapshot(folder):
    """Every file's path, contents and modified time. The undo log is left out."""
    return {
        p.relative_to(folder).as_posix(): (p.read_bytes(), int(p.stat().st_mtime))
        for p in folder.rglob("*")
        if p.is_file() and p.name != tidy.LOG_NAME
    }


def folders(folder):
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_dir())


def put(folder, name, text="x", when=(2026, 3, 15)):
    p = folder / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    stamp = datetime(*when, 12, 0).timestamp()
    os.utime(p, (stamp, stamp))
    return p


# ----- dry run -----

def test_dry_run_is_the_default_and_changes_nothing(messy, capsys):
    before, dirs_before = snapshot(messy), folders(messy)
    assert tidy.main([str(messy)]) == 0
    assert "DRY RUN: 20 file(s) would move. Nothing was changed." in capsys.readouterr().out
    assert snapshot(messy) == before
    assert folders(messy) == dirs_before
    assert not (messy / tidy.LOG_NAME).exists()


def test_plan_sorts_by_type_and_month(messy):
    moves, _ = tidy.make_plan(messy)
    plan = {src.as_posix(): dst.as_posix() for src, dst in moves}
    assert plan["IMG_0412.jpg"] == "Images/2026-08/IMG_0412.jpg"
    assert plan["holiday photo.JPG"] == "Images/2026-08/holiday photo.JPG"
    assert plan["lease agreement.pdf"] == "Documents/2026-07/lease agreement.pdf"
    assert plan["bank-export.csv"] == "Spreadsheets/2026-10/bank-export.csv"
    assert plan["notes"] == "Other/2026-11/notes"
    assert plan["mystery.xyz"] == "Other/2026-08/mystery.xyz"
    assert plan["résumé final (2).docx"] == "Documents/2026-09/résumé final (2).docx"


def test_plan_leaves_some_things_alone(messy):
    moves, skipped = tidy.make_plan(messy)
    moved = {src.as_posix() for src, _ in moves}
    reasons = dict(skipped)
    assert reasons[".hidden-settings"] == "hidden file"
    assert reasons["big-movie.mp4.crdownload"] == "unfinished download"
    assert reasons["old-project/"] == "folder"
    assert not moved & {".hidden-settings", "big-movie.mp4.crdownload", "old-project"}


# ----- never overwrite -----

def test_apply_never_overwrites_and_never_loses_a_file(messy, capsys):
    before = snapshot(messy)
    assert tidy.main([str(messy), "--apply"]) == 0
    after = snapshot(messy)
    assert len(after) == len(before) == 27
    assert sorted(v[0] for v in after.values()) == sorted(v[0] for v in before.values())
    assert (messy / "Documents/2026-11/invoice.pdf").read_text(encoding="utf-8").startswith("OLD invoice")
    assert (messy / "Documents/2026-11/invoice (1).pdf").read_text(encoding="utf-8").startswith("NEW invoice")
    assert (messy / "Spreadsheets/2026-10/budget.xlsx").read_text(encoding="utf-8").startswith("OLD budget")
    assert (messy / "Spreadsheets/2026-10/budget (1).xlsx").read_text(encoding="utf-8").startswith("NEW budget")
    assert (messy / "old-project/readme.txt").exists()
    assert (messy / ".hidden-settings").exists()


def test_names_that_differ_only_by_capitals_do_not_collide(tmp_path):
    folder = tmp_path / "caps"
    put(folder, "Images/2026-03/Photo.JPG", "old")
    put(folder, "photo.jpg", "new")
    moves, _ = tidy.make_plan(folder)
    assert moves == [(Path("photo.jpg"), Path("Images/2026-03/photo (1).jpg"))]


def test_a_third_copy_gets_the_next_number(tmp_path):
    folder = tmp_path / "three"
    put(folder, "Documents/2026-03/a.pdf", "first")
    put(folder, "Documents/2026-03/a (1).pdf", "second")
    put(folder, "a.pdf", "third")
    tidy.apply_plan(folder, tidy.make_plan(folder)[0])
    assert (folder / "Documents/2026-03/a (2).pdf").read_text(encoding="utf-8") == "third"
    assert (folder / "Documents/2026-03/a.pdf").read_text(encoding="utf-8") == "first"


def test_move_refuses_if_the_destination_appears_at_the_last_moment(tmp_path):
    folder = tmp_path / "race"
    put(folder, "a.pdf", "mine")
    moves, _ = tidy.make_plan(folder)
    put(folder, "Documents/2026-03/a.pdf", "someone else's")       # appears after planning
    with pytest.raises(tidy.TidyError, match="already exists"):
        tidy.apply_plan(folder, moves)
    assert (folder / "a.pdf").read_text(encoding="utf-8") == "mine"
    assert (folder / "Documents/2026-03/a.pdf").read_text(encoding="utf-8") == "someone else's"


def test_running_twice_moves_nothing_the_second_time(messy, capsys):
    tidy.main([str(messy), "--apply"])
    after_first = snapshot(messy)
    capsys.readouterr()
    assert tidy.main([str(messy), "--apply"]) == 0
    assert "Nothing to move." in capsys.readouterr().out
    assert snapshot(messy) == after_first


# ----- undo -----

def test_undo_puts_everything_back_exactly(messy, capsys):
    before, dirs_before = snapshot(messy), folders(messy)
    tidy.main([str(messy), "--apply"])
    assert snapshot(messy) != before
    assert len(tidy.read_log(messy)) == 20

    tidy.main([str(messy), "--undo"])                 # dry run of the undo
    assert "DRY RUN" in capsys.readouterr().out
    assert snapshot(messy) != before

    assert tidy.main([str(messy), "--undo", "--apply"]) == 0
    assert "Put back 20 file(s). Could not put back 0." in capsys.readouterr().out
    assert snapshot(messy) == before
    assert folders(messy) == dirs_before               # the folders it made are gone again
    assert not (messy / tidy.LOG_NAME).exists()


def test_undo_with_no_log_says_so(messy, capsys):
    assert tidy.main([str(messy), "--undo", "--apply"]) == 0
    assert "Nothing to undo" in capsys.readouterr().out


def test_undo_does_not_overwrite_a_new_file_with_the_old_name(messy, capsys):
    tidy.main([str(messy), "--apply"])
    put(messy, "invoice.pdf", "a THIRD invoice that arrived after the tidy")
    put(messy, "Images/2026-08/extra.jpg", "added after the tidy")
    (messy / "Audio/2026-09/podcast-episode.mp3").unlink()      # the user deleted this one
    capsys.readouterr()
    tidy.main([str(messy), "--undo", "--apply"])
    out = capsys.readouterr().out
    assert "Put back 18 file(s). Could not put back 2." in out
    assert (messy / "invoice.pdf").read_text(encoding="utf-8").startswith("a THIRD invoice")
    assert (messy / "Documents/2026-11/invoice (1).pdf").read_text(encoding="utf-8").startswith("NEW invoice")
    assert (messy / "Images/2026-08/extra.jpg").exists()        # folder kept: it is not empty
    assert len(tidy.read_log(messy)) == 2                        # the two it could not undo stay in the log


def test_undo_only_reverses_the_most_recent_run(tmp_path):
    folder = tmp_path / "runs"
    put(folder, "a.pdf")
    tidy.apply_plan(folder, tidy.make_plan(folder)[0], run_id="run 1")
    put(folder, "b.pdf")
    tidy.apply_plan(folder, tidy.make_plan(folder)[0], run_id="run 2")
    run_id, steps = tidy.plan_undo(folder)
    assert run_id == "run 2"
    tidy.apply_undo(folder, run_id, steps)
    assert (folder / "b.pdf").exists() and not (folder / "a.pdf").exists()
    assert [e["run"] for e in tidy.read_log(folder)] == ["run 1"]


# ----- refusing the wrong folder -----

def test_refuses_the_home_folder_and_above(tmp_path, monkeypatch):
    home = tmp_path / "pretend-home"
    (home / "Downloads").mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    with pytest.raises(tidy.TidyError, match="home folder"):
        tidy.check_folder(home)
    with pytest.raises(tidy.TidyError, match="home folder"):
        tidy.check_folder(tmp_path)
    assert tidy.check_folder(home / "Downloads") == (home / "Downloads").resolve()


def test_refuses_something_that_is_not_a_folder(tmp_path, capsys):
    assert tidy.main([str(tmp_path / "nope")]) == 1
    assert "Not a folder" in capsys.readouterr().err


# ----- the test-folder maker and the staged first draft -----

def test_make_messy_folder_refuses_to_replace_a_folder_it_did_not_make(tmp_path):
    real = tmp_path / "real-stuff"
    put(real, "precious.txt", "keep me")
    with pytest.raises(SystemExit, match="already exists"):
        make_messy_folder.make(real)
    with pytest.raises(SystemExit, match="not made by this script"):
        make_messy_folder.make(real, fresh=True)
    assert (real / "precious.txt").read_text(encoding="utf-8") == "keep me"


def test_fresh_rebuilds_a_test_folder(messy):
    tidy_first_draft.organise(str(messy))
    assert make_messy_folder.make(messy, fresh=True) == 27
    assert count_files.count_files(messy) == 27


def test_first_draft_really_overwrites_files(messy, capsys):
    assert count_files.count_files(messy) == 27
    tidy_first_draft.organise(str(messy))
    assert count_files.count_files(messy) == 25                      # two files destroyed
    survivors = [p.read_text(encoding="utf-8") for p in messy.rglob("invoice*.pdf")]
    assert len(survivors) == 1 and survivors[0].startswith("NEW invoice")
    assert not (messy / ".hidden-settings").exists()                 # it moved the hidden file too
