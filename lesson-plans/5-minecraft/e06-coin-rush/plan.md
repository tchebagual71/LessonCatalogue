# S5E06: Capstone: a mini-game

Game version for this whole series: **Minecraft Java Edition 26.4. Datapack pack format 129.**
(The pin at the top of `catalogue/03-minecraft-datapacks.md`. Java Edition, not Bedrock.)

## At a glance

- **Promise:** after this you can build a complete mini-game as a datapack: start,
  game loop, timer, random spawns, stop, score, and you can direct an AI through it one
  tested piece at a time.
- **You build:** Coin Rush. Sixty seconds on the clock, a gold nugget drops near you
  every second, your count shows on the sidebar, and at zero the game announces your
  score and the best score so far.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** Minecraft Java Edition 26.4; S5E02 to S5E04 (packs, load and tick,
  scoreboards, execute); a plain text editor; any AI assistant.
- **Working titles:**
  - I built a Minecraft mini-game with only commands and an AI
  - Minecraft datapack capstone: a 60 second coin rush game
  - How a game loop works, shown in Minecraft
- **Thumbnail idea:** gold nuggets on flat ground around a player, "Time left: 12"
  above the hotbar. Text: "60 SECONDS".

## Why this is worth an episode

Every game, in any engine, is the same five parts: set up, start, a loop that runs
while the game is on, a rule that ends it, and a result. Building them in Minecraft
commands makes each part a separate file you can point at. The working method carries
over too: do not ask an AI for "a mini-game". Write the list of parts yourself, then ask
for one part at a time and test each before the next.

## New to you?

Lesson mc-12 is this build. What is different from how you taught it:

- **A state machine with one switch.** The fake player `#running` on the objective
  `cr_game` is 1 while a game is on and 0 otherwise. The tick function asks that one
  question 20 times a second and does nothing else. `start` flips it on, `stop` flips
  it off. This is the smallest possible "game state", and the same idea scales up to
  lobby / playing / finished in a bigger game.
- **Every variable is a fake player.** `#time`, `#spawn`, `#spot`, `#seconds`,
  `#twenty`, `#best` are all scores on `cr_game`. Real players only have `cr_coins`.
- **Scoreboard maths.** Scores are whole numbers, and you can only do arithmetic
  between two scores: `scoreboard players operation #seconds cr_game /= #twenty cr_game`
  divides one by the other and rounds down. That is why the number 20 is stored in a
  fake player called `#twenty`. The operator `>` means "keep the bigger one", which
  gives a best score in one line.
- **Random in Java.** `random value 1..6` rolls a number. On its own it only prints it;
  `execute store result score #spot cr_game run random value 1..6` puts the roll into
  a score. Bedrock has a different command for this, which is today's catch.
- **Counting items.** `clear @s minecraft:gold_nugget 0` removes nothing (the 0 is the
  maximum to remove) and reports how many the player holds. `execute store result
  score @s cr_coins run ...` saves that report. So the score is "nuggets in your
  inventory right now". Drop them and your score drops.
- **Titles.** `title` has a big line (`title`), a small line under it (`subtitle`) and
  a line above the hotbar (`actionbar`). The subtitle is set first and appears when the
  next `title` line runs. See the checklist: whether an old subtitle shows again under
  a later title was an open question in the source lesson, so `stop` sets a new
  subtitle of its own rather than relying on either answer.
- **Two changes from lesson mc-12 in this version.** `start` now removes nuggets left
  on the ground by a game that was restarted halfway. `stop` sets its own subtitle and
  adds the best-score lines. Everything else is the lesson's code.
- **Known limits, to say out loud.** Coins appear at six fixed offsets from each
  player, so play on flat open ground or they land inside blocks. In Creative mode a
  player can take nuggets from the item menu, and the score cannot tell the difference;
  play real rounds in Survival or Adventure.

Off camera first: build it once from the prompts, play three full rounds, and work
through "Not run" under Verification status. Nothing in this plan has been run in the
game.

## Before you film

- Minecraft Java Edition 26.4 from the official launcher; check with `/version`.
- A Superflat world with "Allow Commands" on. Stand in an open area at least 12 blocks
  from anything. Film the rounds in Survival (`/gamemode survival`) so the score is
  honest; switch to Creative only for building.
- No `coin_rush` pack in the world yet if you are filming the build. `starter_pack` can
  stay enabled: both packs run side by side, and the game merges their load and tick
  lists. Its sidebar is replaced by the game's sidebar when a round starts.
- Reset state between takes: `/function coinrush:stop`, then
  `/scoreboard objectives remove cr_game` and `/scoreboard objectives remove cr_coins`,
  then `/reload`. (Removing `cr_game` also clears the best score.)
- Game log visible off camera (`logs/latest.log` in the `.minecraft` folder, or the
  launcher's game output window).
- A sheet of paper or a blank text file for segment 2: the five parts of the game are
  written out before any prompt.
- Windows: game on the left and large, editor on the right with the `coin_rush` folder
  tree visible, AI assistant in a third window. Editor font 18 pt or larger.
- A 60 second round is long on camera. Film one full round for the test segment and
  plan to speed up the middle in the edit. For build tests, shorten the round: after
  `/function coinrush:start`, type `/scoreboard players set #time cr_game 200` for a
  10 second finish.
- Check the reference pack (from the repo root):
  `python lesson-plans/5-minecraft/e06-coin-rush/example/tests/check_pack.py`
  Expected last line: `RESULT: OK - reference is clean and every staged file is caught`.
- The numbers to expect on screen:
  `python lesson-plans/5-minecraft/e06-coin-rush/example/tests/timer_model.py`
- To run the reference in game: copy `example/datapacks/coin_rush` into the world's
  `datapacks` folder, `/reload`, then `/function coinrush:start`.

## Cold open (first 30 seconds)

On screen: you type `/function coinrush:start`. The gold title "Coin Rush!" appears,
"Time left: 59" starts counting down above the hotbar, and nuggets begin dropping
around you. Cut to the last five seconds: you are running between nuggets, the sidebar
says 23. "Time's up!" in red, then in chat "You grabbed 23 coins!" and "Best so far: 23".

Say: that is a whole game: a start, a loop, a timer, random drops, an ending and a
score. It is six small files. I did not ask the AI for a game. I asked it for six
things, one at a time, and tested each one.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | A round of the finished game | See Cold open | Play the cold open |
| 2 | 0:30-2:00 | Paper or a blank file: the plan | Five parts of any game: set up, start, loop, end rule, result; one switch says whether the game is on; list the variables before writing any code | Write the list under "The plan on paper" in Reference solution |
| 3 | 2:00-4:00 | New `coin_rush` folder, `load`, `tick` | A second pack beside the first; its own namespace; tick does one thing: check the switch | Prompt P1; save five files; `/reload`; look for the yellow message |
| 4 | 4:00-6:15 | `start`, `game_tick`, then the game | Start sets every number; the loop counts down; ticks to seconds by dividing by 20; test before there are any coins | Prompt P2; save; `/reload`; `/function coinrush:start`; shorten with `#time` 200 |
| 5 | 6:15-8:15 | `spawn_coin`, nuggets appearing | A second timer inside the loop; a dice roll stored in a score; six `if`s, one per spot | Prompt P3; save; `/reload`; start a round |
| 6 | 8:15-10:15 | The wrong random line, in editor and game | The catch: a Bedrock command in a Java pack; it reads fine; how to notice; what the game does with it | Show the AI's own slip or the staged file (say it is staged); `/reload`; start; restore |
| 7 | 10:15-12:00 | `stop`, chat with the scores | End rule calls stop; stop flips the switch first, cleans up, reports; best score in one line with `>` | Prompt P4; save; `/reload` |
| 8 | 12:00-14:00 | A full round, sped up in the middle, then the break attempts | Prove it end to end; then try to break it: start twice, stop twice, reload mid-game, throw coins away | Steps 2-10 of "Test it on camera" |
| 9 | 14:00-15:00 | The six files side by side | The one idea; what the series covered; the challenge; next series | Point at each file and name its part |

## Prompts

Paste the plan from segment 2 at the top of P1, and keep the conversation going for
P2-P4 so the AI has it. Every prompt still repeats the edition and version.

**P1** (segment 3)

> I am making a datapack for Minecraft Java Edition 26.4. Java Edition, not Bedrock.
> Datapack pack format 129, written in pack.mcmeta as min_format and max_format.
> It is a new pack called coin_rush with the namespace coinrush.
>
> Here is my plan for the whole game: [paste the plan]
>
> Do not write the whole game. Write only the skeleton, each file in full with its path:
> pack.mcmeta; the load and tick function tags; load.mcfunction, which creates a dummy
> objective cr_coins (display name "Coins" in gold) and a dummy objective cr_game,
> sets the fake player #twenty on cr_game to 20, and tells everyone "Coin Rush loaded!
> Type /function coinrush:start" in yellow; and tick.mcfunction, which runs the
> function coinrush:game_tick only while #running on cr_game is 1.
>
> Use the folder names for this exact version. If you are not sure something is current
> for 26.4, say which part. I will test with /reload and /datapack list.

A good answer contains: `pack.mcmeta` with `min_format` and `max_format` 129; tags at
`data/minecraft/tags/function/load.json` and `tick.json` (under `minecraft`, folder
`function` with no s); functions under `data/coinrush/function/`; a one-line
`tick.mcfunction` of the shape
`execute if score #running cr_game matches 1 run function coinrush:game_tick`. If it
writes `"pack_format"` alone, or `tags/functions`, that is the old-format catch from
S5E02 and S5E05 again: fix it and say so in one sentence. If it writes the whole game
anyway, take only these five files and carry on in order.

**P2** (segment 4)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock.
> Now write start.mcfunction and game_tick.mcfunction in full.
>
> start: remove any item entities tagged cr_coin, clear gold nuggets from all players,
> tag all players cr_player, set everyone's cr_coins to 0, set #time to 1200 ticks,
> #spawn to 0 and #running to 1 (all on cr_game), show cr_coins on the sidebar, and
> show the title "Coin Rush!" in gold with the subtitle
> "Grab the gold nuggets. 60 seconds!".
>
> game_tick: take 1 from #time and 1 from #spawn. When #spawn is 0 or less run
> coinrush:spawn_coin. Set each cr_player's cr_coins to the number of gold nuggets they
> hold, without removing any. Work out #seconds as #time divided by #twenty and show
> "Time left: " and that number on the action bar. When #time is 0 or less run
> coinrush:stop.
>
> spawn_coin and stop do not exist yet. I will test that the timer counts down from 59
> and that the game does not crash when it reaches 0.

A good answer contains: `scoreboard players set` lines for the three fake players;
`tag @a add cr_player`; the subtitle line before the title line;
`execute as @a[tag=cr_player] store result score @s cr_coins run clear @s minecraft:gold_nugget 0`;
two `scoreboard players operation` lines (`=` then `/=`); a `title ... actionbar` line
with a score component; the stop check as the last line. If it counts nuggets some
other way that tests correctly, keep it. If it sets the subtitle after the title, the
subtitle will not show with that title: swap the two lines. If it divides by a literal
20, that is not possible with scores: point it at `#twenty`.

**P3** (segment 5)

> Same pack, same version: Minecraft Java Edition 26.4. Java commands only, not Bedrock.
> Write spawn_coin.mcfunction in full. It sets #spawn on cr_game back to 20, rolls a
> random whole number from 1 to 6 into the fake player #spot on cr_game, and then,
> depending on the roll, summons one gold nugget item at one of six fixed offsets from
> every player tagged cr_player: 5 blocks east, 5 west, 5 south, 5 north, and two
> diagonals 3 blocks out, all 1 block above the player's feet. Tag each nugget item
> cr_coin so it can be removed later.
>
> Say exactly which command produces the random number and how it gets into the score.
> I will test with /scoreboard players get #spot cr_game after several rolls.

A good answer contains:
`execute store result score #spot cr_game run random value 1..6`; six lines of the
shape `execute if score #spot cr_game matches N at @a[tag=cr_player] run summon
minecraft:item ...` with `Item:{id:"minecraft:gold_nugget",count:1}` and
`Tags:["cr_coin"]`. If the random line is `scoreboard players random ...`, that is the
catch: go straight to segment 6. If it uses a loot table or a predicate for the random
number, that can also work in Java, but it is more files than this needs: ask for the
`random value` form. If the item data uses `Count:1b` (capital C), that is the older
item format: ask for the 26.4 form.

**P4** (segment 7)

> Same pack, same version: Minecraft Java Edition 26.4, not Bedrock.
> Write stop.mcfunction in full. In this order: set #running to 0; remove all item
> entities tagged cr_coin; set a subtitle "Your score is in chat" and then show the
> title "Time's up!" in red to players tagged cr_player; tell each of those players
> "You grabbed N coins!" where N is their own cr_coins score; update the fake player
> #best on cr_game so it holds the highest cr_coins seen so far, and tell them
> "Best so far: " and that number; clear gold nuggets from those players; remove the
> cr_player tag from everyone.
>
> I will test by playing a round, then a second round with a lower score, and
> expecting the best score to stay.

A good answer contains: the `#running` line first (so the loop cannot run again);
`kill @e[type=minecraft:item,tag=cr_coin]`; a `tellraw` with a score component whose
name is `"*"` (each reader sees their own score); an operation with `>` run as each
player; the tag removed last, after everything that selects by it. If the tag is
removed before the `tellraw`, nobody gets the message: that is a good thing to catch by
reading. If it keeps the best score with `if score ... >` and a `set`, that also works.

## Reference solution

`example/datapacks/coin_rush/` is the whole pack as it sits in a world's `datapacks`
folder:

```text
coin_rush/
  pack.mcmeta                          min_format and max_format 129
  data/
    minecraft/tags/function/
      load.json                        runs coinrush:load once
      tick.json                        runs coinrush:tick every tick
    coinrush/function/
      load.mcfunction                  set up: objectives and the #twenty helper
      tick.mcfunction                  the switch: only loop while #running is 1
      start.mcfunction                 start: reset everything, flip the switch on
      game_tick.mcfunction             loop: timer, spawn timer, count coins, display
      spawn_coin.mcfunction            one coin per player at a random spot
      stop.mcfunction                  end: flip the switch off, clean up, report
```

`example/staged-catch/` holds the wrong `spawn_coin.mcfunction` for segment 6.
`example/tests/check_pack.py` checks the pack on your computer.
`example/tests/timer_model.py` replays the timer arithmetic to give expected numbers.

Run it in game: copy `coin_rush` into the world's `datapacks` folder, `/reload`, then
`/function coinrush:start`.

The plan on paper (segment 2):

```text
Coin Rush: 60 seconds, grab gold nuggets, highest count wins.

Parts
  load        make the scoreboards
  tick        if a game is on, run the loop
  start       reset scores and timer, switch on
  game_tick   count down, drop a coin every second, count coins, show time
  spawn_coin  pick 1 of 6 spots at random, drop a nugget there
  stop        switch off, remove coins, show score and best

Numbers (all on objective cr_game, except cr_coins)
  #running    1 while a game is on, else 0
  #time       ticks left, starts at 1200
  #spawn      ticks until the next coin, reset to 20
  #spot       the dice roll, 1 to 6
  #seconds    #time / 20, for the display
  #twenty     the number 20, for dividing
  #best       best score so far
  cr_coins    per player: nuggets held right now
```

`tick.mcfunction`:

```mcfunction
# Only run the game loop while a game is on.
execute if score #running cr_game matches 1 run function coinrush:game_tick
```

`game_tick.mcfunction`:

```mcfunction
# Runs every tick while the game is on.
scoreboard players remove #time cr_game 1
scoreboard players remove #spawn cr_game 1
execute if score #spawn cr_game matches ..0 run function coinrush:spawn_coin
# Count the nuggets each player is holding. The 0 means "count, do not take".
execute as @a[tag=cr_player] store result score @s cr_coins run clear @s minecraft:gold_nugget 0
# Turn ticks into seconds for the display.
scoreboard players operation #seconds cr_game = #time cr_game
scoreboard players operation #seconds cr_game /= #twenty cr_game
title @a[tag=cr_player] actionbar [{text:"Time left: ",color:"yellow"},{score:{name:"#seconds",objective:"cr_game"}}]
execute if score #time cr_game matches ..0 run function coinrush:stop
```

The top of `spawn_coin.mcfunction` (five more `summon` lines follow, one per spot):

```mcfunction
# Wait 20 ticks (1 second) until the next coin.
scoreboard players set #spawn cr_game 20
# Roll a dice from 1 to 6 to pick a spot.
execute store result score #spot cr_game run random value 1..6
execute if score #spot cr_game matches 1 at @a[tag=cr_player] run summon minecraft:item ~5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
```

`stop.mcfunction`:

```mcfunction
# Game over. Stop the loop, clean up, and show the score.
scoreboard players set #running cr_game 0
kill @e[type=minecraft:item,tag=cr_coin]
# Set a new subtitle first, so the one from start cannot show up again under "Time's up!".
title @a[tag=cr_player] subtitle {text:"Your score is in chat"}
title @a[tag=cr_player] title {text:"Time's up!",color:"red"}
tellraw @a[tag=cr_player] [{text:"You grabbed ",color:"gold"},{score:{name:"*",objective:"cr_coins"}},{text:" coins!"}]
# Best score since the pack was added: ">" keeps whichever number is bigger.
execute as @a[tag=cr_player] run scoreboard players operation #best cr_game > @s cr_coins
tellraw @a[tag=cr_player] [{text:"Best so far: ",color:"yellow"},{score:{name:"#best",objective:"cr_game"}}]
clear @a[tag=cr_player] minecraft:gold_nugget
tag @a remove cr_player
```

Lines to point at:

- `tick`: the whole file is one question. When `#running` has never been set, the test
  is false, so nothing runs before the first start.
- `game_tick`, first three lines: two timers on the same loop. `#time` ends the game,
  `#spawn` paces the coins.
- `game_tick`, the `store result` line: the game does not track "coins picked up". It
  counts what is in the inventory every tick. Simple, and it means dropped or crafted
  nuggets change the score.
- `game_tick`, last line: the end rule. It is last so the final count is taken before
  `stop` reports it.
- `spawn_coin`, the `random value` line: this is the line an AI most often gets wrong.
- `spawn_coin`, `at @a[tag=cr_player]`: with several players, each gets a coin at the
  same offset from themselves.
- `stop`, first line: switch off before anything else.
- `stop`, the subtitle line: the fix for the open question in the checklist.
- `stop`, last line: the tag is removed after every line that needs it.

Expected numbers, from `timer_model.py` (arithmetic, not the game): the first number
on the action bar is 59; it shows 0 for the last second; a round is 1200 ticks; 60
nuggets drop per player, the first on the first tick and the last 19 ticks before the
end. So 60 is the highest possible score in Survival.

## The catch

**The mistake:** one line from the other edition. Asked for a random number in a
score, an AI very often writes

```mcfunction
scoreboard players random #spot cr_game 1 6
```

That is a real command, in Bedrock Edition. Java has never had it. It sits in the
middle of a file of otherwise correct Java and reads as perfectly reasonable. The Java
26.4 form is

```mcfunction
execute store result score #spot cr_game run random value 1..6
```

Other things from the wrong edition or year that show up in a build this size:
`tags/functions` or `data/coinrush/functions` (plural folders, before Java 1.21);
`"pack_format"` alone in `pack.mcmeta`; `Count:1b` in item data; `titleraw`; text
components as quoted strings.

**How to notice, by reading:** you cannot know every command. You can ask of each
unfamiliar line: "is this subcommand in Java Edition?" and check it against the command
list on the Minecraft Wiki, which marks each command with its edition. For
`scoreboard players`, the Java subcommands are add, remove, set, get, reset, list,
enable, operation and display.

**How to notice, in chat:** type `/scoreboard players ` in the Java chat box and read
the suggestions the game offers. `random` is not among them. Then paste the whole bad
line with a `/`: the unreadable part is expected to turn red. (To confirm; see the
checklist.)

**How to notice, with the checker:**
`python example/tests/check_pack.py <folder that holds your pack>` reports the line.
This was run; see Verification status. The repo's own lint does not report it: to that
lint `scoreboard` is a known command and the brackets balance. Say this on camera. A
tool that says "no problems" has only told you about the problems it knows how to find.

**How to notice, by playing:** save the bad file, `/reload`, start a round. Expected:
the title and the countdown work, and no nuggets ever appear. What exactly the game
does with a function file that has one bad line is the open question on the checklist,
so the precise symptom (no coins at all, or errors elsewhere too) has to be seen first.
Whatever it is, film it: a game that half works is the most convincing argument for
testing each piece as you add it.

**The fix:** paste the line back with "this is a Bedrock Edition command; I am on
Minecraft Java Edition 26.4; give me the Java way to put a random number from 1 to 6
into this score". Then `/reload`, check `/scoreboard players get #spot cr_game` a few
times during a round, and watch the nuggets land in different places.

**If it does not happen on the day:** try P3 off camera in a fresh conversation
without "Java commands only, not Bedrock" and without the version. If the answer is
still correct, copy
`example/staged-catch/coin_rush/data/coinrush/function/spawn_coin.mcfunction` over your
own, `/reload`, start a round and show the result. Then restore your file and `/reload`.
Say on camera that the line is staged and that it is a real Bedrock command.

## Test it on camera

Step 1 was run while writing this plan. Steps 2-11 give the result expected from
reading the files and from the timer model. None of them has been seen in the game
yet; run them off camera first and correct this list.

1. On your computer: `python example/tests/check_pack.py`. Expected last line:
   `RESULT: OK - reference is clean and every staged file is caught`. And
   `python example/tests/timer_model.py`. Expected last line: `OK`.
2. `/reload`, then `/datapack list`. Expected: yellow "Coin Rush loaded! Type /function
   coinrush:start", and `[file/coin_rush]` in the enabled list.
3. Before any game: wait ten seconds. Expected: nothing happens. No timer, no coins.
4. `/function coinrush:start` on open flat ground. Expected: gold title "Coin Rush!"
   with the subtitle under it, "Time left: 59" above the hotbar, a nugget near you
   about once a second, the sidebar showing Coins with your name.
5. Pick up nuggets. Expected: the sidebar number goes up by one each.
6. Input chosen to break it: throw three nuggets away (Q) and step back out of pickup
   range. Expected: the sidebar number drops by 3. The score is what you hold, not what
   you picked up.
7. Input chosen to break it: at about 40 seconds left, run `/function coinrush:start`
   again. Expected: timer back to 59, score 0, nuggets on the ground from the first
   attempt gone, nuggets cleared from your inventory.
8. Input chosen to break it: mid-game, `/reload`. Expected: the yellow loaded message,
   and the round carries on with the same time and score, because scores are saved in
   the world and `load` does not touch `#running` or `#time`.
9. Let the timer reach 0. Expected: "Time's up!" in red with "Your score is in chat"
   under it, and NOT the start subtitle; chat lines "You grabbed N coins!" and "Best so
   far: N"; nuggets on the ground vanish; nuggets leave your inventory; the action bar
   stops updating.
10. Start a second round and collect fewer. Expected at the end: your new, lower score,
    and "Best so far" still showing the first round's number.
11. Input chosen to break it: `/function coinrush:stop` when no game is running.
    Expected: no title and no chat line (nobody has the `cr_player` tag), no errors.

## The one idea

A game is a loop with a switch. Something turns the switch on, the loop runs the same
small steps over and over, and one of those steps is "is it over yet?". It is a kitchen
timer and a tally sheet: start the timer, make a mark each time something happens, and
when it rings, read out the total. Every engine you will ever use has this same shape
under a different name.

## Viewer challenge and next episode

Challenge: a rare bonus coin. One drop in ten is a gold ingot worth 5. First prompt:

> I am using Minecraft Java Edition 26.4, not Bedrock. Here is my Coin Rush datapack
> (namespace coinrush): [paste spawn_coin.mcfunction and game_tick.mcfunction]. Add a
> bonus coin: about one drop in ten is a minecraft:gold_ingot instead of a nugget, and
> an ingot counts as 5 coins. Scores can only be multiplied by another score, so use a
> helper fake player for the 5, the same way #twenty works. Show both files in full.
> I will test by giving myself 2 nuggets and 1 ingot during a round and expecting a
> score of 7.

That is the end of the Minecraft series. Next is series 6, Level up, and it starts with
the tool that would have saved every broken file in this one: Git, the undo button for
everything, including an AI's bad change.

## Description, chapters, tags

- **Description:** The capstone of the Minecraft datapack series: Coin Rush, a 60
  second mini-game for Minecraft Java Edition 26.4 with a start, a game loop, a timer,
  random coin drops, a stop and a best score. Built one tested piece at a time with an
  AI, including the Bedrock command it slipped into a Java pack.
- **Chapters:**
  - `0:00 The finished game`
  - `0:30 Plan the game on paper first`
  - `2:00 A new pack and the on/off switch`
  - `4:00 Start and the timer`
  - `6:15 Random coin drops`
  - `8:15 The AI used a command from the wrong edition`
  - `10:15 Stopping and scoring`
  - `12:00 Full round, then trying to break it`
  - `14:00 A game is a loop with a switch`
- **Tags:** minecraft datapack, minecraft mini game, game loop, scoreboard, minecraft
  java edition, coding with ai, datapack tutorial, learn game development

## Verification status

- **Run here:**
  - `python lesson-plans/5-minecraft/e06-coin-rush/example/tests/check_pack.py`
    Result: reference pack 0 problems (6 functions, objectives `cr_coins` and
    `cr_game`); with the staged `spawn_coin.mcfunction` copied over it, 1 problem, on
    the `scoreboard players random` line; exit code 0.
  - Inside that script: all 3 JSON files parse; `pack.mcmeta` passes
    `check_pack_mcmeta` against the pin (26.4, format 129); all 6 `.mcfunction` files
    pass `pipeline.check_minecraft.lint_mcfunction` with no errors and no warnings;
    every function named in a tag or a `function` command exists; every objective used
    is created in `load.mcfunction`.
  - The repo lint alone on the staged file: 0 errors, 0 warnings. It does not catch
    this episode's catch. The lint is shallow: command names, slashes and brackets
    only.
  - `python lesson-plans/5-minecraft/e06-coin-rush/example/tests/timer_model.py`
    Result: 1200 ticks, first display 59, last display 0 (for 20 ticks), 60 coins per
    player, first at tick 1, last at tick 1181; `OK`. This is a Python replay of the
    arithmetic as the files read, not the game.
  - Compared with lesson mc-12: `pack.mcmeta`, both tags, `load`, `tick`, `game_tick`
    and `spawn_coin` are the lesson's code unchanged. `start` adds one `kill` line.
    `stop` adds the subtitle line and the two best-score lines.
- **Not run:** Minecraft cannot be run here. Nothing in this plan has been loaded in
  the game. Confirm in a 26.4 world before filming:
  1. Every step of "Test it on camera", in order, including three full rounds. Correct
     the expected results there.
  2. **Open question from the source lesson: the subtitle.** In lesson mc-12 `start`
     sets a subtitle and `stop` shows a title without setting one, and it was never
     confirmed whether the old subtitle shows again under "Time's up!". This version
     sets a new subtitle in `stop`, so the old one cannot appear either way. Confirm
     step 9. Then, to know the answer for the narration, delete the subtitle line from
     `stop` once and watch what shows; `title @a reset` before the title line is the
     other fix to try if you would rather have no subtitle at all.
  3. **Open question from the source lessons: one bad line in a function file.** Lesson
     mc-11 describes a bad line as failing by itself; lesson mc-12 says the function
     "will not load, and the whole game stops spawning coins". Load the staged
     `spawn_coin.mcfunction`, `/reload`, read `logs/latest.log`, start a round, and
     note: does the timer run, do any coins drop, does `/function coinrush:spawn_coin`
     still exist, does `game_tick` (which calls it) still run. Narrate only that.
  4. Summoned nugget items can be picked up at once, keep the `cr_coin` tag, and are
     removed by `kill @e[type=minecraft:item,tag=cr_coin]`.
  5. `clear @s minecraft:gold_nugget 0` reports the count, and the stored score is 0
     when the player holds none.
  6. The action bar shows the `#seconds` score for a fake player, and counts 59 down
     to 0.
  7. `{score:{name:"*",objective:"cr_coins"}}` in `tellraw` shows each reader their
     own score.
  8. `scoreboard players operation #best cr_game > @s cr_coins` works when `#best` has
     never been set, and "Best so far" survives a second, lower round and a `/reload`.
  9. Step 8 (reload mid-game) behaves as described.
  10. `random value 1..6` gives all six spots over a round: watch where nuggets land.
  11. In chat, the suggestions after `/scoreboard players ` and how the Bedrock line
      looks when pasted (red text or not).
  12. With `starter_pack` also enabled: both packs run, and the sidebar switches to
      Coin Rush on start. After a round the sidebar stays on `cr_coins`; `/reload`
      brings the `starter_pack` sidebar back, since its load function sets it.
- **Depends on the AI's answer:** whether it follows the one-piece-at-a-time
  instruction; how it counts nuggets; how it writes the best score; whether the
  Bedrock random line appears unprompted. The challenge prompt was not built or
  tested.
