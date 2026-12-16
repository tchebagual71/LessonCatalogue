# S4E01: Studio tour and your first script

## At a glance

- **Promise:** After this you can open Roblox Studio, find your way around it, write a script that runs, and change a part in the world from code.
- **You build:** A floating brick that, by script, turns glowing red, grows, goes half see-through and then drops. Plus your first messages in the Output window.
- **Runtime target:** 11-12 minutes.
- **Viewer needs:** Roblox Studio (free, from the official Roblox creator site) and a Roblox account to sign in to it. Any AI assistant. No earlier episodes.
- **Working titles:**
  - Your first Roblox script, start to finish
  - Roblox Studio for complete beginners: one brick, one script
  - I asked AI for a Roblox script. It guessed wrong. Here is why
- **Thumbnail idea:** Studio viewport with a glowing red cube in mid-fall, the Output window showing a red error line beside it. Words: "FIRST SCRIPT".

## Why this is worth an episode

Every later episode assumes three things: you know where things live in Studio (Explorer, Properties, Output), you know that a script changes the world by setting properties, and you know how to tell an AI where your script sits. A viewer who never opens Roblox again still learns the general habit: an AI cannot see your project, so anything you do not tell it, it guesses.

## New to you?

You have taught this, so most of it is familiar. The parts worth refreshing because you will say them to adults, and because Studio has changed:

- **Luau** is the language Roblox uses. It grew out of Lua 5.1 and adds things like `task.wait` and `+=`. Files in `example/` end in `.luau`; in Studio you never see a file, you paste the text into a Script object.
- **The three windows.** *Explorer* is the tree of everything in the game. *Properties* shows the settings of whatever is selected in Explorer. *Output* shows every `print` and every error. If a window is missing, open it from Studio's window or view menu. Studio's toolbar was redesigned in recent versions, so the exact spot of the Part button and the Output toggle may differ from older tutorials and from the catalogue's wording. Find them in your build before filming and say what you click.
- **Workspace** holds what exists in the 3D world. **ServerScriptService** is a container for server scripts that are not attached to any object; players never see inside it.
- **Three kinds of script.** A **Script** runs on the server (Roblox's computer). A **LocalScript** runs on one player's device, and only in certain containers (the player's own folders, their character, a few others). A **ModuleScript** runs only when another script asks for it. For this whole series until episode 5, every script is a plain Script. A LocalScript dropped into ServerScriptService or Workspace does not run and gives no error; that silence is the confusing part.
- A Script has a **RunContext** property. Leave it on its default (Legacy). Do not get drawn into it on camera.
- **Play and Stop.** Play (F5) starts a test with your avatar in the world. Stop (Shift+F5) ends it. Anything that changed during Play is thrown away on Stop: the brick goes back to where it was. Script edits made while playing are also lost, so always Stop before editing.
- **Properties are how code changes things.** `workspace.MagicBrick.Color = ...` is the same action as picking a colour in the Properties window. Showing the Properties window change while the script runs is the clearest picture of this.
- **Value types.** A colour is a `Color3` (`Color3.fromRGB(255, 0, 0)`, each number 0 to 255). A size or position is a `Vector3` (three numbers: X, Y, Z; Y is up). A material is picked from a fixed list: `Enum.Material.Neon`. Assigning the wrong type, for example the text `"red"` to `Color`, is an error.
- **Studs** are Roblox's unit of length. A default character is about 5 studs tall.
- **Anchored** means "physics leaves this part alone". Un-anchoring from code is what makes the brick fall.
- `script.Parent` means "the object this script is inside". It is correct when the script sits inside the part, and wrong when the script sits in ServerScriptService. This is the catch of the episode.
- Try off camera: put the same code in a LocalScript in ServerScriptService and press Play. Confirm for yourself that nothing prints and nothing is reported. You mention this in segment 2.

## Before you film

- Install Roblox Studio from the official Roblox creator site and sign in. Let it update first; an update prompt in the middle of a take costs you the take.
- Create a new place from the **Baseplate** template.
- Build the one part in `example/SETUP.md` (`MagicBrick`, anchored, floating near the spawn). Do not add the scripts yet: you add them on camera.
- Open Explorer, Properties and Output. Dock Output along the bottom, at least eight lines tall.
- Raise the script editor font size in Studio's settings until code is readable at 1080p (about 18 to 20 point).
- Have your AI assistant open in a second window, signed in, with a fresh conversation.
- Have `example/` open in a file viewer so you can paste the reference or the staged catch if the AI's answer goes another way.
- Do the "Confirm in Studio before filming" list in "Verification status". None of this was run in Studio by the writer.
- Optional, off camera, if the repository's Luau tools are installed: `python example/tests/run_tests.py` runs the scripts' logic against a small stand-in for Roblox. You do not need it to film.

## Cold open (first 30 seconds)

On screen: the test is already running. A grey brick floats in front of your character. It turns glowing red, swells into a cube, goes half see-through, then drops and thuds on the floor. Cut to the Output window with the four lines the script printed.

Say: nobody touched that brick. About twenty lines of code did. In this video you write them, and you see the first thing an AI gets wrong when it writes Roblox code for you.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:15 | Studio, new Baseplate place. Explorer, Properties, Output pointed at in turn. | Explorer is the tree of everything. Properties is the settings of the selected thing. Output is where the game talks back. Workspace is the 3D world; ServerScriptService is where loose server scripts go. | Click `MagicBrick` in Explorer. Change its colour by hand in Properties, then put it back. Tick and untick Anchored. |
| 2 | 2:15-4:00 | Script editor with `HelloScript`; Output below. | A script is a list of instructions, run top to bottom. `print` writes to Output. Text needs quotes; maths does not. There are three kinds of script and for now you only want the plain one: a LocalScript here would run nothing and say nothing. | Add a Script to ServerScriptService, rename it `HelloScript`, type the three `print` lines by hand (from `HelloScript.luau`). Press Play, read Output, press Stop. |
| 3 | 4:00-5:45 | AI assistant window, then Studio. | Now a script that changes the world. Ask the lazy way first, on purpose. Read the answer before running it: look at the first line that mentions the brick. | Add a Script named `BrickScript` to ServerScriptService. Send prompt P1. Paste the answer in. Press Play and wait. |
| 4 | 5:45-7:30 | Output with a red error line; the brick unchanged. | The catch: the AI could not see your Explorer, so it guessed where the script is. Read the error out loud: it names the property and the place. `script.Parent` means "what I am inside". | If the AI's answer worked, paste `catch_script_parent_guess.luau` and say it is staged. Click the red error to jump to the line. Send prompt P2. Paste the fix. Play: the brick does its show. |
| 5 | 7:30-9:30 | Script editor, top of `BrickScript`. | The numbers are scattered through the code. A variable is a name for a value: change it in one place and every use changes. `local` makes one. | Send prompt P3. Paste the answer (or `BrickScript.luau`). Point at the settings block. Change `size` from 6 to 12, Play, watch a much bigger cube and the printed numbers change. |
| 6 | 9:30-10:45 | Studio, Play test, Output. | Prove it works, then break it on purpose. Names are exact: one wrong capital is a different name. | Do "Test it on camera" steps 1 to 6. |
| 7 | 10:45-11:30 | The finished script on screen. | The one idea. The challenge. Next episode: the world reacts to the player. | Say "The one idea". Show the challenge prompt on screen. |

## Prompts

**P1** (lazy on purpose; say so on camera)

> Write a Roblox script that waits 5 seconds, then turns a part red and makes it glow, then 2 seconds later makes it half transparent, then 2 seconds later makes it fall.

What a typical answer contains: a script that starts with `local part = script.Parent`, with an instruction to put the script inside the part. Some answers say "LocalScript". Some use the old `wait(5)` instead of `task.wait(5)`.

What to do with it: put it where **you** planned to put it, in `BrickScript` in ServerScriptService, without correcting it. If it fails there, that is the catch, live. If the answer happens to use `workspace` and a part name, rename nothing, note that it guessed the name, and use the staged file for segment 4.

**P2** (the fix: tell it what it could not see, and paste the error)

> That did not work. Here is my setup, which I should have told you. I am in Roblox Studio. In Workspace there is one Part named MagicBrick. It is anchored and floating. My code is in a plain Script (not a LocalScript) named BrickScript, and it sits in ServerScriptService, not inside the part. After 5 seconds the Output window showed this error: [paste the red line from Output here]. Please fix the script for where it actually is. Use task.wait, keep it as simple as possible with no functions, and add a short comment on each line.

A good answer: reaches the brick by its path, `workspace.MagicBrick` (also fine: `workspace:WaitForChild("MagicBrick")` or `game.Workspace.MagicBrick`). Uses `Color3.fromRGB` or `Color3.new` for the colour, `Enum.Material.Neon`, `Transparency = 0.5`, `Anchored = false`, and `task.wait`. It should explain that `script.Parent` was ServerScriptService.

If it is different: if it tells you to move the script inside the part instead, that is also a correct fix; say so, and say you are keeping scripts in ServerScriptService so they are all in one place. If it still uses plain `wait(`, change it to `task.wait(` by hand and mention that `wait` is the old form (episode 3 comes back to this). If it is stuck, paste `BrickScript_step1.luau`.

**P3** (variables)

> Same script, same place. Please move every value I might want to change into variables at the top: the brick itself, the delay before it starts, the pause between steps, the transparency and the colour. Also add one step after the colour change that resizes the brick to a cube, with a variable called size set to 6, and print the size and double the size to the Output window. Use the variables everywhere below. Do not add functions or anything else new.

A good answer: a block of `local` lines at the top, one of them `local brick = workspace.MagicBrick`; the lines below contain no bare numbers except inside the variables; `brick.Size = Vector3.new(size, size, size)`; two `print` lines.

If it is different: variable names will differ; that is fine. What must be true: changing the one `size` line changes the cube and both printed numbers. If the answer adds functions, loops or services, ask it to remove them, or paste `BrickScript.luau`.

## Reference solution

Files in `example/`:

- `SETUP.md`: the one part to create and where the scripts go.
- `HelloScript.luau`: the three `print` lines for segment 2.
- `BrickScript_step1.luau`: the working script before variables (a good answer to P2).
- `BrickScript.luau`: the finished script with variables (a good answer to P3).
- `catch_script_parent_guess.luau`: the staged mistake.
- `tests/`: a writer's check that runs the scripts against a stand-in for Roblox. Command: `python example/tests/run_tests.py` (needs the standalone `luau` program; see "Verification status").

To run the example for real: build the part from `SETUP.md`, paste `BrickScript.luau` into a Script named `BrickScript` in ServerScriptService, press Play.

The finished script:

```lua
-- Settings. Change a value here, press Play again, and every line that uses it changes.
local brick = workspace.MagicBrick
local startDelay = 5 -- seconds before anything happens
local pause = 2 -- seconds between steps
local size = 6 -- studs along each side
local seeThrough = 0.5 -- 0 is solid, 1 is invisible
local glowColor = Color3.fromRGB(255, 0, 0) -- red, green, blue: each 0 to 255

-- The work. These lines only use the names above.
task.wait(startDelay)
print("Starting the show for " .. brick.Name)

brick.Color = glowColor
brick.Material = Enum.Material.Neon
task.wait(pause)

brick.Size = Vector3.new(size, size, size)
print("Each side is now " .. size .. " studs")
print("Twice that would be " .. size * 2)
task.wait(pause)

brick.Transparency = seeThrough
task.wait(pause)

brick.Anchored = false
print("Let go!")
```

Lines to point at:

- `local brick = workspace.MagicBrick`: a path, read left to right: in Workspace, the thing named MagicBrick. The name `brick` now stands for that part.
- `brick.Color = glowColor`: object, dot, property, equals, new value. Every change in this script has that shape.
- `task.wait(pause)`: the script stops here for that many seconds. Without the waits all the changes would land in the same instant.
- `Vector3.new(size, size, size)`: one variable used three times. `size * 2` uses it a fourth time.
- `..` joins text. A number joined to text becomes text.
- `brick.Anchored = false`: the same tick box you clicked by hand in segment 1.

## The catch

**The AI guesses where your script lives.** Asked for "a script that changes a part", most assistants write `local part = script.Parent`, because the most common tutorial layout is a script inside the part. Your script is in ServerScriptService, so `script.Parent` is ServerScriptService.

How it looks: you press Play. Nothing happens for 5 seconds (that is the script's own wait), then still nothing happens to the brick. Output shows one red line. It should read close to: `Color is not a valid member of ServerScriptService "ServerScriptService"`, followed by the script name and a line number. Read the real text from your screen; do not quote this one from memory.

How to notice by reading, before running: find the first line that mentions the part. If it says `script.Parent`, ask yourself "what is this script inside?" and look at Explorer.

How to notice by testing: the brick does not change and Output has a red line. Click the red line; Studio jumps to the failing line.

The fix: either point at the brick by its path, `local brick = workspace.MagicBrick`, or move the script inside the brick. The lasting fix is in the prompt: say what kind of script it is, where it is, and what the part is called (P2).

Two smaller versions of the same guess, worth one sentence each if they turn up:

- The answer says "create a LocalScript". In ServerScriptService or Workspace a LocalScript does not run and reports nothing. Use a Script.
- The answer invents a part name (`workspace.Part`, `workspace.MyPart`). The error then reads like `MyPart is not a valid member of Workspace "Workspace"`.

**If it does not happen on the day:** paste `example/catch_script_parent_guess.luau` over the code in `BrickScript`, press Play, wait 5 seconds, and show the error. Say on camera that this is a staged version of a mistake you get often, then carry on with P2.

## Test it on camera

All with `BrickScript.luau` in `BrickScript`, in ServerScriptService. The timings and printed lines below are what the reference script produced when run against the stand-in (see "Verification status"); what the brick looks like while it happens is for you to confirm in Studio.

1. Press Play and walk to where you can see the brick. **Expect:** nothing for 5 seconds.
2. At 5 seconds. **Expect:** the brick turns glowing red, and Output shows `Starting the show for MagicBrick`.
3. At 7 seconds. **Expect:** the brick becomes a 6 by 6 by 6 cube, and Output shows `Each side is now 6 studs` and `Twice that would be 12`.
4. At 9 seconds. **Expect:** half see-through. At 11 seconds. **Expect:** it falls, and Output shows `Let go!`. Four lines in Output in total, no red.
5. Press Stop. **Expect:** the brick is back in the air, grey and small. Select it and show that Anchored is ticked again: a test never changes your saved place.
6. Break it on purpose: change the first setting line to `local brick = workspace.Magicbrick` (small b). Press Play. **Expect:** a red error in Output straight away, close to `Magicbrick is not a valid member of Workspace "Workspace"`, and the brick never changes. Fix the capital, Play again, **expect** the full show.

Optional seventh, if there is time: select the brick during the test and keep the Properties window visible, so the viewer sees Color, Material, Size, Transparency and Anchored change by themselves.

## The one idea

A script changes the game by setting properties, the same ones you can click in the Properties window. To do that it first has to find the object, and it finds it by a path that depends on where things are in your Explorer. The AI is like a friend giving directions over the phone to a house they have never seen: if you do not say where you are standing, they will confidently send you somewhere.

## Viewer challenge and next episode

Challenge: make the brick count down. Before it lets go, it flashes between two colours three times, with the number of flashes in a variable. First prompt:

> Here is my working Roblox script. It is a plain Script in ServerScriptService and the part is workspace.MagicBrick. [paste your script] Before the line that un-anchors the brick, make it switch between red and white three times, half a second each. Put the number of flashes in a variable at the top. Explain any new keyword you use.

(The answer will use a `for` loop. That is a preview of episode 3.)

Next episode: the brick did its show whether or not anyone was watching. Next time the world reacts to you: a pad that makes you fast and a wall you can switch off by stepping on a button.

## Description, chapters, tags

- **Description:** A first hour in Roblox Studio, compressed: the three windows you need, your first script, and a brick that changes colour, size and falls, all from code. Along the way an AI assistant writes a script that fails, and you see exactly why and how to ask so it does not.
- **Chapters:**
  - `0:00 A brick that moves by itself`
  - `0:30 Studio tour: Explorer, Properties, Output`
  - `2:15 Your first script: print`
  - `4:00 Asking an AI for a script`
  - `5:45 The catch: it guessed where the script is`
  - `7:30 Variables: change it in one place`
  - `9:30 Test it, then break it`
  - `10:45 The one idea and your challenge`
- **Tags:** roblox studio, roblox scripting, luau, beginner coding, first script, coding with ai, game development, roblox tutorial

## Verification status

- **Run here:**
  - Syntax: `tools/bin/luau-compile --null <file>` on all four `.luau` files in `example/`. All compiled with no errors.
  - Logic: `python example/tests/run_tests.py` (from this episode folder), 22 checks, all passed. This joins the unchanged example scripts to `example/tests/mock_roblox.luau`, a hand-written stand-in for the Roblox API with a virtual clock, and runs them with the standalone `luau` program (in this repository at `tools/bin/luau`). It confirmed: the three `HelloScript` lines and their order; for both brick scripts, that nothing changes before 5 seconds and that each property changes at 5, 7, 9 (and 11) seconds; the four printed lines of `BrickScript.luau`; that the staged catch raises exactly one error after 5 seconds and leaves the brick unchanged; that the same catch code runs clean when the script is inside the brick; and, for test step 6, only that the stand-in's own rule for a misspelled name raises an error at once (that says nothing about Studio).
  - The stand-in is the writer's model of Roblox, not Roblox. Error texts in it were written to match the format Roblox uses, from memory.
- **Not run:** Roblox Studio. Nothing here was play-tested. **Confirm in Studio before filming:**
  1. Where the Part button, the Output window toggle, the **+** button in Explorer and Rename are in your Studio build. Adjust what you say in segments 1 and 2.
  2. `HelloScript` prints three lines, and the second reads `Two plus three is 5` (a space between the two values).
  3. `BrickScript.luau`: all six steps in "Test it on camera", including that 5 seconds is long enough for your character to have loaded on your machine. If not, raise `startDelay`.
  4. The resized cube: the brick grows around its centre. At the suggested height of 10 studs a 6-stud cube stays clear of the floor; with `size = 12` it should still clear it, but check how it looks.
  5. The staged catch: the exact red error text when `script.Parent` is ServerScriptService. Update the wording in "The catch" if it differs.
  6. Step 6: the exact error text for the wrong capital, and that it appears immediately rather than after the 5-second wait (the variable line runs first).
  7. A LocalScript holding the `print` lines in ServerScriptService: confirm it prints nothing and shows no warning in your build, since you say so in segment 2.
  8. Stop restores the brick (position, colour, Anchored).
- **Depends on the AI's answer:** P1 (it may or may not guess `script.Parent`; the staged file covers this). The variable names and comments in P2 and P3. Whether an answer uses `wait` instead of `task.wait`, or adds `WaitForChild`; both are handled in "Prompts".
