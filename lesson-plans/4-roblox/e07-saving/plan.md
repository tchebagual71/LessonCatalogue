# S4E07: Saving progress

## At a glance

- **Promise:** after this the viewer can save a player's coins in Roblox so they are
  still there next time, and can tell a save script that is safe from one that will
  wipe players' progress on a bad day.
- **You build:** a `CoinData` server script that loads coins on join, saves them on
  leave and on shutdown, and refuses to save when loading failed.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Roblox Studio and a Roblox account; S4E04 (leaderstats and coins).
  S4E05 helps (why the server owns the number).
- **Working titles:**
  - Save player data in Roblox without wiping it
  - The Roblox saving bug that deletes your players' coins
  - DataStores done properly: pcall, loading, BindToClose
- **Thumbnail idea:** a leaderboard row reading "Coins 5,000" with an arrow to the same
  row reading "Coins 0". Words: "ONE BAD LOAD".

## Why this is worth an episode

Saving is the first place in a Roblox game where your code talks to something that can
say no: a service on the internet. The skill underneath is handling "I do not know"
differently from "the answer is zero", and that applies to every program that loads and
saves anything. It is also the task where an AI's first answer most often looks finished,
works in the happy test, and loses data the first time something fails.

## New to you?

- **Data store.** A key-value store that Roblox runs for each experience. You give it a
  name (`GetDataStore("CoinsV1")`), then read a key with `GetAsync(key)` and write one
  with `SetAsync(key, value)`. Only server Scripts can use it. A LocalScript cannot.
- **"Async" means it yields.** The call goes over the network. Your function pauses on
  that line until the answer comes back, which may be a fraction of a second or several
  seconds. Other scripts keep running in the meantime. That pause is why "what if the
  player steps on a coin while we are still loading" is a real question.
- **The calls can fail.** The service can be down or busy, the game can hit its request
  budget, or Studio may not be allowed to use it. A failed call does not return nil. It
  throws an error. An error that nobody catches stops that function on that line.
- **`pcall`.** "Protected call": `local ok, result = pcall(function() ... end)`. If the
  function runs, `ok` is true and `result` is what it returned. If it throws, `ok` is
  false and `result` is the error message. The script carries on either way. `pcall` on
  its own fixes nothing. What matters is what you do when `ok` is false.
- **nil is not failure.** For a player who has never been saved, `GetAsync` succeeds and
  returns nil. So there are three outcomes on join: a number, nil (new player), and
  failed (unknown). The classic bug treats the third like the second.
- **Keys.** One key per player, built from `player.UserId`, for example `Player_12345`.
  UserId is a number that never changes. Display names and usernames can change.
- **PlayerRemoving.** An event on the Players service that fires as a player leaves.
  It is the usual place to save.
- **BindToClose.** `game:BindToClose(function() ... end)` registers a function that runs
  when the server is shutting down: the last player left, you shut the servers down for
  an update, or you pressed Stop in Studio. The server stays alive until the function
  returns, up to a time limit (the official DataStore docs state it; about 30 seconds at
  the time of writing, check before saying a number on camera). Without it, the server
  can be gone before the save sent from PlayerRemoving has finished.
- **Enable Studio Access to API Services.** A switch in the experience's settings. Off
  by default. While it is off, every data store call made from a Studio test fails. It
  exists because a Studio test with it on uses the experience's real saved data, so you
  could damage live players' saves from your desk. Turn it on for a test place. For a
  game with real players, keep a separate copy for testing.
- **The place must be published.** Data stores belong to an experience on Roblox's
  servers. A file that was never published has none.
- **`SetAsync` or `UpdateAsync`.** `SetAsync` overwrites. `UpdateAsync` reads the current
  value and lets you decide the new one, which protects against two servers writing at
  once. This episode uses `SetAsync` because one number per player does not need more.
  Say on camera that bigger games use `UpdateAsync` and often a tested community module.
- **Attributes.** `player:SetAttribute("CoinsLoaded", true)` sticks a named value on an
  instance; `GetAttribute` reads it. It is how `CoinData` tells the pad "this player's
  coins are loaded, you may hand out coins now".
- **Try off camera first:** the whole "Test it on camera" list, including turning the
  Studio setting off. You need to see the real error text before you film.

## Before you film

- [ ] Roblox Studio installed from the official Roblox Creator site and logged in.
- [ ] A **new test place**, published (File > Publish to Roblox). Not a game with players.
- [ ] File > Experience Settings > Security > **Enable Studio Access to API Services**
      on, saved. Find where the switch is in your Studio version before recording.
- [ ] Starting state built from `example/SETUP.md`: the `CoinPad` part,
      `start/CoinPad.luau` in it, and `start/Leaderstats.luau` in ServerScriptService.
- [ ] Output window open (Window menu) and large enough to read. Clear it between takes.
- [ ] Script editor font size 18 or more. Explorer and Properties visible.
- [ ] `example/CoinData.luau`, `example/CoinPad.luau` and
      `example/staged/CoinData_ai_version.luau` open in a text editor off screen, ready
      to paste if the AI's answer is not usable.
- [ ] A fresh store for the take: set `STORE_NAME` to a name you have not used (for
      example `"CoinsTake3"`), so the cold open starts from 0.
- [ ] Done every item under "Not run" in Verification status. Several on-camera steps
      depend on how Studio behaves when you press Stop.
- [ ] Logic check, from the repository root (optional, needs the `luau` program):
      `python lesson-plans/4-roblox/e07-saving/example/tests/run_mock_tests.py`
      Expected last line: `42 passed, 0 failed`.

## Cold open (first 30 seconds)

On screen: the finished game. You step on the pad until the leaderboard says 5. Press
Stop. Output shows `Saved 5 coins for <you>`. Press Test. The leaderboard comes up at 5.

Then cut to the staged version: leaderboard at 5, one forced failed load, leaderboard at
0, and it stays at 0 on the next run.

Point to make: "Saving coins takes fifteen lines. This fifteen-line version, which is
what you usually get when you ask an AI, can delete everything a player has earned.
Here is how to tell the difference."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | Studio: Publish dialog, then Experience Settings > Security | A data store is a table of keys and values on Roblox's servers, one set per experience. The place has to be published. Studio is locked out until you flip one switch, and why: Studio tests touch real data | Publish. Turn on Enable Studio Access to API Services. Show the starting place: pad, leaderboard, no saving. Play, earn 3, Stop, Play: back to 0 |
| 2 | 2:00-3:30 | AI chat, then the answer | Ask the simple way first, like most people do. Before running anything, read it with five questions (list under P1) | Send P1. Scroll the answer. Tick or cross each of the five questions on screen |
| 3 | 3:30-5:00 | Studio: paste, Test, earn, Stop, Test | It works. This is the test everyone does, and it only tests the day when nothing goes wrong | Replace `Leaderstats` with the AI's script. Earn 5, Stop, Test again: 5. If nothing was saved on Stop, that is the BindToClose mistake: show it, come back to it in segment 6 |
| 4 | 5:00-7:15 | Script editor: one added line. Then Test | You cannot make Roblox's servers fail on request, so fake one failure: one `error(...)` line where the load happens. Watch what the script does with "I do not know" | Add the failure line (see The catch). Test: leaderboard 0. Leave so that the save runs. Remove the line. Test: still 0. The 5 coins are gone |
| 5 | 7:15-8:15 | AI chat | Ask the AI to trace the failure path itself. It usually finds the bug once asked. Then ask for the fix with the rules spelled out | Send P2, read the answer aloud in one line. Send P3 |
| 6 | 8:15-11:00 | Script editor: `CoinData`, top to bottom | Three outcomes of a load: number, nil, failed. Retry, then give up honestly. `sessions[player].loaded` decides whether we may save. Leaderboard is parented last. Save on PlayerRemoving and in BindToClose; the `sessions[player] = nil` line stops a double save; BindToClose waits for saves in flight. The pad checks `CoinsLoaded` | Paste the fixed version (AI's or `example/CoinData.luau`) and the new pad. Point at the lines listed under Reference solution |
| 7 | 11:00-12:45 | Studio: Test, Output, settings | Run the same forced failure against the fixed script. Then a real failure: turn the Studio setting off | Do "Test it on camera" steps 1-8 |
| 8 | 12:45-13:30 | You, or the Output window | What Studio cannot prove (list under Test it on camera). The one idea. Challenge and next episode | Say the one idea. Tease the HUD |

## Prompts

**P1** (the simple ask, on purpose)

> I have a Roblox game. A server Script creates a leaderstats folder with an IntValue
> called Coins for each player, and a pad gives coins when you step on it. Add saving
> with DataStoreService so a player's coins are still there the next time they join.
> Give me one complete server Script that replaces my leaderstats script.

What a good answer contains: a single Script for ServerScriptService that calls
`GetDataStore`, loads with `GetAsync` when a player joins, and saves with `SetAsync` or
`UpdateAsync` in `PlayerRemoving`, with a key built from `player.UserId`.

Read it on camera with these five questions. Any good answer passes all five:

1. Is every `GetAsync`, `SetAsync` and `UpdateAsync` inside a `pcall`?
2. When the load fails, does the script remember that, and skip saving for that player?
3. Is "nothing saved yet" (nil) handled separately from "the load failed"?
4. Does it save in `PlayerRemoving` and in `game:BindToClose`, and does the BindToClose
   function wait until the saves have finished?
5. Is it current Luau: `task.wait`, no `wait()`, `spawn()` or `delay()`?

If the answer passes all five: say so, run it anyway, and use the staged file for
segment 4 (say it is staged). If it uses a key based on the player's name, add that to
the list of problems. If it gives several scripts or a ModuleScript, ask: "Put it in one
Script for ServerScriptService, please."

**P2** (make it find its own bug)

> Walk through your script line by line for this case: a player who has 5 coins saved
> joins, and the GetAsync call fails with an error. What does the leaderboard show? What
> gets written to the data store when they leave? Then the same for the server shutting
> down while a player is still in the game.

What a good answer contains: it says the leaderboard shows 0 and that 0 (or whatever
they earned on top of 0) is written over the 5; and that without BindToClose the server
may close before the save completes. If the AI claims the script is fine, run segment 4
again and paste what Output showed: "Here is what happened when I tested it."

**P3** (the real spec)

> Rewrite it as one server Script named CoinData with these rules:
> 1. Wrap every data store call in pcall. Try up to 3 times, with task.wait between
>    tries.
> 2. Loading has three outcomes: a number (use it), nil (a new player, use 0), or failed
>    after all tries. Keep them separate.
> 3. Do not create or parent leaderstats until loading has finished. Then set a player
>    attribute CoinsLoaded to true or false.
> 4. If loading failed, never save for that player in this server. Print a warning that
>    says so.
> 5. Save in Players.PlayerRemoving and in game:BindToClose. Make sure the two cannot
>    both save the same player, and make BindToClose wait until all saves have finished.
> 6. Handle players who joined before the script started, and a player who leaves while
>    their data is still loading.
> 7. Add a constant SIMULATE_LOAD_FAILURE = false near the top. When I set it to true,
>    the load should fail on purpose so I can test rule 4.
> Use task.wait and task.spawn, never wait or spawn. Print a line when coins load and
> when they save, with the amount and the player's name. Also change my coin pad script
> so it gives nothing unless the player's CoinsLoaded attribute is true.

What a good answer contains: everything on the five-question list, plus the switch and
the pad change. Compare with `example/CoinData.luau`. Differences that are fine: a
different retry delay, `UpdateAsync` instead of `SetAsync`, a table of flags instead of
`sessions`, different print wording (then the Output lines in the test steps will differ;
read yours). Differences that are not fine: any path where a save can run after a failed
load; a BindToClose that starts saves and returns without waiting; leaderstats parented
before the load. If you see one, say which rule it broke and ask the AI to fix that
rule, or paste the reference.

## Reference solution

Files in `example/` (setup and instance names are in `example/SETUP.md`):

- `CoinData.luau`: Script in ServerScriptService. Loads, makes leaderstats, saves.
- `CoinPad.luau`: Script inside the `CoinPad` part. One coin per second per player, only
  when `CoinsLoaded` is true.
- `start/Leaderstats.luau`, `start/CoinPad.luau`: the place before this episode.
- `staged/CoinData_ai_version.luau`: the version with the mistakes.
- `tests/`: logic tests against a mock of Roblox. Run from the repository root:
  `python lesson-plans/4-roblox/e07-saving/example/tests/run_mock_tests.py`

There is nothing to run from the command line to play it. Paste the two scripts into
Studio as SETUP.md says and press Test.

The load. Point at the three `return` lines: number, new player, and "leave it alone".

```lua
local function loadCoins(player)
	for attempt = 1, ATTEMPTS do
		local ok, result = pcall(function()
			if SIMULATE_LOAD_FAILURE then
				error("simulated load failure (test switch is on)")
			end
			return coinStore:GetAsync(keyFor(player))
		end)

		if ok then
			if result == nil then
				return true, 0 -- nothing saved yet: a new player
			elseif typeof(result) == "number" then
				return true, result
			end
			warn("Saved data for " .. player.Name .. " is not a number. Leaving it alone.")
			return false
		end

		warn("Load attempt " .. attempt .. " failed for " .. player.Name .. ": " .. tostring(result))
		if attempt < ATTEMPTS then
			task.wait(attempt) -- wait 1 second, then 2, before trying again
		end
	end
	return false
end
```

Joining. Point at `loaded = ok` (the memory of whether we know the real number) and at
`leaderstats.Parent = player` being the last step.

```lua
	sessions[player] = { coins = coins, loaded = ok }
	player:SetAttribute("CoinsLoaded", ok)
	leaderstats.Parent = player
```

Saving. Point at the first six lines: this is the whole fix for the catch.

```lua
local function saveCoins(player)
	local session = sessions[player]
	if not session then
		return -- still loading, or already saved
	end
	sessions[player] = nil -- take it now, so PlayerRemoving and BindToClose cannot both save

	if not session.loaded then
		warn("Not saving for " .. player.Name .. ": their coins never loaded.")
		return
	end
```

Shutdown. Point at the `while` loop: BindToClose has to still be running while saves are
in flight, because the server only stays up until this function returns.

```lua
game:BindToClose(function()
	for _, player in Players:GetPlayers() do
		task.spawn(saveCoins, player)
	end
	while savesInProgress > 0 do
		task.wait()
	end
end)
```

The pad's one new line:

```lua
	if player:GetAttribute("CoinsLoaded") ~= true then
		return -- still loading, or loading failed: do not hand out coins we cannot keep
	end
```

A design choice to say out loud: after a failed load the player can still play but earns
nothing in that server, because we could not keep it. Another reasonable choice is to
kick the player with a "could not load your data, please rejoin" message. Both are
honest. Letting them earn coins that vanish is not.

## The catch

The AI's first version treats a failed load as zero and then saves it.

How it looks in the code, usually one of these two shapes:

```lua
local success, data = pcall(function()
	return coinStore:GetAsync("Player_" .. player.UserId)
end)
if success and data then
	coins.Value = data
else
	coins.Value = 0        -- "failed" and "new player" end up in the same place
end
```

or no `pcall` at all around `GetAsync`, in which case the function stops on that line
and the player may get no leaderboard, or a leaderboard stuck at 0. In both shapes,
`PlayerRemoving` then writes the Coins value with no check on whether the load worked.
Often there is no `BindToClose` either.

How to notice by reading: question 2 of the five. Find the line that saves. Trace
backwards: is there any `if` between a failed load and that line? If the only thing a
failed load changes is the number on the leaderboard, the next save will overwrite the
real data.

How to notice by testing (this is the step most people never do): force one failed load.

1. With coins already saved (say 5), add this as the first line inside the function that
   calls `GetAsync` (inside the `pcall` function if there is one, otherwise on the line
   just above `GetAsync`): `error("test: pretend the data store is down")`
2. Test. The leaderboard shows 0 (or there is no leaderboard and a red error in Output).
3. Leave in a way that lets the save run (see the note below). Output shows the save
   line with 0.
4. Delete the `error` line. Test. The leaderboard shows 0. The 5 are gone.

Note on step 3: if the script has no BindToClose, pressing Stop may end the server
before the save from PlayerRemoving finishes, and nothing is written. That is the second
mistake showing itself, and it happens to hide the first. To show the overwrite anyway,
start the test with Server & Clients (1 player) and close the player's window so the
player leaves while the server keeps running; or add a BindToClose first. Find out
before filming which of these your Studio needs (see Verification status).

The fix: P3. Three outcomes kept separate, a per-player "loaded" flag checked before any
save, BindToClose that waits.

If it does not happen on the day: paste `example/staged/CoinData_ai_version.luau` into
`CoinData`, and use `example/start/CoinPad.luau` for the pad. It has a
`SIMULATE_LOAD_FAILURE` switch at the top in place of the hand-added `error` line. Say
on camera: "The AI got this right today. This is a version I prepared that shows the
mistake, because it is the one you will meet most often." In the logic tests this file,
with the switch on, shows 0, prints `Saved 0 coins for Ana` when the player leaves, and
loads 0 in the next server with the switch off.

## Test it on camera

Use the finished `CoinData` and `CoinPad`. Use a fresh `STORE_NAME`. The Output lines
below are the ones the reference prints; the results are what the logic tests showed
(see Verification status for what that does and does not cover).

1. `SIMULATE_LOAD_FAILURE = false`. Press Test. Expected: Output `Loaded 0 coins for
   <you>`; leaderboard shows Coins 0.
2. Walk on and off the pad five times, a second apart. Expected: Coins 5. Standing still
   on the pad gives nothing more; jumping on it rapidly still gives at most one a second.
3. Press Stop. Expected: Output `Saved 5 coins for <you>`.
4. Press Test. Expected: Output `Loaded 5 coins for <you>`; leaderboard shows 5.
5. Stop (Output: `Saved 5 coins for <you>`). Set `SIMULATE_LOAD_FAILURE = true`. Press
   Test. Expected: over about three seconds, three yellow lines `Load attempt 1 failed`,
   `2`, `3`, then `Could not load coins for <you>. Nothing will be saved for them in
   this server.` The leaderboard appears only after that, showing 0. Step on the pad:
   it stays 0.
6. Press Stop. Expected: Output `Not saving for <you>: their coins never loaded.` and no
   `Saved` line.
7. Set the switch back to `false`. Press Test. Expected: `Loaded 5 coins for <you>`.
   This is the input chosen to break it, and the 5 survives.
8. A real failure, not a simulated one: Stop. Turn **Enable Studio Access to API
   Services** off and save the setting. Press Test. Expected: the same three warnings,
   this time with Roblox's own error text after the colon, then the same `Could not
   load` line; on Stop, `Not saving`. Turn the setting back on, Test: still 5.

Say what this did not test, because Studio cannot show it:

- A real shutdown of a live server with many players, and whether every save fits in
  the shutdown time limit.
- The data store service being slow or throttled under real load.
- The same player leaving one server and joining another before the first has finished
  saving. That needs `UpdateAsync` and session locking, which is why larger games use a
  well-tested data module.
- Anything on a phone or console. Test the published game on a real device once.

## The one idea

"I do not know" is not zero. When a program asks for saved data and gets no answer, the
only safe move is to remember that it does not know, and to refuse to write anything
until it does. It is like a bank teller whose screen will not load your account: a good
one says "try again in a minute", a bad one writes down a balance of zero and files it.

## Viewer challenge and next episode

Challenge: add an autosave, so a crash loses at most a minute of coins. First prompt:

> Add an autosave to my CoinData script: every 60 seconds, save each player whose data
> loaded and whose coins changed since their last save. Use the same pcall and retry
> rules, do not save the same player twice at once, and do not save at all for players
> whose load failed. Explain how this interacts with the data store request limits.

Next episode: the number is safe on the server; now put it on the player's screen,
properly sized for a phone, with a counter that reacts when you earn.

## Description, chapters, tags

- **Description:** How to save player progress in Roblox with DataStoreService, and how
  to spot the common version that wipes a player's coins after one failed load. We ask
  an AI for the code, test it on a bad day as well as a good one, and fix it with pcall,
  a loaded flag and BindToClose.
- **Chapters:**
  - `0:00 Saved coins, and the bug that deletes them`
  - `0:30 What a data store is, and the Studio setting`
  - `2:00 Asking the AI, and five questions for its answer`
  - `3:30 It works (on a good day)`
  - `5:00 Forcing a failed load`
  - `7:15 Making the AI trace its own bug`
  - `8:15 The safe version, line by line`
  - `11:00 Testing the bad day for real`
  - `12:45 What Studio cannot test, and the one idea`
- **Tags:** roblox studio, roblox scripting, datastore, save player data, luau, pcall,
  bindtoclose, coding with ai

## Verification status

- **Run here:**
  - Syntax: `tools/bin/luau-compile --null <file>` on all five example scripts
    (`CoinData.luau`, `CoinPad.luau`, `start/Leaderstats.luau`, `start/CoinPad.luau`,
    `staged/CoinData_ai_version.luau`) and the two test files. All compiled with no
    errors. No `wait()`, `spawn()` or `delay()` anywhere.
  - Logic, outside Roblox: `python lesson-plans/4-roblox/e07-saving/example/tests/run_mock_tests.py`
    ran the real script files in the standalone Luau runtime against
    `tests/mock_roblox.luau`. Result: `42 passed, 0 failed`. Covered for the reference:
    new player 0 then 5 then saved 5 then loaded 5; 20 touches at once give 1 coin;
    load failing every time (3 attempts, 0 shown, `CoinsLoaded` false, pad gives nothing,
    `SetAsync` never called, saved 5 intact); load succeeding on the third try; stepping
    on the pad while the load is in flight; shutdown with a player present (saved exactly
    once); save succeeding on the second try; a non-number saved value left alone; a
    player leaving mid-load; two players with separate keys; and the on-camera sequence
    with the switch set to true and back. Covered for the staged version: a failed load
    overwrites 5 with 0, a shutdown loses coins, and coins earned before the load
    returns are discarded. So the "how to notice" test does catch it, in the mock.
  - The mock is our model of Roblox, written from the documented behaviour of
    `GetAsync`/`SetAsync` (they yield and can throw), `PlayerRemoving` and `BindToClose`.
    In particular "the server stops as soon as BindToClose functions return" is an
    assumption of the mock.
- **Not run:** Roblox Studio is not available where this plan was written. Nothing here
  has been run in Studio, and no real data store was touched. The "Test it on camera"
  results are from the mock. Confirm all of the following in Studio before filming:
  1. Where the publish command and the **Enable Studio Access to API Services** switch
     are in your Studio version, and the exact labels (**Test**, **Stop**, **Server &
     Clients**). The names in this plan come from the catalogue's notes.
  2. Steps 1-4 of "Test it on camera": `Loaded 0`, earn 5, `Saved 5` appears in Output
     after pressing Stop, `Loaded 5` on the next run.
  3. That pressing Stop in a solo test runs `BindToClose` and waits for the save (the
     `Saved` line appears). If it does not, do the save steps with Server & Clients and
     change the plan's steps to match.
  4. Steps 5-7 with the switch: three warnings about 1 and 2 seconds apart, leaderboard
     appearing only after the third, pad giving nothing, `Not saving` on Stop, 5 intact.
  5. Step 8 with the setting off: that the failure arrives as an error inside the
     `pcall` (three warnings), and what the error text says. Also that the script does
     not stop earlier with a red error at `GetDataStore`, which is outside any `pcall`.
     If it does, say so on camera and keep the place published with the setting toggled
     only for this step.
  6. What an unpublished place does (expected: data store calls fail). The plan tells
     viewers to publish first; do not claim a specific message without seeing it.
  7. The staged version in Studio: with the switch on, does a solo Stop write 0 (prints
     `Saved 0 coins`), or does the server end before the save? Decide from that which
     leaving method segment 4 uses (Stop, or Server & Clients with the player's window
     closed). Then confirm the next run shows 0 with the switch off.
  8. That the pad awards a coin once per second when you walk on and off, and that the
     leaderboard appearing about three seconds late in step 5 causes no error in other
     scripts of your place.
  9. The current shutdown time limit for `BindToClose` in the official docs, before you
     say a number.
  10. In a Server & Clients test, test players have their own UserIds, so their saves
      are separate from your account's. Expected, not confirmed.
- **Depends on the AI's answer:** segments 2 to 5. P1 may come back already correct (use
  the staged file and say so), or wrong in a different way (no `pcall` at all, name-based
  key, `wait()`). P2's wording will vary. P3's script will differ from the reference in
  names and print text, so the Output lines in the test steps may not match word for
  word; the behaviour in each step must.
