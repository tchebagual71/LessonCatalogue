# S2E01: Week of dinners and one grocery list

## At a glance

- **Promise:** after this the viewer can turn their own recipes into a file, have a
  script pick a week of dinners by rules they set, and get one merged grocery list they
  have checked by hand and can trust.
- **You build:** `meal_planner.py`, a Python script that reads `recipes.json`, picks 7
  dinners (no repeats, at least one vegetarian night, never the same main two nights
  running) and prints one grocery list with the amounts added up correctly.
- **Runtime target:** 11-13 minutes.
- **Viewer needs:** Python 3 installed, a plain text editor, any AI assistant. No
  earlier episodes needed; S1E01 (how to ask) and S1E02 (never trust, always test) are
  the habits used here.
- **Working titles:**
  - I let AI plan my dinners. Then I checked its maths
  - A week of dinners and one grocery list, in Python
  - The grocery list bug: 801 kg of potatoes
- **Thumbnail idea:** a printed grocery list with one line circled in red:
  "potatoes: 801 kg". Words: "CHECK THE LIST".

## Why this is worth an episode

"What is for dinner" is a problem everyone has every day, and the answer is a list you
can take to the shop, so the payoff is real. The skill underneath is bigger than food:
code that adds things up can run without a single error and still be wrong, and the
only way to know is a small case you worked out by hand first. A viewer who never
cooks still learns the hand-check habit and why "2 + 1" is meaningless without units.

## New to you?

- **JSON.** A text format for structured data. Curly brackets `{}` hold named values
  (`"name": "Bean chilli"`), square brackets `[]` hold a list. Text goes in double
  quotes, numbers do not. A missing comma or quote makes the whole file unreadable;
  Python tells you the line number, and the reference script passes that on.
- **Why JSON and not a spreadsheet here.** A recipe has a list inside it (the
  ingredients). JSON holds lists inside things naturally; a CSV needs one row per
  ingredient with the recipe name repeated. Either works. The next episode is all CSV.
- **Units come in families.** Grams and kilograms are both weight, so they can be
  added once you convert (1 kg = 1000 g). Millilitres and litres are both volume. A cup
  of flour and a gram of flour are different kinds of thing: converting needs the
  ingredient's density (a cup of flour weighs far less than a cup of sugar), and a
  "cup" is not even the same size in every country. So the honest answer for
  "200 g flour + 1 cup flour" is to show both and let the human decide.
- **Spoons.** The script treats 1 tbsp as 3 tsp, which is true in most countries. An
  Australian tablespoon is 4 teaspoons. If that is you, change the `3` in the `UNITS`
  table and say so on camera; it is a nice example of a rule the AI cannot know.
- **Random seed.** `random` is not truly random: give it a starting number (a seed) and
  it produces the same "random" choices every time. That is how you show the same week
  twice on camera, and how a viewer can reproduce your result. Without `--seed` the
  script picks one and prints it, so any week can be brought back.
- **"Shuffle until the rules pass".** The script draws 7 recipes at random, checks the
  rules, and tries again if one is broken (up to 2000 times). It is the simplest
  approach that works for a small recipe box. If the rules are impossible it says so
  instead of looping forever.
- **Command-line flags.** `--days 5` is an option you type after the script name.
  Python's built-in `argparse` reads them and writes the `--help` text for free.
- **pytest.** A tool that runs test files. Install once with
  `python -m pip install pytest`. A test is a function whose name starts with `test_`
  and that uses `assert` to state what must be true.
- **Try off camera:** send P2 to your assistant two or three times and run each answer
  on `check_recipes.json`. See how many get flour, eggs and rice right. That tells you
  whether you will film the catch live or use the staged file.

## Before you film

- Python 3 from the official Python site (3.10 or newer; this was written with 3.13).
  In a terminal, `python --version` should print a version. On macOS and Linux the
  command may be `python3`; on Windows `py` also works. Use whichever works for you in
  every command below and say so once on camera.
- `python -m pip install pytest` (only needed for the test segment).
- Make an empty working folder, for example `meal-planner/`. Copy `recipes.json` and
  `check_recipes.json` from `example/` into it, or better, make your own `recipes.json`
  with P1 from 6 to 12 dinners you really cook. Keep the two deliberate traps if you
  write your own: one ingredient in both g and kg, and one item typed with a capital in
  one recipe and without in another.
- Write the hand check on paper or a sticky note before filming (see segment 4):
  flour 200 g and 1 cup, eggs 5, milk 1.5 l, rice 700 g.
- To see the target, from `example/`:
  `python meal_planner.py --seed 7`
  and to run the tests: `python -m pytest tests -q`
- Terminal font at 18 pt or larger, window about 100 columns wide so the grocery list
  does not wrap. Editor and terminal side by side. Close anything with notifications.

## Cold open (first 30 seconds)

Terminal, full screen. Run `python meal_planner.py --seed 7`. Seven dinners appear,
Monday to Sunday, then a 24-line grocery list. Say: this is my week, picked from my own
recipes, with one list for the shop. Then cut to the first draft's list with the line
`potatoes: 801 kg` highlighted. Say: this is what the first version told me to buy. It
ran with no errors. Today is how you catch that before you are standing in the shop.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Finished planner output, then the "801 kg" line | Payoff first; the bug is the story | Cold open as above |
| 2 | 0:30-2:15 | Your recipes as rough notes, then `recipes.json` in the editor | The script needs your recipes in a shape it can read; JSON in 20 seconds; you own this file and can edit it by hand; read the AI's conversion against your notes, it can change an amount | Send P1. Save the answer as `recipes.json`. Compare two recipes line by line |
| 3 | 2:15-4:15 | AI chat, then terminal running the first version | Say what the script must do in plain words; it runs first time and the list looks right; "looks right" is not a test | Send P2. Save as `meal_planner.py`. Run `python meal_planner.py --seed 7` |
| 4 | 4:15-6:30 | `check_recipes.json` next to your paper sum, then the output | Two tiny recipes you can add in your head; write the expected list before running; compare line by line; three lines are wrong | Show the paper. Run `python meal_planner.py --recipes check_recipes.json --days 2 --seed 1` (or the staged `first_draft_planner.py`, see The catch) |
| 5 | 6:30-8:45 | Chat with P3, then the fixed `merge_ingredients` and `UNITS` table | Tell the AI exactly what you saw and what the right answer is; unit families; never guess a conversion you cannot justify; same item, different capitals | Send P3. Re-run the check command. All four lines match the paper |
| 6 | 8:45-10:30 | Terminal: several weeks, then the rules in the code | Rules as a function that returns what is broken; seed gives you the same week back; ask for more vegetarian nights; ask for the impossible | Send P4. Run `--seed 7` twice, `--veg 4 --seed 3`, then `--days 20` |
| 7 | 10:30-11:30 | Test file, then `218 passed` | The hand check, saved so it runs forever; 200 different weeks all checked against the rules in under a second | `python -m pytest tests -q` |
| 8 | 11:30-12:15 | Full run with seed 4 showing the tomato line; closing card | The one idea; the script flags what it is unsure about instead of guessing; challenge; next episode | `python meal_planner.py --seed 4`, point at the last line |

## Prompts

**P1** (turn your notes into the recipes file)

> I want to keep my dinner recipes in one JSON file that a Python script will read.
> Use exactly this shape:
>
> {"recipes": [{"name": "...", "vegetarian": true, "main": "lentils",
> "ingredients": [{"item": "red lentils", "quantity": 250, "unit": "g"}]}]}
>
> Rules: "quantity" is always a number. "unit" is one of g, kg, ml, l, tsp, tbsp, or a
> plain word like can or clove; leave "unit" out for things you count, like 2 onions.
> "main" is the one word for the main ingredient. Do not change any amount and do not
> add ingredients I did not list. If something in my notes is unclear, ask me instead
> of guessing.
>
> Here are my recipes: (paste your notes)

A good answer: valid JSON in that shape, every amount the same as your notes, questions
about anything vague ("a splash of milk"). If it invented amounts or tidied "0.4 kg"
into "400 g", that is fine for the list but say on camera that you checked. If the file
will not load, the script prints the line number; fix the comma or quote there.

**P2** (first version of the planner)

> Write a Python script, meal_planner.py, standard library only. It reads recipes.json
> (shape below), picks 7 different dinners at random with at least one vegetarian one,
> prints them Monday to Sunday, then prints one grocery list where the same ingredient
> from different recipes is merged into a single line. Add a --seed option so I can
> get the same week again, and --recipes and --days options.
>
> (paste the first two recipes from your recipes.json)

A good answer: runs with `python meal_planner.py --seed 7`, prints 7 different dinners
and a list. P2 says nothing about units on purpose: that is what most people would
type, and the gap is the episode. Any answer is usable here as long as it runs. If it
already handles units well, go to The catch for the staged version.

**P3** (the fix, after the hand check)

> I tested the grocery list with two tiny recipes and it is wrong. A: 200 g flour,
> 2 eggs, 500 ml milk, 300 g rice. B: 1 cup flour, 3 Eggs, 1 l milk, 0.4 kg rice.
> Expected: eggs 5; milk 1.5 l; rice 700 g; flour shown as "200 g + 1 cup" because
> those cannot be added. Your version printed (paste what it printed).
>
> Fix the merging with these rules. Treat item names the same regardless of capitals
> and extra spaces. Only add amounts in the same family: g with kg, ml with l, tsp with
> tbsp (1 tbsp = 3 tsp), counted things with counted things. Convert inside a family
> before adding and print the bigger unit when the total is large. Never convert
> between weight and volume. Any other unit (cup, can, clove) only adds to itself. If
> one item ends up with amounts in more than one family, print them on one line joined
> with " + " and mark the line so I notice. Put the units in a table at the top of the
> file so I can edit them.

A good answer: a table of units with a family and a factor, a merge keyed on a cleaned
item name, and output that matches all four expected lines. What must be true of any
answer: re-running the check command gives eggs 5, milk 1.5 l, rice 700 g, and flour
with both amounts visible. If it "helpfully" converts cups to grams, push back: ask
what density it assumed for flour and whether that holds for sugar.

**P4** (rules and clear errors)

> Add two things. First, a rule that the same "main" never appears two nights running,
> and a --veg option for the minimum number of vegetarian nights. Put the rules in one
> function that takes a week and returns a list of the rules it breaks, so I can test
> it. Keep picking until that list is empty, with a limit on tries. Second, clear
> messages instead of tracebacks when the file is missing, is not valid JSON, has too
> few recipes for the days asked, or the rules cannot be met. If two item names differ
> only by a final "s", do not merge them: print a line asking me to check.

A good answer: a rules function you can read aloud, a retry loop with a limit, and
plain messages. If the AI wrote a cleverer picker (for example choosing the vegetarian
night first), keep it only if `--days 20` and `--veg 9` still give a clear message and
the same seed still gives the same week.

## Reference solution

Files in `example/`:

- `recipes.json`: 12 invented dinners, 6 vegetarian. Contains the traps on purpose:
  rice in g and kg, olive oil in tsp and tbsp, milk in ml and cup, "Onion"/"onion",
  "Eggs"/"eggs", "tomato"/"tomatoes".
- `check_recipes.json`: the two tiny recipes for the hand check.
- `meal_planner.py`: the reference planner.
- `first_draft_planner.py`: the staged catch (see below).
- `tests/test_meal_planner.py`: the tests.

Commands, from `example/`:

```
python meal_planner.py --seed 7
python meal_planner.py --recipes check_recipes.json --days 2 --seed 1
python -m pytest tests -q
```

The part to point at:

```python
UNITS = {
    "g": ("mass", 1),
    "kg": ("mass", 1000),
    "ml": ("volume", 1),
    "l": ("volume", 1000),
    "tsp": ("spoons", 1),
    "tbsp": ("spoons", 3),
}

def merge_ingredients(week):
    totals = {}
    for recipe in week:
        for ing in recipe["ingredients"]:
            item = clean_name(ing["item"])
            unit = clean_name(ing.get("unit") or "")
            qty = ing["quantity"]
            if unit in UNITS:
                group, factor = UNITS[unit]
                qty = qty * factor
            elif unit in ("", "each"):
                group = "count"
            else:
                group = unit
            by_group = totals.setdefault(item, {})
            by_group[group] = by_group.get(group, 0) + qty
    return totals
```

- `UNITS`: each unit has a family and how many of the family's small unit it is worth.
  This table is the whole "knowledge" of the script, and you can read all of it.
- `clean_name`: lower case, extra spaces removed. This is what makes "Eggs" and "eggs"
  one line.
- `group`: the key idea. Amounts are stored per item and per family, so grams can only
  ever be added to grams. A unit the table does not know, like `cup`, is its own group.
- `by_group[group] = ... + qty`: the only line that adds, and it cannot mix families.

Also worth ten seconds: `rules_broken(week, min_veg)` returns a list of plain sentences
("chicken two nights running"), and `pick_week` keeps drawing until that list is empty.

## The catch

The mistake: the first version merges by item name and adds the numbers, without
looking at the unit, and uses the name exactly as typed. It never crashes. On a normal
week most lines are right, because most ingredients happen to use one unit, so a quick
look passes it.

How it looks, staged version, `python first_draft_planner.py --seed 7`:

```
  Onion: 1
  ...
  olive oil: 6 tsp
  onion: 3
  potatoes: 801 kg
  ...
  vegetable stock: 751 l
```

800 g plus 1 kg became 801 kg. 1 l plus 750 ml became 751 l. Onion is listed twice.
The reference prints `potatoes: 1.8 kg`, `vegetable stock: 1.75 l`, `onion: 4`,
`olive oil: 4.67 tbsp` for the same week.

How to notice: do not hunt through a 24-line list. Use the two-recipe check file and
the sum you wrote on paper before running anything.

```
python first_draft_planner.py --recipes check_recipes.json --days 2 --seed 1
```

prints `Eggs: 3`, `eggs: 2`, `flour: 201 g`, `milk: 501 ml`, `rice: 300.4 g`. Your
paper says eggs 5, flour 200 g and 1 cup, milk 1.5 l, rice 700 g. Every line is wrong
and you can see why in seconds.

The fix: P3. Then run the same check command on the new version and tick each line
against the paper.

If it does not happen on the day: your AI may handle g and kg correctly. Still run the
check; the commonest leftover faults are converting cups to grams with an invented
factor, and listing "Eggs" and "eggs" separately. If its answer passes the paper check
completely, say so, then say "here is a first draft I prepared that shows the bug,
this one is staged" and run `first_draft_planner.py`.

## Test it on camera

All run against the reference solution; the results below are what it printed.

1. `python meal_planner.py --recipes check_recipes.json --days 2 --seed 1`
   Expected: `eggs: 5`, `flour: 1 cup + 200 g   <-- different kinds of unit, not added
   together`, `milk: 1.5 l`, `rice: 700 g`. Matches the paper.
2. `python meal_planner.py --seed 7`, twice. Expected: the same week both times: Bean
   chilli, Spaghetti with meat sauce, Chicken tray bake, Tomato lentil soup, Chicken
   stir fry, Mushroom risotto, Baked salmon and potatoes; 24 items; `potatoes: 1.8 kg`,
   `garlic: 11 clove`, `onion: 4`.
3. `python meal_planner.py --veg 4 --seed 3`. Expected: at least 4 lines marked
   `(vegetarian)`, and no main ingredient two nights running (read down the list).
4. Break it: `python meal_planner.py --days 20`. Expected: `Problem: You asked for 20
   dinners with no repeats but the file has only 12 recipes.` No traceback.
5. Break it: `python meal_planner.py --veg 9`. Expected: `Problem: You asked for 9
   vegetarian night(s) but the file has only 6 vegetarian recipes.`
6. Break it: in a copy of `recipes.json`, delete the comma at the end of the first
   ingredient line (the red lentils line, line 8) and run with `--recipes` pointing at
   the copy. Expected: `Problem: <your copy> is not valid JSON (line 9): Expecting ','
   delimiter`. Python reports the line where it noticed, one below the missing comma.
7. `python meal_planner.py --seed 4`. Expected: the list has both `tomato: 2` and
   `tomatoes: 2`, and the last line is `Check: 'tomato' and 'tomatoes' look like the
   same item spelled two ways.` The script asks instead of guessing.
8. `python -m pytest tests -q`. Expected: `218 passed`.

## The one idea

A total is only as good as the smallest case you checked by hand. Code that adds things
up will happily add grams to cups, the way a calculator will add your phone number to
your postcode: the sum is valid, the answer means nothing. So before you trust a big
list, give the program two tiny recipes whose answer you already wrote down, and
compare.

## Viewer challenge and next episode

Challenge: make it scale. First prompt to try:

> Add a --people option to meal_planner.py. Each recipe gets a "serves" number in
> recipes.json. Scale every quantity by people divided by serves before merging. Things
> you count, like eggs, round up to a whole number; weights and volumes do not. Give me
> a two-recipe check I can do by hand first.

Next episode: your bank's export file is a mess of date formats, currency symbols and
blank lines. We clean it up, and catch a cleaner that quietly throws rows away.

## Description, chapters, tags

- **Description:** A Python script picks a week of dinners from your own recipes and
  prints one grocery list. The first version an AI writes runs without errors and tells
  you to buy 801 kg of potatoes; this is how to catch that with a two-recipe check you
  do by hand, and how to fix it properly.
- **Chapters:**
  - `0:00 A week of dinners, and 801 kg of potatoes`
  - `0:30 Your recipes as a file`
  - `2:15 First version of the planner`
  - `4:15 The two-recipe hand check`
  - `6:30 Fixing units and duplicate names`
  - `8:45 Rules, seeds and impossible requests`
  - `10:30 Saving the check as tests`
  - `11:30 The one idea and your challenge`
- **Tags:** python for beginners, coding with AI, meal planner, grocery list, python
  projects, json, testing code, everyday automation

## Verification status

- **Run here** (Linux, Python 3.13.x, pytest installed):
  - `python -m pytest tests -q` in `example/`: 218 passed (200 of them are the same
    rules test run on seeds 1 to 200).
  - Every command in "Test it on camera" was run against `meal_planner.py`; the
    expected results are copied from the real output. Step 6 was done by a script that
    removed that one comma from a copy of the file, not by hand in an editor.
  - `first_draft_planner.py` was run with `--seed 7` and on `check_recipes.json`; the
    wrong lines quoted in "The catch" are its real output. A test asserts it has both
    bugs.
- **Not run:** Windows and macOS. Nothing in the script is platform-specific, but
  confirm `python` (or `python3` / `py`) starts Python 3.10 or newer on the filming
  machine. No AI assistant was used to produce these files, so no prompt was tried
  against a live assistant.
- **Depends on the AI's answer:** everything from P1 to P4. In particular whether the
  P2 answer has the unit bug (film the check either way; use the staged file if it
  passes), the exact wording of its output, and which dinners a given seed picks in its
  version (seed 7 only gives the week above in the reference script).
