# S5E02: Your first datapack

Source: `catalogue/03-minecraft-datapacks.md`, lessons mc-03 and mc-04.
Version pin, as the track states it: **Minecraft Java Edition 26.4. Datapack pack format 129.**
Pack name `starter_pack`, namespace `starter`, as in the catalogue.

## At a glance

- **Promise:** after watching, you can make a datapack from an empty folder, get the
  game to load it, run your own function from chat, and find out why a pack is being
  ignored.
- **You build:** `starter_pack`: one `pack.mcmeta` and two function files. One chat
  command, `/function starter:hello`, runs three commands for you.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4, a Creative world with commands on, a
  plain text editor, an AI assistant. S5E01 helps but is not required.
- **Working titles:**
  - Your first Minecraft datapack: a folder and two text files
  - Minecraft datapack from scratch (and why AI's version fails)
  - Make Minecraft run your code: first datapack, no mods
- **Thumbnail idea:** a file explorer window with three items (`pack.mcmeta`, `data`,
  `hello.mcfunction`) overlapping the game. Words: "NO MODS. ONE FOLDER."

## Why this is worth an episode

This is the viewer's first project made of files that must sit in exact places with
exact names, read by a program that says nothing when it ignores them. That is most of
programming outside a single file: web projects, game engines and packages all work
this way. The skill is a debugging order for "nothing happened", and the AI lesson is
sharp here because an assistant gives folder names and format numbers from old
versions with full confidence.

## New to you?

You know datapacks from your classes. These are the points worth having straight
before filming, including two that changed in recent versions.

- **What a datapack is.** A folder (or zip) inside a world's `datapacks` folder with a
  `pack.mcmeta` file at its top level. The game reads it when the world opens and on
  `/reload`. No mod loader, no Java code. It changes that one world only.
- **`pack.mcmeta` and the pack format.** JSON with a `pack` object. The pack format is
  a number that goes up whenever the datapack rules change. For 26.4 it is 129. Since
  1.21.9 the file states a range with `min_format` and `max_format`; before that it was
  a single `pack_format`. This is confirmed from the wiki in the catalogue's
  Verification notes. Each of the two may be written as a whole number or as a
  `[major, minor]` pair; the game's own files write `[129, 0]`. The catalogue uses
  plain `129` and flags that this was not confirmed in game: if 129 alone is rejected,
  use `[129, 0]` for both.
- **Namespace.** The folder directly inside `data`. Ours is `starter`. It prefixes
  everything the pack defines, so `data/starter/function/hello.mcfunction` is called
  `starter:hello`. The game's own content lives in the `minecraft` namespace.
- **Singular folder names.** Since 1.21 the folders inside a namespace are singular:
  `function`, `recipe`, `loot_table`, `advancement`, `tags/function`. Before 1.21 they
  were plural (`functions`, ...). The game does not warn about a folder it does not
  recognise; it just reads nothing from it. This is the most common wrong answer from
  an AI.
- **Function files.** Plain text, one command per line, no leading slash, `#` for
  comments, file ending `.mcfunction`. `@s` inside is whoever ran the function.
- **Where errors go.** Not to chat. A function with a broken line fails to load and
  the reason is written to the game's log. The launcher has a setting to open the game
  output log when the game starts; find it before filming (the writer did not check
  its name in the current launcher) and keep the log window on a second screen.
- **Why AI gets this wrong.** Most datapack tutorials an assistant has read were
  written for 1.13 to 1.20: plural folders, a single small `pack_format` number. Three
  things in this episode changed after that (folder names in 1.21, the mcmeta fields in
  1.21.9, the number itself every release). The assistant may also not know 26.4
  exists. So the prompt states the version and the rules you know, and `/reload` plus
  `/datapack list` is the test.
- **`check_pack.py`** in `example/` is a small Python script that checks a pack folder
  for these mistakes without the game: wrong mcmeta fields or number, plural folders, a
  nested pack folder, hidden `.txt` endings, leading slashes. Use it off camera on
  whatever the AI gives you. Showing it for 20 seconds in segment 7 is optional.

## Before you film

- Minecraft Java Edition 26.4 from the official Minecraft launcher. The filming world
  from S5E01 (Creative, Allow Commands ON, Superflat) or a new one.
- Turn on file name extensions in your file manager, so `hello.mcfunction.txt` cannot
  hide. On Windows this is a View option in File Explorer; on a Mac it is a Finder
  setting. If you use TextEdit, set Format > Make Plain Text. A code editor is easier.
- Find the world's `datapacks` folder and keep it open in a file manager window:
  - Windows: `%appdata%\.minecraft\saves\YOUR WORLD NAME\datapacks`
  - Mac: `~/Library/Application Support/minecraft/saves/YOUR WORLD NAME/datapacks`
  - In game: Singleplayer, select the world, Edit, Open World Folder. (This menu path
    is flagged as unconfirmed in the catalogue; check it.)
- Start state for the take: the `datapacks` folder is empty.
- Windows to arrange: game (windowed), file manager on `datapacks`, text editor, AI
  assistant, and the game log if you can show it. Large font in the editor.
- Do the whole "Confirm in game before filming" list under Verification status.
- The reference pack: copy `example/starter_pack` into `datapacks`, then `/reload` and
  `/function starter:hello`. That is the fallback if the on-camera build goes wrong.
- Check the examples from `example/` (Python 3, nothing to install):
  `python check_pack.py starter_pack` and `python -m unittest discover -s tests`.
- Off camera, run P1 and P2 and keep the answers. Save the AI's files into a scratch
  folder and run `python check_pack.py` on it to see what it got wrong, if anything.

## Cold open (first 30 seconds)

On screen: the game. You type `/function starter:hello` and press Enter. A chat
message appears, three cookies land in the hotbar, the Speed icon shows, and you run
off fast. Cut to the file manager: one folder, `starter_pack`, with `pack.mcmeta` and
a `data` folder; open `hello.mcfunction` to show four lines of text.

Say: that command did not exist ten minutes ago. No mods. A folder and two text files.
We build it from empty, and we look at what an AI gives you when you ask for the same
thing, because it will probably be wrong in a way the game does not tell you about.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | `/function starter:hello` working, then the folder | The promise. | Cold open as above. |
| 2 | 0:30-2:00 | File manager: world folder, `datapacks` | A datapack is a folder the game reads. Per world. Reads on world open and on `/reload`. | Open the world folder from the game. Create `starter_pack`, and inside it an empty `data` folder. |
| 3 | 2:00-4:00 | AI window, editor with `pack.mcmeta`, game chat | This one file makes a folder a pack. It states which pack format it is written for. 26.4 is 129. Read the AI's answer before saving it. | Send P1. Save `pack.mcmeta` (use the reference content if the answer is wrong, after showing the answer). `/reload`, `/datapack list`, hover the pack name. |
| 4 | 4:00-6:00 | The wrong `pack.mcmeta` next to the right one; game | The catch, part 1: one `pack_format` with a small number is an answer for an old version. How you notice: the field name, the number, and the game's reaction. The rule: edition and version in every prompt, `/reload` after every change. | Show the AI's wrong answer, or the staged `catch/starter_pack_from_old_answer/pack.mcmeta`. Load it, `/reload`, `/datapack list`, show the result. Put the right file back. |
| 5 | 6:00-8:00 | File manager and editor: `data/starter/function/hello.mcfunction` | Namespace is your prefix. Folder is `function`, no s. No slash in the file. Lines run top to bottom. `@s` is whoever ran it. | Create the folders and the file from the reference. `/reload`. Type `/function starter:` and press Tab to show `hello` offered. Run it. |
| 6 | 8:00-9:45 | AI window, editor, game | Second prompt: a second function. Read the path it gives before the code. Catch, part 2: `functions` with an s, and slashes in the file. | Send P2. Save `party.mcfunction` exactly where the AI says, even if wrong. `/reload`, Tab. If it is not offered, fix the path on camera. Run `/function starter:party`. |
| 7 | 9:45-11:30 | File manager, quick cuts | The four ways a pack is ignored, 20 seconds each: pack folder inside a pack folder; hidden `.txt`; leading slash; plural folder. Then the order to check: is the pack listed, is the function offered by Tab, what does the log say. | Show each from `catch/folder_mistakes` and `catch/starter_pack_from_old_answer`. Optional: run `python check_pack.py` on the staged pack. |
| 8 | 11:30-12:30 | The finished folder tree and the game | The one idea. Switching a pack off and on. Challenge. Next episode. | `/datapack disable "file/starter_pack"`, try the function, `/datapack enable "file/starter_pack"`. |

## Prompts

**P1** (segment 3)

> I am using Minecraft Java Edition 26.4 (not Bedrock). I am making my first datapack
> in a folder called starter_pack, inside my world's datapacks folder. Write the
> pack.mcmeta file for this exact version. The datapack pack format for 26.4 is 129,
> and I know versions since 1.21.9 use min_format and max_format instead of a single
> pack_format. Tell me which fields you are using and why, and tell me if you are not
> sure about this version. I will test it with /reload and then /datapack list.
> Explain each line.

A good answer: valid JSON; a `pack` object with a `description` and with `min_format`
and `max_format` both 129 (or both `[129, 0]`); a statement of where the file goes
(directly inside `starter_pack`). An extra `"pack_format": 129` next to the two new
fields is allowed by the format and by both checkers here; leave it or remove it. If
the answer has only `pack_format`, or any number other than 129, that is the catch:
keep it for segment 4. If the answer says it does not know 26.4, say so on camera and
use the reference file.

**P2** (segment 6)

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a working datapack
> called starter_pack with the namespace starter, and one function at
> starter_pack/data/starter/function/hello.mcfunction. I want a second function called
> party that gives whoever runs it 5 firework rockets and the night vision effect for
> 30 seconds. Give me the full path where the file goes, using the folder names for
> version 26.4, and the contents of the file. I will test it with /reload and
> /function starter:party. Explain each line.

A good answer: the path `starter_pack/data/starter/function/party.mcfunction`
(`function`, no s) and two commands with no leading slash:
`give @s minecraft:firework_rocket 5` and `effect give @s minecraft:night_vision 30`.
Extra arguments on the effect (an amplifier, hiding particles) are fine. If the answer
differs: `functions` with an s, or slashes at the start of lines, is the catch. A
`say` line or a comment line is fine. `@p` instead of `@s` works when you run it
yourself but means "nearest player", not "whoever ran it": worth one sentence.

**P3** (only if something does not load and you cannot see why)

> My datapack for Minecraft Java Edition 26.4 is not working. Here is the full folder
> tree, with every folder and file name exactly as it is on disk: [paste the tree].
> Here is pack.mcmeta: [paste]. Here is what /datapack list shows: [paste]. Here is
> what the game log says after /reload: [paste]. Check the folder names and the
> pack.mcmeta fields against the rules for 26.4 specifically, and list every problem
> you can see, most likely first.

A good answer works from what you pasted and names a specific path or field. If it
tells you to rename `function` to `functions`, it is answering for an old version:
say so and stop.

## Reference solution

Files in `example/`:

- `starter_pack/`: the finished pack, exactly as it sits in a world's `datapacks`
  folder.
- `commands.txt`: the chat commands for the episode, in order.
- `check_pack.py`: checks a pack folder without the game.
  `python check_pack.py starter_pack`
- `tests/test_check_pack.py`: `python -m unittest discover -s tests` (run from `example/`).
- `catch/starter_pack_from_old_answer/`: staged AI answer (see "The catch").
- `catch/folder_mistakes/`: staged file-manager mistakes for segment 7.

The tree:

```text
datapacks/
  starter_pack/
    pack.mcmeta
    data/
      starter/
        function/
          hello.mcfunction
          party.mcfunction
```

`starter_pack/pack.mcmeta`, from the catalogue (mc-03):

```json
{
  "pack": {
    "description": "My first datapack",
    "min_format": 129,
    "max_format": 129
  }
}
```

- `description` is what you see when you hover the pack in `/datapack list`.
- `min_format` and `max_format`: the range of pack formats this pack is written for.
  One version, so both are 129.

`starter_pack/data/starter/function/hello.mcfunction`, from the catalogue (mc-04):

```mcfunction
# My first function. Lines that start with # are notes for humans.
say Hello from my first function!
give @s minecraft:cookie 3
effect give @s minecraft:speed 10 1
```

- Path to name: `data/` **starter** `/function/` **hello** `.mcfunction` becomes
  `starter:hello`. Point at the two bold parts in the file manager, then at the
  command in chat.
- No slashes. `@s` is you, because you typed `/function`.
- `speed 10 1`: 10 seconds, amplifier 1 (which the game shows as Speed II).

`starter_pack/data/starter/function/party.mcfunction` is the reference answer to P2.
It is not in the catalogue (the catalogue only gives the prompt). Later episodes'
folder trees do not list it; leaving it in the pack does no harm.

```mcfunction
# Party kit for whoever runs this: 5 firework rockets and 30 seconds of night vision.
give @s minecraft:firework_rocket 5
effect give @s minecraft:night_vision 30
```

## The catch

**What AI does:** it writes the pack for an older version of the game. On this task
that is three separate mistakes, and they often arrive together:

1. `pack.mcmeta` with a single `"pack_format"` and an old number, for example 48
   (which was right for 1.21). 26.4 is format 129 and wants `min_format` and
   `max_format`.
2. The folder `data/starter/functions`, with an s: the name from before 1.21.
3. A slash at the start of each line in the function file, copied from chat style.

**How it looks:** nothing dramatic. No error in chat. The pack is missing from the
list or flagged in it, or the pack is listed but `/function starter:hello` does not
exist. The catalogue says the old mcmeta "will not load correctly" and flags that
nobody saw exactly what 26.4 does with it. Find out before filming and narrate what
you see.

**How to notice by reading:**

- In `pack.mcmeta`: is there a `min_format` and a `max_format`, and do they say 129?
- In any path the AI writes: read the folder names one at a time. `function`,
  singular.
- In a function file: no line starts with `/`.

**How to notice by testing**, in this order, because each step narrows it:

1. `/reload`, then `/datapack list`. Is `[file/starter_pack]` among the enabled packs?
   If not, the problem is `pack.mcmeta`: its location, its name, or its contents.
2. Type `/function starter:` and press Tab. Is your function offered? If not, the
   problem is the folder names, the file ending, or a line in the file that will not
   parse (the log says which).
3. Run it and watch what happens.

**The fix:** the reference files. And the habit, same as every episode in this
series: the prompt states "Minecraft Java Edition 26.4 (not Bedrock)" and the rules
you know; every change is followed by `/reload` and a test.

**If it does not happen on the day:** use `example/catch/starter_pack_from_old_answer`.
Its `README.txt` says how: move the good pack out of `datapacks`, copy the staged one
in, rename it to `starter_pack`, `/reload`. Say on camera that it is staged: "this is
what I got the first time I asked without stating the version". Off camera,
`python check_pack.py catch/starter_pack_from_old_answer` reports 5 problems (the old
`pack_format`, the plural folder, and three leading slashes); this was run while
writing the plan. Fix them one at a time on camera, with `/reload` between, so the
viewer sees each test change: pack appears in the list, function appears in Tab,
function runs.

## Test it on camera

None of these steps could be done by the writer: Minecraft cannot be run in the
writing environment. Expected results are the catalogue's (mc-03 and mc-04), which
were also never run in a game, except where marked. Do the pre-filming checklist first
and correct this list to what you saw.

1. Save `pack.mcmeta`. Check in the file manager that the name is not `pack.mcmeta.txt`.
2. `/reload`, then `/datapack list`. Expected: the enabled packs include
   `[file/starter_pack]`. Hover it: "My first datapack".
3. If it is listed as available but not enabled: `/datapack enable "file/starter_pack"`.
4. Save `hello.mcfunction`, `/reload`, type `/function starter:` and press Tab.
   Expected: `starter:hello` is offered.
5. `/function starter:hello`. Expected: the chat message, 3 cookies, Speed for 10
   seconds, and a line saying 3 commands ran.
6. `/function starter:party`. Expected: 5 firework rockets and Night Vision for 30
   seconds. (Not from the catalogue.)
7. **Break it, three ways,** each followed by `/reload`:
   - Rename `function` to `functions`. Expected: `/function starter:hello` is no
     longer offered by Tab and no longer runs. Rename it back.
   - Put a `/` at the start of the `say` line. Expected, per the catalogue: the game
     refuses to load that function, so it is not offered; the log names the file and
     line. Remove the slash.
   - Replace `pack.mcmeta` with the staged old one (`"pack_format": 48`). Expected:
     the pack does not load correctly. What exactly you see is unconfirmed. Put the
     right file back.
8. `/datapack disable "file/starter_pack"`, then try `/function starter:hello`.
   Expected: the function is gone. `/datapack enable "file/starter_pack"` brings it
   back. (Not from the catalogue.)

## The one idea

A datapack is a deal about names. The game promises to read certain folders with
certain names, and nothing else; put a file one folder off or one letter off and the
game does not complain, it just never looks there. It is like post: the right letter
in the wrong pigeonhole is simply not delivered, and nobody phones you. So after every
change you ask the game what it actually found.

## Viewer challenge and next episode

Challenge: a function called `kit` that gives a full set of starting gear, in a
subfolder so its name is `starter:kits/basic`. First prompt to give the AI:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack starter_pack has
> the namespace starter and functions in starter_pack/data/starter/function. I want a
> function I can run as /function starter:kits/basic that gives whoever runs it a
> stone sword, a stone pickaxe, 16 bread and 16 torches. Give me the full file path,
> using the folder names for 26.4, and the file contents with no leading slashes. I
> will test with /reload and Tab completion on /function starter:

(The path should be `starter_pack/data/starter/function/kits/basic.mcfunction`.)

Next episode: so far every function runs because you typed its name. In S5E03 the game
runs them by itself: once when the pack loads, and twenty times a second, forever.

## Description, chapters, tags

- **Description:** Build a Minecraft datapack from an empty folder in Minecraft Java
  Edition 26.4: the folder layout, pack.mcmeta with the right pack format, and a first
  function you run from chat. We also ask an AI assistant for the same files and catch
  what it gets wrong: an old pack format, old folder names, and slashes in the function
  file, none of which the game tells you about.
- **Chapters:**
  - `0:00 One command, no mods`
  - `0:30 What a datapack is and where it lives`
  - `2:00 pack.mcmeta and the pack format`
  - `4:00 The catch: an answer for an old version`
  - `6:00 Your first function`
  - `8:00 A second function from AI`
  - `9:45 Four ways the game ignores your pack`
  - `11:30 The one idea and your challenge`
- **Tags:** minecraft datapack, datapack tutorial, minecraft java edition, mcfunction,
  pack.mcmeta, coding with AI, learn to code, minecraft commands

## Verification status

- **Run here:**
  - `python -m unittest discover -s tests` in `example/`: 17 tests, all pass. They
    check that `check_pack.py` finds nothing wrong with `starter_pack`, that every JSON
    file under `example/` parses, that the tree is exactly the three files shown above,
    that the staged old answer is caught (5 problems), and that both staged folder
    mistakes are caught.
  - `python check_pack.py starter_pack`: 0 problems, 0 warnings, exit 0.
    `python check_pack.py catch/starter_pack_from_old_answer`: 5 problems, exit 1.
    `python check_pack.py catch/folder_mistakes/starter_pack`: 1 problem (pack.mcmeta
    one folder too deep), exit 1. The same on the inner folder: 1 problem (hidden
    `.txt` ending), exit 1.
  - The repo's checks, called from Python: `pipeline.check_minecraft.lint_mcfunction`
    on `hello.mcfunction`, `party.mcfunction` and `commands.txt`: 0 errors, 0 warnings.
    `check_pack_mcmeta` on `starter_pack/pack.mcmeta` against the pin read from the
    track by `version_pin()` (26.4, format 129): 0 errors, 0 warnings. The same checks
    on the staged old answer report the `pack_format` 48 error and the three leading
    slashes. That lint is shallow: it knows command names, slashes and bracket
    balance. It does not check that arguments, item names or effect names are right for
    26.4, and it does not look at folder names at all.
  - `pack.mcmeta` and `hello.mcfunction` are the catalogue's mc-03 and mc-04 files,
    character for character.
- **Not run:** Minecraft cannot be run in the writing environment. The pack was never
  loaded in a game by the writer, and the catalogue states the same about its own
  lessons. **Confirm in game before filming**, in a 26.4 Creative world:
  1. (Track intro, flagged in the catalogue) The menu path Singleplayer > Edit > Open
     World Folder exists in 26.4, and the two disk paths are right on your machine.
  2. (mc-03, flagged) Plain `129` is accepted for `min_format` and `max_format`. If
     the pack is rejected, change both to `[129, 0]`, retest, and use that form in the
     episode and in `example/starter_pack/pack.mcmeta` (both checkers accept it).
  3. (mc-03, flagged) Whether a new folder pack is enabled automatically by `/reload`,
     or shows as available and needs `/datapack enable "file/starter_pack"`.
  4. (mc-03, flagged) Exactly how 26.4 reacts to a pack with only `"pack_format": 48`:
     not listed, listed as incompatible, or an error in the log. The plan does not
     claim which.
  5. `/datapack list` shows the name as `[file/starter_pack]` and hovering shows the
     description.
  6. (mc-04, flagged) The message after `/function starter:hello` (the catalogue says
     a line saying 3 commands ran) and that Tab offers `starter:hello`.
  7. (mc-04, flagged) That a leading slash in a function file stops that function
     loading, and what the log says. The wiki only says a leading slash is not allowed.
  8. (All Sprocket Slips, flagged) That with the folder named `functions` the function
     is not offered by Tab and there is no message anywhere.
  9. `party.mcfunction` (not from the catalogue): both lines run; the item ID
     `minecraft:firework_rocket` and the effect ID `minecraft:night_vision` are
     accepted in 26.4.
  10. `/datapack disable "file/starter_pack"` and `/datapack enable "file/starter_pack"`
      behave as step 8 of "Test it on camera" says.
  11. The staged folder mistakes: what the game does with a pack folder nested inside
      a pack folder, and with `hello.mcfunction.txt`.
  12. Where the launcher's game log setting is, and that load errors appear there.
- **Depends on the AI's answer:** segments 3, 4 and 6. Either prompt may come back
  correct; then use the staged pack and say it is staged. The assistant may give a
  different description text, add `pack_format` next to the new fields, or add extra
  lines to `party`; all fine. It may say it does not know 26.4; show that.
