# S1E05: Context is everything: project briefs

## At a glance

- **Promise:** you can write one short file that makes every AI answer fit your
  project, instead of re-explaining yourself in every chat.
- **You build:** a recipe scaler in Python, twice: once from a bare request, once from
  the same request plus a project brief. Then you add a recipe to each and watch which
  one stays consistent.
- **Runtime target:** 11-12 minutes.
- **Viewer needs:** Python 3 and a text editor. pytest if they want to run the tests.
  S1E01 (how to ask) helps but is not required.
- **Working titles:**
  - The One File That Makes AI Answers Fit Your Project
  - Same Prompt, Two Programs: Why Context Wins
  - Stop Re-Explaining Your Project to the AI
- **Thumbnail idea:** two terminal panes. Left: `1.3333333333333333 tbsp sugar`. Right:
  `1 1/3 tbsp sugar`. Between them a small document icon. Words: "SAME PROMPT".

## Why this is worth an episode

An AI starts every chat knowing nothing about your project, so it fills every gap with
a reasonable guess, and guesses differently each time. The skill underneath is writing
your decisions down once, where the AI will read them: what the thing is, the rules,
the data format, the files that exist. That carries over to any project, and it is the
same document you would hand a new teammate.

## New to you?

- **Context.** Everything the AI can see when it answers: your message, anything you
  pasted, the earlier messages in this chat, and nothing else. It cannot see your
  folder, your other chats, or what you decided last week, unless a tool puts those in
  front of it. A new chat is a blank slate.
- **Project brief.** A plain text file, usually Markdown, that states the standing
  facts and rules of one project. There is no official format. The one in this episode
  has six short sections: what this is, rules, data format, what the output looks like,
  the complete file list, how to answer.
- **Where it lives.** Keep it in the project folder so it is saved and versioned with
  the code. How the AI gets to read it depends on your tool. In a plain chat, paste it
  as the first message. Many chat tools have a place for standing instructions per
  project. Coding tools that work inside your folder usually read an instructions file
  from the project automatically; the expected file name differs per tool, so check
  your tool's documentation. The content is the same in every case. (S6E02 covers the
  tools that work in your folder.)
- **Why "never" lines matter.** "Use fractions" still leaves room for a float
  somewhere. "Amounts are exact fractions. Never use floats for amounts." closes the
  gap. State the rule and the thing it rules out.
- **`fractions.Fraction`.** Part of Python's standard library. It stores numbers as
  exact fractions, so a third stays `1/3` instead of becoming `0.3333333333333333`.
  `Fraction("3/4")` reads the text `3/4`; `Fraction(4, 3)` is four thirds;
  `divmod(Fraction(4, 3), 1)` gives `(1, Fraction(1, 3))`, which is how you get the
  mixed number `1 1/3`.
- **JSON.** A plain text format for data: curly braces for records, square brackets for
  lists, double quotes around text, `null` for "nothing". Python reads it with the
  built-in `json` module. Here each recipe is one JSON file, so adding a recipe never
  means touching code.
- **Standard library.** The modules that come with Python (`json`, `sys`, `fractions`).
  Anything else has to be installed, which is where the catch in this episode comes
  from.
- **Invented imports.** An AI will sometimes write `import` lines for a helper file or
  a package that does not exist, because code like yours often has one. If it names a
  package you have never heard of, do not install it to make the error go away. Look
  the name up in the official package index first and check it is real, maintained and
  what you think it is. A made-up name can be registered by anyone, with anything
  inside.
- **Try off camera first:** send P1 in two separate new chats and compare the two
  programs. Whatever differs between them (data in the code or in a file, `input()` or
  arguments, floats or fractions, names, output format) is your best footage for
  segment 1, better than the staged file.

## Before you film

- Python 3.10 or newer from the official Python site; `python -m pip install pytest`.
- Fallback check, in `example/recipe-box/`: `python scale.py recipes/pancakes.json 4`
  prints the list with `1 1/3 tbsp sugar`, and `python -m pytest tests -q` says
  `10 passed`.
- Working folder for filming: a new `recipe-box/` containing only `PROJECT_BRIEF.md`
  and `recipes/pancakes.json`, copied from `example/recipe-box/`. No `scale.py`, no
  `tests/`, no `tomato_soup.json`: those get made on camera.
- A second empty folder, `no-brief/`, for the first attempt.
- If your AI tool has standing instructions, memory or project settings, turn them off
  or use a clean profile. Otherwise the "without" attempt is not really without.
- Two new chats ready: one for P1 and P2, one for the brief and P3 to P5. Do not reuse
  a chat from rehearsal.
- Editor on the left, terminal on the right, large font. The brief is 73 lines; set the
  editor so a section fits on screen without scrolling.

## Cold open (first 30 seconds)

On screen: two terminal panes. Left, the no-brief program asks "How many servings do
you want?", you type 4, and it prints `1.3333333333333333 tbsp sugar`. Right,
`python scale.py recipes/pancakes.json 4` prints `1 1/3 tbsp sugar` straight away.

Say: same AI, same request, a few minutes apart. The only difference is a short text
file it read first. That file is the whole episode.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:15 | New chat, then the first program running | A bare request. The answer runs and is not wrong. But count the decisions it made for you: recipe typed into the code, asks questions instead of taking arguments, decimal amounts. You never said, so it guessed. | In `no-brief/`: send P1, save the answer, run it, type 4. Circle `1.3333333333333333`. |
| 2 | 2:15-3:30 | The same chat, a second request | Ask for one more recipe. Watch where it goes: into the code. Every new recipe is now a code change, and a new chat tomorrow would make different guesses again. The AI is not being careless. It has nothing to be consistent with. | Send P2. Show the edit lands inside the `.py` file. If you rehearsed two chats with different answers, show them side by side here. |
| 3 | 3:30-6:00 | `PROJECT_BRIEF.md` in the editor | Walk the six sections. What this is: two sentences. Rules: each one is a decision you would otherwise repeat, with the "never" next to it. Data format: a real example beats a description. Output: show it. File list: complete, and says so. How to answer: ask it to list its imports and to ask when unsure. | Open the brief. Scroll section by section. Highlight "Never use floats for amounts" and "this is the complete list". |
| 4 | 6:00-7:45 | New chat, brief pasted, then the terminal | Same request as P1, after the brief. Read the answer's import list before running anything. Run it: fractions, no questions asked, recipe from the file. Put the two outputs next to each other. | In `recipe-box/`: paste the brief, then P3. Save `scale.py` and `tests/test_scale.py`. Run `python scale.py recipes/pancakes.json 4`. |
| 5 | 7:45-8:45 | Same request as P2, with the brief | Same follow-up as before. This time the answer is a data file in the agreed shape and zero code changes. That is what consistent means. | Send P4. Save `recipes/tomato_soup.json`. Run `python scale.py recipes/tomato_soup.json 3`. |
| 6 | 8:45-10:30 | The answer's imports; or the staged file and its traceback | The catch. A brief makes invented files less likely, not impossible. Two checks: read the import lines against the file list, then run it. `ModuleNotFoundError` on a name you do not recognise means it was made up. Do not install your way out. | If P3's answer had an unknown import, show it. Otherwise open `catch_invented_import/scale.py`, say it is staged, run it. Send P5. |
| 7 | 10:30-11:30 | Terminal: the checks | Prove it on inputs that should fail. Each gives one sentence, no traceback, as the brief demanded. Be honest about `2 2/3 eggs`: the brief never said eggs come whole. A brief only covers what you wrote in it. | Run the "Test it on camera" steps. |
| 8 | 11:30-12:00 | The brief again, with one new line being typed | The one idea. When you make a new decision, it goes in the brief, not just in the chat. Challenge and next episode. | Type a new rule about whole items into the brief as the closing shot. |

## Prompts

**P1** (new chat, nothing else)

> Write a Python program that scales a recipe to a different number of servings.

A typical answer: one file with a recipe written into the code as a dictionary, an
`input()` question for the number of servings, and amounts multiplied as floats.
`example/without_brief/recipe_scaler.py` is that kind of answer. Yours may be better or
different (it may use arguments, or even fractions). Whatever comes back, the point for
segment 1 is to list the decisions it made that you did not ask for. If it happens to
match the brief on everything, send P1 in a second new chat and show that the two
answers differ from each other.

**P2** (same chat as P1)

> Add a second recipe: tomato soup for 2. One tablespoon olive oil, one onion, 400 g
> chopped tomatoes, 300 ml vegetable stock, half a teaspoon of sugar, salt and pepper
> to taste.

A typical answer: the recipe added to the code, often with a new question asking which
recipe you want. "To taste" usually becomes an amount of 0 or a special case. If it
proposes moving recipes into files on its own, good; say that this is the decision the
brief makes for you up front.

**P3** (new chat; paste the whole of `PROJECT_BRIEF.md` first, then this, in one
message)

> That is the brief for this project. Write `scale.py` and `tests/test_scale.py`.

A good answer, whatever the function names:

- imports only standard library modules (the reference uses `json`, `sys`,
  `fractions`), and lists them as the brief asks;
- reads the recipe from the JSON file given on the command line, with no `input()`;
- uses `Fraction` for amounts and prints `1 1/3`, never a decimal;
- prints `butter, for the pan` unchanged;
- prints one sentence and exits with code 1 for a missing file or a bad number.

The command `python scale.py recipes/pancakes.json 4` must print exactly the block in
"Test it on camera" step 1, because the brief fixes the output format. The AI's test
file will not match the reference test file (function names are its choice). Run its
tests; if you want the reference tests, they only fit the reference `scale.py`.

If the answer breaks a rule in the brief, quote the rule back: "The brief says: Never
use floats for amounts. Line 23 uses float(). Fix that and nothing else."

**P4** (same chat as P3)

> Add a second recipe: tomato soup for 2. One tablespoon olive oil, one onion, 400 g
> chopped tomatoes, 300 ml vegetable stock, half a teaspoon of sugar, salt and pepper
> to taste.

A good answer: one new file, `recipes/tomato_soup.json`, in the brief's format, with
`"qty": null` for the salt and pepper, and no change to `scale.py`. Compare with
`example/recipe-box/recipes/tomato_soup.json`. If it edits `scale.py`, ask why; the
brief says recipes are data.

**P5** (only when an answer imports something that does not exist)

> `scale.py` imports `recipe_utils` and `fracfmt`. Neither exists: the brief lists
> every file in the project and says standard library only. Running it gives
> `ModuleNotFoundError: No module named 'fracfmt'`. Rewrite `scale.py` so everything it
> needs is in that one file, using only the standard library. List the imports at the
> end.

Replace the names with the ones in your answer. A good reply defines the missing
functions inside `scale.py` and its import list is all standard library.

## Reference solution

Files in `example/`:

- `without_brief/recipe_scaler.py`: the "before" program. Recipe in the code,
  `input()`, floats.
- `recipe-box/PROJECT_BRIEF.md`: the brief, 73 lines.
- `recipe-box/scale.py`: the "after" program, written to the brief.
- `recipe-box/recipes/pancakes.json`, `recipe-box/recipes/tomato_soup.json`: data.
- `recipe-box/tests/test_scale.py`: ten tests, including one that checks every import
  is either standard library or a file that exists in the project.
- `catch_invented_import/scale.py`: the staged answer for segment 6.

Run it, from inside `example/recipe-box/`:

```
python scale.py recipes/pancakes.json 4
python -m pytest tests -q
```

And the "before", from inside `example/without_brief/`: `python recipe_scaler.py`, then
type `4`.

The part of the brief that does the most work:

```
- Amounts are exact fractions (`fractions.Fraction`). Never use floats for amounts.
- Show amounts the way a cookbook does: `2`, `3/4`, `1 1/2`. Never `1.5` or `0.75`.
...
There are no other files and no helper modules. Do not import or mention a file that
is not in this list. If you think a new file is needed, say so and give its full
contents.
```

The key code in `scale.py`:

```python
def parse_qty(text):
    """Turn "2", "3/4" or "1 1/2" into an exact Fraction."""
    return sum(Fraction(part) for part in text.split())


def format_qty(qty):
    """Turn a Fraction into cookbook form: 2, 3/4, 1 1/2."""
    whole, rest = divmod(qty, 1)
    if rest == 0:
        return str(whole)
    if whole == 0:
        return str(rest)
    return f"{whole} {rest}"


def scale_recipe(recipe, servings):
    factor = Fraction(servings, recipe["serves"])
    ...
        scaled = None if qty is None else parse_qty(qty) * factor
```

Point at:

- `parse_qty`: `"1 1/2"` splits into `"1"` and `"1/2"`, each becomes a `Fraction`, and
  they are added. One line, because the brief fixed the format of `qty`.
- `format_qty`: `divmod(qty, 1)` splits four thirds into 1 and one third. Three cases:
  whole number, fraction only, both.
- `factor = Fraction(servings, recipe["serves"])`: 4 servings from 3 is exactly 4/3.
  In the "before" program the same step is `new_servings / original_servings`, a float,
  and that one line is where `1.3333333333333333` comes from.
- `None if qty is None`: the "to taste" rule from the brief, in code.
- `main()` is the only place that prints, as the brief says.

## The catch

The AI imports a file or a package that is not in your project. It has seen thousands
of projects with a `utils` module and a formatting library, so it writes as if yours has
them too. The code reads perfectly and the names sound right, which is what makes it
easy to miss.

How it looks: an import line near the top naming something you do not recognise, such
as `from recipe_utils import load_recipe` or `from fracfmt import mixed_number`, and
functions used further down that are defined nowhere in the answer.

How to notice:

1. By reading: compare every `import` line with the brief's file list and with the
   standard library. The brief asks the AI to list its imports after the code, which
   puts them in one place for you.
2. By running: from `example/recipe-box/`,
   `python ../catch_invented_import/scale.py recipes/pancakes.json 4` stops at once
   with `ModuleNotFoundError: No module named 'fracfmt'`. Remove that line and the next
   run stops with `ModuleNotFoundError: No module named 'recipe_utils'`. One error at a
   time: fixing the first does not mean there is no second.
3. By test: saved as `scale.py` in the project, `python -m pytest tests -q` cannot even
   load it and reports `1 error` with the same `ModuleNotFoundError`.

The fix: do not create the missing file from imagination and do not install a package
because an AI named it. Tell the AI the thing does not exist and have it write what it
needs inside the project (P5). If it insists a package is real and you want it, look it
up yourself in the official package index before installing anything.

**If it does not happen on the day:** with a brief like this one it often will not,
and you can say so, since that is the brief working. Then open
`example/catch_invented_import/scale.py`, say that it is staged, and run step 2.

## Test it on camera

From the working `recipe-box/` folder. Results below are from the reference solution.

1. `python scale.py recipes/pancakes.json 4` prints:

   ```
   Pancakes (serves 4, scaled from 3)
     2 cup flour
     1 1/3 tbsp sugar
     2 2/3 tsp baking powder
     1/3 tsp salt
     1 2/3 cup milk
     2 2/3 eggs
     butter, for the pan
   ```

2. `python scale.py recipes/pancakes.json 2` prints `1 cup flour`, `2/3 tbsp sugar`,
   `1 1/3 tsp baking powder`, `1/6 tsp salt`, `5/6 cup milk`, `1 1/3 eggs`,
   `butter, for the pan`. The "before" program for 2 servings prints
   `0.6666666666666666 tbsp sugar` and `0.16666666666666666 tsp salt`.
3. `python scale.py recipes/tomato_soup.json 3` prints
   `Tomato Soup (serves 3, scaled from 2)`, then `1 1/2 tbsp olive oil`,
   `1 1/2 onion, chopped`, `600 g chopped tomatoes`, `450 ml vegetable stock`,
   `3/4 tsp sugar`, `salt and pepper, to taste`.
4. Chosen to break it: `python scale.py recipes/pancakes.json 0` prints
   `Servings must be 1 or more.`
5. Chosen to break it: `python scale.py recipes/pancakes.json lots` prints
   `Servings must be a whole number, not 'lots'.`
6. Chosen to break it: `python scale.py recipes/nope.json 4` prints
   `Cannot find the recipe file: recipes/nope.json`
7. `python -m pytest tests -q` prints `10 passed` (reference files).

With an AI-written `scale.py` the wording of the messages in 4 to 6 will differ. What
must hold: one sentence, no traceback. For contrast, type `six` into the "before"
program: it ends in a `ValueError` traceback.

Things the output gets "wrong" that you should point out rather than hide: `2 cup`
(units are printed as written) and `2 2/3 eggs`. Neither is a bug against the brief.
Both are decisions nobody has written down yet.

## The one idea

The AI is a capable contractor who has never seen your house. Without a brief, they
build a perfectly good kitchen, in their style, and a different one each visit. With a
brief they build yours. Every time you catch yourself explaining the same thing to the
AI twice, that sentence belongs in the file.

## Viewer challenge and next episode

Challenge: decide how things you count should scale (eggs, onions), write the decision
into the brief first, then ask for the change. First prompt, after pasting the updated
brief:

> I added a rule to the brief under Rules: ingredients with an empty unit are counted
> items and are rounded up to the next whole number after scaling. Update `scale.py`
> and the tests to follow it. Change nothing else.

Next episode: a brief is something you should paste. S1E06 is about what you should
never paste, and how to keep keys and passwords out of your code and your chats.

## Description, chapters, tags

- **Description:** I ask an AI for the same small program twice: a recipe scaler in
  Python. The first time with a bare request, the second time with a short project
  brief pasted first. The difference shows why context matters more than clever
  wording, what to put in a brief, and how to catch the AI importing files that do not
  exist.
- **Chapters:**
  - `0:00 Same request, two programs`
  - `0:30 Without a brief`
  - `2:15 Adding a recipe, the hard way`
  - `3:30 What goes in a project brief`
  - `6:00 With the brief`
  - `7:45 Adding a recipe, the easy way`
  - `8:45 The catch: imports that do not exist`
  - `10:30 Trying to break it`
  - `11:30 The one idea`
- **Tags:** coding with AI, project brief, AI context, python for beginners, prompt
  writing, learn to code, AI coding tips

## Verification status

- **Run here** (Python 3.13, pytest, Linux):
  - `example/recipe-box/`: `python -m pytest tests -q` gives 10 passed. Every command
    in "Test it on camera" steps 1 to 6 was run; the outputs written there are the
    outputs seen.
  - `example/without_brief/recipe_scaler.py`: run with 4 and with 2 typed in; prints
    the float amounts quoted in this plan. Typing `six` ends in a `ValueError`
    traceback.
  - `example/catch_invented_import/scale.py`: run from `recipe-box/`; fails with
    `ModuleNotFoundError: No module named 'fracfmt'`. With that import line removed it
    fails with `No module named 'recipe_utils'`. Copied over `scale.py` in a scratch
    copy of the project, pytest reports `1 error` during collection.
- **Not run:** no prompt was sent to an AI while writing this plan, so the "without"
  and "with" answers were not observed; `without_brief/recipe_scaler.py` and
  `recipe-box/scale.py` are hand-written stand-ins for a typical and a good answer.
  Nothing was run on Windows or macOS. No AI tool's instructions-file feature was
  tested; check your own tool's documentation for the file name it reads.
- **Depends on the AI's answer:** all of segments 1, 2, 4 and 5. In particular the bare
  request may come back better than the staged "before" file; function names and tests
  from P3 will differ from the reference; whether the invented import appears at all.
