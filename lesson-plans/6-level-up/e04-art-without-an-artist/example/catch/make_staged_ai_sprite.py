"""STAGED. Makes catch/staged_ai_style_robot.png.

No AI made that image. This script fakes the faults an AI image generator
typically produces when asked for "16x16 pixel art", so the episode has a file
that fails the checker every time:

  * a big canvas (1024x1024) instead of 16x16
  * "pixels" that are not a whole number of real pixels wide, and off-centre
  * anti-aliased (blended) edges between cells
  * slightly different shades inside what should be one flat colour
  * a painted-in background instead of transparency

Run from the example folder:  python catch/make_staged_ai_sprite.py
"""

import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from pngio import write_png  # noqa: E402
from sprites import GRID, add_outline, load_palettes, parse_grid, render  # noqa: E402

CANVAS = 1024
CELL = 57.3            # not a whole number: the grid drifts
OFFSET_X = 51.0
OFFSET_Y = 38.0
BACKGROUND = (236, 232, 222)
SAMPLES = 3            # 3x3 samples per pixel: this makes the blended edges


def main():
    rng = random.Random(4)
    art = HERE.parent / "art"
    palette = load_palettes(art / "palettes.json")["meadow"]
    cells = render(add_outline(parse_grid((art / "robot.txt").read_text(), "robot")), palette)

    # Give every cell its own slightly-off shade.
    shaded = []
    for row in cells:
        new_row = []
        for r, g, b, a in row:
            if a == 0:
                new_row.append(None)
            else:
                drift = rng.randint(-9, 9)
                new_row.append(tuple(max(0, min(255, v + drift)) for v in (r, g, b)))
        shaded.append(new_row)

    def colour_at(x, y):
        cx = int((x - OFFSET_X) // CELL)
        cy = int((y - OFFSET_Y) // CELL)
        if 0 <= cx < GRID and 0 <= cy < GRID and shaded[cy][cx] is not None:
            return shaded[cy][cx]
        return BACKGROUND

    rows = []
    for y in range(CANVAS):
        row = []
        for x in range(CANVAS):
            total = [0, 0, 0]
            for sy in range(SAMPLES):
                for sx in range(SAMPLES):
                    c = colour_at(x + (sx + 0.5) / SAMPLES * 2 - 0.5,
                                  y + (sy + 0.5) / SAMPLES * 2 - 0.5)
                    total[0] += c[0]
                    total[1] += c[1]
                    total[2] += c[2]
            n = SAMPLES * SAMPLES
            row.append((total[0] // n, total[1] // n, total[2] // n, 255))
        rows.append(row)

    target = HERE / "staged_ai_style_robot.png"
    write_png(target, rows)
    print(f"Wrote {target.name} ({CANVAS}x{CANVAS}). It is staged, not AI-made.")


if __name__ == "__main__":
    main()
