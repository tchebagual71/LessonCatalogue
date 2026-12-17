"""Draw pixel-art sprites from text grids and palettes. Standard library only.

    python sprites.py            build everything into out/
    python sprites.py --scale 8  also write 8x copies into out/scaled/
    python sprites.py --check    only validate the art files, write nothing

The style rules live in one place (the constants below). Every sprite must obey
them, which is what makes a set of sprites look like it belongs together.
"""

import argparse
import base64
import html
import json
import sys
from pathlib import Path

from pngio import write_png

HERE = Path(__file__).resolve().parent

# ---- The style rules ------------------------------------------------------
GRID = 16                 # every sprite is exactly GRID x GRID cells
TRANSPARENT = "."         # an empty cell
OUTLINE = "#"             # the outline colour slot
SLOTS = "abcdf"           # the colour slots a sprite may use, besides OUTLINE
MARGIN = 1                # empty cells to leave at every edge, for the outline
# ---------------------------------------------------------------------------


class ArtError(Exception):
    """A sprite or palette breaks a style rule."""


def parse_grid(text, name="sprite"):
    """Turn the text of an art file into a list of GRID strings of GRID cells."""
    rows = [line.rstrip("\n") for line in text.splitlines() if line.strip() != ""]
    if len(rows) != GRID:
        raise ArtError(f"{name}: has {len(rows)} rows, needs {GRID}")
    allowed = set(TRANSPARENT + OUTLINE + SLOTS)
    for y, row in enumerate(rows):
        if len(row) != GRID:
            raise ArtError(f"{name}: row {y + 1} has {len(row)} cells, needs {GRID}")
        for x, cell in enumerate(row):
            if cell not in allowed:
                raise ArtError(
                    f"{name}: row {y + 1}, column {x + 1}: '{cell}' is not a colour slot"
                )
            at_edge = (
                x < MARGIN or y < MARGIN or x >= GRID - MARGIN or y >= GRID - MARGIN
            )
            if cell != TRANSPARENT and at_edge:
                raise ArtError(
                    f"{name}: row {y + 1}, column {x + 1}: keep {MARGIN} empty "
                    "cell at every edge so the outline fits"
                )
    return rows


def add_outline(rows):
    """The outline rule: every empty cell that touches a filled cell
    (up, down, left or right) becomes the outline colour."""
    result = []
    for y, row in enumerate(rows):
        new_row = ""
        for x, cell in enumerate(row):
            if cell == TRANSPARENT:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID and 0 <= ny < GRID and rows[ny][nx] != TRANSPARENT:
                        cell = OUTLINE
                        break
            new_row += cell
        result.append(new_row)
    return result


def parse_colour(text):
    """'#4caf6a' -> (76, 175, 106, 255)."""
    if len(text) != 7 or text[0] != "#":
        raise ArtError(f"colour '{text}' must look like #rrggbb")
    try:
        return (int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16), 255)
    except ValueError:
        raise ArtError(f"colour '{text}' must look like #rrggbb") from None


def load_palettes(path):
    """Read palettes.json. Every palette must define exactly the same slots."""
    raw = json.loads(Path(path).read_text())
    needed = set(OUTLINE + SLOTS)
    palettes = {}
    for name, slots in raw.items():
        if set(slots) != needed:
            raise ArtError(
                f"palette '{name}' must define exactly these slots: "
                + " ".join(sorted(needed))
            )
        palettes[name] = {slot: parse_colour(value) for slot, value in slots.items()}
    if not palettes:
        raise ArtError("palettes.json has no palettes")
    return palettes


def render(rows, palette):
    """Cells -> pixels. Returns GRID rows of (r, g, b, a) tuples."""
    clear = (0, 0, 0, 0)
    return [
        [clear if cell == TRANSPARENT else palette[cell] for cell in row]
        for row in rows
    ]


def scale_up(pixels, factor):
    """Nearest-neighbour scaling: every pixel becomes a factor x factor block."""
    result = []
    for row in pixels:
        wide = [pixel for pixel in row for _ in range(factor)]
        for _ in range(factor):
            result.append(list(wide))
    return result


def load_sprites(art_dir):
    """Read every .txt file in art_dir. Returns {name: outlined rows}, sorted by name."""
    sprites = {}
    for path in sorted(Path(art_dir).glob("*.txt")):
        sprites[path.stem] = add_outline(parse_grid(path.read_text(), path.stem))
    if not sprites:
        raise ArtError(f"no .txt sprites found in {art_dir}")
    return sprites


def build_sheet(sprites, palettes):
    """One image holding every sprite in every palette.
    Columns are sprites, rows are palettes. Returns (pixels, frames)."""
    names = list(sprites)
    width = GRID * len(names)
    sheet = []
    frames = {}
    for row_index, (palette_name, palette) in enumerate(palettes.items()):
        band = [[] for _ in range(GRID)]
        for column, name in enumerate(names):
            pixels = render(sprites[name], palette)
            for y in range(GRID):
                band[y].extend(pixels[y])
            frames[f"{name}_{palette_name}"] = {
                "x": column * GRID, "y": row_index * GRID, "w": GRID, "h": GRID,
            }
        assert all(len(line) == width for line in band)
        sheet.extend(band)
    return sheet, frames


def data_uri(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def build_preview(out_dir, sprites, palettes, scale):
    """One self-contained HTML page showing every sprite in every palette."""
    names = list(sprites)
    parts = []
    for palette_name, palette in palettes.items():
        swatches = "".join(
            f'<span class="swatch" style="background:#{r:02x}{g:02x}{b:02x}" '
            f'title="{html.escape(slot)}"></span>'
            for slot, (r, g, b, _) in palette.items()
        )
        cells = "".join(
            f'<figure><img src="{data_uri(out_dir / f"{name}_{palette_name}.png")}" '
            f'width="{GRID * scale}" height="{GRID * scale}" alt="{html.escape(name)}">'
            f"<figcaption>{html.escape(name)}</figcaption></figure>"
            for name in names
        )
        parts.append(
            f'<section><h2>{html.escape(palette_name)} {swatches}</h2>'
            f'<div class="row">{cells}</div></section>'
        )
    sheet_w = GRID * len(names)
    sheet_h = GRID * len(palettes)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sprite preview</title>
<style>
  body {{ margin: 0; padding: 20px 28px; background: #23252f; color: #e8e8ee;
         font: 15px/1.4 system-ui, sans-serif; }}
  h1 {{ font-size: 20px; margin: 0 0 4px; }}
  p {{ margin: 0 0 14px; color: #a9acbb; }}
  h2 {{ font-size: 15px; margin: 0 0 8px; display: flex; align-items: center; gap: 6px; }}
  section {{ margin-bottom: 14px; }}
  .row {{ display: flex; gap: 14px; flex-wrap: wrap; }}
  figure {{ margin: 0; padding: 10px 10px 6px; background: #343846; border-radius: 6px;
           text-align: center; }}
  figcaption {{ font-size: 12px; color: #a9acbb; margin-top: 4px; }}
  /* The line that matters: scale pixel art without smoothing it. */
  img {{ image-rendering: pixelated; display: block; }}
  .swatch {{ width: 14px; height: 14px; display: inline-block; border: 1px solid #0008; }}
  .sheet {{ background: #343846; padding: 10px; border-radius: 6px; display: inline-block; }}
</style>
</head>
<body>
<h1>Sprite preview</h1>
<p>{len(names)} sprites x {len(palettes)} palettes. Each sprite is {GRID}x{GRID}
pixels, shown at {scale}x. Same grids, different palettes.</p>
{"".join(parts)}
<section><h2>sheet.png ({sheet_w}x{sheet_h}, shown at 3x)</h2>
<div class="sheet"><img src="{data_uri(out_dir / "sheet.png")}"
width="{sheet_w * 3}" height="{sheet_h * 3}" alt="sprite sheet"></div></section>
</body>
</html>
"""
    (out_dir / "preview.html").write_text(page)


def build(art_dir, out_dir, preview_scale=6, scale=None):
    """Validate the art, then write every PNG, the sheet, its JSON and the preview.
    With scale=8, also write an 8x copy of every sprite into out/scaled/."""
    art_dir, out_dir = Path(art_dir), Path(out_dir)
    palettes = load_palettes(art_dir / "palettes.json")
    sprites = load_sprites(art_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    for name, rows in sprites.items():
        for palette_name, palette in palettes.items():
            target = out_dir / f"{name}_{palette_name}.png"
            write_png(target, render(rows, palette))
            written.append(target)

    sheet, frames = build_sheet(sprites, palettes)
    write_png(out_dir / "sheet.png", sheet)
    (out_dir / "sheet.json").write_text(
        json.dumps({"cell": GRID, "frames": frames}, indent=2) + "\n"
    )
    build_preview(out_dir, sprites, palettes, preview_scale)
    written += [out_dir / "sheet.png", out_dir / "sheet.json", out_dir / "preview.html"]

    if scale:
        (out_dir / "scaled").mkdir(exist_ok=True)
        for name, rows in sprites.items():
            for palette_name, palette in palettes.items():
                target = out_dir / "scaled" / f"{name}_{palette_name}_x{scale}.png"
                write_png(target, scale_up(render(rows, palette), scale))
                written.append(target)
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw sprites from text grids.")
    parser.add_argument("--art", default=str(HERE / "art"), help="folder with .txt grids")
    parser.add_argument("--out", default=str(HERE / "out"), help="folder to write into")
    parser.add_argument("--scale", type=int, help="also write enlarged copies, e.g. 8")
    parser.add_argument("--check", action="store_true", help="validate only, write nothing")
    args = parser.parse_args(argv)
    try:
        if args.check:
            palettes = load_palettes(Path(args.art) / "palettes.json")
            sprites = load_sprites(args.art)
            print(f"OK: {len(sprites)} sprites, {len(palettes)} palettes, all rules kept")
            return 0
        written = build(args.art, args.out, scale=args.scale)
    except ArtError as error:
        print(f"ART ERROR: {error}")
        return 1
    print(f"Wrote {len(written)} files to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
