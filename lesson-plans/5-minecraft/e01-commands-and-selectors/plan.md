# S5E01: Commands and target selectors

Source: `catalogue/03-minecraft-datapacks.md`, lessons mc-01 and mc-02.
Version pin, as the track states it: **Minecraft Java Edition 26.4. Datapack pack format 129.**
This episode is typed in chat only. No files, no datapack yet.

## At a glance

- **Promise:** after watching, you can write a Minecraft command that hits exactly the
  entities you mean, and you can tell when an AI has handed you a command for the wrong
  edition or an old version.
- **You build:** a set of chat commands: a named item made with components, and a "pig
  party" where one line makes the near pigs glow, one lifts exactly two at random, and
  one cleans up pigs only.
- **Runtime target:** 11-12 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4 and a Creative world with commands on.
  No earlier episodes. An AI assistant for two prompts.
- **Working titles:**
  - Minecraft commands are code (and AI gets them wrong)
  - Pick exactly who: Minecraft target selectors explained
  - Why AI writes Minecraft commands that do not work
- **Thumbnail idea:** six pigs in a row, two floating with a glow outline, chat bar
  showing a selector in brackets. Words: "ONLY THESE TWO".

## Why this is worth an episode

A command is a small program: a name, a target, and details. Selectors with filters are
the first place a beginner writes a real query ("pigs, within 10 blocks, nearest two"),
and the same thinking carries to every later episode in this series. It is also the
cleanest demonstration of the series' main lesson about AI: Minecraft has two editions
and years of changed syntax, and an assistant will mix them unless you pin it down and
then test what it gives you.

## New to you?

You have taught this material, so the commands are familiar. What may be new is why AI
gets them wrong, and the exact shape of the wrong answers.

- **Two editions, one set of names.** Java Edition and Bedrock Edition both have
  `/give`, `/effect`, `/tp` and `@e`, but the details differ. Bedrock selectors use
  `r=` (radius) and `c=` (count); Java uses `distance=` and `limit=`. Bedrock writes
  `/effect @p speed 10`; Java needs `/effect give @p minecraft:speed 10`. An AI has
  read both and blends them.
- **Version drift.** Most of what an AI has read was written for versions numbered
  1.x. The track pins 26.4. Three changes matter in this episode, all confirmed from
  the wiki in the catalogue's Verification notes:
  - Item data moved from NBT in curly brackets (`diamond_sword{display:{Name:...}}`) to
    **components** in square brackets (`minecraft:diamond_sword[minecraft:custom_name=...]`)
    in 1.20.5.
  - Text inside commands changed from a JSON string in quotes (`'{"text":"Hi"}'`) to
    plain structured text with no outer quotes (`{text:"Hi",color:"gold"}`) in 1.21.5.
    The catalogue calls this format SNBT.
  - So there are two wrong answers for a named item, not one: fully old (curly
    brackets), and half updated (square brackets, but quoted JSON inside).
- **The AI may not know your version at all.** If an assistant says it has no
  information about 26.4, that is an honest answer and a useful moment on camera. The
  workaround is in prompt P1: you state the rules you know ("components in square
  brackets, not NBT") and let the game judge the result.
- **The chat box is a checker.** As you type a command, the game colours the parts it
  understands and turns the rest red, and Tab offers what can come next. This is your
  first test, before you press Enter. The exact look in 26.4 was not confirmed by the
  writer; see the checklist.
- **Counting without changing anything.** `/execute if entity <selector>` reports how
  many entities a selector matches and does nothing else. It is the dry run for any
  selector: count first, then run the real command. `execute` is taught properly in
  S5E04; here you use this one form as a tool.
- **`check_commands.py`** in `example/` is a small Python script that reads a text
  file of commands and flags the known signs of Bedrock or old syntax. It is for you,
  off camera, to check an AI answer before you film. It does not know the game's
  grammar. You can show it for ten seconds, but the game is the real test.

## Before you film

- Install Minecraft Java Edition 26.4 from the official Minecraft launcher. In the
  launcher, check the installation says 26.4, not "latest" if a newer build is out.
- Create a world named for filming: Game Mode Creative, Allow Commands ON, world type
  Superflat. Set difficulty to Peaceful in Options so nothing wanders in.
- In the world, type `/version` and confirm it reports 26.4 (the track tells viewers to
  do this; see what it prints so you can describe it).
- Raise the GUI scale and the chat text size in Options until a long command is
  readable in the recording. Widen chat if the setting exists.
- Do the whole "Confirm in game before filming" list under Verification status. Several
  expected results below come from the catalogue and were never seen in a game.
- Have `example/commands.txt` open in a text editor on a second screen. It is every
  command in order.
- Off camera, run the two prompts once and keep the answers. Check them:
  `python check_commands.py answer.txt` from the `example/` folder (Python 3, nothing to
  install). Then type them into the game.
- Reset before each take: `/kill @e[type=!minecraft:player]` clears every non-player
  entity. Clear your inventory with `/clear @s`. Stand at a marked spot with 20 blocks
  of open ground around you.
- Run the tests for the checker once: from `example/`, `python -m unittest discover -s tests`.

## Cold open (first 30 seconds)

On screen: six pigs standing around you. You type one line and press Enter:
`/effect give @e[type=minecraft:pig,limit=2,sort=random] minecraft:levitation 3`.
Exactly two pigs rise. Run it again (Up arrow, Enter): a different two.

Say: one line of code, six pigs, and the game picked two. By the end you can write the
part in the square brackets yourself, and you will see the two ways an AI gets this
wrong.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Pigs, the levitation line, two float | The promise. No intro. | Cold open as above. |
| 2 | 0:30-2:15 | Chat, inventory, F3 coordinates | A command has parts: name, who, details. `@s` is me. Coordinates are X Y Z; `~` means "from where I am". `~ ~20 ~` versus `0 100 0`. | Type the four Part 1 lines from `commands.txt`. Press F3 before and after each `/tp`. |
| 3 | 2:15-4:00 | Chat with the wand command, then the AI window | Square brackets after an item hold components: extra facts about the item. Read the wand line aloud part by part. Then ask the AI for a second one. | Type the Magic Wand line. Hover the stick. Send prompt P1. |
| 4 | 4:00-5:45 | AI answer next to the game chat | The catch. Curly brackets after the item name means an answer from before 1.20.5. Quoted JSON inside square brackets means half updated. Type it anyway and let the game judge. State the rule: edition and version in every prompt, then test. | Type the AI's answer (or staged slips 1 and 2). Show what the game does. Send P3 if needed. Type the fixed Dragon Blade line. |
| 5 | 5:45-8:00 | Six pigs, selector lines one at a time | Four selectors: `@s` me, `@p` nearest player, `@a` all players, `@e` every entity. Filters narrow it: `type`, `distance=..10` (the dots mean "up to"), `limit`, `sort`. Read each line as a sentence. | Summon 6 pigs. Type the five Part 3 lines. |
| 6 | 8:00-9:30 | AI window, then five cows | Second prompt. Say out loud how you will test it: count the glowing cows. Bedrock's `r=` and `c=` are the giveaway if they appear. | Summon 5 cows. Send P2. Type the answer. Count. Show staged slip 3 if the AI got it right. |
| 7 | 9:30-11:00 | Pigs, cows, dropped items | `@e` with no filter is everything. Count before you act. Then the same clean-up with filters, and the cows are still standing. | Type the four Part 4 lines in order, reading the count each time. |
| 8 | 11:00-11:45 | The reference `commands.txt` scrolling | The one idea. Challenge. Next episode. | Read "The one idea". |

## Prompts

**P1** (segment 3)

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a Creative world with
> commands on. I want one /give command that gives me a diamond sword named "Dragon
> Blade" in gold text, not italic. Use the item component syntax with square brackets,
> not the old NBT syntax with curly brackets after the item name. Write the name as a
> text component without wrapping it in quotes as a JSON string. If you are not sure
> the syntax is right for my version, say so. I will test it by typing it in chat and
> reading the item name. Explain each part of the command.

A good answer: one command; `minecraft:diamond_sword[` straight after the target;
`minecraft:custom_name=` (or `custom_name=`) followed by `{text:"Dragon Blade",color:"gold",italic:false}`
with no single quotes around the braces; an explanation that names the target, the
item, the component, and the count. The reference is line 13 of `example/commands.txt`.
If the answer differs: `@s` instead of `@p` is fine. Double quotes around the keys
(`{"text":"Dragon Blade"}`) with no outer single quotes should also be accepted by the
game, but confirm it in game before saying so. Curly brackets after `diamond_sword`, or
single quotes around the name, are the catch: keep the answer, it is your footage.

**P2** (segment 6)

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a Creative world with
> some cows and pigs near me. I want one command that gives the glowing effect for 10
> seconds to only the 3 cows closest to me, and only if they are within 15 blocks. Use
> Java Edition target selector arguments, not Bedrock ones. I will test it by standing
> near the animals and counting how many glow. Explain each selector argument.

A good answer: `/effect give` (with the word `give`), `@e[...]` containing
`type=minecraft:cow` (or `type=cow`), `distance=..15`, `limit=3`, `sort=nearest`, then
`minecraft:glowing 10`. The reference is line 26 of `example/commands.txt`. If the
answer differs: the order of the arguments inside the brackets does not matter. A
missing `sort=nearest` is a real bug worth showing: `limit=3` alone does not promise
the closest three. `r=15` or `c=3`, or `/effect @e` with no `give`, is the catch.

**P3** (segment 4, only if P1 came back in old syntax)

> That command did not work in Minecraft Java Edition 26.4. Here is exactly what I
> typed and what the game showed: [paste the command] [describe what happened]. Tell
> me which Minecraft version that syntax is from, then rewrite it for 26.4: item
> components in square brackets, and the name as {text:"...",color:"..."} with no
> quotes around the braces.

A good answer names the old version range and gives the fixed command. If it repeats
the same mistake, stop asking and type the reference line. Say that out loud: when an
AI goes in circles, a known-good example beats a fourth prompt.

## Reference solution

Files in `example/`:

- `commands.txt`: every chat command for the episode, in order, with notes.
- `catch/ai-slips.txt`: four staged wrong commands (see "The catch").
- `check_commands.py`: reads a file of commands and flags Bedrock and old-version
  signs. `python check_commands.py commands.txt`
- `tests/test_check_commands.py`: `python -m unittest discover -s tests` (run from `example/`).

There is nothing to run for the commands themselves except the game. The lines to
point at:

```mcfunction
/give @s minecraft:stick[minecraft:custom_name={text:"Magic Wand",color:"light_purple",italic:false}]
```

- `@s` is who. `minecraft:stick` is what. No count, so one.
- `[ ... ]` holds components. `minecraft:custom_name=` is the component; the value in
  `{ }` is a text component: the words, a colour, and `italic:false` because custom
  names are italic unless you say otherwise.

```mcfunction
/effect give @e[type=minecraft:pig,distance=..10] minecraft:glowing 10
/effect give @e[type=minecraft:pig,limit=2,sort=random] minecraft:levitation 3
/tp @e[type=minecraft:pig,limit=1,sort=nearest] @s
```

- Read each as a sentence: "every entity, that is a pig, within 10 blocks";
  "every entity, that is a pig, two of them, chosen at random"; "every entity, that is
  a pig, one of them, the nearest: bring it to me".
- `distance=..10` is a range: up to 10. `distance=10` would mean exactly 10.
  `distance=5..` means 5 or more.

```mcfunction
/execute if entity @e
/execute if entity @e[type=minecraft:pig]
/kill @e[type=minecraft:pig,distance=..20]
```

- The first two only count. The difference between the two numbers is everything the
  filter protected.

## The catch

**What AI does:** it answers in the wrong edition or an old version. On this task it
shows up three ways.

1. **Old item NBT** (from before 1.20.5):
   `/give @p diamond_sword{display:{Name:'{"text":"Dragon Blade","color":"gold"}'}} 1`
2. **Half updated** (square brackets, but the name is a quoted JSON string, the style
   before 1.21.5):
   `/give @p minecraft:diamond_sword[minecraft:custom_name='{"text":"Dragon Blade","color":"gold","italic":false}'] 1`
3. **Bedrock selectors and Bedrock `/effect`:**
   `/effect @e[type=cow,r=15,c=3] glowing 10`

**How to notice by reading:**

- Curly brackets directly after an item name, or the word `display`: old NBT.
- Single quotes wrapped around `{"text":...}`: old text format.
- `r=`, `rm=`, `c=`, `m=` inside selector brackets: Bedrock.
- `/effect @...` with no `give` or `clear`: Bedrock.

**How to notice by testing:** type it in chat. The catalogue says slips 1 and 3 turn
red in the chat box and will not run; that was not seen in a game by anyone, so check
it. Slip 2 is the interesting one because it may not turn red at all: the game may
accept it and give you a sword whose name is the raw text, brackets and quotes
included. Confirm which happens before filming and narrate what you actually see.
Either way the test in the prompt ("reading the item name") catches it, which is the
point of writing the test into the prompt.

**The fix:** the reference lines 13 and 26 in `commands.txt`. And the habit: every
prompt in this series starts with "Minecraft Java Edition 26.4 (not Bedrock)", names
the syntax rule you already know, and says how you will test.

**If it does not happen on the day:** open `example/catch/ai-slips.txt`, say "this is
staged: these are answers I have had before", and type slips 1, 2 and 3. Off camera,
`python check_commands.py catch/ai-slips.txt` flags all four staged lines (6 problems,
1 warning); this was run while writing the plan.

Slip 4 in the same file is the human version: `distance=10`. It is valid, it runs, and
it matches almost nothing. Use it in "Test it on camera" as the input that breaks.

## Test it on camera

None of these steps could be done by the writer: Minecraft cannot be run in the
writing environment. Expected results in steps 1 to 9 are the catalogue's (mc-01 and
mc-02), which were also never run in a game. Do the pre-filming checklist first and
correct this list to what you saw.

1. `/say Hello! I am learning to code.` Expected: the message in chat with your name in front.
2. `/give @s minecraft:cookie 5` Expected: 5 cookies in your inventory.
3. `/tp @s ~ ~20 ~` Expected: you jump 20 blocks up; F3 shows Y went up by 20.
4. `/tp @s 0 100 0` Expected: F3 shows XYZ close to `0 100 0`.
5. The Magic Wand line. Expected: a stick named Magic Wand in light purple, not italic.
6. Summon 6 pigs, then the glowing line. Expected: pigs within 10 blocks get a white
   outline for 10 seconds. Walk one pig's distance check: move so some are past 10
   blocks and run it again; only the near ones glow.
7. The levitation line. Expected: exactly 2 pigs rise for 3 seconds, then drop. Run it
   three times; the pair changes.
8. The `/tp ... sort=nearest` line. Expected: the closest pig appears where you stand.
9. The P2 answer with 5 cows around you. Expected: exactly 3 cows glow, and they are
   the 3 nearest. Then walk more than 15 blocks away and run it again: none glow.
10. **Break it:** `/effect give @e[type=minecraft:cow,distance=10,limit=3,sort=nearest] minecraft:glowing 10`.
    Expected: no cow glows and the game reports that nothing was found, because
    `distance=10` means exactly 10. Add the two dots and it works. (Writer's
    expectation, not from the catalogue; confirm.)
11. `/execute if entity @e` then `/execute if entity @e[type=minecraft:pig]`. Expected:
    two counts; the second is 6, the first is larger (pigs, cows, you, any items).
12. `/effect give @e minecraft:glowing 5` Expected: every mob glows, and so do you
    (switch to third person with F5 to show it).
13. `/kill @e[type=minecraft:pig,distance=..20]` Expected: pigs gone, cows untouched,
    pork items on the ground. Then `/kill @e[type=minecraft:item,distance=..20]`:
    items gone, cows still there.

## The one idea

A command is a sentence with a blank for "who", and a selector fills that blank with a
search. `@e` is "everyone in the building"; each filter is one more word on the
invitation: only pigs, only on this floor, only two. Write the invitation as narrowly
as you mean it, and count the guests before you do anything you cannot undo.

## Viewer challenge and next episode

Challenge: make every pig that is more than 5 blocks away glow, and none of the near
ones. First prompt to give the AI:

> I am using Minecraft Java Edition 26.4 (not Bedrock). Write one command that gives
> the glowing effect for 10 seconds to every pig that is more than 5 blocks away from
> me, and to no pig closer than that. Use Java target selector arguments. I will test
> it by standing next to one pig with others far away. Explain the distance argument.

(The answer should contain `distance=5..`.)

Next episode: typing commands one at a time gets old. In S5E02 you put them in a file,
inside a folder the game treats as part of itself: your first datapack.

## Description, chapters, tags

- **Description:** Minecraft commands are small programs, and target selectors are how
  you say exactly who they apply to. We build a named item with components and a "pig
  party" with type, distance, limit and sort filters in Minecraft Java Edition 26.4,
  and catch the two classic ways an AI assistant gets command syntax wrong: Bedrock
  syntax and syntax from old versions.
- **Chapters:**
  - `0:00 Two pigs out of six`
  - `0:30 The parts of a command`
  - `2:15 Item components and the first AI prompt`
  - `4:00 The catch: old and Bedrock syntax`
  - `5:45 Target selectors and filters`
  - `8:00 Asking AI for a selector, and testing it`
  - `9:30 Why @e needs filters`
  - `11:00 The one idea and your challenge`
- **Tags:** minecraft commands, target selectors, minecraft java edition, datapack
  tutorial, coding with AI, learn to code, minecraft give command, AI coding mistakes

## Verification status

- **Run here:**
  - `python -m unittest discover -s tests` in `example/`: 10 tests, all pass. They
    check that `check_commands.py` reports no problems for `commands.txt` (2 warnings,
    both for the deliberate bare `@e` lines) and flags every staged line in
    `catch/ai-slips.txt`.
  - `python check_commands.py commands.txt`: 0 problems, 2 warnings, exit 0.
    `python check_commands.py catch/ai-slips.txt`: 6 problems, 1 warning, exit 1.
  - The repo's lint, `pipeline.check_minecraft.lint_mcfunction`, called from Python on
    `commands.txt` as chat input: 0 errors, 0 warnings. That lint is shallow: it knows
    command names, slashes and bracket balance, not arguments. It also reports 0 errors
    for `catch/ai-slips.txt`, which shows its limit: all four staged slips pass it.
  - The commands in Parts 1 to 3 of `commands.txt` are the catalogue's mc-01 and mc-02
    code, character for character, plus the two corrected "slip" commands from those
    lessons.
- **Not run:** Minecraft cannot be run in the writing environment. No command in this
  plan was typed into a game by the writer, and the catalogue states the same about
  its own lessons. **Confirm in game before filming**, in a 26.4 Creative world:
  1. (Track intro, flagged in the catalogue) The world-creation screen really labels
     the setting "Allow Commands" in 26.4. Correct the wording here if not.
  2. `/version` works and what it prints.
  3. Every line of `commands.txt` runs, with the results in "Test it on camera".
  4. (mc-01, flagged in the catalogue) What the old NBT `/give` (slip 1) looks like
     when typed: the catalogue says red text that will not run. Note where the red
     starts and what message Enter gives.
  5. (All Sprocket Slips, flagged in the catalogue) What the Bedrock line (slip 3)
     looks like when typed: the catalogue says it turns red, at `r=` or earlier
     because `give` is missing.
  6. What slip 2 (quoted JSON inside square brackets) does: rejected, or accepted with
     the raw text as the name. This plan does not claim either.
  7. Whether a text component with quoted keys and no outer quotes
     (`{"text":"Dragon Blade","color":"gold"}`) is accepted, since an AI may write it.
  8. The Part 4 additions, which are not in the catalogue: what `/execute if entity`
     prints (the plan only says "a count"); that `/effect give @e minecraft:glowing 5`
     succeeds when `@e` includes things that cannot have effects, such as dropped
     items; that killed pigs drop items in Creative and the item clean-up removes them.
  9. Step 10: what the game says when `distance=10` matches nothing.
  10. That 3 seconds of levitation lifts and drops a pig without killing it.
- **Depends on the AI's answer:** segments 3, 4 and 6. P1 and P2 may come back
  correct, in which case use the staged slips and say they are staged. The assistant
  may say it does not know 26.4; that is usable footage, see "New to you?".
