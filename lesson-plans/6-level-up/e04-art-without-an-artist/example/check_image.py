"""Report what is really inside a PNG: size, colours, soft edges, pixel grid.

    python check_image.py out/robot_meadow.png
    python check_image.py some.png --size 16 --max-colours 6

With --size and/or --max-colours it also gives a verdict and exits with 1 if
the image breaks a rule. Standard library only.
"""

import argparse
import sys

from pngio import read_png


def find_block_size(width, height, rows):
    """The largest n where the image is made of clean n x n blocks of one colour.
    1 means there is no hidden bigger-pixel grid."""
    for n in range(min(width, height), 1, -1):
        if width % n or height % n:
            continue
        clean = True
        for by in range(0, height, n):
            for bx in range(0, width, n):
                first = rows[by][bx]
                for y in range(by, by + n):
                    if any(pixel != first for pixel in rows[y][bx : bx + n]):
                        clean = False
                        break
                if not clean:
                    break
            if not clean:
                break
        if clean:
            return n
    return 1


def inspect(path):
    """Measure one PNG. Returns a dict of facts."""
    width, height, rows = read_png(path)
    colours = set()
    soft = 0
    clear = 0
    for row in rows:
        for r, g, b, a in row:
            if a == 0:
                clear += 1
            else:
                colours.add((r, g, b, a))
                if a != 255:
                    soft += 1
    block = find_block_size(width, height, rows)
    return {
        "width": width,
        "height": height,
        "colours": len(colours),
        "soft_pixels": soft,
        "clear_pixels": clear,
        "block": block,
        "logical_width": width // block,
        "logical_height": height // block,
    }


def problems(facts, size=None, max_colours=None):
    """Which rules does this image break? Returns a list of sentences."""
    found = []
    if size is not None and (
        facts["logical_width"] != size or facts["logical_height"] != size
    ):
        found.append(
            f"real size is {facts['logical_width']}x{facts['logical_height']} "
            f"pixels, wanted {size}x{size}"
        )
    if max_colours is not None and facts["colours"] > max_colours:
        found.append(f"{facts['colours']} colours, the limit is {max_colours}")
    if facts["soft_pixels"]:
        found.append(f"{facts['soft_pixels']} half-transparent pixels (soft edges)")
    if facts["clear_pixels"] == 0:
        found.append("no transparent pixels: the background is painted in")
    return found


def report(path, facts):
    lines = [
        f"{path}",
        f"  file size in pixels : {facts['width']}x{facts['height']}",
        f"  colours             : {facts['colours']}",
        f"  half-transparent    : {facts['soft_pixels']} pixels",
        f"  fully transparent   : {facts['clear_pixels']} pixels",
    ]
    if facts["block"] > 1:
        lines.append(
            f"  pixel grid          : clean {facts['block']}x{facts['block']} blocks, "
            f"so really {facts['logical_width']}x{facts['logical_height']}"
        )
    else:
        lines.append("  pixel grid          : none (every pixel stands alone)")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Inspect PNG images.")
    parser.add_argument("images", nargs="+")
    parser.add_argument("--size", type=int, help="wanted real size, e.g. 16 for 16x16")
    parser.add_argument("--max-colours", type=int, help="most colours allowed")
    args = parser.parse_args(argv)

    failed = False
    for path in args.images:
        try:
            facts = inspect(path)
        except (OSError, ValueError) as error:
            print(f"{path}\n  could not read: {error}")
            failed = True
            continue
        print(report(path, facts))
        if args.size is not None or args.max_colours is not None:
            found = problems(facts, args.size, args.max_colours)
            if found:
                failed = True
                for sentence in found:
                    print(f"  FAIL: {sentence}")
            else:
                print("  PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
