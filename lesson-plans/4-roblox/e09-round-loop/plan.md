# S4E09: A round-based mini-game

## At a glance

- **Promise:** You can describe a game loop as a short list of states, get an AI to
  write it as one server script, and check that it survives players joining and leaving.
- **You build:** "Tile Drop": lobby countdown, teleport to a floating floor of 36 tiles,
  tiles turn red and vanish one by one, last player standing wins, arena resets, repeat.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Roblox Studio. S4E05 (client and server) and S4E08 (a label that
  follows a server value) help, but the episode stands on its own.
- **Working titles:**
  - A full Roblox mini-game loop in one script (with AI)
  - Describe the states first: building a round-based Roblox game
  - Why your Roblox round system breaks when someone leaves
- **Thumbnail idea:** A blue tile floor in the sky with one red tile and a character
  mid-jump; a four-box loop arrow in the corner. Words: "ONE SCRIPT, FULL GAME".

## Why this is worth an episode

Almost every multiplayer game is a loop of states: waiting, countdown, playing, result.
The skill here is writing those states down in plain words *before* asking for code,
because the AI's code is only as complete as the description it was given. The same
habit works for a menu, a checkout page or a traffic light: name the states, name what
ends each one, then ask "what if someone leaves in the middle?".

## New to you?

- **State machine.** A system that is always in exactly one named state, with rules
  for moving to the next. Here: `Waiting` (not enough players) -> `Intermission`
  (countdown) -> `Playing` -> `Ended` -> back to the top. You do not need a library.
  In this script each state is one function and the "machine" is an eight-line
  `while true do` loop that calls them in order.
- **One server script owns the round.** Clients only display it. That is the rule from
  S4E05 applied to a whole game: the server decides who is in, who is out and who won.
- **Why `task.wait` matters inside a loop.** A Roblox server runs scripts in turns. A
  loop keeps its turn until it waits. `task.wait(1)` means "pause me for a second and
  let everything else run". A `while` loop with no wait never gives the turn back, so
  the server stops doing anything else: no movement, no other scripts. Studio becomes
  unresponsive and after some seconds stops the script with a timeout error.
- **Sharing state with clients.** Anything in ReplicatedStorage is copied to every
  player's device. The server writes a sentence into a `StringValue` called
  `RoundStatus`; each client shows `RoundStatus.Value` in a label. The script also
  sets an **attribute** on the same object (`State` = `Waiting`, `Intermission`,
  `Playing` or `Ended`). An attribute is a named value you attach to any instance with
  `SetAttribute` and read with `GetAttribute`. The label uses it to pick a colour, and
  later scripts can use it without parsing the sentence.
- **`PivotTo`.** The current way to move a whole character: `character:PivotTo(cframe)`.
  A `CFrame` is a position plus a rotation. `someCFrame + Vector3.new(0, 5, 0)` means
  "the same place, 5 studs higher".
- **A player can vanish at any moment.** When someone leaves, `player.Character`
  becomes `nil` and the Player object is removed from `Players`. When someone dies,
  the character is replaced a few seconds later. Code that says
  `player.Character.HumanoidRootPart` with no check will throw an error the first time
  either happens, and an error inside the main loop ends the loop for the whole server.
- **Reset by ownership.** The script creates every tile inside one folder (`Tiles`).
  Resetting is then one line: destroy the folder. If the tiles were scattered loose in
  Workspace, reset would mean hunting for them.
- **Kicking a test player.** In a Server & Clients test, click the server window and
  type in the command bar: `game.Players.Player2:Kick("test")`. That removes the player
  the same way leaving does. Use it for the catch.
- **Try off camera first:** build it once with `MIN_PLAYERS = 1` and play three rounds
  alone. Then do one two-player test and kick a player mid-round. Read "Verification
  status" before filming: the loop logic was tested outside Studio, the physical parts
  were not.

## Before you film

- [ ] Roblox Studio installed from the official Roblox site and signed in.
- [ ] New place from the Baseplate template. Build everything in `example/SETUP.md`
      (seven instances). Paste in `RoundManager.server.luau` and
      `StatusClient.client.luau`. Save the place as a local file.
- [ ] Do the whole pre-filming checklist under "Verification status". Fix the plan
      where Studio behaves differently.
- [ ] Keep a second copy of the place with the scripts empty, for building on camera.
- [ ] Have `catch/RoundManager_staged_bugs.server.luau` open in a text editor, ready to
      paste.
- [ ] Explorer, Properties and Output visible. Output cleared. Script editor font large
      enough to read at 1080p (around 18).
- [ ] Testing menu set so "Server & Clients" with 2 players is one click away. Three
      windows open in that mode: arrange them before recording.
- [ ] A sheet of paper or a drawing app for the four state boxes.
- [ ] AI assistant open in a fresh conversation. Paste in your project brief from
      S1E05 if you use one.
- [ ] Optional, off camera: run the logic tests. From `example/`:
      `python tests/run_tests.py` (needs the `luau` command-line tool from the official
      Luau releases; in this repository `bash tools/install_luau.sh` fetches it).

## Cold open (first 30 seconds)

On screen: the two-player test, already running. The label counts "Next round in 3, 2,
1". Both characters appear on the blue floor in the sky. A tile turns red and vanishes,
then another. One player drops through a hole. The label changes to "Player1 wins the
round!", the floor disappears, and the countdown starts again.

Say: "That is a complete multiplayer game loop, and it is one script. I did not start
by asking an AI for code. I started with four words on paper."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Finished game, two-player test | The loop repeats forever; one script runs it | Play the cold open footage |
| 2 | 0:30-2:00 | Paper or drawing: four boxes with arrows | Waiting, Intermission, Playing, Ended. For each box: what ends it? Write the answer on the arrow. Then the awkward questions: someone leaves, someone joins, everyone leaves | Draw the boxes live. Leave the awkward questions unanswered for now |
| 3 | 2:00-3:30 | AI chat | Ask for states, not code. Compare its list with your drawing. Correct it in plain words | Send P1. Read the table aloud. Fix one thing it got differently from what you want |
| 4 | 3:30-5:00 | Studio Explorer, then AI chat | The seven instances and why the script builds the tiles itself. The code prompt carries the agreed states and exact names | Show `SETUP.md` instances (speed up the clicking). Send P2 |
| 5 | 5:00-7:30 | Script editor: `RoundManager` | Read the last eight lines first: that is the whole game. Then each state function. Point at every `task.wait`. Point at `hasLivingCharacter` | Paste the script. Scroll bottom-up: loop, `endRound`, `playRound`, `intermission`, `waitForPlayers` |
| 6 | 7:30-9:00 | AI chat, then solo test | The label only reads; it shows the value at once, then follows changes. Solo test with `MIN_PLAYERS = 1` | Send P3, paste `StatusClient`. Set `MIN_PLAYERS = 1`. Test steps 1-4 |
| 7 | 9:00-11:30 | Server & Clients, three windows | The catch. The version from a one-line prompt works until someone leaves. Then the good version, same test. Then leftover tiles | Swap in the staged script, test steps 5-7. Swap the good script back, test steps 8-10 |
| 8 | 11:30-12:30 | `WaitLoop_staged_freeze.server.luau` in the editor, not running | A loop with no wait freezes the server. How to check any loop: follow every path and find the wait | Show the file. Then in `RoundManager`, trace the path where players leave during the countdown |
| 9 | 12:30-13:30 | The four boxes again, then the game | The one idea. Challenge. Next episode | Send nothing. Say the challenge prompt aloud and show it on screen |

## Prompts

**P1: states before code**

> I am making a round-based mini-game in Roblox Studio called Tile Drop. Players wait
> in a lobby, then get teleported onto a floating floor of tiles. Tiles turn red and
> disappear one at a time. Fall off and you are out. Last player standing wins. Then
> the floor resets and it all repeats.
>
> Do not write any code yet. Describe the game loop as a list of states. For each state
> give: its name, what is true while the game is in it, what the server does during it,
> exactly what ends it, and which state comes next. Keep it to a table.
>
> Then list what could go wrong in each state when a player joins, leaves, or dies, or
> when the server is empty, and say what the game should do in each case.

A good answer has: four or five named states (names may differ: "Lobby" for Waiting,
"Results" for Ended); a condition that ends each one, including two ways out of
Playing (one player left, or time up); and a list of edge cases that mentions a player
leaving mid-round and a player joining mid-round. If it writes code anyway, say "no
code yet, only the table" and move on. If it leaves out "not enough players", ask
"what happens with one player in the server?" and let it add the state. Decide the
edge cases yourself on camera and say them aloud: late joiners watch from the lobby
until the next round; a leaver is simply out.

**P2: the server script**

> Good. Here are the states I want, with my decisions:
>
> 1. Waiting: fewer than MIN_PLAYERS (2) in the server. Check once a second.
> 2. Intermission: 10 second countdown in the lobby.
> 3. Playing: only players who have a living character when the countdown ends take
>    part. Teleport them onto the tiles. After 3 seconds of grace, every second one
>    random tile turns red, and the tile that was red disappears. A player is out when
>    they fall 12 studs below the tiles, die, or leave the game. The round ends when
>    one player is left (or none, if it started with one), or after 30 seconds.
> 4. Ended: show the result for 5 seconds (winner, or everyone still standing if time
>    ran out, or "Nobody survived!"), move survivors to the lobby, remove the arena.
>
> Players who join during a round stay in the lobby until the next one.
>
> Write ONE server Script for ServerScriptService called RoundManager, in current Luau.
> Rules:
> - Use the task library (task.wait). Every loop must wait on every path through it.
> - Never assume a player still has a character or is still in the game. Check each
>   time, in one helper function.
> - The script builds the floor itself: a 6 by 6 grid of anchored 8-stud tiles centred
>   on a part called ArenaCenter in Workspace, all inside one Folder called Tiles in
>   Workspace. Resetting means destroying that folder. Building always clears the old
>   one first.
> - The lobby is a SpawnLocation in Workspace called LobbySpawn. Move characters with
>   PivotTo.
> - Tell clients what is happening through a StringValue in ReplicatedStorage called
>   RoundStatus: set its Value to a short sentence, and set an attribute called State
>   on it to "Waiting", "Intermission", "Playing" or "Ended".
> - Write each state as its own function and keep the main loop short enough to read
>   in one glance. Put the settings in constants at the top.
> - No client scripts yet. Explain nothing until after the code, then list the places
>   where the script waits.

A good answer must have, whatever its style: a `while true do` at the bottom that calls
the states in order; a `task.wait` in the waiting loop, the countdown and the round
loop; one function that checks player, character and humanoid health before touching a
character; tiles parented to a `Tiles` folder and a clear step that destroys it; no
`wait(`, `spawn(` or `delay(`. Search the answer for `.Character.` with a dot after it:
every hit is a place that assumes the character exists. If the answer tracks leavers
with a `PlayerRemoving` connection instead of checking each tick, that is fine. If it
drops tiles when touched instead of at random, that is a different game: say so and
ask again, or keep it and adjust the test steps. If anything is missing, use the
reference script and tell the viewer you did.

**P3: the status label**

> Now the client side. I have a ScreenGui in StarterGui called RoundGui with a TextLabel
> called StatusLabel. Write a LocalScript called StatusClient, placed inside RoundGui,
> that shows RoundStatus.Value in the label and changes the label's background colour
> depending on the State attribute. It must show the correct text immediately for a
> player who joins in the middle of a round, not only after the next change. The
> client must not decide anything about the round.

A good answer: `WaitForChild` for `RoundStatus` and the label, one `refresh` function,
connected to the value changing and to the attribute changing, and **called once at the
end**. If the call at the end is missing, a late joiner sees the placeholder text until
the next change: ask "what does a player who joins mid-round see for the first few
seconds?".

**P4: make it walk the edge cases (use when the answer to P2 looks plausible)**

> Here is the script I am going to use. Do not rewrite it. Walk through it line by line
> for each of these and tell me exactly what happens, with line references:
> (a) a contestant leaves the game in the middle of a round,
> (b) a new player joins in the middle of a round,
> (c) every player leaves during the countdown,
> (d) three rounds are played in a row: how many tile parts are in Workspace at the
> start of round 3?
> If any of these ends in an error or a stuck loop, say which line and why.

A good answer names real lines and gives 36 for (d). Treat it as a reading aid, not as
proof: the proof is the two-player test.

## Reference solution

Files in `example/`:

- `RoundManager.server.luau`: the whole game. ServerScriptService > RoundManager.
- `StatusClient.client.luau`: the label. StarterGui > RoundGui > StatusClient.
- `SETUP.md`: the seven instances to create, with names and properties.
- `catch/RoundManager_staged_bugs.server.luau`: staged, two bugs (leaver, leftover tiles).
- `catch/WaitLoop_staged_freeze.server.luau`: staged, a loop with no wait. Show, do not run.
- `tests/`: logic tests on a fake Roblox. Run from `example/`: `python tests/run_tests.py`.

To run it for real: build `SETUP.md`, paste the two scripts, press Test.

The part to read first on camera is the end of `RoundManager`:

```lua
clearArena()
while true do
	waitForPlayers()
	intermission()
	local contestants = playersReadyToPlay()
	if #contestants >= MIN_PLAYERS then
		endRound(playRound(contestants))
	end
end
```

That is the drawing from segment 2. Each box is a function. Then point at:

```lua
local function hasLivingCharacter(player)
	if player.Parent ~= Players then
		return false -- they left the game
	end
	local character = player.Character
	if not character or not character.Parent then
		return false -- no character right now (respawning, or gone)
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
end
```

Every place that touches a character goes through this. Leaving, dying and falling all
become the same thing: "not standing". Inside the round loop:

```lua
for player in alive do
	if isStanding(player) then
		table.insert(standing, player)
	else
		alive[player] = nil
		sendToLobby(player) -- does nothing if they left or died
	end
end
if #standing <= stopAt then
	break
end
```

- `alive` is a table with players as keys. Removing someone is `alive[player] = nil`.
- `stopAt` is 1 with two or more players, 0 when you test alone, so a solo round does
  not end the moment it starts.
- The tile step warns one tile (red), and on the next step destroys it and warns
  another. `table.remove(tiles, math.random(1, #tiles))` takes a random tile out of the
  list so it cannot be picked twice.
- `buildArena` begins with `clearArena()`. Even if a round ended in some way nobody
  planned, the next round cannot build on top of an old floor.
- Last, the waits: `waitForPlayers` (1 s), `intermission` (1 s per count), `playRound`
  (0.25 s per check), `endRound` (5 s). Trace the path "players leave during the
  countdown": `intermission` still ran, so the loop still waited.

## The catch

**Main catch: the loop that dies when a player leaves.** Ask for "a round system" in
one line and you usually get code that takes a list of players at the start of the
round and then uses `player.Character.HumanoidRootPart` on each of them every second.
It works in every solo test. The first time a contestant leaves (or is between
characters after dying), `player.Character` is `nil`, the line throws, and the error
ends the main loop. Nothing restarts it. Everyone left in the server stares at a
frozen label until the server shuts down.

- **How it looks:** the status label stops changing mid-round. No more tiles vanish.
  The server's Output shows one red error, "attempt to index nil with
  'HumanoidRootPart'".
- **How to notice by reading:** search the script for `.Character.` and `.Character:`.
  Each hit that is not behind a check is a crash waiting for someone to leave.
- **How to notice by testing:** Server & Clients with 2 players (3 is better, so the
  round would otherwise continue). Mid-round, in the server window's command bar, run
  `game.Players.Player2:Kick("test")`. Watch the label in Player1's window and the
  server Output.
- **Fix:** one helper that checks player, character and health; treat "left", "dead"
  and "fell" as the same result. Prompt: "A player leaving mid-round makes line N throw
  'attempt to index nil'. Never index player.Character without checking it. Put the
  check in one helper and treat a missing character as 'out of the round'."

**Second catch, in the same staged file: a reset that leaves old parts.** The staged
`buildArena` does `tiles = {}` and builds 36 new tiles straight into Workspace. Tiles
that had not dropped are still there, invisible under the new ones.

- **How it looks:** from round 2 on, some tiles turn red and "vanish" but the floor
  under them stays solid, because an old tile sits in the same spot. Rounds get easier
  and the part count climbs.
- **How to notice:** during the round-2 countdown, look at Workspace in the server
  window's Explorer. There should be no parts called `Tile` between rounds. With the
  staged script there are about 6 after round 1 and about 12 after round 2 (30 of 36
  drop in a 30 second round).
- **Fix:** everything the round creates goes in one folder; reset destroys the folder;
  building starts by clearing.

**Third catch, show but do not run: a loop with no wait.**
`catch/WaitLoop_staged_freeze.server.luau` has
`while #Players:GetPlayers() < MIN_PLAYERS do status.Value = "Waiting for players" end`.
Nothing in the loop waits, so the server never gets to add the player that would end
it. How to notice: for every `while` and `repeat`, find the `task.wait` (or another
call that pauses) on every path. Fix: `task.wait(1)` inside the loop.

**If it does not happen on the day:** the AI given P2 will probably get the leaver
case right, because P2 tells it to. That is the point of the episode. Say: "this next
version is staged; it is what I got wrong the first time and what a one-line prompt
tends to produce." Disable `RoundManager` (untick Enabled), add a Script, paste
`catch/RoundManager_staged_bugs.server.luau`, and run test steps 5-7. Then delete it
and re-enable the good one.

## Test it on camera

Status texts below are the ones the reference script produced in the logic tests. The
physical results (teleport, falling, tiles) are expected, not yet seen: confirm them in
the pre-filming checklist and correct this list if needed.

Solo, with `MIN_PLAYERS = 1`:

1. Press Test. Expected: label shows "Next round in 10" and counts down to 1 on a blue
   background. No `Tiles` folder in Workspace yet.
2. Countdown ends. Expected: you are standing on a 6 x 6 blue checkered floor in the
   sky. Label is green: "30s left, 1 standing". Workspace has a `Tiles` folder with 36
   parts. Nothing drops for 3 seconds.
3. Stay on the floor. Expected: one tile turns red; a second later it is gone and
   another is red. Walk off the edge. Expected: within a moment you are back at the
   lobby, label is amber: "Nobody survived!". The `Tiles` folder is gone. Five seconds
   later the countdown starts again.
4. Play the next round and survive the full 30 seconds (keep moving to blue tiles).
   Expected: "Time! Still standing: " and your name; you are moved to the lobby.

Two players, staged script (say it is staged):

5. Set up the staged script as described in "The catch". Server & Clients, 2 players
   (3 if your machine copes). Expected: countdown, both players on the floor, label
   "Round: 30s left" counting down by one each second.
6. **The input chosen to break it.** In the server window's command bar run
   `game.Players.Player2:Kick("test")`. Expected: one red error in the server Output
   containing "attempt to index nil with 'HumanoidRootPart'". Player1's label stops on
   the last "Round: ..s left" text and never changes again. In the logic test it was
   still stuck two minutes later.
7. End the session. Start it again and this time do not kick anyone; let two rounds
   run on the timer. During the second countdown, expand Workspace in the server
   window. Expected: loose parts named `Tile` are still there (about 6 after round 1).
   In round 2 some red tiles vanish and leave no hole.

Two players, reference script, `MIN_PLAYERS = 2`:

8. Server & Clients, 2 players. Expected: "Next round in 10", then both players on the
   floor, "30s left, 2 standing".
9. Kick Player2 as in step 6. Expected: no error. Within a quarter of a second the
   label reads "Player1 wins the round!", Player1 is moved to the lobby, the `Tiles`
   folder is gone. After 5 seconds: "Waiting for players (1/2)". The loop is alive.
10. End and restart the session. Let Player2 walk off the edge during the round.
    Expected: Player2 appears at the lobby, "Player1 wins the round!". Let two more
    rounds run. During each countdown, Workspace has no `Tiles` folder and no parts
    named `Tile`; at each round start the folder has exactly 36.

## The one idea

A game loop is a short list of states, and for each state one question: what ends it?
It is like a board game's turn order printed inside the box lid. Nobody argues about
what happens next, even when a player gets up and leaves the table. Write the lid
first; the code, yours or the AI's, is then just each line of the lid turned into a
function.

## Viewer challenge and next episode

Challenge: give the winner something that lasts. First prompt:

> Add a "Wins" value to each player's leaderstats in my RoundManager script and add 1
> to the winner's Wins when a round ends with exactly one player standing. Time-outs
> and solo rounds give nothing. Show me only the lines that change, and tell me what
> happens if the winner leaves during the 5 second result screen.

Next episode: the game works on your machine. S4E10 gets it ready for other people:
filtering anything players type, a pre-publish checklist, and a playtest that turns
what you see into your next prompts.

## Description, chapters, tags

- **Description:** Build a complete round-based Roblox mini-game with one server
  script: lobby countdown, teleport, disappearing tiles, a winner, reset, repeat. The
  method is to describe the game loop as states before asking an AI for any code, then
  test what happens when a player leaves mid-round. Includes the three mistakes that
  break most round systems.
- **Chapters:**
  - 0:00 The finished loop
  - 0:30 Four states on paper
  - 2:00 Ask for states, not code
  - 3:30 Setup and the code prompt
  - 5:00 Reading the loop
  - 7:30 Status label and solo test
  - 9:00 The catch: a player leaves
  - 11:30 The loop that freezes the server
  - 12:30 The one idea and your challenge
- **Tags:** roblox studio, roblox scripting, luau, round system, game loop, state
  machine, coding with ai, roblox minigame

## Verification status

- **Run here:** `tools/bin/luau-compile --null <file>` (from the repository root) on
  all four example scripts and every file under `tests/`: all compile. No `wait(`,
  `spawn(` or `delay(` in the reference scripts.
- **Run here:** `python tests/run_tests.py` from `example/`: 8 scenarios, all pass.
  These run the real script files, unmodified (one scenario swaps `MIN_PLAYERS` to 1),
  on the Luau command-line tool against `tests/roblox_mock.luau`, a small fake of the
  Roblox objects the scripts use, with a fake clock. What that showed:
  - Reference: Waiting (0/2), (1/2); countdown 10 to 1; 36 tiles built; both players
    moved; no tile lost in the 3 s grace; tiles then removed; a faller, a death and a
    leaver each end in "X wins the round!"; all players leaving mid-countdown returns
    to Waiting with no arena built; a mid-round joiner stays in the lobby, is not
    counted, sees the current status at once in `StatusClient`, and plays the next
    round; three timed-out rounds each start with exactly 36 tile parts and end with
    none; solo mode gives "Nobody survived!" and "Time! Still standing: Ann". Zero
    script errors in every reference scenario.
  - Staged: kicking a contestant gives exactly one error, "attempt to index nil with
    'HumanoidRootPart'", and the status is unchanged 120 fake seconds later. Tile
    parts in Workspace at round starts: 35, 41, 47. The freeze file never returns
    (stopped by a 5 second timeout).
- **Not run:** Roblox Studio cannot be run in the writing environment. Nothing here
  was executed by the real engine. The fake has no physics, rendering, networking or
  real player lifecycle. Pre-filming checklist, in Studio, with the reference scripts:
  1. Baseplate template: the spawn is called `SpawnLocation` and can be renamed to
     `LobbySpawn`; players spawn on it.
  2. Solo, `MIN_PLAYERS = 1`: the label shows the countdown; text and colour change
     per state (blue, green, amber; grey while waiting).
  3. At round start the character lands on the tiles, not beside or under them, and
     the floor is 60 studs up at Z 150. Tiles are a visible two-tone blue grid.
  4. A warned tile is clearly red for about a second, then disappears, and a
     character standing on it falls.
  5. Falling: the character is returned to the lobby before hitting the baseplate and
     survives the landing. (`AssemblyLinearVelocity` is set from the server; the
     player's own device controls their character's physics, so the velocity reset may
     not take effect. If the character arrives still falling fast or dies on
     landing, lower the 5 in `sendToLobby` to 3 and note what you saw.)
  6. A player who resets or dies mid-round is out and respawns at `LobbySpawn`.
  7. Server & Clients with 2 players opens one server and two client windows, the
     players are named Player1 and Player2, and
     `game.Players.Player2:Kick("test")` in the server command bar removes that
     player without ending the session. If it does not, close that client's window
     instead and note which works.
  8. After the kick: no red text in the server Output, "Player1 wins the round!",
     then "Waiting for players (1/2)".
  9. Staged script: the exact error text in Output after a kick, and that the label
     freezes. Staged leftover tiles: loose `Tile` parts in Workspace during the
     second countdown, and red tiles that leave no hole in round 2.
  10. Do not need to run the freeze file. If you choose to, save first; the exact
      wording of Studio's timeout error was not confirmed.
  11. A real mid-round join cannot be staged in a local Server & Clients test because
      all test players join at the start. It was only checked in the fake. Confirm it
      with a second account or a friend in the private published game in S4E10.
  12. With `StreamingEnabled` on (the default in new places), check that a player in
      the lobby can still see the arena 150 studs away, and that tiles appear for
      players the moment they are teleported.
- **Depends on the AI's answer:** P1's state names and edge-case list; P2's code
  style, tile behaviour and status wording (test-step texts above are the reference
  script's); whether P3 includes the initial refresh; P4's line references.
