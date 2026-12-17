# S4E02: Events: things that happen when you touch them

## At a glance

- **Promise:** After this you can make any part in a Roblox game react when a player touches it, and you know the one check that stops such scripts from breaking.
- **You build:** A speed pad that doubles your walking speed, and a wall you can turn into a ghost (walk-through) and back by stepping on two buttons.
- **Runtime target:** 12 minutes.
- **Viewer needs:** Roblox Studio and S4E01 (the three windows, where scripts go, properties, variables). Any AI assistant.
- **Working titles:**
  - Roblox events explained: speed pad and ghost wall
  - Make parts react to players in Roblox Studio (Touched event)
  - The one check every Roblox touch script needs
- **Thumbnail idea:** A character mid-stride halfway through a see-through wall, a yellow pad behind them. Words: "ON TOUCH".

## Why this is worth an episode

Almost everything in a game is "when this happens, do that". Events and functions are how you write that sentence in code, and Touched is the friendliest event to learn them on because you can trigger it with your feet. The catch teaches a habit that carries to any language: code that only works for the input you had in mind will meet other input.

## New to you?

Most of this you have taught. The points to have straight before explaining them to adults:

- A **function** is a named block of instructions. Writing it does nothing; it runs when it is **called** with brackets, `goGhost()`. A function can take inputs (`hit`) and can hand an answer back with `return`.
- An **event** is something Roblox announces: "this part was touched", "a player joined". You do not check for it over and over. You hand Roblox a function once with `:Connect(...)`, and Roblox calls your function every time the event happens. A function used this way is often called a **callback** or a handler.
- `pad.Touched:Connect(onTouch)` has **no brackets** after `onTouch`. You are handing the function over, not calling it. `Connect(onTouch())` calls it at once with nothing for `hit` and errors.
- **`hit`** is the single part that touched: `LeftFoot`, a ball, a hat's handle. It is never "the player". `hit.Parent` is whatever that part belongs to. For a foot that is the character model; for a loose ball that is Workspace; for a hat that is the Accessory.
- A **Humanoid** is the object inside every character that holds health, walking speed and jump settings. Looking for one is the standard test for "is this a character?". Default `WalkSpeed` is 16.
- `FindFirstChildOfClass("Humanoid")` returns the Humanoid, or **`nil`** (nothing) if there is none. It never errors. `character.Humanoid`, with a dot, errors when there is none. `FindFirstChild("Humanoid")` (search by name) is also common in AI answers and is fine.
- `character and character:FindFirstChildOfClass("Humanoid")` reads: "if there is a character, look inside it; otherwise the answer is nothing". The guard matters because a part that was destroyed in the same instant has no parent.
- **Touched fires a lot.** One step onto a pad is several body parts, and each fires again as you move. With current default avatars (R15) the names are things like `LeftFoot` and `RightLowerLeg`; older R6 avatars say `Left Leg`. In this episode that is harmless, because setting speed to 32 twenty times is the same as setting it once. Next episode it is not harmless, and that is the cliffhanger.
- Two **anchored** parts never fire Touched on each other. A pad resting on the baseplate is quiet only because both are anchored. Forget to anchor the pad and the baseplate starts "touching" it.
- **CanCollide** off means things pass through. Touched still fires for a part with CanCollide off (that is controlled by a separate property, CanTouch).
- The speed change is made by a server Script, so it sticks. The server deciding things is the theme of episode 5; do not open that here.
- Try off camera: the `TouchLogger` experiment, and count how many lines one step prints with your avatar.

## Before you film

- New place from the **Baseplate** template. Build the five parts in `example/SETUP.md`. Add no scripts yet.
- Check `TestBall` is **not** anchored and is directly above `SpeedPad`. Press Play once and watch it land on the pad, not beside it.
- Open Explorer, Properties and Output. Clear Output before each take (right-click in it).
- Script editor font about 18 to 20 point.
- AI assistant in a second window, fresh conversation.
- `example/` open for pasting the reference or the staged catch.
- Do the "Confirm in Studio before filming" list in "Verification status". None of this was run in Studio by the writer.
- Optional, off camera, if the repository's Luau tools are installed: `python example/tests/run_tests.py`.

## Cold open (first 30 seconds)

On screen: your character walks at normal speed onto a grey pad; the pad flashes yellow and the character shoots off at double speed. Cut: the character walks into a wall and bounces off, steps on a green button, the wall fades, and the character walks straight through it.

Say: the game just reacted to me twice. Both are the same three-line pattern, and once you have it you can make anything in Roblox respond to a player.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | Explorer with the five parts; the viewport. | Last time the script ran on its own schedule. Today it waits for something to happen. That "something" is an event. | Click through the five parts. Show `TestBall` is not anchored and everything else is. |
| 2 | 1:30-3:30 | `TouchLogger` in the editor; Output filling up. | A function is a named block; nothing runs until it is called. `Connect` hands it to Roblox. `hit` is one part, not the player. Look how many lines one step makes. Look at the ball's parent. | Add a Script inside `SpeedPad`, name it `TouchLogger`, type `TouchLogger.luau` by hand. Play. Let the ball land, then walk on and off the pad once. Stop. Scroll Output. Delete `TouchLogger`. |
| 3 | 3:30-5:15 | AI assistant, then `PadScript` in the editor. | Tell the AI where the script is (lesson from episode 1). Read the answer: what does it do with `hit`? | Add a Script inside `SpeedPad` named `PadScript`. Send P1. Paste the answer. Play, walk onto the pad. |
| 4 | 5:15-7:15 | Output with a red error; the character running fast anyway. | The catch: it works when you test it with your feet and breaks for everything else. The game did not stop, so without Output you would never know. The fix is to ask "is this a character?" first. | If the AI's answer had no check, the ball's landing already put a red line in Output: scroll to it. Otherwise paste `catch_no_humanoid_check.luau` and say it is staged. Send P2, paste the fix, Play: ball lands, no error. |
| 5 | 7:15-9:45 | AI assistant, then `WallScript` in ServerScriptService. | Two functions that do something (`goGhost`, `goSolid`), one that answers a question (`findHumanoid`). One script, two buttons, two `Connect` lines. Order matters: a function must be written above the line that uses it. | Add a Script named `WallScript` to ServerScriptService. Send P3. Paste the answer (or `WallScript.luau`). Walk the code top to bottom. |
| 6 | 9:45-11:15 | Play test, Output visible. | Prove it, then try to break it. | Do "Test it on camera" steps 1 to 8. |
| 7 | 11:15-12:00 | Output scrolled to the repeated `Wall is a ghost` lines. | The one idea. Then the cliffhanger: count those lines. Harmless today. Next time each one costs health. | Say "The one idea". Show the challenge prompt. |

## Prompts

**P1** (speed pad)

> I am learning Roblox Studio and Luau. In Workspace I have an anchored Part named SpeedPad. Inside it I have a plain Script (not a LocalScript) named PadScript. Write the code for that script: when a player's character touches the pad, set their walking speed to 32, turn the pad yellow, and print a message to Output. Keep it simple, with a short comment on each line.

A good answer: `local pad = script.Parent` (correct here, because the script is inside the pad), a function taking `hit`, a look for the Humanoid with `FindFirstChildOfClass("Humanoid")` or `FindFirstChild("Humanoid")` on `hit.Parent`, an `if humanoid then`, `humanoid.WalkSpeed = 32`, and `pad.Touched:Connect(...)`.

If it is different: many answers pass an unnamed function straight into `Connect(function(hit) ... end)`. That is the same thing; say so in one sentence. Some answers add a timer that puts the speed back after a few seconds, or a debounce variable. Both are reasonable; say you are keeping the first version minimal and that debounce is next episode, and ask for "the simplest version, no timer, no debounce". If the answer has **no** Humanoid check, do not fix it: that is the catch, live.

**P2** (the fix: paste the error)

> It works when I walk on the pad, but I also have a loose ball that falls onto the pad, and then Output shows this error: [paste the red line from Output here]. Why does that happen, and what is the smallest change that makes the script ignore anything that is not a player's character? Please also make it safe if the touching part has no parent.

A good answer: explains that `hit.Parent` is Workspace for the ball, so there is no Humanoid there; replaces the direct `hit.Parent.Humanoid` with a search that can come back empty and an `if`; guards against a missing parent (an `and`, or an early `return`).

If it is different: any shape is fine as long as these are true: a ball landing on the pad causes no error, a hat touching the pad causes no error, and a foot still triggers the boost. If it suggests checking `Players:GetPlayerFromCharacter(hit.Parent)`, that is also correct (it is used in episode 3); keep it if it works.

**P3** (ghost wall)

> New script, same place. In Workspace I have three anchored Parts: GhostWall, GhostButton and SolidButton. I have a plain Script named WallScript in ServerScriptService. When a player's character touches GhostButton, the wall should become 70 percent transparent and stop blocking players. When a player's character touches SolidButton, the wall should go back to fully visible and solid. Please write it with three small named functions: goGhost, goSolid, and a helper that returns the Humanoid of whatever touched, or nil. Print a line each time the wall changes. No timers and no debounce.

A good answer: reaches the three parts through `workspace.` paths (not `script.Parent`), sets `Transparency` and `CanCollide` in the two functions, and has two `Connect` lines, one per button.

If it is different: function names may differ. What must be true: the wall functions are defined above the lines that use them; touching the wall itself does nothing; a loose part on a button does nothing. If the answer uses `script.Parent` for the wall, that is episode 1's catch again: point at it and fix the path.

## Reference solution

Files in `example/`:

- `SETUP.md`: the five parts, their sizes and properties, and where each script goes.
- `TouchLogger.luau`: the segment 2 experiment. Deleted before the real build.
- `PadScript.luau`: the speed pad. Goes inside `SpeedPad`.
- `WallScript.luau`: the ghost wall. Goes in ServerScriptService.
- `catch_no_humanoid_check.luau`: the staged mistake.
- `tests/`: a writer's check against a stand-in for Roblox. Command: `python example/tests/run_tests.py`.

To run the example for real: build the parts from `SETUP.md`, paste `PadScript.luau` into a Script inside `SpeedPad` and `WallScript.luau` into a Script in ServerScriptService, press Play.

The speed pad:

```lua
local pad = script.Parent
local boostSpeed = 32 -- normal walking speed is 16

local function onTouch(hit)
	-- A foot's parent is the whole character. A loose ball's parent is Workspace.
	local character = hit.Parent

	-- Characters have a Humanoid inside them. Balls, hats and baseplates do not.
	-- "character and ..." means: only look if there is a character to look in.
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if humanoid then
		humanoid.WalkSpeed = boostSpeed
		pad.Color = Color3.fromRGB(255, 255, 0)
		print("Zoom! " .. character.Name .. " touched the pad with " .. hit.Name)
	end
end

pad.Touched:Connect(onTouch)
```

Lines to point at:

- `local pad = script.Parent`: right this time, because the script is inside the pad. Same line that was wrong in episode 1; what changed is where the script sits.
- `local function onTouch(hit)`: Roblox fills in `hit` each time it calls the function.
- `local humanoid = ...`: the question "is this a character?". The answer is a Humanoid or nothing.
- `if humanoid then`: only the three lines inside run, and only for characters.
- Two `end`s: one closes the `if`, one closes the function.
- `pad.Touched:Connect(onTouch)`: the last line, and the one that makes anything happen. No brackets after `onTouch`.

The ghost wall, the part worth showing:

```lua
-- A function that gives an answer back: the Humanoid of whoever touched, or nil.
local function findHumanoid(hit)
	local character = hit.Parent
	return character and character:FindFirstChildOfClass("Humanoid")
end

local function goGhost()
	wall.Transparency = 0.7
	wall.CanCollide = false -- players and parts pass through
	print("Wall is a ghost")
end

local function onGhostButtonTouched(hit)
	if findHumanoid(hit) then
		goGhost()
	end
end

ghostButton.Touched:Connect(onGhostButtonTouched)
```

Point at: `return` (a function can answer a question), the same check now written once and used by both buttons, and `goGhost()` with brackets (here you do want to call it).

## The catch

**The script assumes that whatever touched the pad is a player.** The short version an AI (or a rushed person) writes is:

```lua
local function onTouch(hit)
	hit.Parent.Humanoid.WalkSpeed = 32
end
```

How it looks: it works. You walk on the pad and you get fast, so you move on. Meanwhile Output shows a red error each time anything else touches the pad. For the ball it should read close to `Humanoid is not a valid member of Workspace "Workspace"`. If your avatar wears a hat or hair that brushes the pad, you may also see `Humanoid is not a valid member of Accessory` with the accessory's name. Read the real text from your screen.

Why it matters even though the game keeps running: the function stops at the error, so anything written after that line never happens for that touch, and a busy game fills Output with red until real problems are impossible to see.

How to notice by reading: any line that goes `hit.Parent.Something` with dots all the way, and no `if` before it.

How to notice by testing: test with something that is not you. That is the whole reason `TestBall` is in the place. Keep Output open and look for red after the ball lands and before you move.

The fix: look for the Humanoid with a function that can come back empty, then `if humanoid then` (see `PadScript.luau`).

Related slips, one sentence each if they turn up:

- `pad.Touched:Connect(onTouch())` with brackets: a red error the moment the game starts, before anything is touched.
- The pad was not anchored: it gets kicked around, and Output shows the baseplate touching it.
- A LocalScript inside the pad: nothing happens at all and nothing is reported.

**If it does not happen on the day:** paste `example/catch_no_humanoid_check.luau` over `PadScript`, press Play, let the ball land, and show the red line; then walk on the pad to show it "works". Say on camera that this is a staged version of a common mistake, then send P2.

## Test it on camera

With `PadScript.luau` inside `SpeedPad` and `WallScript.luau` in ServerScriptService. The printed lines and property changes below are what the reference scripts produced against the stand-in, where one step was modelled as four body parts touching at once. In Studio the number of lines per step will differ; everything visual is for you to confirm.

1. Press Play and do not move. The ball drops onto the pad. **Expect:** no red in Output, no `Zoom!` line, pad still its original colour.
2. Walk onto the pad. **Expect:** the pad turns yellow, your character moves at double speed, and Output shows lines such as `Zoom! YourName touched the pad with LeftFoot`. More than one line: one per body part that touched.
3. Walk off and on again. **Expect:** more `Zoom!` lines, speed still 32, nothing else changes. Say why that is fine: setting 32 again changes nothing.
4. Walk into `GhostWall`. **Expect:** you bump into it. Nothing prints.
5. Step on `GhostButton`. **Expect:** the wall goes mostly see-through and Output shows `Wall is a ghost` (several times).
6. Walk through the wall. **Expect:** you pass through, and nothing new prints from touching the wall itself.
7. Step on `SolidButton`, then walk into the wall. **Expect:** `Wall is solid` in Output, the wall fully visible, and you bump into it again.
8. Try to break it: push or kick `TestBall` onto `GhostButton` (or, with the game stopped, move the ball above the button and play again). **Expect:** the wall does not change and there is no red in Output. A ball is not a player.

## The one idea

You do not write "keep checking whether someone is on the pad". You write a function and hand it to the event, like leaving your number with a restaurant: they call you when the table is ready, and you get on with other things. And because the call can come from anyone, the first thing your function does is check who is calling.

## Viewer challenge and next episode

Challenge: a reset pad that puts your speed back to 16 and turns the speed pad back to its first colour. First prompt:

> Here is my working Roblox speed pad script. It is a plain Script inside an anchored Part named SpeedPad in Workspace. [paste your script] I added a second anchored Part named ResetPad in Workspace. Write a plain Script to go inside ResetPad: when a player's character touches it, set their walking speed back to 16 and set workspace.SpeedPad back to grey. Use the same Humanoid check as my script and explain each line.

Next episode: look at Output after one step on a button and count the lines. Today the repeats did no harm. Next time the pad is lava, every repeat costs health, and one step would kill you. You fix that, and add checkpoints and falling meteors to make a small obby.

## Description, chapters, tags

- **Description:** Make a Roblox game react to the player: a speed pad and a wall you can switch off by stepping on a button. You learn functions, events and the Touched event, see an AI-written script that works for you and breaks for everything else, and learn the one check that fixes it.
- **Chapters:**
  - `0:00 Two things that react to you`
  - `0:30 What is in the place`
  - `1:30 Functions and events: the touch logger`
  - `3:30 Speed pad with an AI assistant`
  - `5:15 The catch: not everything that touches is a player`
  - `7:15 Ghost wall: three small functions`
  - `9:45 Test it, then try to break it`
  - `11:15 The one idea and your challenge`
- **Tags:** roblox studio, roblox scripting, luau, touched event, speed pad, roblox functions, coding with ai, beginner game development

## Verification status

- **Run here:**
  - Syntax: `tools/bin/luau-compile --null <file>` on all four `.luau` files in `example/`. All compiled with no errors. No file uses the old `wait`, `spawn` or `delay`.
  - Logic: `python example/tests/run_tests.py` (from this episode folder), 24 checks, all passed. This joins the unchanged example scripts to `example/tests/mock_roblox.luau`, a hand-written stand-in for the Roblox API, and runs them with the standalone `luau` program (in this repository at `tools/bin/luau`). It confirmed: `TouchLogger` prints one line per touching part with the parent's name (Workspace for the ball, the Accessory for a hat); `PadScript` ignores the ball and a hat with no error, and on a step sets speed 32, turns the pad yellow and prints once per body part; `WallScript` changes the wall only for a character on the right button and ignores a ball on a button and touches on the wall itself; the staged catch works for a foot and raises the two errors quoted above for the ball and for a hat.
  - The stand-in is the writer's model of Roblox, not Roblox. In particular it is told that a step is four body parts touching at once, and its error texts were written from memory of Roblox's format.
- **Not run:** Roblox Studio. Nothing here was play-tested. **Confirm in Studio before filming:**
  1. `TestBall` lands on the pad and that landing fires the pad's Touched (step 1 relies on it, and so does the live catch).
  2. With the staged catch: the exact red error text when the ball lands. Update "The catch" if it differs. Check whether your avatar's accessories also trigger an error; if they do, show it, and if not, drop that sentence.
  3. With `TouchLogger`: how many lines one step prints with your avatar, and the body part names (R15 names such as `LeftFoot`, or R6 names such as `Left Leg`). Use the names you actually see when you talk.
  4. An anchored `SpeedPad` resting on the baseplate prints no `Baseplate` line in `TouchLogger`. Then untick Anchored once, off camera, and see what the logger prints, so you can describe the unanchored slip accurately.
  5. `WalkSpeed = 32` set by a server Script visibly doubles your speed and stays after you leave the pad.
  6. `GhostWall` with `CanCollide = false` lets the character through, and stepping on the buttons still works while the wall is a ghost.
  7. Turning the wall solid while standing away from it works cleanly. Do not stand inside it when it turns solid on camera unless you have seen what happens.
  8. Test step 8: that you can get the ball onto `GhostButton` in a way that is clear on camera.
  9. `Connect(onTouch())` with brackets: if you plan to mention it, trigger it once and read the real error.
- **Depends on the AI's answer:** whether P1's answer already includes the Humanoid check (often it does; the staged file covers that), whether it uses a named or an unnamed function, and whether it adds a timer or debounce. Names and comments in P3.
