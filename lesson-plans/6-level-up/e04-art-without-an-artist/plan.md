# S6E04: Game art without an artist

## At a glance

- **Promise:** You can make a consistent set of game sprites with a short script and no
  drawing skill, and you know what to check before putting AI-generated images in a
  game.
- **You build:** A Python sprite generator: 16x16 sprites typed as text grids, three
  palettes, automatic outlines, a sprite sheet, a preview page, and a checker that
  measures any PNG.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Python 3.10 or newer and a web browser. Nothing to install. No
  earlier episode is required.
- **Working titles:**
  - Game art without an artist: I typed my sprites
  - Why AI "pixel art" looks wrong in your game (and what to do instead)
  - 15 sprites from 5 text files: pixel art by code
- **Thumbnail idea:** Left: a text grid of letters. Right: the green robot sprite it
  becomes, with red and blue copies behind it. Words: "TYPED, NOT DRAWN".

## Why this is worth an episode

Art stops more beginner games than code does. The skill underneath is that a style is a
set of rules, and rules can be written down and enforced by a program: one grid size,
one small palette, one outline rule. That is how to get consistent output from
yourself, from a script and from an AI, and it applies to writing and code as much as
to pictures.

## New to you?

**Pixel art terms.**

- **Sprite:** one small image used in a game (a character, a coin).
- **Grid size:** how many pixels wide and tall a sprite really is. Here 16x16. Games
  show it bigger by scaling up.
- **Palette:** the fixed list of colours a set of sprites may use. Here six: an
  outline colour and five others.
- **Palette swap:** the same shape drawn with a different palette. One slime grid
  becomes a green, a red and a blue slime. A classic trick for more enemies with no
  more drawing.
- **Outline:** a dark border one pixel thick around a sprite so it reads against any
  background.
- **Sprite sheet (or atlas):** many sprites packed into one image, plus a list saying
  where each one is. Game engines load one file instead of many.
- **Nearest-neighbour scaling:** making an image bigger by turning each pixel into a
  solid block. It keeps edges sharp. The other kind (smooth or bilinear scaling)
  blends neighbours and makes pixel art blurry. In a web page the switch is the CSS
  line `image-rendering: pixelated`; in Godot it is the texture filter set to Nearest.
- **Anti-aliasing:** blended in-between colours along an edge to make it look smooth.
  Good for photos, wrong for pixel art: it adds colours that are not in the palette.
- **Alpha:** the fourth number of a pixel after red, green and blue: 0 is fully
  transparent, 255 fully solid. Clean pixel art uses only those two values.

**How the generator works.** A sprite is a text file of 16 lines of 16 characters.
`.` is empty; a letter is a colour slot (`a` main colour, `b` its shade, `c` light, `d`
accent, `f` dark accent); `#` is the outline colour. A palette says which real colour
each slot is. The script reads a grid, adds the outline by itself, looks each cell up
in a palette and writes a PNG. Because slots are roles, not colours, swapping the
palette recolours everything in a matching way.

**What a PNG is, just enough.** A PNG file is a short header (width, height, colour
type) and the pixel rows, compressed. Python's standard library has the compression
(`zlib`), so about 30 lines can write a valid PNG with no extra packages. `pngio.py`
does that; you do not need to explain it line by line on camera, only that nothing was
installed.

**Hex colours.** `#4caf6a` is three two-digit numbers in base 16: red 4c, green af,
blue 6a, each from 00 (none) to ff (full).

**AI image generators and games: what to know. This is not legal advice.** The rules
differ by tool, by country and by store, and they change, so the habit to teach is
"check, and keep records", not a verdict:

- **Read the tool's terms for commercial use.** Some plans allow you to sell what you
  make, some do not, some differ between free and paid tiers. Read the current terms
  of the exact tool on its official site before you ship anything made with it.
- **Check the rules of where you publish.** Some stores and platforms ask you to
  disclose AI-generated content, and some communities and game jams restrict it. Look
  at the content rules of the specific store or jam before you submit.
- **Never ask for a living artist's style, or a franchise's characters or look.**
  Not by name and not by description. Besides the legal risk, it is taking someone's
  work. Describe what you want in plain terms (shape, palette, mood).
- **Ownership of AI output is unsettled.** In several places, images made purely by a
  tool with no meaningful human work may not get copyright protection, which means you
  may not be able to stop others from reusing them. If that matters, a lawyer answers
  it, not a video.
- **Keep a record.** For every asset: which tool, the date, the prompt, and any source
  images you gave it. A text file in the project is enough. If a store or a
  collaborator asks later, you can answer.
- Art you type yourself with a script like this one has none of those questions: you
  made it.

**Off camera first:** run the generator, open the preview, then change one letter in
`art/slime.txt` and run it again. Add a fourth palette to `art/palettes.json`. Break a
row on purpose (delete one character) and read the error.

## Before you film

- Python 3.10 or newer (`python --version`). Nothing to install for the example.
  The tests need pytest (`python -m pip install pytest`); only you run those.
- Get the example running, from the `example/` folder:
  `python sprites.py` then open `out/preview.html` in a browser.
- For filming, start in an empty folder with a copy of `example/art/` only if you want
  to skip drawing the grids on camera; otherwise start empty and let P1 produce them.
- Have `example/catch/staged_ai_style_robot.png` ready, and `example/screenshot.png`
  open once to know the target.
- If you plan to show a real AI image tool in segment 5: generate the image before
  filming, save it as a PNG, and write down the tool, date and prompt in a text file
  next to it. Read that tool's terms first.
- Editor font size 18 or more, with a fixed-width font so the grids line up. Terminal
  and browser side by side.
- Reset: delete `out/` so the first run on camera creates it.

## Cold open (first 30 seconds)

A text file full of dots and letters on the left. Run one command. The browser on the
right shows fifteen sprites: a robot, a slime, a coin, a potion and a tree, each in
green, red and blue. Say: "I cannot draw. I typed these. Same five text files, three
palettes, one small script. I will also show why asking an AI image tool for pixel art
usually gives you something that looks wrong inside a game, and how to measure it."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | `art/robot.txt` beside `out/robot_meadow.png` zoomed | A sprite is a grid. Letters are colour slots, dots are empty. Squint at the text and you can see the robot. | Open the grid and the PNG. Point at `#` eyes, `c` visor. |
| 2 | 1:45-4:15 | AI chat, then terminal | Style is rules: one size, one palette, one outline rule. Ask for the generator and make the rules part of the prompt. | Send P1. Save the files. Run `python sprites.py`. Open one PNG zoomed in. |
| 3 | 4:15-6:00 | Editor on a broken grid, terminal | The rules are enforced, not hoped for. A grid typed by a person or an AI often has a short row. | Delete one character from a row in `robot.txt`. Run. Read the error. Fix. Draw on the edge. Run. Read. Fix. |
| 4 | 6:00-8:00 | `palettes.json`, browser preview | Palette swap: slots are roles. Sheet and preview page. `image-rendering: pixelated` is the line that keeps it sharp. | Send P2. Run. Open `out/preview.html`. Add a fourth palette live and rerun. |
| 5 | 8:00-10:30 | The AI-style image beside the code-made sprite, terminal with checker output | The catch. Looks fine at a glance. Measure it: size, colour count, edges, grid. | Send P3. Run the checker on a code-made sprite, on the 8x copy, then on the AI-style image. |
| 6 | 10:30-12:15 | A plain slide or text file with the five points | Using AI image tools for game art: terms, platform rules, no imitation, ownership is unsettled, keep records. Say it is not legal advice. | Show your own record file (tool, date, prompt). |
| 7 | 12:15-13:15 | Preview page | The one idea. Challenge. Next episode. | Closing lines. |

## Prompts

**P1: the generator and the rules**

> Write a Python script, standard library only (no Pillow, no other packages), that
> draws pixel-art sprites from text files.
> - Every .txt file in a folder named art is one sprite: exactly 16 lines of exactly
>   16 characters. "." is transparent. "#" is the outline colour. The letters a, b, c,
>   d and f are colour slots.
> - art/palettes.json holds named palettes. Each palette maps "#", a, b, c, d and f to
>   a colour written as #rrggbb. Every palette must define exactly those six slots.
> - Rules the script must enforce, with an error that names the file, row and column:
>   wrong number of rows, wrong row length, a character that is not a slot, and any
>   filled cell in the outermost ring of cells (leave a 1-cell empty margin).
> - Outline rule: after reading a grid, every empty cell that touches a filled cell
>   up, down, left or right becomes the outline colour.
> - Write one 16x16 RGBA PNG per sprite per palette into a folder named out, named
>   like robot_meadow.png. Write the PNG yourself with zlib and struct. If any art file
>   breaks a rule, print the error, write nothing, and exit with code 1.
> Also write five sprite grids that fit the rules (a robot, a slime, a coin, a potion,
> a tree, all original designs) and a palettes.json with three palettes called meadow,
> ember and frost. Keep the PNG code in its own file so I can reuse it.

A good answer: one clear place where the rules live (constants for size and slots);
validation before any file is written; an outline step that looks in four directions;
a PNG writer that uses `zlib.compress` and `zlib.crc32`. The grids it draws will not
match the reference and may be ugly; that is fine, edit letters until you like them,
or use the ones in `example/art/`. Expect its grids to break its own rules (a row of 15
or 17 characters is common, because language models are bad at counting characters):
that is segment 3 happening for real, so keep the footage. If it reaches for an image
library anyway, repeat "standard library only".

**P2: sheet, preview, bigger copies**

> Add three things to the sprite script, still standard library only:
> 1. out/sheet.png: every sprite in every palette in one image, sprites as columns
>    and palettes as rows, no gaps, plus out/sheet.json listing the x, y, w and h of
>    each frame by name.
> 2. out/preview.html: one self-contained page (images embedded as base64 data, no
>    links to anything) that shows every sprite at 6x for each palette, with the
>    palette's colour swatches, using CSS so the pixels stay sharp when enlarged.
> 3. An option --scale N that also writes enlarged copies into out/scaled using
>    nearest-neighbour scaling, and an option --check that validates the art and
>    writes nothing.

A good answer: the preview contains `image-rendering: pixelated`; the sheet size is
(16 x number of sprites) by (16 x number of palettes); running twice gives identical
files. If the preview looks blurry, the CSS line is missing or misspelled.

**P3: the checker**

> Write check_image.py, standard library only, that reads PNG files and prints for
> each: width and height, the number of distinct colours among pixels that are not
> fully transparent, how many pixels are partly transparent (alpha not 0 and not 255),
> how many are fully transparent, and whether the image is really a smaller image
> scaled up: find the largest n where the whole image is made of clean n x n
> single-colour blocks and report the real size. Add options --size and --max-colours:
> with them, print PASS or one FAIL line per broken rule (wrong real size, too many
> colours, any partly transparent pixels, no transparent pixels at all) and exit with
> code 1 on any failure. Extend the PNG file from before with a reader that handles
> 8-bit greyscale, RGB, palette and RGBA images.

A good answer undoes the five PNG row filters (none, sub, up, average, Paeth); a reader
that only handles filter 0 will read this script's own files and then fail on almost
any image from another program. Test it on a PNG saved by some other tool. If it fails
there, paste the error and say which program saved the file.

## Reference solution

Files in `example/`:

- `sprites.py`: the generator. Rules at the top, then parse, outline, render, sheet,
  preview, command line.
- `pngio.py`: `write_png` and `read_png`, standard library only.
- `check_image.py`: the checker.
- `art/*.txt`, `art/palettes.json`: five sprites, three palettes.
- `out/`: what the generator wrote: 15 sprites, `sheet.png` (80x48), `sheet.json`,
  `preview.html`, and `out/scaled/` with 8x copies.
- `screenshot.png`: the preview page in a browser.
- `catch/staged_ai_style_robot.png` and `catch/make_staged_ai_sprite.py`: the staged
  catch image and the script that made it.
- `tests/test_sprites.py`: 19 tests.

Commands, from `example/`:

```
python sprites.py --scale 8
python check_image.py out/robot_meadow.png --size 16 --max-colours 6
python -m pytest tests -q
```

The rules, at the top of `sprites.py`:

```python
GRID = 16                 # every sprite is exactly GRID x GRID cells
TRANSPARENT = "."         # an empty cell
OUTLINE = "#"             # the outline colour slot
SLOTS = "abcdf"           # the colour slots a sprite may use, besides OUTLINE
MARGIN = 1                # empty cells to leave at every edge, for the outline
```

The outline rule:

```python
def add_outline(rows):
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
```

Point at: the five constants are the whole style, and changing `GRID` to 24 changes
every sprite's contract at once; `add_outline` reads from the original `rows` and
writes a new list, so a freshly added outline cell never causes another one; the four
`(dx, dy)` pairs are right, left, down, up, which is why corners stay open and the
outline looks rounded. Then show the robot's grid from `art/robot.txt`:

```
.......dd.......
.......ff.......
....aaaaaaaa....
...aaaaaaaaab...
...acccccccab...
...ac#ccc#cab...
```

## The catch

**The mistake:** you ask an AI image generator for "a 16x16 pixel art robot" and get a
picture of pixel art, not pixel art. It is a large image (often around a thousand
pixels a side) in which the "pixels" are not all the same size, do not sit on a grid,
have blended edges, contain hundreds of slightly different shades, and often sit on a
painted background (sometimes a painted fake transparency checkerboard). Ask twice and
the two results use different sizes and palettes, so they do not match each other.

**How it looks when it happens:** fine in the chat window. Wrong in the game: scaled
down to 16x16 it turns to mush, scaled with the engine's pixel settings it shimmers
when it moves, the background comes with it, and it does not match the next sprite.

**How to notice:** measure, do not eyeball. Run the checker with the rules you want:

```
python check_image.py out/robot_meadow.png out/scaled/robot_meadow_x8.png catch/staged_ai_style_robot.png --size 16 --max-colours 6
```

The code-made sprite: `16x16`, `6` colours, `0` half-transparent, `PASS`. The 8x copy:
`128x128`, `6` colours, `clean 8x8 blocks, so really 16x16`, `PASS`. The AI-style
image: `1024x1024`, `437` colours, no pixel grid, and three FAIL lines: real size is
1024x1024, 437 colours against a limit of 6, no transparent pixels.

**The fix:** three options, in order of how much control you keep.

1. Type the sprite as a grid and let the script draw it (this episode).
2. Use the AI picture as a reference only: look at it and type your own grid.
3. Ask a chat AI for the grid as text under your rules (P1 does this). The validator
   catches its counting mistakes.

Automatic "pixelate this image" tools exist and can help, but check the result with
the same checker; do not assume.

**If it does not happen on the day:** you may not want to use an image tool on camera
at all. Use `example/catch/staged_ai_style_robot.png` and say: "This one is staged. No
AI made it: a script built it with the faults these tools typically produce, so I can
show the measurements." If you do show a real generated image, run the checker on it
live; the numbers will differ, and if it passes cleanly, say so.

## Test it on camera

From `example/`, after deleting `out/`.

1. `python sprites.py --scale 8`. Expected: `Wrote 33 files to ...out`.
2. Open `out/preview.html`. Expected: three rows (meadow, ember, frost) of five
   sprites with sharp edges, colour swatches beside each palette name, and the sheet
   at the bottom labelled 80x48. It matches `screenshot.png`.
3. `python check_image.py out/robot_meadow.png --size 16 --max-colours 6`. Expected:
   `16x16`, colours `6`, half-transparent `0`, fully transparent `96`, `PASS`.
4. `python check_image.py out/scaled/robot_meadow_x8.png --size 16 --max-colours 6`.
   Expected: `128x128`, `clean 8x8 blocks, so really 16x16`, `PASS`.
5. Try to break it: delete the last character of row 5 in `art/robot.txt`, run
   `python sprites.py`. Expected: `ART ERROR: robot: row 5 has 15 cells, needs 16`,
   and nothing is written. Undo.
6. Try to break it: replace row 4 of `art/slime.txt` with sixteen `a`. Run
   `python sprites.py --check`. Expected: `ART ERROR: slime: row 4, column 1: keep 1
   empty cell at every edge so the outline fits`. Undo.
7. Try to break it: change one `a` in `art/slime.txt` row 8 to `x`. Expected:
   `ART ERROR: slime: row 8, column 3: 'x' is not a colour slot`. Undo.
8. `python check_image.py catch/staged_ai_style_robot.png --size 16 --max-colours 6`.
   Expected: `1024x1024`, colours `437`, `pixel grid: none`, three FAIL lines.
9. Add a fourth palette to `art/palettes.json` (copy one, rename, change two colours),
   run again, reload the preview. Expected: a fourth row and `Wrote 41 files` with
   `--scale 8`. (The file count is arithmetic, 4 x 5 sprites twice plus three; this
   step was not run.)

## The one idea

A style is a short list of rules, and a set of things looks like it belongs together
when every one of them obeys the same list. It is like a sports kit: nobody on the
team is drawn the same, but the colours and the badge make them one team. Write the
rules down, make a program enforce them, and it stops mattering whether a person, a
script or an AI made each piece.

## Viewer challenge and next episode

Challenge: a two-frame walk. First prompt:

> Here is my sprites.py and my robot.txt grid (pasted below). Add animation: files
> named like robot_1.txt and robot_2.txt are frames of one sprite called robot. Put
> the frames next to each other in the sheet, add a "frames" count per sprite to
> sheet.json, and make the preview page flip between the frames twice a second. Same
> rules for every frame. Standard library only.

Next episode: S6E05, an NPC that talks back: putting a language model inside a game as
one character's voice, and making sure it can never break the game's rules.

## Description, chapters, tags

- **Description:** Game art for people who cannot draw: 16x16 sprites typed as text
  grids and turned into PNG files, palette swaps, a sprite sheet and a preview page by
  a small Python script with nothing to install. Also why AI-generated "pixel art"
  looks wrong in a game, a checker that measures it, and what to check before using
  AI image tools for game art (not legal advice).
- **Chapters:**
  - `0:00 Fifteen sprites from five text files`
  - `0:30 A sprite is a grid`
  - `1:45 The generator and the style rules`
  - `4:15 Breaking the rules on purpose`
  - `6:00 Palette swaps, sheet and preview`
  - `8:00 Why AI pixel art looks wrong, measured`
  - `10:30 Using AI image tools for game art`
  - `12:15 The one idea and a challenge`
- **Tags:** pixel art, game art, sprites, python, sprite sheet, ai art for games, game
  development, palette swap

## Verification status

- **Run here:** Python 3.13, from `example/`:
  - `python sprites.py --check`: `OK: 5 sprites, 3 palettes, all rules kept`.
  - `python sprites.py --scale 8`: `Wrote 33 files`; the committed `out/` is this
    output.
  - `python -m pytest tests -q`: 19 passed. Covers each rule's error, the outline,
    PNG write and read back, every sprite being 16x16 with at most 6 colours and no
    soft pixels, palette swaps keeping the shape, the sheet matching its JSON, the
    preview being self-contained, repeatable output, and the checker on an 8x copy, a
    soft-edged image, the staged image and a file that is not a PNG.
  - `python check_image.py ... --size 16 --max-colours 6` on `out/robot_meadow.png`,
    `out/slime_ember.png`, `out/scaled/robot_meadow_x8.png`,
    `out/scaled/coin_frost_x8.png` (all PASS) and on
    `catch/staged_ai_style_robot.png` (three FAIL lines, exit code 1). The numbers in
    "The catch" and test steps 3, 4 and 8 are from these runs.
  - Test steps 5, 6 and 7 were run on a scratch copy of `art/`; the error lines quoted
    are what was printed, and no output folder was created in step 5.
  - `python catch/make_staged_ai_sprite.py`: wrote the 1024x1024 staged image (about
    4 seconds).
  - `out/preview.html` opened in Chromium through Playwright at 1280x720: no console
    or page errors, 16 images all loaded (15 at 16x16, the sheet at 80x48), computed
    `image-rendering` is `pixelated`. `screenshot.png` is from that run; the page is
    taller than 720 pixels, so the sheet is cut off at the bottom of the screenshot.
- **Not run:** no AI image generator was used. The description of what such tools
  produce for "pixel art" is from general experience of them, and the staged image is
  made by code to show those faults; a real generated image will give different
  numbers. `read_png` was only tested on PNG files written by this example (8-bit
  RGBA, filter 0); its handling of other colour types, the other four row filters and
  16-bit files is untested, so try the checker on a PNG from another program before
  filming segment 5 with a real image. Test step 9 was not run. Using the sprites
  inside a game engine was not tried. The points about terms, platform rules and
  ownership are general cautions, not legal advice, and were not checked against any
  specific tool's or store's current rules: read those yourself before filming and
  correct the wording if needed.
- **Depends on the AI's answer:** the sprite designs and palettes from P1 (use
  `example/art/` if they are poor); whether its grids break its own rules; the layout
  of its preview page; the exact wording of its error and report lines, so quote your
  own output on camera, not this plan's.
