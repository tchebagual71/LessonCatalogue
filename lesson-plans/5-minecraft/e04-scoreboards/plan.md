# S5E04: Scoreboards and execute

Game version for this whole series: **Minecraft Java Edition 26.4. Datapack pack format 129.**
(The pin at the top of `catalogue/03-minecraft-datapacks.md`. Java Edition, not Bedrock.)

## At a glance

- **Promise:** after this you can give a datapack a memory (scoreboards) and the power
  to decide (execute), and you know how to get commands for the right edition and
  version out of an AI.
- **You build:** a coin counter on the sidebar, a gold block launch pad, a diamond pad
  that only works for players with enough coins, and a "You are rich!" title that fires
  once at the moment a player reaches 10 coins.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4, the `starter_pack` datapack from S5E03
  (a load function and a tick function that already run), a plain text editor, any AI
  assistant.
- **Working titles:**
  - Minecraft datapacks: scoreboards and execute, explained by building
  - I asked AI for Minecraft commands. Half were for the wrong game
  - Give your datapack a memory: coins, conditions, a launch pad
- **Thumbnail idea:** a player in mid-air above a gold block, the sidebar showing
  "Coins 10". Text: "IF coins >= 10".

## Why this is worth an episode

Scoreboards are the only variables a datapack has, and `execute` is its only `if`.
Everything later in the series (cooldowns, timers, a whole mini-game) is these two
ideas combined. The wider skill: an AI answers for "Minecraft" in general, which means
a blend of two editions and ten years of syntax, unless you tell it exactly which one
you are on and then test what it gives you.

## New to you?

You taught most of this in the classes (lessons mc-06 and mc-07). Four things here go
further than those lessons:

- **Fake players.** A scoreboard entry does not have to be a real player. Any name
  works, for example `#rich_at`. `scoreboard players set #rich_at vars 10` stores 10
  under that name. Pack makers use this for settings and for game state. By convention
  the name starts with `#`: a real player name cannot contain `#`, and names starting
  with `#` are hidden from the sidebar. (That hiding is long-standing Java behaviour; it
  is on the checklist below because it was not seen in 26.4.) We keep fake players on
  their own objective, `vars`, so the `coins` sidebar only ever lists real players.
- **Comparing two scores.** `matches 10..` compares a score with a fixed range.
  `if score @s coins >= #rich_at vars` compares one score with another. The operators
  are `<`, `<=`, `=`, `>=`, `>`. This lets you change the limit in one place.
- **No score is not zero.** A player who has never been given coins has no `coins`
  score at all. Every `if score` test on them is false, even `matches ..9`, and every
  `unless score` test is true. They also do not appear on the sidebar. `scoreboard
  players add` creates the score starting from 0.
- **Entity tags as "already done" flags.** A tick function runs 20 times a second. "If
  coins are at least 10, show a title" would show the title 20 times a second for ever.
  The fix is a one-word label on the player: `tag @s add rich`. The check only runs for
  players without the tag (`@a[tag=!rich]`), and the function it calls adds the tag.
  That turns "while rich" into "at the moment you become rich".

Text in commands: the part in curly brackets, `{text:"Coins",color:"gold"}`, is a text
component. Since Java 1.21.5 commands read it in the game's own data format (SNBT), so
keys need no quotes. This is one of the places an AI is most often out of date.

Where errors go: `/reload` does not list mistakes in chat. They are written to the game
log: the file `logs/latest.log` inside the `.minecraft` folder, or the launcher's game
output window if you turn that on in the launcher settings. Have the log visible while
you work off camera. What 26.4 writes there for each mistake has not been seen yet; see
the checklist.

A fast check that needs no file: paste a suspicious command into chat with a `/` in
front and do not press Enter. Java's chat box colours the part it cannot read red.

Off camera first: build the whole pack once from the prompts, and work through
"Not run" under Verification status. Nothing in this plan has been run in the game.

## Before you film

- Minecraft Java Edition 26.4 installed from the official Minecraft launcher. Check
  with `/version` in chat.
- A Creative, Superflat world with "Allow Commands" on. Flying off (double-tap Space),
  so you stand on blocks.
- The `starter_pack` from S5E03 in that world's `datapacks` folder, enabled
  (`/datapack list`). If you do not have it, use the example pack in the S5E03 episode
  folder. To film the build you need the S5E03 state, not this episode's finished pack.
- Reset state so the cold open is repeatable. In chat:
  `/scoreboard objectives remove coins`, `/scoreboard objectives remove vars`,
  `/tag @s remove rich`. (Each prints an error if the thing does not exist. That is fine.)
- Place one gold block and one diamond block on the ground a few blocks apart. Summon
  three pigs nearby for the `as` / `at` demo: `/summon minecraft:pig` three times.
- Windows: game windowed on the left, text editor on the right with the
  `starter_pack` folder open, AI assistant in a third window. Editor font 18 pt or
  larger. Game GUI scale large enough that chat is readable in the recording.
- Close anything that shows notifications or personal accounts.
- Check the reference pack before you start (from the repo root):
  `python lesson-plans/5-minecraft/e04-scoreboards/example/tests/check_pack.py`
  Expected last line: `RESULT: OK - reference is clean and every staged file is caught`.
- To run the reference in game: copy `example/datapacks/starter_pack` into the world's
  `datapacks` folder (replace the old one), then `/reload`.

## Cold open (first 30 seconds)

On screen, no talking for the first five seconds: you walk onto the gold block, jump,
and go several blocks up. You land, walk onto the diamond block, jump: a normal jump.
You run `/function starter:coin` (Up arrow, Enter) and the sidebar ticks from 9 to 10.
The gold title "You are rich!" fills the screen. Back onto the diamond block: a bigger
jump than the gold one.

Say: the game just remembered a number and made three decisions with it. That is two
commands, `scoreboard` and `execute`, and today the AI writes most of it, including the
parts it gets wrong.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Finished build in game | See Cold open | Play the cold open |
| 2 | 0:30-2:15 | Game chat, sidebar appearing | A scoreboard objective is a named number per player; `dummy` = only commands change it; set, add, remove, get; this is the pack's only kind of variable | Type the five chat commands under "Chat demo A" in Reference solution |
| 3 | 2:15-4:00 | AI window, then editor, then game | Typing it in chat is lost on a new world; put it in `load`; the prompt names edition, version, pack, files and how you will test | Prompt P1; save `load.mcfunction` and `coin.mcfunction`; `/reload`; `/function starter:coin` |
| 4 | 4:00-6:00 | Pigs, then the gold block | `as` changes who, `at` changes where, `if` asks a yes/no question, `run` is the command; you nearly always want `as @a at @s` together | Type "Chat demo B"; prompt P2; save `tick.mcfunction`; `/reload`; jump on gold |
| 5 | 6:00-8:00 | A wrong answer, in the editor and in game | The catch: answers that mix Bedrock and old Java; how to spot it by reading; what the game does with it; the fix is in the prompt | Show the AI's own slip, or copy in the staged `tick.mcfunction` (say it is staged); `/reload`; test; restore |
| 6 | 8:00-10:30 | Editor: `load`, `tick`, two new files | A fake player holds a setting; compare two scores with `>=`; a tag makes "once" out of "every tick"; `unless` is the way back | Prompt P3; save four files; `/reload` |
| 7 | 10:30-12:15 | Game, sidebar and chat | Prove it: 9, 10, 11, back to 9, then a player with no score at all | Steps 2-9 of "Test it on camera" |
| 8 | 12:15-13:00 | Editor showing `tick.mcfunction` | The one idea; the challenge; next episode | Read the four `execute` lines aloud once, in plain English |

## Prompts

Every prompt repeats the edition and the version. That is deliberate: say so once on
camera.

**P1** (segment 3)

> I am making a datapack for Minecraft Java Edition 26.4. Java Edition, not Bedrock.
> Datapack pack format 129. The pack is called starter_pack and its namespace is
> starter. It already has data/starter/function/load.mcfunction (in the load tag) and
> data/starter/function/tick.mcfunction (in the tick tag).
>
> Write two files in full, each with its path:
> 1. load.mcfunction: create a scoreboard objective called coins, type dummy, display
>    name "Coins" in gold. Show it on the sidebar. Then tell all players
>    "Starter pack loaded!" in green.
> 2. coin.mcfunction: add 1 to the coins score of the player who runs it, and tell
>    that player "Ka-ching! +1 coin" in gold.
>
> Rules: no leading slash inside function files. Use only syntax that is valid in this
> exact version. If you are not sure that a piece of syntax is current for 26.4, tell
> me which piece. I will test with /reload and then /function starter:coin.

A good answer contains: `scoreboard objectives add coins dummy` followed by a text
component; `scoreboard objectives setdisplay sidebar coins`; `scoreboard players add @s
coins 1`; two `tellraw` lines; no slashes; paths under `data/starter/function/`
(`function`, no s). If the text components have quoted keys
(`{"text":"Coins","color":"gold"}`), that form is expected to load too, but it is on the
checklist; the reference uses the unquoted form. If the answer puts the files in a
folder called `functions`, that is the catch arriving early: use it in segment 5.

**P2** (segment 4)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock.
> Write the whole of data/starter/function/tick.mcfunction. It runs every tick. One
> command: any player standing on a minecraft:gold_block gets the jump boost effect for
> 1 second at amplifier 5, with particles hidden. Use execute with as, at, if block and
> run. Explain each part of the line in one sentence. I will test by standing on a gold
> block and jumping, then on grass and jumping.

A good answer is one line of the shape
`execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true`.
What must be true of any answer: a subcommand word straight after `execute`; both `as`
and `at`; `effect give` (the word `give` is required in Java); the block checked is one
below the feet (`~ ~-1 ~`). If it used `positioned as @s` instead of `at @s`, that also
works. If there is no `at`, the test in segment 4 fails (the pad never works), which is
worth showing.

**P3** (segment 6)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock. Here are my
> current load.mcfunction and tick.mcfunction: [paste both files]
>
> Add four things and show every changed or new file in full with its path:
> 1. In load.mcfunction: a second dummy objective called vars, and a fake player
>    #rich_at on vars set to 10.
> 2. In tick.mcfunction: a second launch pad on minecraft:diamond_block with jump boost
>    amplifier 9, which only works for players whose coins score is greater than or
>    equal to #rich_at vars. Compare the two scores. Do not hard-code 10.
> 3. When a player's coins reach #rich_at, run a new function starter:rich for that
>    player once. It shows the title "You are rich!" in gold and tells them the diamond
>    pad is open. It must not run again on later ticks while they stay rich. Use an
>    entity tag called rich to remember that it has run.
> 4. When a tagged player drops below #rich_at, run a new function starter:not_rich
>    once. It removes the tag and tells them in gray.
>
> I will test with coins at 9, 10, 11, back to 9, and with a player who has no coins
> score at all. Tell me what happens in each of those five cases.

A good answer contains: `scoreboard objectives add vars dummy` and
`scoreboard players set #rich_at vars 10` in load; a diamond line with two conditions
chained (`if block ... if score @s coins >= #rich_at vars`); a check restricted to
`@a[tag=!rich]` that calls `starter:rich`; a check restricted to `@a[tag=rich]` using
`unless score` that calls `starter:not_rich`; the two small functions. If the answer
hard-codes `matches 10..`, ask again for the comparison: the point of the fake player is
one place to change the limit. If it uses `matches 10` with no dots, keep it for the
test segment: it breaks at 11. If it tracks "already done" with another score instead
of a tag, that is fine as long as the five test cases pass. Its description of the "no
score" case should say the player is treated as not rich; if it says "no score counts as
0", that is wrong and worth a sentence on camera.

## Reference solution

`example/datapacks/starter_pack/` is the whole pack as it sits in a world's `datapacks`
folder:

```text
starter_pack/
  pack.mcmeta                          min_format and max_format 129
  data/
    minecraft/tags/function/
      load.json                        runs starter:load once
      tick.json                        runs starter:tick every tick
    starter/function/
      hello.mcfunction                 from S5E02, unchanged
      load.mcfunction                  objectives coins and vars, the #rich_at setting
      coin.mcfunction                  +1 coin for whoever runs it
      tick.mcfunction                  two pads and the rich check
      rich.mcfunction                  runs once when a player reaches the line
      not_rich.mcfunction              runs once when they drop below it
```

`example/staged-catch/` is the wrong answer for segment 5 (see The catch).
`example/tests/check_pack.py` is a checker you run on your computer, not in the game.

Run it in game: copy `starter_pack` into the world's `datapacks` folder, `/reload`,
then `/function starter:coin`.

Chat demo A (segment 2), typed one at a time:

```mcfunction
/scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
/scoreboard objectives setdisplay sidebar coins
/scoreboard players set @s coins 10
/scoreboard players add @s coins 5
/scoreboard players remove @s coins 3
/scoreboard players get @s coins
```

Chat demo B (segment 4), with pigs nearby:

```mcfunction
/execute as @e[type=minecraft:pig] run say Oink!
/execute at @e[type=minecraft:pig] run particle minecraft:heart ~ ~1 ~ 0.3 0.3 0.3 0 5
/execute if score @s coins matches 10.. run say I am rich!
/execute unless score @s coins matches 10.. run say I need more coins.
```

`load.mcfunction`:

```mcfunction
# Runs one time, when datapacks load (so also after every /reload).
# coins: one number per player. "dummy" means only commands change it.
scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
scoreboard objectives setdisplay sidebar coins
# vars: numbers that belong to the pack, not to any player.
scoreboard objectives add vars dummy
# A fake player: a made-up name that holds a number. This one is a setting.
scoreboard players set #rich_at vars 10
tellraw @a {text:"Starter pack loaded!",color:"green"}
```

`tick.mcfunction`:

```mcfunction
# Runs 20 times every second.
# Launch pad: any player standing on a gold block gets a big jump.
execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true
# VIP pad: a diamond block gives a bigger jump, but only to players with enough coins.
execute as @a at @s if block ~ ~-1 ~ minecraft:diamond_block if score @s coins >= #rich_at vars run effect give @s minecraft:jump_boost 1 9 true
# Rich check. The tag makes each function run once, at the moment a player crosses the line.
execute as @a[tag=!rich] if score @s coins >= #rich_at vars run function starter:rich
execute as @a[tag=rich] unless score @s coins >= #rich_at vars run function starter:not_rich
```

`rich.mcfunction`:

```mcfunction
# @s just reached the #rich_at line. The tag stops this running again on the next tick.
tag @s add rich
title @s title {text:"You are rich!",color:"gold"}
tellraw @s {text:"The diamond pad is open for you.",color:"gold"}
```

Lines to point at:

- `load`, the `add` lines: after the first load these fail because the objective
  already exists. Inside a function that is silent and harmless, and the scores are kept.
- `load`, `#rich_at`: it is set on every `/reload`. If you change it in chat, the next
  `/reload` puts it back to 10. To change it for good, edit the file.
- `tick`, line 1 of code: read it left to right as a sentence. "For every player, at
  that player's position, if the block below is gold, give them jump boost."
- `tick`, the diamond line: two `if`s in a row mean "and". Both must be true.
- `tick`, last two lines: same comparison, once with `if` for untagged players, once
  with `unless` for tagged players. Together they are an on/off switch.
- `rich`, first line: the tag is added before anything else, so even if a later line
  failed the function could not repeat every tick.

The pad gives an effect; it does not push the player. You have to jump. Jump boost
lasts 1 second and is re-applied every tick while you stand on the block.

## The catch

**The mistake:** the AI answers for the wrong game. "Minecraft commands" in its
training covers Bedrock Edition, Java before 1.13, and every version since. Without a
firm edition and version it blends them, and the blend looks confident. On this task
the usual pieces are:

| What it writes | Where that is from | Java 26.4 form |
|---|---|---|
| `execute @a ~ ~ ~ detect ~ ~-1 ~ gold_block 0 ...` | Java 1.12 and old Bedrock | `execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run ...` |
| `effect @s jump_boost 1 5 true` | Bedrock | `effect give @s minecraft:jump_boost 1 5 true` |
| `scoreboard players test @a coins 10 *` | Java before 1.13, Bedrock | `execute if score @s coins matches 10.. run ...` |
| `titleraw @s title {"rawtext":[...]}` | Bedrock | `title @s title {text:"..."}` |
| files saved under `data/starter/functions/` | Java before 1.21 | `data/starter/function/` |

**How to notice, by reading** (works every time, and is the habit to teach):

1. The word straight after `execute` must be a subcommand: `as`, `at`, `if`, `unless`,
   `store`, `positioned`, `run`. A selector or coordinates there means the old form.
2. `effect` is followed by `give` or `clear`.
3. No `detect`, no `scoreboard players test`, no `titleraw`, no `rawtext`.
4. Folder names inside `data/starter/` have no s.

**How to notice, with the checker:** `python example/tests/check_pack.py <folder that
holds your pack>` reports all four bad lines of the staged file. This was run; see
Verification status. The repo's own lint (`pipeline/check_minecraft.py`) on its own
reports only one of the four (`titleraw`): it knows command names, not their arguments.
Say that on camera: a clean lint is not a working pack.

**How to notice, in the game:** paste a bad line into chat with a `/` and look for red
text. Then save the file, `/reload`, stand on the gold block and jump. Expected: the pad
does nothing, and the log names the file and line. What the game does with the *rest*
of a function file that has one bad line is an open question in the source lessons (see
the checklist): do not narrate it until you have seen it.

**The fix:** put edition and version in every prompt, not just the first. Paste the
bad line back with "this is not valid in Minecraft Java Edition 26.4; which edition and
version is each line from, and what is the 26.4 form?". Then `/reload` and test.

**If it does not happen on the day:** first try the lazy prompt off camera, in a fresh
conversation with no version in it:

> Write Minecraft commands for a launch pad: when a player stands on a gold block they
> get jump boost. Also show the title "You are rich!" when a player has 10 coins on the
> scoreboard.

If that also comes back as clean Java, use the staged file: copy
`example/staged-catch/starter_pack/data/starter/function/tick.mcfunction` over your
`tick.mcfunction`, `/reload`, show the result, then restore your own file and `/reload`
again. Say on camera that this answer is staged and that each line in it is a real
command from another edition or an older version.

## Test it on camera

Step 1 was run while writing this plan. Steps 2-10 give the result expected from
reading the commands. None of them has been seen in the game yet; run them off camera
first and correct this list.

1. On your computer: `python example/tests/check_pack.py`. Expected last line:
   `RESULT: OK - reference is clean and every staged file is caught`.
2. `/reload`. Expected: green "Starter pack loaded!".
3. `/scoreboard players set @s coins 9`. Expected: the gold "Coins" box on the right
   shows your name and 9.
4. Stand on the gold block and jump. Expected: a jump of several blocks. Stand on grass
   and jump about a second later. Expected: a normal jump.
5. Stand on the diamond block and jump. Expected: a normal jump (9 is below the line).
6. `/function starter:coin`. Expected: "Ka-ching! +1 coin", sidebar 10, the title "You
   are rich!" once, and "The diamond pad is open for you." once. Wait three seconds:
   nothing repeats.
7. Diamond block, jump. Expected: higher than the gold pad.
8. `/function starter:coin` again. Expected: sidebar 11, no second title, no gray
   message. (An answer that used `matches 10` fails here.)
9. `/scoreboard players remove @s coins 2`. Expected: sidebar 9, the gray "Below the
   line again" message once, diamond pad back to a normal jump.
10. Input chosen to break it: `/scoreboard players set @s coins 10`, then
    `/scoreboard players reset @s coins`. Now you have no score at all. Expected: you
    vanish from the sidebar, the gray message appears once (no score fails the `>=`
    test), nothing errors. Then
    `/execute if score @s coins matches ..9 run say low`. Expected: nothing is said,
    because no score is not 0. `/function starter:coin` brings you back at 1.

## The one idea

A scoreboard is the whiteboard on the wall: one column per name, and anything can read
it. `execute` is the person at the door who looks at the whiteboard before letting a
command through: who is asking, where are they standing, is the number high enough.
Almost every datapack feature is that pair: write a number down, then check it before
you act.

## Viewer challenge and next episode

Challenge: pay players for jumping. Minecraft can count jumps by itself. First prompt:

> I am using Minecraft Java Edition 26.4, not Bedrock. My datapack starter_pack
> (namespace starter) has a dummy objective coins and a tick function. Add an objective
> that counts jumps by itself using the criterion minecraft.custom:minecraft.jump. In
> the tick function, every time a player's jump count reaches 10, give them 1 coin and
> set the jump count back to 0. Show the changed files in full. I will test by jumping
> 30 times and expecting 3 coins.

Next episode: content with no commands at all. A crafting recipe, a loot table and an
advancement are plain JSON files that the game reads, and that is where AI answers are
most out of date.

## Description, chapters, tags

- **Description:** Scoreboards are the variables of a Minecraft datapack and execute is
  its if statement. We build a coin counter, a launch pad and a "rich" check in
  Minecraft Java Edition 26.4, with an AI writing the commands, and we catch it mixing
  in Bedrock and outdated Java syntax.
- **Chapters:**
  - `0:00 What we are building`
  - `0:30 Scoreboards: a number per player`
  - `2:15 Coins in the load function`
  - `4:00 Execute: as, at, if, run`
  - `6:00 The AI answered for the wrong Minecraft`
  - `8:00 Fake players, comparing scores, run once`
  - `10:30 Testing it: 9, 10, 11 and no score`
  - `12:15 The one idea and your challenge`
- **Tags:** minecraft datapack, minecraft commands, scoreboard, execute command,
  minecraft java edition, coding with ai, datapack tutorial, learn to code

## Verification status

- **Run here:**
  - `python lesson-plans/5-minecraft/e04-scoreboards/example/tests/check_pack.py`
    Result: reference pack 0 problems (6 functions, objectives `coins` and `vars`);
    with the staged `tick.mcfunction` copied over it, 4 problems, one per bad line;
    exit code 0.
  - Inside that script: all 3 JSON files parse; `pack.mcmeta` passes
    `check_pack_mcmeta` against the pin read from the track file (26.4, format 129);
    every `.mcfunction` passes `pipeline.check_minecraft.lint_mcfunction` with no errors
    and no warnings; every function named in a tag or a `function` command exists; every
    objective used is created in `load.mcfunction`.
  - The repo lint alone on the staged file: 1 error (`titleraw`). The other three bad
    lines pass it. The lint is shallow: it checks command names, slashes and brackets,
    not arguments.
- **Not run:** Minecraft cannot be run here. Nothing in this plan has been loaded in
  the game. Confirm in a 26.4 world before filming:
  1. `/version` says 26.4, and the pack shows in `/datapack list` with
     `min_format` / `max_format` 129 (the track notes say to use `[129, 0]` for both if
     the plain number is rejected).
  2. Every step of "Test it on camera", in order. Correct the expected results there.
  3. `scoreboard objectives add` with a text component display name, and the sidebar
     look.
  4. That a repeated `scoreboard objectives add` on `/reload` is silent.
  5. `if score @s coins >= #rich_at vars` loads and behaves as described, including the
     no-score case in step 10.
  6. Fake players starting with `#` do not show on the sidebar. (Here they are on
     `vars`, which is never displayed, so the build does not depend on it.)
  7. Jump heights: amplifier 5 on gold, amplifier 9 on diamond. The difference must be
     obvious on camera; raise the second number if it is not.
  8. `title @s title {text:...}` shows without setting times first.
  9. A text component with quoted keys (`{"text":"Coins"}`) still loads, in case the AI
     writes that form.
  10. **Open question from the source lessons:** what one bad line does to a whole
      function file. Lesson mc-11 describes a bad line in `load.mcfunction` as failing
      by itself ("the objective is never made", and later lines fail only because they
      use it); lesson mc-12 says the whole function "will not load". Load the staged
      `tick.mcfunction`, `/reload`, read `logs/latest.log`, and check whether
      `/function starter:tick` still exists. Narrate what you see.
  11. How each bad line looks when pasted into chat (red text, and where the red
      starts), and what `/reload` prints in chat, if anything.
- **Depends on the AI's answer:** the wording and layout of P1-P3 answers; whether it
  uses a tag or a score for the run-once flag; whether the catch happens unprompted.
  The lazy prompt may also return correct Java, in which case use the staged file.
