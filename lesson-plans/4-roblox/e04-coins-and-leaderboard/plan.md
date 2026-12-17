# S4E04: Coins and a leaderboard

## At a glance

- **Promise:** You can give every player a score that shows in the player list, and
  fill a map with coins that pay, vanish and come back, all run by one script.
- **You build:** A `Coins` leaderboard and a row of collectable coins (normal ones
  worth 1, a gold one worth 5) that respawn after 3 seconds.
- **Runtime target:** 11-12 minutes.
- **Viewer needs:** Roblox Studio. S4E01 to S4E03 (scripts, the `Touched` event, the
  debounce from the lava episode).
- **Working titles:**
  - Roblox coins and a leaderboard, with one script instead of fifty
  - The coin bug that only shows up with two coins
  - Make collectable coins in Roblox (and catch the AI's mistake)
- **Thumbnail idea:** A row of yellow coins with the player list in the corner
  showing `Coins 7`; one coin circled in red. Words: "ONE SCRIPT".

## Why this is worth an episode

The skill underneath is not coins. It is "one piece of code looks after many things,
and remembers something separate about each one". That is a table used as a lookup,
plus a loop over a folder. Shops, enemies, doors and checkpoints are all the same
shape. The catch shows what goes wrong when the "remember something about each one"
part is missing, which is a mistake that passes a one-coin test every time.

## New to you?

- **leaderstats.** Roblox's built-in player list (top right in a test) shows a column
  for every value object inside a Folder named exactly `leaderstats` (all lowercase)
  that sits directly inside a Player. There is no setting to switch on. The folder
  must be created by a server Script; one made by a LocalScript is only visible to
  that one player.
- **IntValue.** An object whose only job is to hold one whole number in its `Value`
  property. Because it is an object in the Explorer, every script can find it and the
  player list can show it. `player.leaderstats.Coins.Value` is the path to it.
- **PlayerAdded and the catch-up loop.** `Players.PlayerAdded` fires when someone
  joins. In a Studio test your own player can arrive before the script has connected
  to the event, so the script also loops over `Players:GetPlayers()` once at the
  start. Without that loop the leaderboard sometimes does not appear in solo tests,
  and you cannot tell why.
- **Tables, two uses.** A Luau table is the one container type. Used as a *list* it
  holds things in order: `folder:GetChildren()` returns a list of the folder's
  contents. Used as a *lookup* (people also say dictionary or map) it pairs a key with
  a value: `COIN_VALUES = { Coin = 1, GoldCoin = 5 }` then `COIN_VALUES["GoldCoin"]`
  is 5. The key can be almost anything, including a part: `available[coin] = true`
  stores one true/false per coin, using the coin itself as the key.
- **`for _, coin in folder:GetChildren() do`.** Runs the body once per item in the
  list. The first loop variable is the position number; `_` is the usual name for
  "I do not need this one". This short form with no `pairs`/`ipairs` is current Luau.
- **Touched fires a lot.** `Touched` fires once for every part that touches: left
  foot, right foot, lower leg and so on, each a separate event within a fraction of a
  second. `hit` is that single part; `hit.Parent` is the character model.
  `Players:GetPlayerFromCharacter(model)` turns the model into the Player, or gives
  `nil` when the thing that touched is not a player's character.
- **`+=`.** `coins.Value += 1` is short for `coins.Value = coins.Value + 1`.
- **Why the gate closes before the wait.** `task.wait(3)` pauses only that one run of
  the function. Other touch events keep arriving during the pause. Anything that must
  stop a second payment has to happen before the first `task.wait`.
- **An alternative you may be shown.** Some answers set `coin.CanTouch = false` while
  the coin is hidden instead of keeping a table. That is also correct: with
  `CanTouch` off the part stops firing `Touched`. The table version is used here
  because the same pattern is needed in the next two episodes for things that are not
  parts (players).
- Try off camera first: the whole build, and the staged catch, so you know how close
  two coins must be to reach the second within 3 seconds.

## Before you film

- Roblox Studio installed from the official Roblox Creator site, signed in.
- Open the place from S4E03 or a new **Baseplate**. Follow `example/SETUP.md` for the
  `Coins` folder and coin parts, but leave both scripts empty at the start: you fill
  them on camera.
- Have these open in a text editor, ready to paste if an AI answer goes wrong:
  `example/Leaderboard.server.luau`, `example/CoinService.server.luau`,
  `example/staged/CoinService_shared_flag.server.luau`.
- Add one extra part for segment 6, off to the side of the map for now: a Part named
  `Crate`, **not** anchored, size about 2, 2, 2.
- Output window open and docked at the bottom, cleared. Explorer and Properties
  visible. Script editor font large enough to read on a phone (16 or more).
- AI assistant open in a separate window, new conversation.
- Close anything with notifications. Hide your account name if you prefer.
- Optional logic check without Studio, from `example/`:
  `python3 tests/run_tests.py` (expect `ALL TESTS PASSED`).

## Cold open (first 30 seconds)

On screen: the finished place in a test. You run down the row of coins. Each one
vanishes as you pass, the `Coins` number in the player list climbs 1, 2, 3, 4, then
jumps to 9 on the gold coin. Behind you the first coins pop back.

Say: every coin here is run by the same script, about fifty lines. Then cut to the
broken version: you run the same row, the first coin pays, the next three do nothing.
Say: this is the version an AI can hand you, it passes the obvious test, and by the
end you will know how to catch it.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:15 | AI window, then the `Leaderboard` script, then a test with the player list | A score needs somewhere to live that every script can reach. Roblox shows anything inside a folder called `leaderstats`. Spelling is the whole trick. The loop at the bottom is for players who beat the script into the game | Send P1. Paste the answer into `Leaderboard`. Press Test. Point at `Coins 0` in the player list. Stop |
| 2 | 2:15-3:30 | Explorer and the 3D view | Coins are just parts in a folder. Anchored so they float, CanCollide off so you run through them. The name is how the script will know what each is worth. A folder is how one script finds them all | Show the `Coins` folder and one coin's properties. Duplicate a coin on camera. Rename the last one `GoldCoin` |
| 3 | 3:30-5:45 | AI window, then `CoinService` in the editor | Ask for ONE script, not a script in every coin: fifty copies means fifty places to fix a bug. Read it top down: the value table, the loop over `GetChildren`, the touch function. `hit` is a foot; `hit.Parent` is the character; `GetPlayerFromCharacter` gets the player | Send P2. Paste into `CoinService`. Scroll through, pointing at the three parts. Do not test yet |
| 4 | 5:45-7:00 | Test running, player list visible | Check the exact number, not "it went up". One walk through a coin fires `Touched` several times; the score must still say 1 | Test steps 1 to 4 from "Test it on camera" |
| 5 | 7:00-9:15 | Test with the staged script, then the editor side by side with the fixed one | One coin worked, so it looked done. The bug needs two coins and less than 3 seconds. Find it by asking where the "already collected" memory lives: one for the script, or one per coin? | Paste the staged script (say it is staged, unless your own P2 answer has the bug). Run test step 5: second coin pays nothing. Send P3, then P4. Paste the fix. Run step 5 again |
| 6 | 9:15-10:45 | Test running; Output window | Try to break it with things that are not players and coins that are not in the table. A good script ignores the first and tells you about the second | Test steps 6 to 8: the falling crate, the part named `Rock`, the new `GemCoin` line |
| 7 | 10:45-11:45 | The value table and the `available` table on screen | The one idea. Then the challenge and the tease: this score is safe because the server changed it. Next episode a button on the player's screen asks for coins, and that changes everything | Say "The one idea". Show the challenge prompt on screen |

## Prompts

**P1**

> I am making a Roblox game in Roblox Studio and writing current Luau. Write one
> server Script for ServerScriptService that gives every player a leaderboard column
> called Coins, starting at 0, shown in Roblox's built-in player list. It must also
> set up any player who is already in the game when the script starts. Keep it short
> and comment each step. Then tell me, in two sentences, how Roblox knows to show
> this value in the player list.

A good answer: creates a Folder named exactly `leaderstats` inside the player, with
an IntValue named `Coins` inside it; connects `Players.PlayerAdded`; loops over
`Players:GetPlayers()` afterwards. The explanation mentions the folder name.
If it differs: a NumberValue instead of IntValue is fine. If it has no loop over
existing players, ask "what about a player who joined before this script ran?" If it
adds saving with DataStore, say you did not ask for that yet (it is S4E07) and ask for
it to be removed.

**P2**

> Same game. In Workspace there is a Folder named Coins. Inside it are anchored Parts
> with CanCollide off, each named either Coin or GoldCoin. Write ONE server Script for
> ServerScriptService, not a script inside each coin, that does this:
> - loops over everything in the Coins folder;
> - when a player's character touches a coin, adds to that player's leaderstats
>   Coins: 1 for a part named Coin, 5 for a part named GoldCoin, with those values in
>   one table at the top of the script;
> - hides the coin, then brings it back after 3 seconds;
> - never pays more than once for one pick-up, even though Touched fires several
>   times;
> - every coin works independently of the other coins.
> Use task.wait, never wait. No LocalScripts. Ignore anything that touches a coin and
> is not a player's character. After the code, list the ways a script like this could
> pay a player twice or fail to pay, and say how yours handles each.

A good answer, whatever its style, must have all of these:
- the values in a table (or attributes on the parts), not `if name == ...` chains
  scattered through the code;
- the player found with `Players:GetPlayerFromCharacter(hit.Parent)`, never
  `Players.LocalPlayer` (that only exists in LocalScripts);
- a "collected" state that is separate for each coin: a table keyed by the coin, an
  attribute on the coin, or `coin.CanTouch = false`;
- that state changed before the `task.wait`;
- `task.wait(3)`, not `wait(3)`.

If it differs: destroying the coin and cloning a new one is a valid design but needs a
template stored somewhere; ask for the hide-and-show version to match the episode.
If it puts a script in each coin anyway, repeat the "ONE server Script" line.

**P3** (the question that finds the catch; ask it whatever the answer looked like)

> In your script, where is the "this coin has already been collected" state stored?
> Is there one for the whole script or one for each coin? If I touch one coin and,
> one second later, a different coin, go through what happens line by line.

A good answer names the exact variable. If the honest answer is "one variable for the
whole script", the walkthrough will show the second coin being ignored. Some
assistants will notice and correct themselves here; that is the point of asking.

**P4** (the fix, if the script has the shared flag)

> This script uses one `ready` variable for every coin, so while one coin is hidden
> no other coin can be collected. Change it so each coin has its own state, stored in
> a table that uses the coin part as the key. Change nothing else, and show me only
> the lines that changed.

A good answer: `local available = {}`, `available[coin] = true` when each coin is set
up, `if not available[coin] then return end` in the touch function, `false` before the
wait and `true` after. Compare with `example/CoinService.server.luau`.

## Reference solution

Files in `example/`:

- `Leaderboard.server.luau`: Script in ServerScriptService. Makes `leaderstats` and
  `Coins` for each player.
- `CoinService.server.luau`: Script in ServerScriptService. Runs every coin in
  Workspace > Coins.
- `staged/CoinService_shared_flag.server.luau`: the catch, for staging.
- `SETUP.md`: the instances to create.
- `tests/`: a logic check that runs outside Studio (`python3 tests/run_tests.py`).

To run it for real: build the place from `SETUP.md`, paste the two scripts, press Test.

The part of `CoinService` to point at:

```lua
local COIN_VALUES = {
	Coin = 1,
	GoldCoin = 5,
}

-- available[thatCoin] is true while that coin can be picked up.
local available = {}

local function onCoinTouched(coin, hit)
	if not available[coin] then
		return
	end

	local character = hit.Parent
	if not character then
		return
	end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return
	end

	local coins = getCoinsValue(player)
	if not coins then
		return
	end

	available[coin] = false

	coins.Value += COIN_VALUES[coin.Name]

	coin.Transparency = 1
	task.wait(RESPAWN_SECONDS)
	coin.Transparency = 0
	available[coin] = true
end
```

And the loop that wires it up:

```lua
for _, coin in coinsFolder:GetChildren() do
	setUpCoin(coin)
end
```

Lines to point at:

- `COIN_VALUES`: a lookup from name to worth. A new kind of coin is one new line.
- `available = {}`: starts empty. `setUpCoin` adds one entry per coin. This is the
  line the catch is about.
- The four early `return`s: each is a reason to do nothing. Already collected; the
  touching part has no parent; not a player; the player has no leaderboard yet.
- `available[coin] = false` comes before anything slow. Every extra `Touched` from
  the same step now stops at the first `if`.
- `task.wait(RESPAWN_SECONDS)` pauses this one pick-up only. Other coins and other
  players carry on.
- In the loop, `setUpCoin` skips anything that is not a part and warns about a part
  whose name is not in the table, instead of failing later with a confusing error.

## The catch

**The mistake:** one "ready" flag shared by every coin.

When an assistant turns the usual one-script-per-coin answer into one script for the
whole folder, it often keeps the single `local ready = true` (or `debounce`) variable
from the per-coin version. In the per-coin version that was correct: each script had
its own copy. Moved into a shared script it becomes one switch for every coin.

**How it looks:** one coin behaves perfectly. With several coins, you collect the
first, run to the second, and the second stays on screen and pays nothing. Three
seconds after the first pick-up everything works again, so it feels random.

**How to notice by reading:** find the variable that says "already collected" and
look at where it is declared. If it is declared once, outside the loop and outside
the function, and its name does not mention a particular coin, every coin shares it.
P3 asks the assistant this directly.

**How to notice by testing:** test step 5. Two coins, less than 3 seconds apart. The
score must go up twice.

**The fix:** one entry per coin in a table keyed by the coin (P4), as in the
reference solution.

**If it does not happen on the day:** paste
`example/staged/CoinService_shared_flag.server.luau` into `CoinService` and say that
this is a staged version of a mistake you have seen. Run test step 5 against it, then
ask P3 and P4 about it and paste the fixed script.

Two smaller things to watch for in any answer, worth one sentence each if they show
up: `wait(3)` instead of `task.wait(3)` (old, still runs, do not accept it), and
`game.Players.LocalPlayer` in a server Script (it is `nil` there, so the first touch
puts a red error in Output).

## Test it on camera

Studio could not be run while writing this plan. The expected results below are what
the scripts' logic produced in the stand-in test (see "Verification status"); confirm
each in Studio before filming.

1. Press Test. Expect your name in the player list with a `Coins` column showing 0.
2. Walk through the first coin once. Expect it to vanish and `Coins` to read exactly
   1. Not 2, not 6.
3. Turn round and walk through the empty spot straight away. Expect `Coins` to stay
   at 1.
4. Wait. Expect the coin back 3 seconds after you took it. Walk through it: `Coins`
   goes to 2.
5. The catch test: walk through two neighbouring coins without stopping. Expect both
   to vanish and `Coins` to go up by 2. (With the staged script: the first vanishes,
   the second stays visible and pays nothing.)
6. Walk through `GoldCoin`. Expect `Coins` to go up by 5.
7. Input chosen to break it, a touch that is not a player: stop the test, move the
   unanchored `Crate` to about 10 studs directly above a coin, press Test. The crate
   falls through the coin. Expect the coin to stay visible, the score to stay at 0,
   and no red text in Output.
8. Input chosen to break it, a coin the table does not know: stop, duplicate a coin,
   rename the copy `Rock`, press Test. Expect one yellow warning in Output:
   `Coins folder: no value listed for a part named Rock`. Expect every other coin to
   work and `Rock` to do nothing. Then stop, rename `Rock` to `GemCoin`, add the line
   `GemCoin = 20,` to `COIN_VALUES`, press Test, and walk through it. Expect `Coins`
   to go up by 20.

## The one idea

One script can run a hundred objects, as long as it keeps a separate note about each
one. Think of a cloakroom: one attendant, many coats, and a numbered ticket for each
coat. The attendant is the function, the tickets are the table. A single shared
"ready" flag is a cloakroom with one ticket: the second customer is turned away until
the first comes back.

## Viewer challenge and next episode

Challenge: make gold coins rarer by having them take 10 seconds to come back while
normal coins take 3. First prompt:

> In my CoinService script, COIN_VALUES maps a coin's name to a number. Change it so
> each entry is a small table with `value` and `respawnSeconds`, and update the rest
> of the script to use both. Show only the lines that change.

Next episode: every coin so far was handed out by the server, so nobody could argue
with it. Next you add a button on the player's own screen that asks for coins, watch
one line typed on the client turn 5 coins into a million, and then fix it.

## Description, chapters, tags

- **Description:** Build a Coins leaderboard and collectable, respawning coins in
  Roblox Studio with one server script instead of one per coin. Covers leaderstats,
  tables as lookups, looping over a folder, and a bug that AI-written coin scripts
  often have: it only appears when you grab two coins quickly.
- **Chapters:**
  - `0:00 One script, every coin`
  - `0:30 A leaderboard with leaderstats`
  - `2:15 Coins are parts in a folder`
  - `3:30 One script for all of them`
  - `5:45 Testing the exact number`
  - `7:00 The two-coin bug`
  - `9:15 Trying to break it`
  - `10:45 The one idea`
- **Tags:** roblox studio, luau, roblox scripting, leaderstats, roblox coins,
  coding with AI, game development, beginner coding

## Verification status

- **Run here:**
  - `tools/bin/luau-compile --null` on `Leaderboard.server.luau`,
    `CoinService.server.luau` and `staged/CoinService_shared_flag.server.luau`: all
    three compile (syntax is valid Luau).
  - `python3 tests/run_tests.py` from `example/`: `ALL TESTS PASSED`, 24 checks in 2
    files. This runs the real script files with the plain Luau interpreter against
    `tests/roblox_mock.luau`, a hand-written stand-in for the Roblox objects and
    events the scripts use, with a fake clock. Confirmed there: leaderstats created
    for a player who joined before the script and one who joined after; two touches
    in the same instant pay once; a hidden coin does not pay; a second coin pays while
    the first is hidden; gold pays 5; the coin returns after 3 seconds and not at 2.9;
    scores are per player; a loose part, a part with no parent and a player without
    leaderstats cause no payment and no error; a part with an unlisted name gives one
    warning with the text quoted in test step 8.
  - The staged script against the same stand-in: first coin pays, a second coin one
    second later pays nothing and stays visible, and works again after the wait. So
    test step 5 does catch it.
  - A deliberately broken copy of `CoinService` (gate never closed) made the test run
    fail, so the checks are not passing by accident.
- **Not run:** Roblox Studio is not available where this plan was written. Nothing
  here has been played in Studio. The stand-in has no physics and no real `Touched`
  behaviour. Confirm before filming:
  1. The player list shows a `Coins` column at 0 on Test, every time, over five
     starts in a row.
  2. Walking once through a coin with CanCollide off fires `Touched` and adds exactly
     1.
  3. The coin is invisible for 3 seconds, pays nothing while invisible, then returns.
  4. Two coins 6 to 8 studs apart can both be collected inside 3 seconds, and both
     pay. Adjust the spacing in `SETUP.md` if not.
  5. `GoldCoin` adds 5.
  6. The falling `Crate` fires `Touched` on the coin (it should, as an unanchored part
     passing through an anchored one) and produces no error. If it produces no
     `Touched` at all the test still passes but proves less; say so.
  7. The `Rock` warning appears in yellow with the quoted text, and the `GemCoin`
     line works.
  8. The staged script shows the second coin staying visible, on camera, at your
     running speed.
  9. The wording of Studio's buttons and menus (Test, Stop, Output, the duplicate
     shortcut) matches what you say.
  10. Cylinder-shaped coins are oriented the way you want; the size in `SETUP.md`
      assumes the flat faces point along the X axis and may need rotating.
- **Depends on the AI's answer:** segments 1, 3 and 5. P1 and P2 may produce code laid
  out differently from the reference; the "a good answer must have" lists say what to
  check. Whether P2 produces the shared-flag bug on the day is not predictable, which
  is why the staged file exists.
