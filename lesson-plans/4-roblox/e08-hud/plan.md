# S4E08: A HUD: showing coins on screen

## At a glance

- **Promise:** after this the viewer can put a live counter on the player's screen that
  follows a number the server owns, fits a phone as well as a monitor, and reacts when
  the number goes up.
- **You build:** a `CoinHud` ScreenGui with one TextLabel and one LocalScript that
  listens to the player's Coins value and bounces the label when it rises.
- **Runtime target:** 10-12 minutes.
- **Viewer needs:** Roblox Studio; S4E04 (leaderstats and coins) and S4E05 (client and
  server). Works with or without the saving from S4E07.
- **Working titles:**
  - Make a coin counter HUD in Roblox that fits every screen
  - Roblox GUI: why your label never updates (and the fix)
  - Scale vs offset, LocalScripts, and a HUD that pops
- **Thumbnail idea:** a phone outline with a neat "Coins: 12" pill at the top, next to a
  second phone where the pill is cut off by the edge. Words: "FITS EVERY SCREEN".

## Why this is worth an episode

A HUD is the cleanest example of the split every online game has: the server owns the
truth, the screen only shows it. The skill underneath is "display follows data": the
interface never keeps its own copy of the number and never changes it, it listens and
redraws. The same idea runs every scoreboard, health bar and inventory, in Roblox or
anywhere else.

## New to you?

- **ScreenGui, StarterGui, PlayerGui.** A ScreenGui is a container for 2D interface
  objects. You build it inside **StarterGui**, but that is only a template. When a
  player's character spawns, Roblox copies everything in StarterGui into that player's
  own **PlayerGui** (Players > the player > PlayerGui). The copy is what is on their
  screen. Changing the template later changes nothing on anyone's screen. This is the
  whole reason for this episode's catch.
- **ResetOnSpawn.** A ScreenGui property. True (the default) means the copy is deleted
  and made again each time the character respawns, and its scripts restart. False means
  it is copied once and kept. A HUD has nothing to reset, so we set it to false.
- **LocalScript.** A script that runs on the player's device, not the server. It only
  runs in certain places, and a ScreenGui (once copied to PlayerGui) is one of them.
  `Players.LocalPlayer` is "the player whose device this is"; it exists only in
  LocalScripts.
- **What the client can see.** The server's `leaderstats` folder and its `Coins`
  IntValue replicate to every client, so a LocalScript can read `coins.Value`. If a
  LocalScript writes to it, the change exists only on that device. The server never
  hears about it and will overwrite it the next time the real value changes.
- **`WaitForChild`.** The LocalScript can start before the server has made
  `leaderstats`. `player:WaitForChild("leaderstats")` pauses until it exists.
- **Listening for a change.** `coins:GetPropertyChangedSignal("Value")` is an event that
  fires each time that one property changes; the handler gets no arguments, so you read
  `coins.Value` inside it. `coins.Changed` also works on value objects such as IntValue
  and passes the new value. Either is fine. A loop that re-reads the value every frame
  is not needed.
- **UDim2: scale and offset.** Every GUI size and position has two parts per axis:
  `{scale, offset}`. Scale is a fraction of the parent (0.5 is half the screen). Offset
  is pixels. `{0, 400}` is always 400 pixels, which is a fifth of a wide monitor and
  half of a phone. `{0.22, 0}` is 22% on both. In Lua: `UDim2.fromScale(0.22, 0.08)` or
  `UDim2.new(0.22, 0, 0.08, 0)`.
- **AnchorPoint.** Which point of the object its Position refers to, as fractions:
  `0, 0` is the top left corner, `0.5, 0` is the top middle. With AnchorPoint `0.5, 0`
  and Position `{0.5, 0}, {0.03, 0}` the label is centred near the top on any screen.
- **Constraints.** Small objects you put inside a GUI object. UISizeConstraint sets a
  minimum and maximum size in pixels, so "22% wide" never gets unreadably small on a
  phone or huge on a TV. UITextSizeConstraint does the same for text when TextScaled is
  on. UICorner rounds the corners.
- **Device emulator.** Studio can show the viewport at phone and tablet sizes without a
  phone. Look for the device icon on the Test tab or at the top of the viewport.
- **TweenService.** Animates properties over time. `TweenService:Create(object,
  TweenInfo.new(seconds, easingStyle, easingDirection), { Property = target })` gives a
  tween; `:Play()` runs it. `:Cancel()` stops it where it is.
- **UIScale.** An object that multiplies the size of its parent GUI object. Setting its
  `Scale` to 1.25 makes the label 25% bigger without touching Size or Position, so it is
  the simple way to do a bounce.
- **Try off camera first:** build the GUI by hand once from `example/SETUP.md`, then
  spend two minutes in the device emulator switching devices.

## Before you film

- [ ] Roblox Studio installed from the official Roblox Creator site and logged in.
- [ ] A place with the coin pad and the server leaderboard working: either your place
      from S4E07, or a new baseplate with `Leaderstats.luau` and `CoinPad.luau` from
      `example/` set up as `example/SETUP.md` says. No HUD yet: the episode builds it.
- [ ] A second copy of the place (or a saved file) with the finished HUD, for the cold
      open.
- [ ] Explorer, Properties and Output visible. Properties wide enough that the Size and
      Position fields are readable on video.
- [ ] Script editor font size 18 or more.
- [ ] Found the device emulator and picked one phone preset to use every time.
- [ ] `example/CoinHud.luau` and both files in `example/staged/` open in a text editor
      off screen.
- [ ] Done every item under "Not run" in Verification status.
- [ ] Logic check, from the repository root (optional, needs the `luau` program):
      `python lesson-plans/4-roblox/e08-hud/example/tests/run_mock_tests.py`
      Expected last line: `18 passed, 0 failed`.

## Cold open (first 30 seconds)

On screen: the finished game in a test. You run over the pad three times; the label at
the top goes 1, 2, 3 with a bounce each time. Switch the emulator to a phone: the label
is still centred and readable. Then two seconds of the broken version: the leaderboard
climbs, the label sits at `Coins: 0`.

Point to make: "This label follows a number that lives on the server, on any screen
size. The first version an AI gave me never moved off zero, and the reason is the most
useful thing to know about Roblox interfaces."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | Explorer: StarterGui. Insert ScreenGui, TextLabel | Interfaces are built in StarterGui. Name things, because scripts find them by name | Insert `CoinHud` and `CoinLabel`. Set Text to `Coins: ...`. Give it a deliberately naive layout: Size `{0, 400}, {0, 80}`, Position `{0, 1400}, {0, 20}` (top right on your monitor) |
| 2 | 1:45-3:45 | Device emulator, then Properties | On a phone the label is off the screen: offsets are pixels. Scale is a fraction of the screen. AnchorPoint decides what Position points at. Constraints stop it getting too small or too big | Switch to the phone preset: label gone. Change to the SETUP.md values: AnchorPoint `0.5, 0`, Position `{0.5, 0}, {0.03, 0}`, Size `{0.22, 0}, {0.08, 0}`, TextScaled on. Add UISizeConstraint, UITextSizeConstraint, UICorner. Flip between phone and desktop |
| 3 | 3:45-5:30 | AI chat, then Studio test | Ask for the script. Read where it runs and what it writes to before pasting. Run it: leaderboard moves, label does not | Send P1. Paste the answer. Test, step on the pad. If the label does update, use the staged file and say so |
| 4 | 5:30-7:00 | Explorer during the test: Players > you > PlayerGui > CoinHud | What you see is a copy in PlayerGui. The server script changed the template in StarterGui. One template for everyone could never show each player their own number anyway | During the test, open PlayerGui and StarterGui side by side and click each CoinLabel: different Text. Stop |
| 5 | 7:00-8:45 | AI chat, then script editor: `CoinHudScript` | A LocalScript inside the gui: find my player, wait for the value, show it once, then listen. It only reads. No loop | Send P2. Paste. Walk through the lines listed under Reference solution. Test: label follows the pad |
| 6 | 8:45-9:45 | Script editor, then test | Feedback when you earn: a UIScale and one tween. Why Cancel before Play | Send P3 (or paste the reference). Test: bounce on each coin |
| 7 | 9:45-11:00 | Test with two players; then the Properties window on the client | Each player sees their own number. Then try to cheat: change Coins on the client. The HUD believes it; the server does not | Do "Test it on camera" steps 3-6 |
| 8 | 11:00-11:30 | You, or the finished HUD | The one idea. Challenge. Next episode | Say the one idea. Tease the round game |

## Prompts

**P1** (the simple ask, on purpose)

> In my Roblox game each player has leaderstats with an IntValue called Coins, created
> and changed by a server Script. In StarterGui I have a ScreenGui named CoinHud with a
> TextLabel named CoinLabel. Write a script that makes CoinLabel show the player's coins
> and keeps it up to date.

What a good answer contains: a **LocalScript** placed inside `CoinHud` (or elsewhere on
the client) that uses `Players.LocalPlayer`, waits for `leaderstats` and `Coins`, sets
the text once, and connects to `Changed` or `GetPropertyChangedSignal("Value")`.

Read it on camera with these four questions. Any good answer passes all four:

1. Is it a LocalScript, and does it say where to put it?
2. Does it reach the label through `script.Parent` or `PlayerGui`, never through
   `game.StarterGui` or `game:GetService("StarterGui")`?
3. Does it wait for an event, with no `while true do` loop?
4. Does it only read `Coins.Value`, never assign to it?

If the answer passes all four, say so, show it working, and use
`example/staged/CoinHudServer_ai_version.luau` for segments 3 and 4 (say it is staged).
If it fails question 3 only (a polling loop), that is the second form of the catch: it
will appear to work; go to "The catch" for how to show it.

**P2** (the spec)

> Rewrite it as a LocalScript that goes inside the CoinHud ScreenGui. Rules: get the
> player with Players.LocalPlayer; get the label with script.Parent:WaitForChild; wait
> for leaderstats and Coins with WaitForChild; set the text once at the start; after
> that update only when the value changes, using GetPropertyChangedSignal("Value") or
> Changed, with no loop. The script must never change Coins, only read it. Also explain
> in two sentences why a server Script writing to StarterGui does not change what a
> player sees.

What a good answer contains: the four questions above, all yes, and an explanation that
mentions the copy in PlayerGui. Compare with `example/CoinHud.luau`. Fine differences:
`.Changed` with the new value as a parameter; `player.PlayerGui:WaitForChild("CoinHud")`
when the script is placed in StarterPlayerScripts; different text format. Not fine: any
`RemoteEvent` added for this (not needed, the value already replicates), any loop, any
`Coins.Value =`.

**P3** (the bounce)

> Add a small effect: when Coins goes up, the label should jump to 1.25 times its size
> and ease back to normal in a quarter of a second. Use a UIScale inside the label and
> TweenService, create the UIScale from the script, and make sure that several coins in
> quick succession restart the effect cleanly. No effect when the number goes down or
> when the script first shows the starting value.

What a good answer contains: `Instance.new("UIScale")` parented to the label, one
`TweenService:Create` on its `Scale`, a remembered previous value to compare with, and
a `Cancel` (or a fresh tween) before each play. If the AI tweens the label's `Size`
instead, it can work, but it fights the UISizeConstraint and shifts the layout; ask for
the UIScale version or paste the reference.

## Reference solution

Files in `example/` (the instance list and every property is in `example/SETUP.md`):

- `CoinHud.luau`: LocalScript inside StarterGui > CoinHud. The HUD logic.
- `Leaderstats.luau`, `CoinPad.luau`: minimal server side so the example stands alone.
- `staged/CoinHudServer_ai_version.luau`: the catch, a server Script writing to StarterGui.
- `staged/CoinHud_polling_ai_version.luau`: the polling loop.
- `tests/`: logic tests against a mock of Roblox. Run from the repository root:
  `python lesson-plans/4-roblox/e08-hud/example/tests/run_mock_tests.py`

There is nothing to run from the command line to see it. Build the instances in Studio
from SETUP.md, paste the scripts, press Test.

Finding things. Point at `LocalPlayer` (this device's player), `script.Parent` (the copy
of the gui this script is inside, which is the one on screen) and the two waits.

```lua
local player = Players.LocalPlayer
local gui = script.Parent
local label = gui:WaitForChild("CoinLabel")

-- The server makes these a moment after you join, so wait for them.
local leaderstats = player:WaitForChild("leaderstats")
local coins = leaderstats:WaitForChild("Coins")
```

The bounce. Point at `Cancel` then set then `Play`: without the cancel, a tween that is
still running would carry on from where it was and the second coin would not bounce.

```lua
local pop = Instance.new("UIScale")
pop.Name = "Pop"
pop.Parent = label

local POP_SCALE = 1.25
local settle = TweenService:Create(
	pop,
	TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
	{ Scale = 1 }
)

local function playPop()
	settle:Cancel() -- in case the last pop is still shrinking
	pop.Scale = POP_SCALE
	settle:Play()
end
```

Show once, then listen. Point out that between coins this script does nothing at all,
and that there is no line anywhere that assigns to `coins.Value`.

```lua
local lastAmount = coins.Value
show(lastAmount) -- once now, for the number we joined with

coins:GetPropertyChangedSignal("Value"):Connect(function()
	local amount = coins.Value
	show(amount)
	if amount > lastAmount then
		playPop()
	end
	lastAmount = amount
end)
```

## The catch

The AI writes a **server Script** that sets `game.StarterGui.CoinHud.CoinLabel.Text`.

How it looks when it happens: the script runs with no errors. You step on the pad, the
leaderboard goes up, and the label stays on its starting text. If the ScreenGui has
ResetOnSpawn on, the label changes only after you respawn, and in a two-player test a
respawning player can get the other player's number, because there is one template.

How to notice by reading: questions 1 and 2 under P1. A Script (not LocalScript) in
ServerScriptService, `Players.PlayerAdded`, and the word `StarterGui` in the path to the
label. Any one of those in a HUD script is the warning.

How to notice by testing: during a test, in the Explorer open Players > your player >
PlayerGui > CoinHud > CoinLabel and look at its Text in Properties. Then click
StarterGui > CoinHud > CoinLabel. With the staged script, after three coins the template
says `Coins: 3` and the copy on your screen still says what it said at the start.

The fix: P2. The label is updated by a LocalScript living inside the copy.

Two more forms of the same mistake, shorter to show:

- **Polling.** A LocalScript with `while true do label.Text = ...; task.wait() end`. It
  looks correct on screen, which is why it survives. Notice it by reading (question 3).
  It runs about 60 times a second for the whole session whether or not anything changed,
  and it gives you nowhere to put "the number just went up" for the bounce. Fix: connect
  to the change signal.
- **Writing the value on the client.** For example a LocalScript that does
  `coins.Value += 1` when you click something, "so the label updates instantly". The
  label and even your own leaderboard row show the new number; no other player and no
  server script ever sees it, and it is not saved. Step 6 of the test shows exactly this
  by hand. Fix: the client asks, the server changes the value (S4E05), the HUD follows.

If it does not happen on the day: disable `CoinHudScript` (untick Enabled in its
Properties, or delete it for now) and add `example/staged/CoinHudServer_ai_version.luau`
as a Script named `CoinHudServer` in ServerScriptService. Say on camera: "The AI gave me
a LocalScript today, which is right. This is the other answer you will often get, so you
recognise it." For the polling form, `example/staged/CoinHud_polling_ai_version.luau`
replaces `CoinHudScript`. Remove the staged scripts afterwards. In the logic tests the
staged server version left the on-screen copy unchanged while the template read
`Coins: 3`, and the polling version woke up about 600 times in ten quiet seconds where
the reference woke up zero times.

## Test it on camera

Use the finished example. Results marked "mock" were seen in the logic tests; everything
visual needs Studio (see Verification status).

1. Press Test. Expected: a dark rounded label at the top middle reading `Coins: 0`
   (mock: text `Coins: 0`). With the S4E07 save script, it shows your saved number.
2. Walk on and off the pad three times, a second apart. Expected: `Coins: 1`, `2`, `3`,
   one bounce each time, and the leaderboard agrees (mock: text follows, one tween play
   per increase, scale back at 1).
3. Switch the emulator to your phone preset, then back. Expected: label still top
   middle, text readable, not touching the leaderboard or the top bar buttons.
4. Stop. Start a Server & Clients test with 2 players. Move only Player1 onto the pad.
   Expected: Player1's window counts up; Player2's window stays at `Coins: 0`.
5. In Player2's window, reset the character (menu > Reset Character). Expected: the
   label is still there afterwards and still shows 0, because ResetOnSpawn is off.
6. The input chosen to break it. Stop, then start a solo Test and earn 2 coins. In the
   Explorer (which shows the client during a solo test) select Players > you >
   leaderstats > Coins and type 999 into Value. Expected: the label bounces to
   `Coins: 999`. Now switch the Client/Server toggle to Server and look at the same
   value: 2. Switch back and step on the pad. Expected: the label drops to `Coins: 3`
   with no bounce, because the server's real value replaced the fake one. Say: the HUD
   shows whatever this device believes; only the server's number is real, which is why
   the HUD script never writes to it.
7. Optional, 20 seconds: swap in the polling version and repeat step 2. Expected: it
   looks the same minus the bounce. Point at the loop and say why you still would not
   keep it.

## The one idea

The screen is a window, not the vault. The server keeps the number; the HUD looks at it
and redraws when it changes. A scoreboard operator at a match does not decide the score:
they watch the referee and flip the cards. Write every interface so that it could be
deleted and the game would still be correct.

## Viewer challenge and next episode

Challenge: make the number count up instead of jumping, and add separators for big
numbers. First prompt:

> In my CoinHud LocalScript, when Coins changes, make the displayed number count from
> the old value to the new one over 0.4 seconds instead of jumping, and format it with
> commas (1,250). Keep it event-driven: no loop running when nothing is changing. If the
> value changes again while it is counting, continue from the number currently shown.

Next episode: a round-based mini-game with a lobby, a countdown and a winner, which
will put a timer on this same HUD.

## Description, chapters, tags

- **Description:** Build a coin counter HUD in Roblox Studio that follows the server's
  value, fits phones as well as monitors, and bounces when you earn. Along the way: why
  a label updated from a server script never changes, scale versus offset, and why the
  interface should only ever read the number.
- **Chapters:**
  - `0:00 A counter that follows the server`
  - `0:30 ScreenGui and TextLabel`
  - `1:45 Scale vs offset: making it fit a phone`
  - `3:45 Asking the AI, and the label that never updates`
  - `5:30 StarterGui is a template, PlayerGui is the copy`
  - `7:00 The LocalScript that listens`
  - `8:45 A bounce with UIScale and a tween`
  - `9:45 Two players, and trying to cheat the HUD`
  - `11:00 The one idea`
- **Tags:** roblox studio, roblox gui, screengui, localscript, udim2 scale offset,
  tweenservice, luau, coding with ai

## Verification status

- **Run here:**
  - Syntax: `tools/bin/luau-compile --null <file>` on all five example scripts
    (`CoinHud.luau`, `Leaderstats.luau`, `CoinPad.luau`,
    `staged/CoinHudServer_ai_version.luau`, `staged/CoinHud_polling_ai_version.luau`)
    and the two test files. All compiled with no errors. No `wait()`, `spawn()` or
    `delay()` anywhere.
  - Logic, outside Roblox: `python lesson-plans/4-roblox/e08-hud/example/tests/run_mock_tests.py`
    ran the real script files in the standalone Luau runtime against
    `tests/mock_roblox.luau`. Result: `18 passed, 0 failed`. Covered for the reference:
    text `Coins: 0` at start; text follows 1, 2, 0, 1234; the tween plays once per
    increase and not on a decrease; the scale ends at 1; the script waits without error
    when `leaderstats` arrives late; and it does not wake up at all during ten seconds
    with no change. Covered for the staged versions: the server Script changes the
    StarterGui template and leaves the PlayerGui copy untouched, and a fresh copy made
    for a second player carries the first player's number; the polling script follows
    the value and wakes up about 600 times in ten seconds.
  - The mock is our model of Roblox: signals, value objects, a tween that jumps to its
    goal, and "a copy in PlayerGui is a separate object from the template". The copying
    itself is done by the test, as an assumption about what Roblox does.
- **Not run:** Roblox Studio is not available where this plan was written. Nothing here
  has been run in Studio and nothing visual has been seen: not the label, its size on
  any device, or the bounce. Confirm all of the following in Studio before filming:
  1. Build the GUI from SETUP.md. The label is at the top middle, text fits, corners
     are rounded. Adjust colours and the 0.22 by 0.08 size to taste, then update
     SETUP.md.
  2. On your phone preset and one tablet preset: label on screen, readable, not under
     the top bar buttons and not overlapping the leaderboard. If it overlaps, lower
     Position Y scale or narrow the label.
  3. The naive layout in segments 1-2 (`{0, 1400}` position) is visible on your monitor
     and off screen on the phone preset. Pick an offset that suits your resolution.
  4. Test steps 1-2: `Coins: 0`, then 1, 2, 3 with a visible bounce each time, and a
     second coin taken while the first bounce is still settling bounces again.
  5. Test steps 4-5 in Server & Clients with 2 players: separate numbers per window; the
     label survives Reset Character. Confirm the reset menu wording.
  6. Test step 6: that Properties lets you edit Coins in the client view of a solo
     test, that the label follows it, that the Server view still shows the real value,
     and that the next real coin replaces the fake number. If Studio does not allow the
     edit, run `game.Players.LocalPlayer.leaderstats.Coins.Value = 999` from a temporary
     LocalScript in StarterGui instead and say so.
  7. The staged server version: label does not change while the leaderboard does; the
     two CoinLabel objects (StarterGui and PlayerGui) show different Text during the
     test. Also try it once with ResetOnSpawn on, so you know what viewers who left the
     default will see after a respawn.
  8. Where the device emulator and the Client/Server toggle are in your Studio version.
  9. With the S4E07 `CoinData` script and its failure switch on, the leaderboard arrives
     about three seconds late: confirm the label shows `Coins: ...` until then and no
     "Infinite yield possible" warning appears (it would need more than a few seconds).
- **Depends on the AI's answer:** segments 3 to 6. P1 may return a correct LocalScript
  (use the staged file for the catch and say so), the server Script, or the polling
  loop. P2 and P3 will differ from the reference in names and structure; judge them with
  the four questions and the P3 notes, and expect text formats other than `Coins: N`.
