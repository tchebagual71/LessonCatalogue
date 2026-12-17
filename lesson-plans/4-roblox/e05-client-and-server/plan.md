# S4E05: Client, server, and why cheaters win

## At a glance

- **Promise:** You can explain which computer runs which script in a Roblox game,
  send a request from a player's screen to the server, and write the server side so
  that a dishonest client gets nothing extra.
- **You build:** A "Claim bonus" button. First the version that can be talked into
  paying a million coins with one line, then the version where the server decides
  the amount and how often.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** Roblox Studio. S4E04 (the `Coins` leaderboard and coin scripts).
- **Working titles:**
  - One line gave me a million coins: Roblox client vs server
  - The most important idea in Roblox scripting (RemoteEvents done right)
  - Why your Roblox game can be cheated, and the fix
- **Thumbnail idea:** The player list showing `Coins 1000005` next to a small
  "Claim bonus (+5)" button. Words: "+5? REALLY?"

## Why this is worth an episode

Every multiplayer game, web shop and banking app has the same rule: the program on
the user's own device can be changed by the user, so nothing it says can be believed
without checking. Roblox makes this unusually easy to see, because Studio lets you
look at the game from the client side and from the server side and type commands as
either. A viewer who never opens Roblox again still leaves with the rule that keeps
web forms and APIs safe: the client asks, the server decides.

## New to you?

- **Two kinds of computer.** A running Roblox game is one **server** (a machine
  Roblox runs for you) and one **client** per player (the phone, console or computer
  that player holds). The server has the real copy of the game. Each client has its
  own copy, kept up to date by the server, and draws it on screen.
- **Which script runs where.** A **Script** in ServerScriptService or Workspace runs
  on the server. A **LocalScript** runs on one client; it only runs in certain
  places, mainly StarterPlayerScripts, StarterCharacterScripts, StarterGui (inside a
  ScreenGui) and tools. Screen buttons are client things, so button code is a
  LocalScript.
- **Replication goes one way.** When the server changes something, Roblox copies
  ("replicates") the change to every client. When a client changes something in its
  own copy, the change stays on that client. The server never sees it and nor does
  anyone else. This is always on and cannot be turned off. The main exception is the
  player's own character: the client is in charge of moving it, which is why movement
  feels instant.
- **RemoteEvent.** The object for sending a message across the gap. It lives in
  ReplicatedStorage because both sides can see that container. The client calls
  `event:FireServer(anything, you, like)`. On the server, functions connected to
  `event.OnServerEvent` are called with `(player, anything, you, like)`.
- **The `player` argument is trustworthy; the rest is not.** Roblox itself adds the
  first argument: it is the player whose device sent the message, and the sender
  cannot change it. Everything after it was chosen by the client and can be any
  value of any type, sent as often as the client likes.
- **Why a client can send anything.** The LocalScript is on the player's device. A
  person who wants to can change what their device sends, without touching your
  button at all. You do not need to know how. You need to assume it happens. Studio
  gives you an honest way to play that person: the Command Bar.
- **The Command Bar.** A one-line code box at the bottom of Studio (open it from the
  same menu as Output). During a test it runs the line on whichever side Studio is
  currently showing. A solo test starts on the client side; the **Client/Server**
  toggle button in the test controls switches to the server's view and back. So in
  Client view, a line typed in the Command Bar runs exactly as if that player's
  device had decided to run it. This was not confirmed in Studio while writing the
  plan; see "Verification status" and the fallback script.
- **`game.Players.LocalPlayer`.** On a client, the player that client belongs to. On
  the server it is `nil`.
- **`os.clock()`.** A number of seconds that only goes up. Subtract two readings to
  get the time between them. Used for the cooldown.
- **A table keyed by player.** Same pattern as `available[coin]` last episode:
  `lastClaim[player]` holds one number per player. Remove the entry in
  `Players.PlayerRemoving`, or the table keeps an entry for everyone who ever joined.
- **Cooldown on the client versus on the server.** A wait in the LocalScript makes
  the button feel right for honest players. It is decoration. Only a check in the
  server Script limits anything.
- Try off camera first: all five command lines against all three server versions, so
  you have seen every number in "Test it on camera" yourself.

## Before you film

- Roblox Studio installed from the official Roblox Creator site, signed in.
- Open the finished place from S4E04 (leaderboard and coins working).
- Build the new instances from `example/SETUP.md`, with `BonusClient` and
  `BonusServer` created but empty.
- Open in a text editor, ready to paste: everything in `example/staged/`, the two
  final scripts, and `example/command_bar_lines.luau`.
- Command Bar visible at the bottom of Studio. Output window open and cleared. Make
  both large enough to read.
- Run the check in "Verification status, Not run, item 1" before anything else. If
  the Command Bar does not act as the client in your Studio, add
  `example/fallback/DishonestClientTest.client.luau` as described in `SETUP.md` and
  use keys G, H, J wherever the plan says command line 3, 4, 2.
- AI assistant open in a separate window, new conversation.
- Decide how you will say it: "a cheater", "someone who changes what their device
  sends". Do not name or describe any outside tools. Everything shown is Studio.
- Optional logic check without Studio, from `example/`:
  `python3 tests/run_tests.py` (expect `ALL TESTS PASSED`).

## Cold open (first 30 seconds)

On screen: a test running, a button that says "Claim bonus", the player list showing
`Coins 0`. You click the button: 5. You type one line in the Command Bar and press
Enter: the player list reads 1000005.

Say: I did not edit the game. I sent the server a message, and it believed me. Then
cut to the fixed version: same line, Enter, the score goes up by 5. Say: this is the
most important idea in Roblox development, and it takes ten lines to get right.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:30 | A test, the Client/Server toggle, the Command Bar, the player list | A Roblox game is several computers. The server holds the real game; your device holds a copy. Changes made on your copy stay on your copy. Your coins on your screen and your coins on the server are two different numbers | Press Test. Paste command line 1 (floor turns red). Toggle to Server: floor is grey. Toggle back. Paste line 2 (player list says 999999). Toggle to Server, open Players > you > leaderstats > Coins in Explorer: still the real number. Stop |
| 2 | 2:30-4:00 | Explorer: ReplicatedStorage, StarterGui | A button is on the client. Coins are on the server. So the client needs a way to ask. That is a RemoteEvent. It sits in ReplicatedStorage because both sides can see that | Show `BonusEvent`, `BonusGui`, `BonusButton` and the two empty scripts. Point out LocalScript versus Script icons |
| 3 | 4:00-5:30 | AI window, then both scripts, then a test | Ask the obvious way and get the obvious answer. Read it: the client sends 5, the server adds what it receives. Click: 5 coins. It works. Most people ship this | Send P1. Paste both answers (or the two staged files). Test: click the button twice, slowly. Stop |
| 4 | 5:30-7:15 | Test in Client view, Command Bar, Output | You are now a player who does not use the button. The server cannot tell the difference: a message is a message. One line: a million. A word instead of a number: the server script throws an error. A negative number takes coins away | Test. Paste command line 3. Show the player list, then toggle to Server and show the same number: this one is real. Paste line 5 and show the red error in Output. Stop |
| 5 | 7:15-9:15 | AI window, server script, test | Ask for "secure" and you often get a bouncer on the door: numbers over 5 are refused. Line 3 now fails. Feels fixed. But nobody limited how often you can ask | Send P2. Paste the answer (or `staged/BonusServer_half_fix`). Test: line 3 pays nothing. Then line 4: 5,000 coins. Stop |
| 6 | 9:15-11:15 | AI window, then the final `BonusServer` in the editor | Stop describing the danger and state the rule: the client sends nothing; the server owns the amount and the clock. Read the result: no amount parameter exists, so it cannot be used. One timestamp per player. The table is cleaned up when a player leaves | Send P3. Paste both final scripts. Walk through `BonusServer` top to bottom |
| 7 | 11:15-12:30 | Test, Command Bar, player list | Same five attacks, now boring. The button's own wait is good manners; the server's check is the law. Show that going round the button gains nothing | Run "Test it on camera" steps 6 to 10 |
| 8 | 12:30-13:00 | The final server script | The one idea. Challenge. Next: spending coins, where the same mistake costs more | Say "The one idea". Show the challenge prompt |

## Prompts

**P1** (deliberately the way a beginner would ask)

> I am making a Roblox game in Roblox Studio with current Luau. Players have a
> leaderstats folder with an IntValue called Coins. There is a RemoteEvent called
> BonusEvent in ReplicatedStorage, and a TextButton called BonusButton inside a
> ScreenGui in StarterGui. I want the button to give the player 5 coins when they
> click it. Write the LocalScript that goes inside the button and the server Script
> for ServerScriptService. Use task.wait if you need to wait, never wait.

What to look for: who chooses the number 5. If the LocalScript calls
`FireServer(5)` (or sends any amount) and the server adds the value it received, you
have the unsafe version and segment 4 will work as written. If the server script
already has its own constant and ignores what the client sends, say so on camera
("this assistant got it right first time; here is the version you will meet in older
tutorials and answers") and paste `staged/BonusClient_sends_amount.client.luau` and
`staged/BonusServer_trusts_client.server.luau`, saying they are staged.

**P2** (deliberately vague about the fix)

> A player could send any number through BonusEvent. Make the server script secure.

What to look for: does the server still read an amount from the message? A typical
answer keeps `amount` and adds checks: it must be a number, it must not be more than
5. That is the half fix; command line 4 still pays 5,000 and a negative number still
takes coins away. If the answer instead ignores the client's number completely, test
it with line 4: unless it also added a server-side cooldown, it still pays 5,000. If
it did both, say so, and show `staged/BonusServer_half_fix.server.luau` as staged.

**P3** (the rule, stated exactly)

> Rewrite both scripts to follow these rules.
> 1. The LocalScript sends no data at all: it calls FireServer with no arguments.
> 2. The server Script decides the amount from its own constant, BONUS_AMOUNT = 5.
>    Its OnServerEvent function takes only the player parameter and ignores anything
>    else that was sent.
> 3. The server allows one paid claim per player every 3 seconds, using os.clock()
>    and a table keyed by the player. A request that arrives too soon is ignored
>    silently. The entry is removed when the player leaves.
> 4. The server must not error if the player has no leaderstats or Coins yet.
> 5. The LocalScript may show "Wait..." on the button for 3 seconds after a click,
>    but say in a comment that this is cosmetic.
> After the code, tell me what happens for each of these messages from a client:
> FireServer(1000000); FireServer("lots"); a loop that calls FireServer(5) 1,000
> times; FireServer(-50).

A good answer must have all of these, whatever the layout:
- no parameter after `player` is used by the server function for anything;
- the amount is a constant in the server Script;
- the cooldown check and the `lastClaim[player] = ...` line are in the server
  Script, with nothing that waits between them;
- one table entry per player, cleared in `PlayerRemoving`;
- the four answers at the end are all "pays 5 once at most".

If it differs: `tick()` or `time()` instead of `os.clock()` works the same way here;
`workspace:GetServerTimeNow()` is also fine. A cooldown done with
`task.wait(3)` and a per-player true/false flag is acceptable. A single
`local lastClaim = 0` for everyone is last episode's catch again: one player's click
blocks all the others.

## Reference solution

Files in `example/`:

- `BonusClient.client.luau`: LocalScript inside `BonusButton`. Sends the request.
- `BonusServer.server.luau`: Script in ServerScriptService. Amount and cooldown.
- `Leaderboard.server.luau`, `CoinService.server.luau`: unchanged from S4E04.
- `command_bar_lines.luau`: the five lines pasted during the test. Not a script.
- `staged/BonusClient_sends_amount.client.luau` and
  `staged/BonusServer_trusts_client.server.luau`: the unsafe pair.
- `staged/BonusServer_half_fix.server.luau`: the half fix.
- `fallback/DishonestClientTest.client.luau`: keys G, H, J in place of the Command
  Bar, if needed.
- `SETUP.md`, `tests/` (`python3 tests/run_tests.py`).

To run it for real: build the place from `SETUP.md`, paste the scripts, press Test.

The unsafe server, all of it:

```lua
bonusEvent.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount -- believes the client
end)
```

The final server:

```lua
local BONUS_AMOUNT = 5
local COOLDOWN_SECONDS = 3

-- lastClaim[player] = the os.clock() time of that player's last PAID claim.
local lastClaim = {}

bonusEvent.OnServerEvent:Connect(function(player)
	local now = os.clock()
	local last = lastClaim[player]
	if last and now - last < COOLDOWN_SECONDS then
		return -- too soon; ignore the request
	end

	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if not coins then
		return
	end

	lastClaim[player] = now
	coins.Value += BONUS_AMOUNT
end)

Players.PlayerRemoving:Connect(function(player)
	lastClaim[player] = nil
end)
```

Lines to point at:

- `function(player)`: compare with `function(player, amount)` above. The safest way
  to not trust a value is to not receive it.
- `BONUS_AMOUNT` is written in a file that exists only on the server. No client has
  a copy to change.
- `if last and now - last < COOLDOWN_SECONDS`: `last` is `nil` the first time, so
  `last and ...` skips the sum. After that it is the seconds since the last paid
  claim.
- `lastClaim[player] = now` is set only when a claim is paid, and immediately before
  the payment. A thousand requests in the same instant: the first sets the time, the
  other 999 fail the check.
- `FindFirstChild` twice instead of `player.leaderstats.Coins`: a request that
  arrives before the leaderboard exists does nothing, where the dotted form would
  put a red error in Output.

In `BonusClient`, point at `bonusEvent:FireServer()` with empty brackets, and at the
comment that the "Wait..." text is for looks.

## The catch

**The mistake:** the server uses a value the client sent as if it were a fact.

It comes in two strengths.

*Full:* `OnServerEvent:Connect(function(player, amount)` followed by adding `amount`.
The assistant mirrors how you described the feature ("the button gives 5 coins"), so
the 5 ends up in the button's script.

*Half:* after you ask for security, the amount still comes from the client but is
checked (`if amount > 5 then return end`), or the cooldown is added to the
LocalScript only. Both look like fixes and both pass a test done by clicking the
button.

**How it looks:** nothing looks wrong. The button works. That is why it ships.

**How to notice by reading:** in the server script, look at the parameter list of
the `OnServerEvent` function. Any name after `player` is data from the client. Follow
each one: if it ends up in arithmetic, in a price, in a position or in a choice of
whom to affect, it is the catch. Then look for the rate limit: if the only wait or
cooldown is in a LocalScript, there is no rate limit.

**How to notice by testing:** stop using the button. In Client view, command line 3
(a huge number), line 4 (a flood) and line 5 (the wrong type). A safe server pays 5
at most for each.

**The fix:** P3 and the reference solution. The client sends an intention ("I
pressed claim"); the server supplies every number.

**If it does not happen on the day:** use the staged files as described under P1 and
P2 and in the table in `SETUP.md`, and say on camera that they are staged versions of
a mistake that is common in older answers and tutorials.

## Test it on camera

Studio could not be run while writing this plan. The coin numbers below are what the
script logic produced when the same command lines were run against the stand-in test
(see "Verification status"). Everything about views, the toggle and what appears on
screen is expected behaviour to confirm in Studio first. Paste one command line at a
time, in Client view. Leave more than 3 seconds between steps 6 to 10.

With the unsafe pair (`staged/..._sends_amount`, `staged/..._trusts_client`):

1. Click "Claim bonus" once. Expect `Coins` 5.
2. Command line 3, `FireServer(1000000)`. Expect `Coins` 1000005, in Client view and
   in Server view.
3. Command line 5, `FireServer("lots")`. Expect no change to `Coins` and one red
   error in Output from the server script containing
   `attempt to perform arithmetic (add) on number and string`.

With the half fix (`staged/BonusServer_half_fix`), from a fresh test:

4. Command line 3. Expect `Coins` 0: refused.
5. Command line 4, the loop of 1,000 requests. Expect `Coins` 5000.

With the final scripts, from a fresh test:

6. Click "Claim bonus". Expect `Coins` 5 and the button to read "Wait..." for 3
   seconds. Click during the wait: still 5.
7. Command line 3. Expect `Coins` 10. A million was asked for; 5 was paid.
8. Command line 4. Expect `Coins` 15. A thousand requests, one payment.
9. Input chosen to break it: command line 5, a string. Expect `Coins` 20 and no red
   error.
10. Input chosen to break it: run command line 3 twice within 3 seconds. Expect one
    payment of 5, not two.
11. Command line 2 (set your own copy to 999999). Expect the player list on your
    screen to read 999999 and the server's value, seen in Server view in Explorer, to
    be unchanged. Then collect one coin from the row: expect your screen to drop back
    to the server's real number plus 1, because the server's change replaces your
    local one.

## The one idea

The client asks; the server decides. Think of a restaurant: you can tell the waiter
what you want, but you do not get to write the bill. A game that lets the client
send the amount has handed the customer the till. So the message from the client
should say what the player wants to do and nothing about what it is worth, and the
server should also decide how often it will listen.

## Viewer challenge and next episode

Challenge: tell the player how long is left when the server refuses. That needs a
message going the other way, server to client. First prompt:

> My BonusServer script ignores a claim that arrives during the 3 second cooldown.
> Add a second RemoteEvent called BonusReply in ReplicatedStorage. When a claim is
> refused, the server should use FireClient to send that player the number of
> seconds left, and the LocalScript should show it on the button. The server must
> still not read any data from the client.

Next episode: a shop. Coins can now be earned fairly; next they get spent, the
server keeps the price list, and you meet a bug where a player pays for something
and loses it the first time they respawn.

## Description, chapters, tags

- **Description:** The client and server model in Roblox, shown with Studio's own
  test tools: a bonus button that can be talked into paying a million coins with one
  line, the "fix" that still leaks, and the version where the server decides the
  amount and the cooldown. Covers LocalScript versus Script, RemoteEvents, and why a
  server must never believe a number sent by a client.
- **Chapters:**
  - `0:00 One line, a million coins`
  - `0:30 Two computers, two copies of the game`
  - `2:30 RemoteEvents: how a client asks`
  - `4:00 The version everyone writes first`
  - `5:30 Breaking it from the client`
  - `7:15 The half fix`
  - `9:15 The rule: client asks, server decides`
  - `11:15 Same attacks, fixed server`
  - `12:30 The one idea`
- **Tags:** roblox studio, luau, remoteevent, client server, roblox scripting,
  game security, coding with AI, game development

## Verification status

- **Run here:**
  - `tools/bin/luau-compile --null` on every `.luau` file in `example/`, including
    `staged/`, `fallback/` and `command_bar_lines.luau`: all compile.
  - `python3 tests/run_tests.py` from `example/`: `ALL TESTS PASSED`, 34 checks in 4
    files. The runner executes the real script files, and the exact lines from
    `command_bar_lines.luau`, with the plain Luau interpreter against
    `tests/roblox_mock.luau`, a hand-written stand-in for the Roblox objects and
    events used, with a fake clock.
  - Seen there with the final scripts: a click pays 5 and the button reads "Wait...";
    a click during the wait pays nothing; a request sent round the button at 2.9
    seconds is refused by the server and one at 3.0 is paid; line 3 pays 5; line 4
    pays 5 in total; line 5 pays 5 with no error; `FireServer(-50)` pays 5; a second
    player is not blocked by the first player's cooldown.
  - Seen there with the unsafe pair: click pays 5; line 3 makes 1000005; line 4 adds
    5,000; a negative number removes coins; line 5 raises
    `attempt to perform arithmetic (add) on number and string` (this text comes from
    the Luau interpreter itself, so Studio should show the same words, with the
    script name and line number in front).
  - Seen there with the half fix: line 3 and line 5 refused; line 4 pays 5,000; a
    negative number removes coins.
  - The fallback script's G and H keys against the final server: 5 each.
- **Not run:** Roblox Studio is not available where this plan was written. Nothing
  here has been played in Studio, and the stand-in has one world, so it cannot show
  the client/server split at all: segment 1 and test step 11 are unverified. Confirm
  before filming, in this order:
  1. In a solo test, in Client view, command line 1 turns the baseplate red on
     screen, and after toggling to Server view the baseplate is its normal colour.
     This proves the Command Bar ran on the client. If the floor is red in both
     views, the line ran on the server: use the fallback script for the whole
     episode.
  2. In Client view, `game.Players.LocalPlayer` is not `nil` in the Command Bar
     (line 2 runs without a red error) and the player list shows 999999 while Server
     view shows the real value.
  3. Test step 11's second half: after a real coin pick-up, the client's display
     returns to the server's number. If it does not, cut that sentence.
  4. A LocalScript placed inside a TextButton in StarterGui runs, the button's
     `Activated` event fires on a mouse click, and the text changes to "Wait...".
  5. Unsafe pair: steps 1 to 3 give 5, 1000005, and a red server error with the
     quoted words.
  6. Half fix: step 5 gives exactly 5000. If Roblox drops or delays some of 1,000
     requests sent in one burst, the number may be lower or arrive over a moment;
     say "thousands" rather than a figure if so.
  7. Final scripts: steps 6 to 10 give 5, 10, 15, 20, and one payment for a double
     send.
  8. Optional: a "Server & Clients" test with 2 players, to see that one player's
     cooldown does not block the other.
  9. The names you say for Studio's controls (Test, Stop, the Client/Server toggle,
     Command Bar, Output) match the Studio version you record with.
- **Depends on the AI's answer:** segments 3, 5 and 6. P1 may give a safe answer
  straight away and P2 may give a complete fix; the notes under each prompt say how
  to carry on with the staged files. P3 is specific enough that any correct answer
  will pass steps 6 to 10.
