# S5E05: Loot, recipes, advancements

Game version for this whole series: **Minecraft Java Edition 26.4. Datapack pack format 129.**
(The pin at the top of `catalogue/03-minecraft-datapacks.md`. Java Edition, not Bedrock.)

## At a glance

- **Promise:** after this you can add a crafting recipe, a random loot table and a
  "when the player does X" trigger to Minecraft with plain JSON files, and you can tell
  when an AI hands you a file format from an older version.
- **You build:** a Treasure Wand. Craft it from a gold ingot and a stick, right-click
  it to roll your own loot table, wait out a 5 second cooldown, and eat the cookies it
  drops for a speed boost.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4, the `starter_pack` from S5E04, a plain
  text editor, any AI assistant.
- **Working titles:**
  - Custom recipes, loot and triggers in Minecraft with zero mods
  - The AI wrote my Minecraft loot table for the wrong year
  - Minecraft datapacks: recipe, loot table, advancement, one build
- **Thumbnail idea:** a crafting grid with a gold ingot above a stick and a
  question mark in the result slot; a diamond falling out of a wand. Text: "JUST JSON".

## Why this is worth an episode

Most of what a game contains is data, not code: what crafts into what, what drops,
what counts as an achievement. Minecraft lets you edit that data directly, and the same
is true of most engines. The skill underneath is working with file formats that change
between versions: an AI knows the format that was common in its training text, which is
usually the old one, so you learn to pin the version, check against a known-good
example, and test.

## New to you?

You taught these as four separate lessons (mc-08 to mc-11). Here they become one
build, and a few things are worth having straight before you film.

- **Data-driven.** A recipe, a loot table and an advancement are not commands. They
  are JSON files in folders with fixed names. The game reads them on `/reload`. The
  folder decides what the file is, and the path decides its name:
  `data/starter/loot_table/treasure.json` is the loot table `starter:treasure`.

  | Folder inside `data/starter/` | What goes in it | Used by |
  |---|---|---|
  | `function/` | `.mcfunction` command files | `/function`, tags, advancements |
  | `recipe/` | crafting and smelting recipes | the crafting table, by itself |
  | `loot_table/` | random item lists | `/loot`, chests, mobs, blocks |
  | `advancement/` | things the game watches for | the game, by itself |

  All four names are singular. Before Java 1.21 they were plural (`recipes`,
  `loot_tables`, ...). A file in a folder with the old name is not an error: the game
  never looks there, so nothing happens and nothing is reported.
- **Two formats that look alike.** Files are strict JSON: every key in double quotes,
  no trailing commas, no comments. Text inside commands (`{text:"Treasure!"}`) is the
  game's own looser format. Do not copy one style into the other.
- **Loot table words.** A table has pools. A pool is rolled `rolls` times. Each roll
  picks one entry; an entry's chance is its `weight` divided by the total of all
  weights in the pool. Weights are shares, not percentages. A `modifier` changes the
  picked item, for example how many you get.
- **The loot format changed recently.** The track's notes record that version 26.3
  renamed loot table fields: `functions` became `modifier`, the `function` key inside
  each became `type`, `conditions` became `condition`, and a number range must name its
  `type` (for example `minecraft:uniform`). Almost everything written about loot tables
  before that uses the old names, so expect an AI to use them. The notes also call the
  loot table the highest-risk file in the track; it is first on the checklist.
- **Advancements as triggers.** An advancement is the game's "achievement" system, but
  one with no `display` part is invisible and makes a good event listener: "when a
  player finishes eating a cookie, run this function". An advancement is earned once
  per player, so the function's first job is to take it away again
  (`advancement revoke`), ready for next time.
- **Detecting a right-click.** There is no "on click" event for functions. The trick:
  a scoreboard objective with a statistic as its criterion. The game adds 1 to
  `minecraft.used:minecraft.carrot_on_a_stick` each time a player right-clicks with
  that item. The tick function watches for a score of 1 or more, reacts, and sets it
  back to 0. A carrot on a stick is used because right-clicking it does nothing else.
- **Cooldown.** A score that is set to 100 and loses 1 every tick. 20 ticks are one
  second, so 100 is 5 seconds. The wand only works while it is 0 (or not set).
- **Known-good examples.** When you doubt a format, compare with the game's own files.
  The Minecraft Wiki has a page per file type, and the vanilla data files (the ones
  inside the game) show what the current version itself uses. The track's notes list
  which pages and files its formats were checked against.

Off camera first: build it once from the prompts and work through "Not run" under
Verification status. Nothing in this plan has been run in the game.

## Before you film

- Minecraft Java Edition 26.4 from the official launcher; check with `/version`.
- The Creative, Superflat test world from S5E04 with `starter_pack` in its `datapacks`
  folder and enabled. You need the S5E04 state of the pack to film the build.
- A crafting table placed in the world. In your hotbar: gold ingots, sticks.
- Empty the rest of your inventory (`/clear @s`, then re-add the ingots and sticks) so
  loot is easy to see when it arrives.
- Have the game log visible off camera (`logs/latest.log` in the `.minecraft` folder,
  or the launcher's game output window). JSON mistakes are reported there, not in chat.
- Windows: game on the left, editor on the right with the `starter_pack` folder tree
  showing, AI assistant in a third window. Editor font 18 pt or larger. Turn on the
  editor's file tree: folder names are half of this episode.
- Check the reference pack (from the repo root):
  `python lesson-plans/5-minecraft/e05-loot-recipes-advancements/example/tests/check_pack.py`
  Expected last line: `RESULT: OK - reference is clean and every staged file is caught`.
- Know the odds before you roll on camera:
  `python lesson-plans/5-minecraft/e05-loot-recipes-advancements/example/tests/loot_odds.py`
- To run the reference in game: copy `example/datapacks/starter_pack` into the world's
  `datapacks` folder (replace the old one), then `/reload`.

## Cold open (first 30 seconds)

On screen: a crafting table. You put a gold ingot above a stick and a carrot on a stick
appears in the result slot. You take it, right-click: cookies and gold ingots land in
your inventory and "Treasure!" shows in chat. You click again at once: "Wand is
recharging...". You eat one of the cookies and the speed effect icon appears.

Say: none of that is a mod. It is three small JSON files and four short functions, and
the game was already built to read them. The hard part today is that the AI keeps
writing those files the way they looked a few versions ago.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Finished build in game | See Cold open | Play the cold open |
| 2 | 0:30-1:30 | Editor file tree of `starter_pack` | Content as data; the folder says what a file is; the path is its name; four singular folder names | Create empty folders `recipe`, `loot_table`, `advancement` next to `function` |
| 3 | 1:30-3:45 | AI window, `recipe/wand.json`, crafting table | A recipe is a picture of the grid (`pattern`), a legend (`key`) and a `result`; no command needed, the table just knows | Prompt P1; save; `/reload`; craft; then try the pattern upside down |
| 4 | 3:45-6:15 | `loot_table/treasure.json`, then chat | Pools, rolls, weights as shares; 6 + 3 + 1 = 10 so a diamond is 1 roll in 10; roll it many times before you believe it | Prompt P2; save; `/reload`; `/loot give @s loot starter:treasure` ten times with Up arrow |
| 5 | 6:15-8:15 | An old-format answer next to the working file | The catch: valid JSON in last year's format; a wrong folder fails silently; how to notice; why the prompt names the version and the changed fields | Show the AI's own slip or the staged files (say they are staged); test; restore |
| 6 | 8:15-10:15 | `advancement/eat_cookie.json`, `cookie_power.mcfunction` | An invisible advancement is an event listener; once per player, so revoke first; `@s` is the player who ate | Prompt P3; save both; `/reload`; eat two cookies in a row |
| 7 | 10:15-12:45 | `load`, `tick`, `wand`, `wand_treasure` | A statistic objective detects the click; reset it so one click counts once; cooldown is a score counting down; the wand calls the loot table | Prompt P4; save four files; `/reload` |
| 8 | 12:45-14:15 | Game: the whole loop | Prove the chain end to end, then try to break it | Steps 2-9 of "Test it on camera" |
| 9 | 14:15-15:00 | Editor file tree | The one idea; the challenge; next episode | Point at each folder once more |

If you run long: drop segment 7 and its test steps, trigger the loot table with
`/loot give` only, and give the wand as the viewer challenge. The episode still covers
the three file types in its title.

## Prompts

**P1** (segment 3)

> I am making a datapack for Minecraft Java Edition 26.4. Java Edition, not Bedrock.
> Datapack pack format 129. The pack is starter_pack, namespace starter.
>
> Write a shaped crafting recipe: one minecraft:gold_ingot directly above one
> minecraft:stick gives 1 minecraft:carrot_on_a_stick. Give me the full file path
> inside the pack and the complete JSON.
>
> Use the recipe format for this exact version. As far as I know that means: the folder
> is called recipe (singular), the values in "key" are plain item ID strings, and
> "result" uses "id" and "count". If any of that is wrong for 26.4, tell me rather than
> guessing. I will test with /reload and a crafting table, and I will also try the two
> items the other way up.

A good answer contains: the path `data/starter/recipe/wand.json` (any file name is
fine); `"type": "minecraft:crafting_shaped"`; a two-row pattern of one character each;
a `key` whose values are strings; a `result` with `id` and `count`. A `category` line
is optional. If the answer uses a different file name, the recipe still works: recipes
are found by folder, not by name. If it gives `{"item": ...}` objects or a `recipes`
folder despite the prompt, that is the catch: keep it for segment 5.

**P2** (segment 4)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock.
>
> Write a loot table called starter:treasure with one pool and 2 rolls: cookies with
> weight 6 (2 to 5 at a time), gold ingots with weight 3 (1 to 3 at a time), and a
> single diamond with weight 1. Give the full file path and the complete JSON.
>
> Loot table JSON changed in version 26.3. Use the 26.3-and-later names: "modifier" on
> an entry (not "functions"), "type" inside each modifier (not "function"), and a
> "type" such as minecraft:uniform on the count range. If you only know the older
> format, say so and I will convert it. I will test with /reload and
> /loot give @s loot starter:treasure, twenty times.
>
> Then tell me the chance that one roll gives a diamond, and the chance of at least one
> diamond in a single use.

A good answer contains: the path `data/starter/loot_table/treasure.json`; one pool with
`"rolls": 2`; three entries of `"type": "minecraft:item"` with weights 6, 3 and 1; the
count ranges written with the new names. The odds it states should be 10% per roll and
19% per use (1 minus 0.9 times 0.9). If it says 20%, that is a small second catch you
can show: check the arithmetic with `loot_odds.py`. If the JSON differs from the
reference in field names, do not judge it by eye: test it in game, and compare it with
the reference file, which follows the track's source-checked format.

**P3** (segment 6)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock.
>
> I want a hidden advancement (no display, so no pop-up) called starter:eat_cookie that
> runs the function starter:cookie_power every time a player finishes eating a cookie.
> The function gives that player speed level 3 for 10 seconds and tells them
> "Cookie power!" in gold. It must work every time, not only the first time.
> Give both files in full with their paths, and explain what makes it repeat.
> I will test by eating two cookies in a row.

A good answer contains: `data/starter/advancement/eat_cookie.json` with one criterion
using the trigger `minecraft:consume_item` limited to cookies, and
`"rewards": {"function": "starter:cookie_power"}`; a function whose first command is
`advancement revoke @s only starter:eat_cookie`. "Speed level 3" is amplifier 2 in the
command (`effect give @s minecraft:speed 10 2`): amplifiers count from 0. If the
function has no `revoke`, do not fix it yet: the two-cookie test in segment 6 shows the
problem on camera. If the item condition is written differently from the reference
(`"items": "minecraft:cookie"`), test it; if any food triggers it, the condition was
ignored.

**P4** (segment 7)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock. Here are my
> current load.mcfunction and tick.mcfunction: [paste both files]
>
> Make a carrot on a stick work as a wand:
> 1. In load.mcfunction add an objective wand_use that counts right-clicks with a
>    carrot on a stick by itself (use the current Java statistic criterion name), and a
>    dummy objective cooldown.
> 2. In tick.mcfunction: lower cooldown by 1 each tick for players whose cooldown is
>    above 0, and run starter:wand as any player whose wand_use is 1 or more.
> 3. wand.mcfunction: set the player's wand_use back to 0. If their cooldown is above
>    0, tell them "Wand is recharging..." in gray. Otherwise run starter:wand_treasure.
> 4. wand_treasure.mcfunction: give the player one use of the loot table
>    starter:treasure, tell them "Treasure!" in aqua, and set their cooldown to 5
>    seconds, written in ticks.
>
> Keep every line that is already in my two files. Show all four files in full with
> paths. I will test by clicking twice quickly, then waiting 5 seconds.

A good answer contains: the criterion `minecraft.used:minecraft.carrot_on_a_stick`;
`scoreboard players remove @a[scores={cooldown=1..}] cooldown 1`; a reset of `wand_use`
before anything else in `wand`; an `if` / `unless` pair on the same cooldown test;
`loot give @s loot starter:treasure`; a cooldown of 100. If it sets the cooldown to 5,
keep it for the test segment: the wand recharges in a quarter of a second. If it
dropped lines from your `tick.mcfunction` (the pads from S5E04), that is common: ask
for the whole file again and compare.

## Reference solution

`example/datapacks/starter_pack/` is the whole pack as it sits in a world's `datapacks`
folder. New or changed in this episode:

```text
starter_pack/
  pack.mcmeta                          unchanged
  data/
    minecraft/tags/function/           unchanged (load.json, tick.json)
    starter/
      recipe/
        wand.json                      NEW  gold ingot over stick -> carrot on a stick
      loot_table/
        treasure.json                  NEW  cookies 6, gold 3, diamond 1, two rolls
      advancement/
        eat_cookie.json                NEW  hidden trigger: finished eating a cookie
      function/
        cookie_power.mcfunction        NEW  revoke, speed, message
        wand.mcfunction                NEW  one click: recharging, or treasure
        wand_treasure.mcfunction       NEW  roll the loot table, start the cooldown
        load.mcfunction                CHANGED  adds wand_use and cooldown
        tick.mcfunction                CHANGED  adds the cooldown and wand lines
        hello, coin, rich, not_rich    unchanged from S5E04
```

`example/staged-catch/` holds the old-format files for segment 5.
`example/tests/check_pack.py` checks the pack on your computer.
`example/tests/loot_odds.py` works out the loot odds from the weights.

Run it in game: copy `starter_pack` into the world's `datapacks` folder, `/reload`,
craft the wand (or `/give @s minecraft:carrot_on_a_stick`) and right-click.

`recipe/wand.json`:

```json
{
  "type": "minecraft:crafting_shaped",
  "category": "misc",
  "pattern": [
    "G",
    "S"
  ],
  "key": {
    "G": "minecraft:gold_ingot",
    "S": "minecraft:stick"
  },
  "result": {
    "id": "minecraft:carrot_on_a_stick",
    "count": 1
  }
}
```

One entry of `loot_table/treasure.json` (the file has three):

```json
{
  "type": "minecraft:item",
  "name": "minecraft:cookie",
  "weight": 6,
  "modifier": [
    {
      "type": "minecraft:set_count",
      "count": {
        "type": "minecraft:uniform",
        "min": 2,
        "max": 5
      }
    }
  ]
}
```

`advancement/eat_cookie.json`:

```json
{
  "criteria": {
    "ate_cookie": {
      "trigger": "minecraft:consume_item",
      "conditions": {
        "item": {
          "items": "minecraft:cookie"
        }
      }
    }
  },
  "rewards": {
    "function": "starter:cookie_power"
  }
}
```

`wand.mcfunction` and `wand_treasure.mcfunction`:

```mcfunction
# @s just right-clicked with the wand.
scoreboard players set @s wand_use 0
execute if score @s cooldown matches 1.. run tellraw @s {text:"Wand is recharging...",color:"gray"}
execute unless score @s cooldown matches 1.. run function starter:wand_treasure
```

```mcfunction
# The wand works. Roll the treasure table, then start a 5 second cooldown.
# 5 seconds x 20 ticks = 100 ticks.
loot give @s loot starter:treasure
tellraw @s {text:"Treasure!",color:"aqua"}
scoreboard players set @s cooldown 100
```

The two lines added to `tick.mcfunction`:

```mcfunction
scoreboard players remove @a[scores={cooldown=1..}] cooldown 1
execute as @a[scores={wand_use=1..}] run function starter:wand
```

Lines to point at:

- Recipe `pattern`: two rows of one character. The pattern is the smallest box that
  holds the shape, so it works anywhere in the grid, but only this way up.
- Recipe `key`: plain strings. Recipe `result`: `id`, not `item`.
- Loot `weight`: 6, 3, 1. Total 10. Say the shares aloud.
- Loot `modifier` and the two `type` lines: these are the words that changed in 26.3.
- Advancement: no `display` block, so nothing pops up. `rewards.function` is the link
  from data to code.
- `cookie_power`, first command: `advancement revoke`. The name after `only` must match
  the file: `advancement/eat_cookie.json` in namespace `starter` is `starter:eat_cookie`.
- `wand`, first command: resetting `wand_use` is what makes one click count once.
- `wand`, the `if` / `unless` pair: the same test twice. A player who has never used
  the wand has no cooldown score, so `unless` is true and the wand works first time.
- The recipe makes an ordinary carrot on a stick, so every carrot on a stick is a
  wand, including ones found in the world. That is a limit of this build, and the
  viewer challenge.

Loot odds, from `loot_odds.py`: per roll cookie 60%, gold 30%, diamond 10%. Per use
(two rolls) at least one diamond 19%. No diamond at all in 10 uses: 12%. In 20 uses:
1.5%. Roll twenty times on camera if you want to be nearly sure of showing one.

## The catch

**The mistake:** the AI writes a correct file for an older version. The JSON parses,
the structure looks professional, and it is in a format the pinned version no longer
reads. Data formats are where this bites hardest, because they changed more recently
than most of what has been written about them.

| What it writes | From | Form used in this track for 26.4 |
|---|---|---|
| folder `recipes/`, `loot_tables/`, `advancements/`, `functions/` | before Java 1.21 | singular: `recipe/`, `loot_table/`, `advancement/`, `function/` |
| recipe key `"G": { "item": "minecraft:gold_ingot" }` | older recipe format | `"G": "minecraft:gold_ingot"` |
| recipe result `"item": "minecraft:carrot_on_a_stick"` | before Java 1.20.5 | `"id": "minecraft:carrot_on_a_stick"` |
| loot entry `"functions": [ { "function": "minecraft:set_count", ...` | before 26.3 | `"modifier": [ { "type": "minecraft:set_count", ...` |
| loot count `{ "min": 2, "max": 5 }` | before 26.3 | `{ "type": "minecraft:uniform", "min": 2, "max": 5 }` |
| criterion `stat.useItem.minecraft.carrot_on_a_stick` | Java 1.12 | `minecraft.used:minecraft.carrot_on_a_stick` |

**How to notice, by reading:** check the folder name in the path the AI gives before
you read a single line of JSON. Then look for the words `item` in a recipe result and
`functions` in a loot table. Compare field by field with a file you know works.

**How to notice, with the checker:**
`python example/tests/check_pack.py <folder that holds your pack>` reports the staged
recipe (wrong folder, `item` in the result, object keys) and the staged loot table
(`functions`, `function`, a count with no `type`). This was run; see Verification
status. It checks against the field names recorded in the track's notes. It is not the
game.

**How to notice, in the game:** this is the test that counts. After `/reload`, put the
gold ingot over the stick: with the staged recipe, expect no result. Run
`/loot give @s loot starter:treasure` several times: with the staged table, expect
either an error, nothing, or items in the wrong amounts. Which of those 26.4 does has
not been seen; find out off camera and look in the log. The dangerous case is the
silent one: a file in a folder called `recipes` produces no message anywhere.

**The fix:** state the edition and version in every prompt, name the fields you know
changed, and ask the AI to say when it only knows an older format. When it slips, paste
its file back with "this is the format from before [version]; convert it to the format
for Minecraft Java Edition 26.4 and list each field you changed". Then `/reload` and
test.

**If it does not happen on the day:** ask P1 and P2 again off camera in a fresh
conversation with the version sentences removed. If the answers are still current, use
the staged files: move your `recipe/wand.json` out of the pack, copy in
`example/staged-catch/starter_pack/data/starter/recipes/` and copy the staged
`loot_table/treasure.json` over yours. `/reload`, show the crafting table and the loot
command, then restore your files and `/reload`. Say on camera that these two files are
staged, and that both are real formats from older versions.

## Test it on camera

Step 1 was run while writing this plan. Steps 2-10 give the result expected from
reading the files. None of them has been seen in the game yet; run them off camera
first and correct this list.

1. On your computer: `python example/tests/check_pack.py`. Expected last line:
   `RESULT: OK - reference is clean and every staged file is caught`.
2. `/reload`. Expected: green "Starter pack loaded!".
3. Crafting table: gold ingot in any slot with a stick directly below it. Expected: a
   carrot on a stick in the result slot. Take it.
4. Input chosen to break it: stick above, gold ingot below. Expected: no result. Side
   by side: no result.
5. `/loot give @s loot starter:treasure`, ten times (Up arrow, Enter). Expected: every
   use gives two picks; mostly cookies in stacks of 2 to 5, some gold ingots in 1 to 3,
   a diamond in roughly one use in five. No diamond in ten uses happens about one time
   in eight, so keep rolling rather than calling it broken.
6. Hold the wand and right-click once. Expected: "Treasure!" in aqua and new items.
7. Input chosen to break it: right-click five more times as fast as you can. Expected:
   "Wand is recharging..." each time and no new items. (An answer with a cooldown of 5
   instead of 100 fails here.)
8. Wait five seconds, right-click. Expected: "Treasure!" again.
9. Eat a cookie (hold right-click until it is gone). Expected: "Cookie power!" in gold
   and the speed effect. Eat a second one straight away. Expected: the message again.
   (An answer with no `advancement revoke` fails on the second cookie.)
10. Use the gold ingots from the loot to craft a second wand. Expected: it works, and
    it shares the cooldown, because the cooldown belongs to the player, not the item.

## The one idea

A game is mostly a pile of tables: what makes what, what drops what, what counts as an
achievement. Minecraft keeps those tables in files you are allowed to edit, like a
restaurant that hands you the menu and a pen. Code is only needed where two tables have
to be connected, and here that is four short functions.

## Viewer challenge and next episode

Challenge: right now any carrot on a stick is a wand. Make the recipe produce a wand
with its own name, and make only that item work. First prompt:

> I am using Minecraft Java Edition 26.4, not Bedrock. My datapack starter_pack
> (namespace starter) has a shaped recipe at data/starter/recipe/wand.json whose result
> is a plain minecraft:carrot_on_a_stick. Change the result so the crafted item has the
> custom name "Treasure Wand" in aqua, not italic, using item components in the recipe
> result. Then tell me how my wand function can check that the player is holding that
> named item and not an ordinary carrot on a stick. Item component formats have changed
> across versions: say which version each piece of syntax is from. I will test by
> crafting one and by using a plain carrot on a stick, which should do nothing.

Next episode: the capstone. Everything from this series in one pack: a 60 second
mini-game with a start, a timer, random coin drops, a stop and a score.

## Description, chapters, tags

- **Description:** Custom crafting recipes, loot tables and advancement triggers in
  Minecraft Java Edition 26.4 are plain JSON files. We build a craftable Treasure Wand
  with a cooldown that rolls our own loot table, with an AI writing the files, and we
  catch it using formats from older versions.
- **Chapters:**
  - `0:00 What we are building`
  - `0:30 Content as data: four folders`
  - `1:30 A crafting recipe`
  - `3:45 A loot table and how weights work`
  - `6:15 The AI used an old file format`
  - `8:15 An advancement that runs a function`
  - `10:15 A wand with a cooldown`
  - `12:45 Testing the whole loop`
  - `14:15 The one idea and your challenge`
- **Tags:** minecraft datapack, loot table, custom recipe, minecraft advancement,
  minecraft java edition, coding with ai, datapack tutorial, json

## Verification status

- **Run here:**
  - `python lesson-plans/5-minecraft/e05-loot-recipes-advancements/example/tests/check_pack.py`
    Result: reference pack 0 problems (9 functions, 1 loot table, 1 advancement,
    objectives `coins`, `cooldown`, `vars`, `wand_use`); with the staged files copied
    over it, 10 problems (6 in the loot table, 4 in the recipe), both staged files
    reported; exit code 0.
  - Inside that script: all 6 JSON files parse; `pack.mcmeta` passes
    `check_pack_mcmeta` against the pin (26.4, format 129); all 9 `.mcfunction` files
    pass `pipeline.check_minecraft.lint_mcfunction` with no errors and no warnings;
    every function, loot table and advancement referenced by a command, a tag or the
    advancement exists; every objective used is created in `load.mcfunction`.
  - `python lesson-plans/5-minecraft/e05-loot-recipes-advancements/example/tests/loot_odds.py`
    Result: per roll 60% / 30% / 10%; at least one diamond per use 19.0%; no diamond in
    10 uses 12.2%, in 20 uses 1.5%; a 100,000-roll simulation matched within 1 point.
    This is arithmetic on the weights, not the game's random generator.
  - The repo lint is shallow and does not read JSON content at all. The field-name
    checks in `check_pack.py` only compare against the names the track's notes record
    for 26.4.
  - `treasure.json`, `eat_cookie.json` and `cookie_power.mcfunction` are lessons mc-09
    and mc-10 unchanged. `wand.mcfunction` and the load and tick lines for the wand
    are lesson mc-11, with one change: the function it calls is `wand_treasure`
    instead of the lesson's `wand_zap`. New here: `recipe/wand.json` (same format as mc-08,
    different items) and `wand_treasure.mcfunction`.
- **Not run:** Minecraft cannot be run here. Nothing in this plan has been loaded in
  the game. Confirm in a 26.4 world before filming:
  1. **The loot table first.** `/loot give @s loot starter:treasure` gives items in the
     stated amounts. The track's notes rate this file the highest risk (the format
     changed in 26.3 and was checked against sources, not the game). The file has no
     root `type`; if the game complains, the notes say to add
     `"type": "minecraft:chest"` at the top and retest.
  2. The recipe: gold ingot over stick gives a carrot on a stick, with no need to
     unlock it in the recipe book, and it does not clash with a vanilla recipe.
  3. The advancement fires when a Creative player eats a cookie while not hungry, and
     fires again on the second cookie. If you cannot eat, switch to Survival and lower
     your food bar first.
  4. `minecraft.used:minecraft.carrot_on_a_stick` goes up on a plain right-click in
     26.4, also in Creative. Check with `/scoreboard players get @s wand_use` after
     commenting out the wand line in tick.
  5. `loot give` called from a function run by tick puts items in the inventory, and
     what happens when the inventory is full.
  6. Every step of "Test it on camera", in order. Correct the expected results there.
  7. What the staged files do in 26.4: the recipe in `recipes/` (expected: ignored,
     no message), and the old-format loot table (error, nothing, or wrong amounts).
     Read `logs/latest.log` after `/reload` and narrate only what you saw.
  8. **Open question from the source lessons:** what one bad line does to a whole
     function file. Lesson mc-11 describes the old criterion line in `load.mcfunction`
     as failing by itself ("the objective is never made"); lesson mc-12 says a function
     with a bad line "will not load". To settle it: put
     `scoreboard objectives add wand_use stat.useItem.minecraft.carrot_on_a_stick` in
     `load.mcfunction`, `/reload`, and see whether the green loaded message still
     appears and whether `coins` still exists in a new world. Restore the file after.
  9. The viewer challenge is a prompt only. Item components in recipe results and the
     held-item check were not written or tested here.
- **Depends on the AI's answer:** file names, the optional `category` line, how the
  cookie condition is written, whether it keeps your existing tick lines in P4, and
  whether the old formats appear unprompted. The odds answer in P2 may be wrong; the
  script gives the right numbers.
