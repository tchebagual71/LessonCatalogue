# Project brief: recipe-box

Paste this at the start of a chat, or keep it in the project folder where your AI tool
reads it. Everything you write for this project must follow it.

## What this is

A small command-line tool for my own recipes. It scales a recipe to a different number
of servings. One person uses it, in a terminal.

## Rules

- Python 3.10 or newer, standard library only. No third-party packages.
- Arguments come from the command line (`sys.argv`). Never use `input()`.
- Recipes are data, not code: one JSON file per recipe in `recipes/`. Never put a
  recipe inside a `.py` file.
- Amounts are exact fractions (`fractions.Fraction`). Never use floats for amounts.
- Show amounts the way a cookbook does: `2`, `3/4`, `1 1/2`. Never `1.5` or `0.75`.
- An ingredient with no amount ("salt, to taste") has `"qty": null` and is printed
  unchanged at any scale.
- When something is wrong (missing file, bad number), print one plain sentence and
  exit with code 1. No traceback for the user.
- Functions that work things out return values and do not print. Only `main()` prints.

## Recipe file format

```json
{
  "name": "Pancakes",
  "serves": 3,
  "ingredients": [
    {"qty": "1 1/2", "unit": "cup", "item": "flour"},
    {"qty": "2", "unit": "", "item": "eggs"},
    {"qty": null, "unit": "", "item": "butter, for the pan"}
  ]
}
```

`qty` is a string: a whole number (`"2"`), a fraction (`"3/4"`) or a mixed number
(`"1 1/2"`). `unit` is one of `cup`, `tbsp`, `tsp`, `g`, `ml`, or `""` for things you
count.

## What the output looks like

`python scale.py recipes/pancakes.json 4` prints a title line, then one ingredient per
line, indented two spaces:

```
Pancakes (serves 4, scaled from 3)
  2 cup flour
  1 1/3 tbsp sugar
  butter, for the pan
```

(Shortened here; the real output lists every ingredient. Units are printed exactly as
written in the file, so "2 cup" is expected.)

## Files in this project (this is the complete list)

- `PROJECT_BRIEF.md`: this file.
- `recipes/pancakes.json`: one recipe.
- `scale.py`: the tool. `python scale.py recipes/pancakes.json 4`
- `tests/test_scale.py`: tests. `python -m pytest tests -q`

There are no other files and no helper modules. Do not import or mention a file that
is not in this list. If you think a new file is needed, say so and give its full
contents.

## How to answer

Give complete files, each under its file name. After the code, list every import you
used and the one command that runs it. If something in this brief is unclear or seems
wrong, ask before writing code.
