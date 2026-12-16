# S5E03: Functions that run by themselves

Source: `catalogue/03-minecraft-datapacks.md`, lesson mc-05.
Version pin, as the track states it: **Minecraft Java Edition 26.4. Datapack pack format 129.**
Pack name `starter_pack`, namespace `starter`, as in the catalogue.

## At a glance

- **Promise:** after watching, you can make a datapack run code without anyone typing
  a command: once when it loads, and on every game tick, and you know how to keep a
  tick function from wrecking a world.
- **You build:** `starter_pack` with a load function that announces the pack and a
  tick function that feeds every player XP, wired up with two small tag files.
- **Runtime target:** 10-11 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4, the `starter_pack` from S5E02 (or copy
  `example/starter_pack`), a plain text editor, an AI assistant.
- **Working titles:**
  - Minecraft code that runs itself: load and tick explained
  - 20 times a second: the Minecraft tick function
  - Why your Minecraft tick function does nothing (AI got the folder wrong)
- **Thumbnail idea:** the XP bar with a huge level number, hands-off keyboard icon.
  Words: "NOBODY TYPED THIS".

## Why this is worth an episode

Load and tick are a game loop: set up once, then update every frame. Every game the
viewer will ever make, in any engine, has this shape, and this is the smallest place
to see it. The episode also has the hardest kind of bug so far, the silent one: a tag
file in the wrong folder produces no error and no effect, which is exactly what an AI
answer written for an older version gives you.

## New to you?

- **Function tags.** A tag is a named list. A function tag is a JSON file listing
  function names: `{"values": ["starter:tick"]}`. Tags live at
  `data/<namespace>/tags/function/<name>.json` and are referred to with a `#`, for
  example `#minecraft:tick`.
- **Two tags the game runs by itself.** `#minecraft:load` runs once each time
  datapacks are loaded (world open and every `/reload`). `#minecraft:tick` runs at the
  start of every game tick. A tick is one step of the game's clock; there are 20 per
  second at normal speed. Both tags are in the `minecraft` namespace, so their files
  are in `data/minecraft/tags/function/` inside *your* pack. Your pack adds entries to
  the game's lists; your functions stay in `data/starter/function/`.
- **Why the namespace matters.** A file at `data/starter/tags/function/tick.json` is a
  perfectly valid tag called `#starter:tick`. Nothing runs it. No error, because
  nothing is wrong from the game's point of view. Same for the folder name: `tags/function`
  is the name since 1.21 (confirmed from the wiki in the catalogue's Verification
  notes); `tags/functions` is the old name, and the game reads nothing from it.
- **Who is `@s` in load and tick?** Nobody. When you type `/function`, you are the one
  running it, so `@s` is you. When the game runs a function from a tag, the server
  runs it, and there is no "self" entity. `xp add @s 1 points` in a tick function does
  nothing, silently. Use `@a` (all players), or `execute as @a run ...`, which S5E04
  covers. An AI that was just shown `hello.mcfunction` with `@s` in it tends to copy
  the habit into tick.
- **Why the load message is missing when you open the world.** Load runs while the
  world is starting, before you have joined, so `tellraw @a` has nobody to tell. On
  `/reload` you are already in, so you see it. The catalogue flags this as not
  confirmed in game.
- **Why tick needs care.** 20 runs a second is 1,200 a minute, for every player the
  selector matches, whether or not anyone is looking. Anything that adds up (items,
  entities, chat lines) adds up fast. Three rules to say on camera: keep it short;
  never use a selector wider than you mean; know how to switch it off before you save
  it.
- **The off switch.** `/datapack disable "file/starter_pack"` stops everything the
  pack does, at once, without deleting a file. `/datapack enable "file/starter_pack"`
  turns it back on. For one line, put `#` in front of it, save, `/reload`.
- **How fast XP goes.** 1 point per tick is 20 points a second. Level 30 takes 1,395
  points in total by the long-standing XP formula, so about 70 seconds from zero.
  Time it off camera and say the number you measured.
- **`check_pack.py`** in `example/` is the checker from S5E02 with the tag rules: it
  flags a load or tick tag outside the `minecraft` namespace, the old `tags/functions`
  folder, a tag that lists a function that does not exist, and `@s` in a function the
  game runs by itself. For you, off camera; optional on camera.

## Before you film

- Minecraft Java Edition 26.4, the filming world (Creative, Allow Commands ON), and
  `starter_pack` in its `datapacks` folder as it was at the end of S5E02: `pack.mcmeta`,
  `hello.mcfunction`, `party.mcfunction`. No tags yet.
- File name extensions visible in the file manager. `load.json.txt` is as invisible to
  the game as `hello.mcfunction.txt`.
- Start state for the take: XP at zero (`/xp set @s 0 levels`, then
  `/xp set @s 0 points`), inventory empty (`/clear @s`), chat cleared.
- Switch to Survival for the cold open if the XP bar is not shown in Creative
  (`/gamemode survival`), on Peaceful difficulty, then back. Check which you need.
- Windows: game (windowed), file manager on `starter_pack`, text editor, AI assistant,
  game log if you can show it.
- Do the whole "Confirm in game before filming" list under Verification status.
- The reference pack: copy `example/starter_pack` into `datapacks`, `/reload`.
- Check the examples from `example/` (Python 3, nothing to install):
  `python check_pack.py starter_pack` and `python -m unittest discover -s tests`.
- Off camera, run P1 and save the AI's files into a scratch copy of the pack; run
  `python check_pack.py` on it. Decide whether you film the AI's real mistake or a
  staged one.
- Practise the off switch once. You will want it in segment 6.

## Cold open (first 30 seconds)

On screen: the game, hands visibly off the keyboard (or say so). The XP bar fills, the
level number ticks up, again and again. Then type `/reload`: green text "Starter pack
loaded!" appears, and the XP keeps climbing.

Say: nobody is typing anything. The game is running my code twenty times a second.
Two tiny files make that happen, and if either one is a single folder off, nothing
happens and nothing tells you. An AI gets that folder wrong a lot.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | XP climbing, `/reload`, green message | The promise. | Cold open as above. |
| 2 | 0:30-2:00 | The S5E02 folder tree; a simple drawing of two lists | So far code runs because you call it. The game keeps two lists of functions it calls itself: load (once) and tick (20 times a second). A tag is a list. We add our functions to the game's lists. | Show the tree. Type `/function starter:hello` once as the reminder. |
| 3 | 2:00-4:30 | AI window, then file manager and editor | Four new files: two functions in `starter`, two tags in `minecraft`. Read the AI's paths aloud, folder by folder, before making anything. | Send P1. Create the four files (from the answer if its paths are right, otherwise from the reference after showing the answer). `/reload`. Watch chat and the XP bar. |
| 4 | 4:30-6:30 | The wrong tree next to the right one; game doing nothing | The catch: the tag in `data/starter/tags/...` or in `tags/functions`. Nothing happens and nothing complains. The test that splits the problem: run the function by hand. If it works by hand, the function is fine and the wiring is wrong. | Load the AI's wrong version or a staged pack. `/reload`: nothing. `/function starter:tick`: works. Move the tag file. `/reload`: works. |
| 5 | 6:30-8:00 | `tick.mcfunction` with `@s`, then `@a` | Second catch: `@s` in a tick function is nobody, because the game runs it, not you. `@a` is every player. | Change `@a` to `@s`, save, `/reload`: XP stops. `/function starter:tick` by hand: one point. Change back. |
| 6 | 8:00-9:30 | Chat flooding, hotbar filling; then silence | Why tick needs care. Do the sum: 20 a second, 1,200 a minute. Show a tick that does too much. Use the off switch. Three rules. | Paste the two lines from `catch/tick_too_loud.mcfunction` into `tick.mcfunction`, `/reload`, let it run 5 seconds, `/datapack disable "file/starter_pack"`. Remove the lines, enable, `/reload`. |
| 7 | 9:30-10:30 | Leave and re-enter the world; finished tree | The load message is not there when you open the world, and why. The one idea. Challenge. Next episode. | Quit to title, reopen the world, show chat. `/reload` to show the message. |

## Prompts

**P1** (segment 3)

> I am using Minecraft Java Edition 26.4 (not Bedrock), datapack pack format 129. My
> datapack is starter_pack with the namespace starter, and my functions are in
> starter_pack/data/starter/function. I want one function that runs once when the pack
> loads and shows a green chat message "Starter pack loaded!" to all players, and one
> function that runs every tick and gives every player 1 experience point. Give me the
> full path and contents of all four files: the two function files and the two tag
> files. Use the folder names for 26.4. The functions are run by the game, not by a
> player, so do not use @s unless you set it with execute. I will test with /reload
> and watch chat and my XP bar. Explain why the tag files go where they go.

A good answer has exactly these four paths, and the reference files are a plausible
form of it:

- `starter_pack/data/minecraft/tags/function/load.json` with `{"values": ["starter:load"]}`
- `starter_pack/data/minecraft/tags/function/tick.json` with `{"values": ["starter:tick"]}`
- `starter_pack/data/starter/function/load.mcfunction` with a `tellraw @a` line
- `starter_pack/data/starter/function/tick.mcfunction` with `xp add @a 1 points`

What must be true of any good answer: the tag files are under `data/minecraft`, in
`tags/function` (singular); the values match the function file names; no leading
slashes; the tick line targets `@a`. If the answer differs: `experience add` is the
long form of `xp add` and is fine. Different function names (`starter:init`,
`starter:main`) are fine if the tag values match the file names. `"replace": false`
in the tag JSON is fine. The text of the `tellraw` may be written with quoted keys
(`{"text":"...","color":"green"}`); that should be accepted, but if it is wrapped in
single quotes it is the old style from S5E01's catch. Tags under `data/starter`, or
in `tags/functions`, or `@s` in tick: that is the catch, keep it.

**P2** (segment 4, only if P1 came back wrong and you want the AI to fix it)

> I made those four files and typed /reload in Minecraft Java Edition 26.4. Nothing
> happened: no message and no XP, and no error. But /function starter:tick typed by
> hand does give me 1 XP. Here is my exact folder tree: [paste the tree]. What does
> that tell you about where the problem is? Check each folder name in the tag paths
> against 26.4.

A good answer reasons from the evidence: the function loads, so the fault is in the
tag files' location, and it names `data/minecraft/tags/function/`. If it suggests
renaming to `functions`, it is answering for an old version; say so and use the
reference.

**P3** (viewer challenge, see below)

## Reference solution

Files in `example/`:

- `starter_pack/`: the finished pack, exactly as it sits in a world's `datapacks` folder.
- `commands.txt`: the chat commands for the episode, in order.
- `check_pack.py`: checks a pack folder without the game. `python check_pack.py starter_pack`
- `tests/test_check_pack.py`: `python -m unittest discover -s tests` (run from `example/`).
- `catch/starter_pack_old_tag_folder/` and `catch/starter_pack_wrong_namespace/`:
  staged AI answers (see "The catch"). Each has a `README.txt`.
- `catch/tick_with_at_s.mcfunction`: staged tick function for segment 5.
- `catch/tick_too_loud.mcfunction`: the two lines for the segment 6 demo.

The tree. `hello.mcfunction` and `party.mcfunction` are unchanged from S5E02:

```text
datapacks/
  starter_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/
        tags/
          function/
            load.json                   (new)
            tick.json                   (new)
      starter/
        function/
          hello.mcfunction              (no change)
          party.mcfunction              (no change)
          load.mcfunction               (new)
          tick.mcfunction               (new)
```

All four new files are the catalogue's (mc-05), character for character.

`data/minecraft/tags/function/load.json`:

```json
{
  "values": [
    "starter:load"
  ]
}
```

`data/minecraft/tags/function/tick.json`:

```json
{
  "values": [
    "starter:tick"
  ]
}
```

`data/starter/function/load.mcfunction`:

```mcfunction
# Runs one time, when datapacks load.
tellraw @a {text:"Starter pack loaded!",color:"green"}
```

`data/starter/function/tick.mcfunction`:

```mcfunction
# Runs 20 times every second.
xp add @a 1 points
```

What to point at:

- In the file manager, the two branches under `data`: `minecraft` holds only the two
  lists; `starter` holds the code. Say "their lists, my functions".
- `"starter:tick"` in the JSON and `starter/function/tick.mcfunction` on disk are the
  same name written two ways. If they do not match, the tag points at nothing.
- `@a`, not `@s`, in both functions.
- `tellraw` with `{text:...,color:...}`: the same text format as the item name in S5E01.

## The catch

**What AI does:** it puts the tag files where an older version, or plain intuition,
says they go. Two forms, both common:

1. **Old folder name:** `starter_pack/data/minecraft/tags/functions/tick.json`
   (`functions` with an s, the name before 1.21).
2. **Own namespace:** `starter_pack/data/starter/tags/function/tick.json`. It looks
   tidy, all your files together. It creates `#starter:tick`, which nothing runs.

And a third, in the function rather than the path: `xp add @s 1 points` in tick. The
game runs it, so `@s` is nobody.

**How it looks:** nothing. `/reload` finishes normally. No message, no XP, no red
text. The catalogue's wording for the namespace case is "nothing happens, and there is
no error message to help you"; that was not seen in a game, so confirm it.

**How to notice by reading:** say the tag path out loud one folder at a time:
`data`, `minecraft`, `tags`, `function`. Two places to go wrong: the namespace must be
`minecraft`, and `function` has no s.

**How to notice by testing:** split the problem in two.

1. `/function starter:tick` by hand. If you get 1 XP point, the function file is fine
   and loads. (If it is not offered by Tab, the problem is the function file: go back
   to the S5E02 checks.)
2. So the fault is between the game and the function: the tag. Open the folder and
   read the path.
3. For the `@s` form the split goes the other way: the tag is right, the function
   runs, and by hand it even works (because by hand `@s` is you). If it works by hand
   and not by itself and the paths are right, look for `@s`.

**The fix:** tags in `data/minecraft/tags/function/`; `@a` in the functions.

**If it does not happen on the day:** use `example/catch/starter_pack_old_tag_folder`
or `example/catch/starter_pack_wrong_namespace` (each `README.txt` says how to swap it
in), and `catch/tick_with_at_s.mcfunction` for segment 5. Say on camera that they are
staged. Off camera, `python check_pack.py` on each staged pack reports 1 problem and
names the right folder; copying `tick_with_at_s.mcfunction` over the tick function
gives the "@s is nobody" warning. All three were run while writing the plan.

## Test it on camera

None of these steps could be done by the writer: Minecraft cannot be run in the
writing environment. Expected results in steps 1 to 4 are the catalogue's (mc-05),
which were also never run in a game; the rest are the writer's expectations. Do the
pre-filming checklist first and correct this list to what you saw.

1. Save all four files. `/reload`. Expected: green text "Starter pack loaded!" once.
2. Expected: the XP bar keeps filling and the level number keeps climbing, with no
   input. Time it: about 70 seconds from zero to level 30.
3. `/reload` again. Expected: the green message again (load runs on every reload),
   and XP continues.
4. Put `#` at the start of the `xp` line, save, `/reload`. Expected: XP stops. Remove
   the `#`, save, `/reload`: it resumes.
5. **Break it, the silent way:** move `tick.json` from `data/minecraft/tags/function/`
   to `data/starter/tags/function/` and `/reload`. Expected: the load message appears,
   XP does not move, no error. Then `/function starter:tick` by hand. Expected: one
   point of XP per run. Move the file back, `/reload`: XP resumes.
6. **Break it, the `@s` way:** change `@a` to `@s` in `tick.mcfunction`, `/reload`.
   Expected: XP does not move. `/function starter:tick` by hand: one point. Change it
   back.
7. **Too loud:** add the two lines from `catch/tick_too_loud.mcfunction`, `/reload`.
   Expected: chat fills with a `tick` line 20 times a second and cookies stack up in
   the inventory. After 5 seconds: `/datapack disable "file/starter_pack"`. Expected:
   everything stops at once. Count the cookies: about 100 for 5 seconds. Remove the
   two lines, `/datapack enable "file/starter_pack"`. Expected: the load message, and
   only XP again.
8. Save and quit to title, reopen the world. Expected: no load message in chat, but
   XP is climbing. `/reload`: the message appears.
9. Reset: `/xp set @s 0 levels`, `/xp set @s 0 points`, `/clear @s`.

## The one idea

Load and tick are the two halves of every game ever written: set the table once, then
do a small job over and over, very fast. A tick function is like a metronome with a
task attached: whatever you hang on it happens on every click, twenty a second,
whether you are watching or not. So hang very little on it, aim it exactly, and know
where the stop button is before you start it.

## Viewer challenge and next episode

Challenge: swap the XP for a small green sparkle that follows every player. First
prompt to give the AI (this is P3):

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack starter_pack has a
> tick function at starter_pack/data/starter/function/tick.mcfunction, run by the
> #minecraft:tick tag. Replace its one line so that, instead of giving XP, it shows
> one minecraft:happy_villager particle at the position of every player, every tick.
> The function is run by the game, not by a player, so use execute at @a run in front
> of the particle command. No leading slash. I will test with /reload and by walking
> around in third person. Explain each part of the line.

(The answer should start with `execute at @a run particle minecraft:happy_villager`.
The reference pack does not include it and it was not tested; `execute` is explained
in the next episode.)

Next episode: the game can now run your code, but it cannot remember anything or make
a decision. In S5E04 you add scoreboards for memory and `execute` for decisions, and
build a coin counter and a launch pad.

## Description, chapters, tags

- **Description:** Make a Minecraft datapack run code by itself in Minecraft Java
  Edition 26.4: a load function that runs once and a tick function that runs twenty
  times a second, wired up with two function tags. We catch the silent mistakes an AI
  assistant makes here (tags in the wrong folder, @s where there is no player) and show
  why tick functions need care and how to switch one off.
- **Chapters:**
  - `0:00 Nobody typed this`
  - `0:30 Load and tick: the game's two lists`
  - `2:00 Four files, from an AI prompt`
  - `4:30 The catch: the tag in the wrong folder`
  - `6:30 Why @s is nobody in tick`
  - `8:00 Why tick needs care, and the off switch`
  - `9:30 The missing load message, and the one idea`
- **Tags:** minecraft datapack, tick function, load function, function tags,
  minecraft java edition, mcfunction, coding with AI, game loop

## Verification status

- **Run here:**
  - `python -m unittest discover -s tests` in `example/`: 12 tests, all pass. They
    check that `check_pack.py` finds nothing wrong with `starter_pack`, that every JSON
    file under `example/` parses, that the tree is exactly the seven files shown above,
    that each tag lists exactly its function, that both staged packs are caught, and
    that the staged `@s` tick function produces the warning.
  - `python check_pack.py starter_pack`: 0 problems, 0 warnings, exit 0.
    `python check_pack.py catch/starter_pack_old_tag_folder`: 1 problem (old
    `tags/functions` folder) and 2 warnings (nothing runs load or tick), exit 1.
    `python check_pack.py catch/starter_pack_wrong_namespace`: 1 problem (the tag is
    `#starter:tick`) and 1 warning, exit 1.
  - The repo's checks, called from Python: `pipeline.check_minecraft.lint_mcfunction`
    on all four `.mcfunction` files in `starter_pack`, on the two staged
    `.mcfunction` files, and on `commands.txt`: 0 errors, 0 warnings.
    `check_pack_mcmeta` on `pack.mcmeta` against the pin read by `version_pin()`
    (26.4, format 129): 0 errors, 0 warnings. That lint is shallow: it knows command
    names, slashes and bracket balance only. It reports nothing for either staged
    pack, because every file in them is well formed; only the folders are wrong. It
    also cannot tell that `@s` is wrong in a tick function or that a tick function does
    too much.
  - `check_pack.py` does not judge whether a tick function is too heavy either; the
    test `test_too_loud_tick_is_valid_layout` records that on purpose.
- **Not run:** Minecraft cannot be run in the writing environment. The pack was never
  loaded in a game by the writer, and the catalogue states the same about its own
  lessons. **Confirm in game before filming**, in a 26.4 world with the S5E02 pack
  working:
  1. The four files load and both effects happen on `/reload` (steps 1 to 4).
  2. (mc-05, flagged in the catalogue) The load message is visible on `/reload` but
     not when the world is first opened (step 8).
  3. (All Sprocket Slips, flagged) With `tick.json` under `data/starter/tags/function/`,
     nothing happens and there is no error in chat. Check the log as well, and say
     what it shows.
  4. With the tags in `data/minecraft/tags/functions/` (plural): same check. This form
     is not in the catalogue; the folder rename since 1.21 is confirmed from the wiki
     there, the in-game result is not.
  5. `@s` in a tick function does nothing, with no error, and works when the function
     is run by hand (step 6). Writer's expectation from how function tags are run;
     not in the catalogue.
  6. What `/function starter:tick` prints when run by hand.
  7. Whether the XP bar is visible in Creative in 26.4, or you need Survival for the
     cold open.
  8. The time from zero to level 30 (the plan says about 70 seconds, from the XP
     formula, not measured).
  9. The too-loud demo (step 7): `say` from a tick function prints a line per tick
     (and what name it shows in front), the cookies arrive, and
     `/datapack disable "file/starter_pack"` stops both immediately.
  10. `/xp set @s 0 levels` and `/xp set @s 0 points` reset the bar.
  11. (From S5E02, still applies) plain `129` in `pack.mcmeta` is accepted; otherwise
      `[129, 0]`.
- **Depends on the AI's answer:** segments 3, 4 and 5. P1 names the right rules, so the
  answer may be correct; then use the staged packs and say they are staged. Function
  names, the message wording and the JSON layout may differ from the reference.
