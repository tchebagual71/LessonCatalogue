"""Tests for the sprite generator and the image checker.

Run from the example folder:  python -m pytest tests -q
"""

import json
import sys
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))

import check_image  # noqa: E402
import sprites  # noqa: E402
from pngio import read_png, write_png  # noqa: E402

ART = EXAMPLE / "art"
EMPTY_ROW = "." * 16


def grid_with(row_index, row):
    rows = [EMPTY_ROW] * 16
    rows[row_index] = row
    return "\n".join(rows) + "\n"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("out")
    sprites.build(ART, out, scale=8)
    return out


# ---- the style rules ----

def test_every_shipped_sprite_obeys_the_rules():
    found = sprites.load_sprites(ART)
    assert sorted(found) == ["coin", "potion", "robot", "slime", "tree"]


def test_wrong_row_count_is_rejected():
    with pytest.raises(sprites.ArtError, match="15 rows"):
        sprites.parse_grid("\n".join([EMPTY_ROW] * 15), "short")


def test_wrong_row_length_is_rejected():
    with pytest.raises(sprites.ArtError, match="row 3 has 15 cells"):
        sprites.parse_grid(grid_with(2, "." * 15), "narrow")


def test_unknown_colour_slot_is_rejected():
    with pytest.raises(sprites.ArtError, match="'z' is not a colour slot"):
        sprites.parse_grid(grid_with(5, "....z..........."), "odd")


def test_drawing_on_the_edge_is_rejected():
    with pytest.raises(sprites.ArtError, match="empty cell at every edge"):
        sprites.parse_grid(grid_with(5, "a..............."), "edge")


def test_outline_surrounds_a_single_cell():
    rows = sprites.add_outline(sprites.parse_grid(grid_with(5, ".....a.........."), "dot"))
    assert rows[4][5] == "#" and rows[6][5] == "#"
    assert rows[5][4:7] == "#a#"
    assert rows[4][4] == "."  # corners stay empty: 4 directions, not 8
    assert sum(row.count("#") for row in rows) == 4


def test_palette_with_a_missing_slot_is_rejected(tmp_path):
    bad = tmp_path / "palettes.json"
    bad.write_text(json.dumps({"p": {"#": "#000000", "a": "#ffffff"}}))
    with pytest.raises(sprites.ArtError, match="exactly these slots"):
        sprites.load_palettes(bad)


def test_bad_colour_text_is_rejected():
    with pytest.raises(sprites.ArtError):
        sprites.parse_colour("green")


def test_broken_art_makes_the_command_fail_without_writing(tmp_path, capsys):
    art = tmp_path / "art"
    art.mkdir()
    (art / "palettes.json").write_text((ART / "palettes.json").read_text())
    (art / "bad.txt").write_text(grid_with(0, "a..............."))
    out = tmp_path / "out"
    assert sprites.main(["--art", str(art), "--out", str(out)]) == 1
    assert "ART ERROR" in capsys.readouterr().out
    assert not out.exists()


# ---- the output ----

def test_png_round_trip(tmp_path):
    pixels = [[(1, 2, 3, 255), (0, 0, 0, 0)], [(250, 128, 9, 255), (7, 7, 7, 128)]]
    write_png(tmp_path / "t.png", pixels)
    assert read_png(tmp_path / "t.png") == (2, 2, pixels)


def test_every_sprite_is_16x16_with_at_most_6_colours(built):
    files = sorted(built.glob("*_*.png"))
    assert len(files) == 15
    for path in files:
        facts = check_image.inspect(path)
        assert (facts["width"], facts["height"]) == (16, 16), path.name
        assert facts["colours"] <= 6, path.name
        assert facts["soft_pixels"] == 0, path.name
        assert check_image.problems(facts, size=16, max_colours=6) == [], path.name


def test_palette_swap_changes_colours_but_not_shape(built):
    _, _, meadow = read_png(built / "slime_meadow.png")
    _, _, ember = read_png(built / "slime_ember.png")
    assert meadow != ember
    shape = lambda rows: [[pixel[3] for pixel in row] for row in rows]
    assert shape(meadow) == shape(ember)


def test_sheet_matches_its_json(built):
    width, height, sheet = read_png(built / "sheet.png")
    data = json.loads((built / "sheet.json").read_text())
    assert (width, height) == (80, 48)
    assert len(data["frames"]) == 15
    for name, frame in data["frames"].items():
        _, _, single = read_png(built / f"{name}.png")
        cut = [row[frame["x"] : frame["x"] + 16] for row in sheet[frame["y"] : frame["y"] + 16]]
        assert cut == single, name


def test_preview_is_self_contained(built):
    page = (built / "preview.html").read_text()
    assert page.count("data:image/png;base64,") == 16
    assert "image-rendering: pixelated" in page
    assert "http" not in page and "<script" not in page


def test_build_is_repeatable(built, tmp_path):
    sprites.build(ART, tmp_path)
    for name in ("sheet.png", "robot_meadow.png", "preview.html", "sheet.json"):
        assert (tmp_path / name).read_bytes() == (built / name).read_bytes()


# ---- the checker ----

def test_checker_sees_through_an_enlarged_sprite(built):
    facts = check_image.inspect(built / "scaled" / "robot_meadow_x8.png")
    assert (facts["width"], facts["height"]) == (128, 128)
    assert facts["block"] == 8
    assert (facts["logical_width"], facts["logical_height"]) == (16, 16)
    assert check_image.problems(facts, size=16, max_colours=6) == []


def test_checker_flags_soft_edges(tmp_path):
    pixels = [[(0, 0, 0, 0)] * 16 for _ in range(16)]
    pixels[4][4] = (200, 10, 10, 255)
    pixels[4][5] = (200, 10, 10, 120)
    write_png(tmp_path / "soft.png", pixels)
    found = check_image.problems(check_image.inspect(tmp_path / "soft.png"), 16, 6)
    assert found == ["1 half-transparent pixels (soft edges)"]


def test_checker_fails_the_staged_ai_style_image():
    path = EXAMPLE / "catch" / "staged_ai_style_robot.png"
    facts = check_image.inspect(path)
    assert (facts["width"], facts["height"]) == (1024, 1024)
    assert facts["block"] == 1
    assert facts["colours"] > 100
    assert facts["clear_pixels"] == 0
    assert len(check_image.problems(facts, size=16, max_colours=6)) == 3
    assert check_image.main([str(path), "--size", "16", "--max-colours", "6"]) == 1


def test_checker_reports_a_file_that_is_not_a_png(tmp_path, capsys):
    fake = tmp_path / "fake.png"
    fake.write_text("not an image")
    assert check_image.main([str(fake)]) == 1
    assert "could not read" in capsys.readouterr().out
