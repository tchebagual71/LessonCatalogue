# S4E03: Obby essentials

## At a glance

- **Promise:** After this you can build the three things every obstacle course needs: hazards that hurt at a fair rate, obstacles the game makes by itself and cleans up, and checkpoints that save your place.
- **You build:** A short obby: a lava floor that takes 25 health once a second instead of killing you in one step, meteors that fall on one stretch of the course, and two checkpoints you respawn at.
- **Runtime target:** 14-15 minutes.
- **Viewer needs:** Roblox Studio, S4E01 and S4E02 (scripts, properties, functions, the Touched event and the Humanoid check). Any AI assistant.
- **Working titles:**
  - Build a Roblox obby: fair lava, meteors and checkpoints
  - Why your Roblox lava kills instantly (and the fix: debounce)
  - Roblox obby essentials: loops, debounce, checkpoints
- **Thumbnail idea:** A character on a narrow platform over glowing lava, orange balls falling around them, a green checkpoint pad ahead. Words: "FAIR LAVA".

## Why this is worth an episode

Debounce is the first real bug most people meet in Roblox: code that reads correctly and still does the wrong thing, because the same function is running several times at once. Seeing why a pause does not fix it, and why a shared switch does, is the start of thinking about things happening at the same time. That idea is not Roblox-specific; a button on a web page that charges a card twice is the same bug.

## New to you?

You have taught debounce and checkpoints with simpler code. This version is closer to what a published game needs, so a few things are new:

- **Every event call is its own run.** When Touched fires four times in one instant, Roblox starts your function four times. Each run has its own local variables and its own place in the code. `task.wait(1)` pauses one run; the other three carry on. This is why "I added a wait" is not a fix.
- **Debounce** means: ignore repeats for a while. It needs something all the runs can see: a variable outside the function. The first run flips it; the others see it and leave. The flip must happen **before** anything that takes time, or several runs get past the check together.
- **One switch or one per player.** The kids' version used one `canBurn` variable for the whole lava. That is fine alone; with two players, whoever touches first shields the other for a second. This version keeps a **table** (Luau's list and dictionary type), `cooling`, with one entry per character. `cooling[humanoid] = true` means "this one is cooling down"; `cooling[humanoid] = nil` removes the entry. Looking up someone who is not in the table gives `nil`, which counts as false.
- `humanoid.Health -= 25` is short for `humanoid.Health = humanoid.Health - 25`. Health is set directly, not with `TakeDamage`, on purpose: a freshly spawned character has a protective force field for a few seconds that blocks `TakeDamage`, which makes a test look broken.
- **Two kinds of loop.** `for _, lava in lavaFolder:GetChildren() do` runs once for each thing in the folder and then finishes; `_` is a name for a value you do not use (the position in the list). `while true do` never finishes, so it needs a `task.wait` inside (without one the script hogs the server and Studio stops it) and it has to be the last thing in the script, because nothing below it ever runs.
- **`task.wait`, not `wait`.** The older global `wait` still runs but is deprecated: it is less precise and can be throttled. Much of the Roblox code on the internet predates `task`, so AI assistants still produce `wait(1)`. Same story for `spawn` and `delay` against `task.spawn` and `task.delay`. Nothing warns you at run time; you catch it by reading.
- **`Instance.new("Part")`** makes a part that is not in the world yet. It appears when you set its `Parent`. Set everything else first and the Parent last, so it shows up finished. There is an older two-argument form, `Instance.new("Part", workspace)`, that parents immediately; Roblox's own guidance is not to use it.
- **Clean-up.** Parts you create stay forever unless something removes them. `Debris:AddItem(part, 6)` books the part's removal 6 seconds from now and lets the loop carry on. A game that spawns without cleaning up slows down until it is unplayable.
- **`math.random(a, b)`** gives a whole number from `a` to `b`, smaller number first.
- **Checkpoints.** A player (the object under the Players service, not the character) has a property `RespawnLocation`. Set it to a **SpawnLocation object** and the player comes back there after dying. It does not take a position and it does not take a plain Part. That is why checkpoints are SpawnLocations.
- **Player versus character.** The character is the body in the world; it is destroyed and rebuilt on every death. The player lasts for the whole visit. `Players:GetPlayerFromCharacter(character)` goes from one to the other and gives `nil` for anything that is not a player's character.
- **Several spawn pads.** With more than one neutral SpawnLocation and no `RespawnLocation` set, Roblox picks among them, so a new player could start at Checkpoint2. The script sets everyone's `RespawnLocation` to `Start` as they join. This is the least certain part of the episode; see "Verification status".
- **A function written inside a loop** (`checkpoint.Touched:Connect(function(hit) ... end)`) has no name and remembers which `checkpoint` the loop was on when it was made. That is how one script serves every checkpoint.
- **Dying.** Health 0 kills the character; Roblox respawns it a few seconds later. Falling off the world also kills.
- Try off camera: run the whole course several times, and time how long the lava takes to kill you if you stand in it.

## Before you film

- New place from the **Baseplate** template. Build everything in `example/SETUP.md` except `LavaStrip` (you add that on camera) and the scripts.
- Run the course once with no scripts and move any platform you cannot reach. The suggested positions were not play-tested.
- Make sure `LavaFloor` does not touch `Start`, and that the Baseplate is **not** in the `Lava` folder.
- Open Explorer, Properties and Output. Script editor font about 18 to 20 point.
- AI assistant in a second window, fresh conversation.
- `example/` open for pasting the reference or the staged catches.
- Decide whether your avatar's health bar is easy to read on camera. If not, plan to read health from the Humanoid's Health property in the Properties window during the test.
- Do the "Confirm in Studio before filming" list in "Verification status". None of this was run in Studio by the writer, and this episode has the most to confirm.
- Optional, off camera, if the repository's Luau tools are installed: `python example/tests/run_tests.py`.

## Cold open (first 30 seconds)

On screen: your character jumps across platforms over glowing lava, clips the lava, loses a quarter of the health bar and jumps out alive. Reaches a pad that turns green. Crosses a long platform while orange meteors fall around; one hits. Falls in the lava on purpose, stays in, dies, and reappears on the green pad, not at the start.

Say: lava that gives you a chance, meteors nobody placed by hand, and a checkpoint that remembers you. Three scripts' worth of ideas, and the first version of the lava is going to kill me in one step.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | The course in the viewport; Explorer showing the `Lava` and `Checkpoints` folders. | What is here: platforms, a folder of deadly parts, a folder of spawn pads. No scripts yet. Folders are how one script will handle many parts. | Fly along the course. Open both folders in Explorer. |
| 2 | 1:30-3:45 | AI assistant, then `HazardScript`; Output; the health bar. | Ask for lava that takes 25 health. Read the answer: is there anything that stops repeats? Then test it properly: one step. | Add a Script named `HazardScript` to ServerScriptService. Send P1. Paste. Play, step onto the lava once. If the answer already has a working debounce, paste `catch_lava_wait_is_not_a_debounce.luau` and say it is staged. Count the `Ouch!` lines. |
| 3 | 3:45-6:15 | The broken function on screen, then the fixed one. | Why: one step is several touches, each touch starts its own run, a wait only pauses its own run. The fix is a switch every run can see, flipped before the wait. One entry per character, so two players do not share it. | Send P2. Paste the fix (or the lava half of `HazardScript.luau`). Point at the three `cooling` lines. Play: step in, step out, read the health. |
| 4 | 6:15-7:30 | Explorer: a new part dragged into the `Lava` folder. Code untouched. | The `for` loop: once per part in the folder. Adding a hazard is now building, not coding. | Stop. Add `LavaStrip` (see SETUP) into the `Lava` folder. Do not open the script. Play: it is orange and it burns. |
| 5 | 7:30-10:00 | AI assistant, then the bottom of `HazardScript`; meteors falling. | The `while` loop: forever, so it needs a wait and goes last. `Instance.new` makes a part from nothing; Parent last. Clean-up. Read the answer for three old habits: plain `wait(`, a second argument to `Instance.new`, and no removal. | Send P3. Read the answer against the three habits before pasting. Paste (or use `HazardScript.luau`). Play, watch the meteor stretch. Select Workspace in Explorer and show the Meteor entries appearing and disappearing. |
| 6 | 10:00-12:30 | AI assistant, then `CheckpointScript`. | A checkpoint is a spawn pad plus one property on the player. It takes the pad itself, not a position. Player is not the same thing as character. The `~=` check is another debounce: it only fires on a new checkpoint. | Add a Script named `CheckpointScript` to ServerScriptService. Send P4. Paste (or `CheckpointScript.luau`). Check the `RespawnLocation` line before running. |
| 7 | 12:30-14:00 | Full play-through, Output visible. | Prove all of it in one run. | Do "Test it on camera" steps 1 to 9. |
| 8 | 14:00-14:45 | The `cooling` lines on screen. | The one idea. The challenge. Next: something to collect and a score. | Say "The one idea". Show the challenge prompt. |

## Prompts

**P1** (lava, first attempt)

> I am building an obby in Roblox Studio with Luau. In Workspace I have a Folder named Lava that contains anchored Parts. I have a plain Script (not a LocalScript) named HazardScript in ServerScriptService. Write the script: paint every part in the folder neon orange, and when a player's character touches any of them, take 25 health away and print a line to Output. Keep it simple and comment each line.

A typical answer: a loop over `workspace.Lava:GetChildren()`, a touch function with a Humanoid check, and `humanoid.Health = humanoid.Health - 25` or `humanoid:TakeDamage(25)`. Many answers add nothing to stop repeats, because the prompt did not ask. Some add a `wait` or `task.wait` at the end of the function "so it only happens once a second". Some add a correct debounce.

What to do with it: paste it and step on the lava once. If one step takes far more than 25 health, that is the catch, live. If the answer has a correct debounce, say so, and show the staged file instead. If it uses `TakeDamage`, the first seconds after spawning may do no damage at all (the spawn force field); mention it and keep going. If it uses plain `wait(`, leave it for now and catch it in segment 5.

**P2** (the fix)

> I tested it. One step onto the lava printed the message several times at once and took almost all my health. I think Touched fires once for each body part. I want the same character to lose 25 health at most once per second, and I want each character to have their own cooldown so two players do not block each other. Do not burn characters whose health is already 0. Use task.wait, not wait. Please explain why a wait on its own at the end of the function does not fix this.

A good answer: a table declared outside the function (keyed by the humanoid, the character or the player); a check of that table in the `if`; the entry is set **before** the damage and the wait; the entry is cleared after the wait. The explanation should say that each touch runs the function separately.

If it is different: answers that store a time stamp per character and compare it with the current time are also correct. What must be true: one step costs exactly 25; standing in the lava costs 25 about once a second; a second character is not protected by the first one's cooldown; the table entry is removed or overwritten so it does not grow forever. If the answer sets the switch **after** the wait, or keeps one shared true/false variable, ask again and name the problem, or paste from `HazardScript.luau`.

**P3** (meteors)

> Add to the same script. In Workspace there is an anchored Part named MeteorZone, a long platform that is not rotated. Every 1.5 seconds, create a glowing orange ball 3 studs across at a random spot 40 studs above MeteorZone, inside its edges, and let it fall. A meteor that touches a character should burn them using the same function and cooldown as the lava. Remove each meteor 6 seconds after it appears so they do not pile up. Put the settings in variables at the top. Use task.wait and the Debris service.

A good answer: a `while true do` loop at the **bottom** of the script; `Instance.new("Part")` with one argument; `Shape = Enum.PartType.Ball`; position worked out from `MeteorZone.Position` and half its `Size`; the meteor's `Touched` connected to the existing function; `Parent = workspace` after the other properties; `Debris:AddItem(meteor, 6)`; a `task.wait` in the loop.

If it is different: removing with `task.delay(6, function() meteor:Destroy() end)` is also correct. Read for the three old habits and fix them by hand, saying what you are doing: `wait(` becomes `task.wait(`; `Instance.new("Part", workspace)` becomes one argument plus a `Parent` line at the end; a loop with no removal gets the Debris line. If the loop was put above the lava set-up, the lava will never be painted: move it to the bottom and say why. If the answer wraps the loop in `task.spawn` so that code after it still runs, that works too; say that you are keeping it simpler.

**P4** (checkpoints)

> New script, same game. In Workspace I have a SpawnLocation named Start and a Folder named Checkpoints that contains SpawnLocation objects named Checkpoint1 and Checkpoint2. I have a plain Script named CheckpointScript in ServerScriptService. When a living player's character touches a checkpoint, make that checkpoint the place they respawn, turn it green, and print their name and the checkpoint's name once, not once per body part. New players must always begin at Start. One script should handle every checkpoint in the folder.

A good answer: `Players.PlayerAdded` setting `player.RespawnLocation` to Start; a loop over the folder connecting `Touched`; `Players:GetPlayerFromCharacter(...)`; a health check; `player.RespawnLocation = checkpoint`, the object itself.

If it is different: check the `RespawnLocation` line first. If it is given `checkpoint.Position` or a `CFrame`, that is the second catch (see below): show it or fix it. If the answer moves the character by hand after each respawn (`CharacterAdded` plus `PivotTo` or setting a `CFrame`) instead of using `RespawnLocation`, that is a different, workable design; say so and ask for the `RespawnLocation` version so it matches the episode, or paste `CheckpointScript.luau`. If it has no loop for players who are already in the game, add the three lines at the bottom of the reference: in a Studio test you can join before the script starts.

## Reference solution

Files in `example/`:

- `SETUP.md`: every part, folder and spawn pad, with sizes and suggested positions.
- `HazardScript.luau`: fair lava and meteors. One script in ServerScriptService.
- `CheckpointScript.luau`: start point and checkpoints. One script in ServerScriptService.
- `catch_lava_wait_is_not_a_debounce.luau`: the staged main catch.
- `catch_checkpoint_position.luau`: the staged second catch.
- `tests/`: a writer's check against a stand-in for Roblox. Command: `python example/tests/run_tests.py`.

To run the example for real: build the place from `SETUP.md`, paste the two scripts into Scripts of the same names in ServerScriptService, press Play.

The debounce, from `HazardScript.luau`:

```lua
-- The debounce. A list of characters who were burned a moment ago.
local cooling = {}

local function onHazardTouched(hit)
	local character = hit.Parent
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	-- Burn only if: it is a character, it is alive, and it is not cooling down.
	if humanoid and humanoid.Health > 0 and not cooling[humanoid] then
		cooling[humanoid] = true -- switch off FIRST, before anything that takes time
		humanoid.Health -= damage
		print("Ouch! " .. character.Name .. " got burned")
		task.wait(cooldown)
		cooling[humanoid] = nil -- ready again, and the list stays small
	end
end
```

Lines to point at:

- `local cooling = {}` is outside the function. That is the whole trick: every run of the function sees the same table.
- `not cooling[humanoid]` in the `if`: the question "is this one cooling down?".
- `cooling[humanoid] = true` is the first line inside. Move it below the `task.wait` in your head: every run would get past the check before any of them set it.
- `cooling[humanoid] = nil` after the wait: the entry is removed, so the table never holds more than the characters burned in the last second.

The meteor loop, from the bottom of the same file:

```lua
while true do
	local meteor = Instance.new("Part") -- a new part, not in the world yet
	meteor.Name = "Meteor"
	meteor.Shape = Enum.PartType.Ball
	meteor.Size = Vector3.new(3, 3, 3)
	meteor.Color = Color3.fromRGB(255, 120, 0)
	meteor.Material = Enum.Material.Neon
	meteor.Position = meteorZone.Position
		+ Vector3.new(math.random(-halfX, halfX), meteorHeight, math.random(-halfZ, halfZ))
	meteor.Touched:Connect(onHazardTouched)
	meteor.Parent = workspace -- put it in the world last, when it is finished
	Debris:AddItem(meteor, meteorLifetime) -- and book its removal straight away

	task.wait(meteorEvery) -- every forever-loop needs a wait
end
```

Point at: the same `onHazardTouched` reused (lava and meteors share one cooldown per character), Parent last, the Debris line, the wait.

The checkpoint, from `CheckpointScript.luau`:

```lua
for _, checkpoint in checkpointFolder:GetChildren() do
	-- A function written inside the loop remembers which checkpoint it belongs to.
	checkpoint.Touched:Connect(function(hit)
		local character = hit.Parent
		local player = character and Players:GetPlayerFromCharacter(character)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")

		-- Must be a player, must be alive, and must not already have this checkpoint.
		if player and humanoid and humanoid.Health > 0 and player.RespawnLocation ~= checkpoint then
			player.RespawnLocation = checkpoint -- the SpawnLocation itself, not its Position
			checkpoint.Color = Color3.fromRGB(0, 255, 0)
			print(player.Name .. " reached " .. checkpoint.Name)
		end
	end)
end
```

Point at: `player.RespawnLocation = checkpoint`, and `~= checkpoint` ("is not equal to"), which makes the message print once without a timer. The checkpoint turns green for everyone, because the server changed it; per-player colours need episode 5.

## The catch

**A wait is not a debounce.** Asked for lava that hurts "once a second", an AI often writes the damage and then a pause, with no shared switch:

```lua
if humanoid and humanoid.Health > 0 then
	humanoid.Health -= damage
	print("Ouch! " .. character.Name .. " got burned")
	task.wait(1) -- "so it can only run once a second". It cannot do that.
end
```

How it looks: the code reads as if it were right, and there is no error anywhere. You step on the lava once. `Ouch!` prints several times in the same instant and most or all of your health is gone. In the stand-in, where a step is modelled as four body parts, one step took health from 100 to 0.

How to notice by reading: look for a variable **outside** the function that the function checks and changes. If there is none, nothing can stop two runs at once, whatever waits are inside.

How to notice by testing: test one step, not "walk around on it". Count the `Ouch!` lines for a single step and read the health afterwards. More than one line, or more than 25 lost, is the bug.

The fix: the `cooling` table in the reference, set before the wait and cleared after it.

Two more to read for in this episode, both from old code the AI has learned from:

- **`wait(1)` with no `task.` in front.** It runs, so no test catches it. It is the deprecated form. Search the answer for `wait(` and check each one. The same goes for `spawn(` and `delay(`.
- **`RespawnLocation` given a position.** `player.RespawnLocation = checkpoint.Position` reads naturally and is wrong: the property wants the SpawnLocation object. This one does show itself: the checkpoint does not turn green, nothing prints, Output shows a red error on that line each time a body part touches, and after dying you are back at Start. Staged in `catch_checkpoint_position.luau` if you want to show it in segment 6.

**If it does not happen on the day:** paste `example/catch_lava_wait_is_not_a_debounce.luau` over `HazardScript`, press Play and take one step onto the lava. Say on camera that this is a staged version of a common mistake. Then send P2.

## Test it on camera

With both reference scripts in place and `LavaStrip` in the `Lava` folder. The health numbers, line counts and meteor counts below are what the reference scripts produced against the stand-in. Positions, timing by eye, respawning and everything visual are for you to confirm in Studio.

1. Press Play. **Expect:** you appear on `Start`. Every part in the `Lava` folder is glowing orange. Meteors are already falling over `MeteorZone`.
2. Step onto the lava once and jump straight out. **Expect:** exactly one `Ouch! YourName got burned` line, and health at 75 (it then creeps back up by itself; that is Roblox's normal regeneration).
3. Step in and stay for three seconds. **Expect:** one `Ouch!` about each second, 25 health each. Get out before it kills you.
4. Cross to `Checkpoint1`. **Expect:** it turns green, and Output shows `YourName reached Checkpoint1` exactly once, however long you stand on it.
5. Cross `MeteorZone` slowly enough to get hit. **Expect:** a hit costs 25 and prints the same `Ouch!` line. In Explorer, the number of `Meteor` entries under Workspace stays small (it never passed 5 in the stand-in) however long the game runs.
6. Reach `Checkpoint2`. **Expect:** it turns green, one `reached Checkpoint2` line.
7. Now try to break the lava: stand in it until you die. **Expect:** four burns from full health, then the `Ouch!` lines stop even though the body is still lying in the lava. A few seconds later you reappear on `Checkpoint2`, not on `Start`.
8. Step in the lava the moment you respawn, while the spawn sparkle is still showing. **Expect:** it still burns.
9. Press Stop, then Play again. **Expect:** you begin on `Start`, not on a checkpoint, and both checkpoints are their original colour. Do this at least three times off camera before you trust it on camera.

## The one idea

When the same thing can be triggered many times at once, a pause inside does not help, because each trigger has its own pause. You need one shared sign on the door: the first one in flips it to "busy", everyone else sees it and leaves, and it is flipped back when the work is done. Flip it before you start the work, not after.

## Viewer challenge and next episode

Challenge: checkpoints that only go forward. At the moment, walking back onto Checkpoint1 after reaching Checkpoint2 moves your respawn point backwards. First prompt:

> Here is my working Roblox checkpoint script. It is a plain Script in ServerScriptService. The checkpoints are SpawnLocation objects named Checkpoint1, Checkpoint2 and so on, inside a Folder named Checkpoints in Workspace. [paste your script] Change it so a player's respawn point can only move forward: touching a checkpoint with a lower number than the one they already have does nothing. Tell me how you decide which checkpoint is "later", and what I have to set up in Studio for that to work.

Read the answer for how it orders the checkpoints. Sorting by name breaks at Checkpoint10; a number stored on each checkpoint does not.

Next episode: the course has danger but nothing to collect and no score. Next time: coins that disappear when you take them and a leaderboard that counts them, which is the same debounce idea used to stop one coin paying out six times.

## Description, chapters, tags

- **Description:** Three things every Roblox obstacle course needs, built in one sitting: lava that takes a fair amount of health instead of killing in one step, meteors the game spawns and cleans up by itself, and checkpoints that save your place. The first AI-written lava has a bug with no error message, and you see why a pause does not fix it and what does.
- **Chapters:**
  - `0:00 Fair lava, meteors, checkpoints`
  - `0:30 The course before any code`
  - `1:30 Lava, first attempt: dead in one step`
  - `3:45 Debounce: why a wait is not enough`
  - `6:15 One loop, any number of lava parts`
  - `7:30 Meteors: a forever loop that cleans up`
  - `10:00 Checkpoints with RespawnLocation`
  - `12:30 The full test run`
  - `14:00 The one idea and your challenge`
- **Tags:** roblox studio, roblox obby, debounce, roblox scripting, luau, roblox checkpoints, coding with ai, beginner game development

## Verification status

- **Run here:**
  - Syntax: `tools/bin/luau-compile --null <file>` on all four `.luau` files in `example/`. All compiled with no errors. No file uses the old `wait`, `spawn` or `delay`.
  - Logic: `python example/tests/run_tests.py` (from this episode folder), 34 checks, all passed. This joins the unchanged example scripts to `example/tests/mock_roblox.luau`, a hand-written stand-in for the Roblox API with a virtual clock, and runs them with the standalone `luau` program (in this repository at `tools/bin/luau`). It confirmed, for `HazardScript`: every part in the folder is painted; one step of four simultaneous touches burns once (100 to 75); a touch half a second later does nothing; a touch after the cooldown burns again; standing in the lava kills in four burns and a dead character is not burned again; two characters stepping in together both lose 25; a meteor exists at once, one more every 1.5 seconds, each 40 studs above the zone and inside its edges; a meteor hit shares the cooldown with the lava; over 60 simulated seconds the number of meteors never passed 5 and removed meteors have no parent; no errors. For `CheckpointScript`: players who joined before and after the script both get Start; a ball or a hat on a checkpoint does nothing; a step sets the respawn point, turns the pad green and prints once; another player's respawn point is unaffected; a dead character cannot take a checkpoint. For the staged catches: the wait-only lava takes 100 to 0 in one step with no error; the Position version raises an error on the `RespawnLocation` line for each touch and leaves the respawn point at Start.
  - The stand-in is the writer's model of Roblox, not Roblox. It has no physics, no respawning, no health regeneration and no force field. It is told that a step is four body parts touching at once and that `RespawnLocation` rejects anything that is not a SpawnLocation; both are assumptions about Studio, not findings.
- **Not run:** Roblox Studio. Nothing here was play-tested, and the layout in `SETUP.md` was never jumped. **Confirm in Studio before filming:**
  1. The course is jumpable with the suggested positions. Move platforms as needed.
  2. With the staged lava catch: one step really does print several `Ouch!` lines and takes far more than 25 with your avatar. Note the real number of lines; the plan's "four" is the stand-in's.
  3. With the reference: one step costs exactly 25, and standing still in the lava keeps burning about once a second. If damage stops while the character is perfectly still (Touched may not fire again without movement), say so on camera and shuffle your feet; do not claim "once a second" for a motionless character unless you saw it.
  4. Setting Health directly ignores the spawn force field (test step 8). If it does not in your build, say so and wait out the sparkle.
  5. Players always begin on `Start` (test step 9), at least five restarts. The catalogue's notes list two things that could not be confirmed from the documentation: that setting `RespawnLocation` in PlayerAdded always lands before the first spawn, and how Roblox chooses among several neutral SpawnLocations when it is not set. If you ever start on a checkpoint, that is the cause; tell the coordinator, because the script then needs a different approach.
  6. After dying you respawn on the last checkpoint touched, and how many seconds that takes.
  7. With `catch_checkpoint_position.luau`: that assigning a position errors (rather than failing silently) and the exact red text. Also, if you plan to say it, that a plain Part in the `Checkpoints` folder errors on the same line.
  8. Meteors: they land on `MeteorZone` rather than beside it, a hit registers and costs 25, they disappear after about 6 seconds, and the place does not slow down after two minutes. Tune `meteorEvery` if the stretch is too easy or too hard.
  9. `Debris:AddItem` shows no deprecation warning in your Studio build's script editor. If it does, switch to the `task.delay` plus `Destroy` form mentioned under P3 and update `HazardScript.luau`.
  10. Whether Studio underlines or warns about a plain `wait(`. The plan does not claim that it does; if it does, show it in segment 5.
  11. A `while true do` loop with no wait: do not test this on camera. If you want to describe what happens, try it once off camera in a throwaway place.
  12. Health regeneration between burns makes the health bar read slightly above 75 or 50 a moment later. Decide how you will read the number out.
- **Depends on the AI's answer:** whether P1's answer has no debounce, a wait-only "debounce" or a correct one (the staged file covers the last case); which of the three old habits appear in P3's answer; whether P4's answer uses `RespawnLocation` or moves the character by hand; all names and comments.
