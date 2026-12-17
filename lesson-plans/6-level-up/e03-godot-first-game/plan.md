# S6E03: Your first Godot game with AI

## At a glance

- **Promise:** You can build a small 2D game in a real game engine with an AI helping,
  and you know how to spot and fix the most common way the AI gets Godot wrong.
- **You build:** "Shard Rush": move a square, collect falling yellow shards, dodge red
  blocks, score counter, game over, restart. Godot 4, GDScript, no art files at all.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** Godot 4 (free, from the official Godot Engine site; the standard
  build, not the .NET one). No earlier episode is required. S6E01 (Git) helps.
- **Working titles:**
  - My first Godot game, built with AI (and where the AI got it wrong)
  - Godot 4 with AI: why the code it gives you does not run
  - I had never opened Godot. One small game, start to finish
- **Thumbnail idea:** The game screen (dark field, cyan square, yellow diamonds, red
  blocks) with a red error line across the bottom. Words: "WRONG VERSION".

## Why this is worth an episode

A game engine gives you for free what you built by hand in the browser series: a game
loop, collisions, scenes, an editor. The real skill here is general: AI assistants
learned from years of old tutorials, so for any tool that changed a lot between
versions they will hand you code for the old one, with full confidence. Saying the
version in every prompt and reading the error panel fixes that for Godot and for every
other fast-moving tool.

## New to you?

Everything below is what you need to follow the build. Try the "off camera first" list
at the end before you film.

**What Godot is.** A free, open-source game engine: one program that contains an editor
(where you assemble the game), a scripting language, physics, rendering and export to
desktop, web and phones. There is no account, no fee and no royalty. A project is just
a folder of text files, which is why it works well with AI and with Git.

**Godot 3 and Godot 4 are different.** Godot 4 came out in 2023 and renamed many things.
Old tutorials and a lot of what an AI learned from are Godot 3. This episode uses
Godot 4; the reference project was run on 4.8.

**Nodes.** Everything in a Godot game is a node: one building block with one job. The
ones used here:

- `Node2D`: an empty thing with a 2D position. Used as the root of the game.
- `CharacterBody2D`: a body you move from code that can collide. The player.
- `Area2D`: an invisible zone that notices when something enters it. Each falling thing.
- `CollisionShape2D`: the actual shape used for collisions. A body or an area does
  nothing until it has one as a child.
- `Polygon2D`: draws a filled shape from a list of points. This is the "art".
- `ColorRect`: a filled rectangle. The background.
- `Timer`: counts down and announces when it finishes. The spawner's clock.
- `Label`: text on screen. The score and the game-over message.
- `CanvasLayer`: a layer drawn on top of the game, for the interface.

**The scene tree.** Nodes are arranged as a tree: a node can have children, and
children move with their parent. The player is a `CharacterBody2D` with three children:
two `Polygon2D` (body and visor) and a `CollisionShape2D`.

**Scenes.** A scene is a tree of nodes saved as one file (`.tscn`). A scene can be
placed inside another scene, as many times as you like; each copy is called an
instance. Here there are three scenes: `player.tscn`, `faller.tscn` (one falling
thing) and `main.tscn` (the game, which contains one player and creates fallers while
it runs). A `.tscn` file is plain text; open one in a text editor once to see it.

**Scripts and GDScript.** A script is a text file (`.gd`) attached to one node; it
gives that node behaviour. GDScript is Godot's own language. It looks like Python:
indentation matters, no semicolons. Things you will see:

- `extends CharacterBody2D`: the first line; says what kind of node this script is for.
- `func _ready():` runs once when the node enters the game.
- `func _physics_process(delta):` runs 60 times a second. `delta` is the time since the
  last run (about 0.0167 seconds). Multiply speeds by `delta` so movement does not
  depend on frame rate.
- `@export var speed: float = 320.0`: a variable that also shows up in the Inspector,
  so you can change it without editing code.
- `@onready var label = $HUD/ScoreLabel`: `$` fetches a child node by its path in the
  tree; `@onready` waits until the nodes exist before fetching.
- `velocity` and `move_and_slide()`: `CharacterBody2D` already has a `velocity`
  variable. You set it, then call `move_and_slide()` with no arguments, and the engine
  moves the body and handles collisions.
- `queue_free()`: delete this node safely at the end of the frame.
- GDScript files are indented with tabs. If you paste code indented with spaces into a
  file that uses tabs, Godot reports a mixed-indentation error; the script editor has a
  menu command to convert indentation.

**Signals.** A signal is a node announcing that something happened: a timer ran out
(`timeout`), a body entered an area (`body_entered`), a button was pressed. Other code
connects a function to the signal; when the signal fires, the function runs. This is
the same idea as events in Roblox (`Touched:Connect`). Two ways to connect, and the
episode shows both:

- In the editor: select the node, open the Node panel (next to the Inspector), double
  click the signal, pick the node whose script should receive it. Godot adds an empty
  function for you and shows a green icon next to it.
- In code: `faller.body_entered.connect(_on_faller_body_entered)`.

**Input actions.** Code does not ask "is the right arrow down", it asks about a named
action. Godot ships with built-in actions: `ui_left`, `ui_right`, `ui_up`, `ui_down`
(arrow keys) and `ui_accept` (Enter or Space). Using them means no input setup at all.
`Input.get_vector(...)` turns the four directions into one direction arrow.

**The editor, by purpose.** Panels can be moved and their exact place can differ
between versions, so learn them by what they are for:

- Where is my tree of nodes? The **Scene** panel (normally top left). The plus button
  adds a node.
- Where are my files? The **FileSystem** panel (normally bottom left). `res://` means
  "the project folder".
- Where do I change a node's settings? The **Inspector** (normally right). Select a
  node first.
- Where are a node's signals? The **Node** panel, a tab beside the Inspector.
- Where do I see or edit the game? The middle. Buttons at the top centre switch it
  between **2D**, **3D** and **Script**.
- Where do errors appear? The bottom panel: **Output** shows printed text and errors,
  **Debugger** shows errors with the file and line while the game runs. The script
  editor also shows the current error for the open file in red at its bottom edge and
  marks the line.
- How do I run it? The play buttons at the top right. F5 runs the whole project, F6
  runs only the scene you have open, F8 stops. The first F5 asks which scene is the
  main one.

**Collision basics.** A body or area needs a `CollisionShape2D` child, and that child
needs a shape picked in the Inspector (rectangle, circle). A yellow warning triangle
next to a node in the Scene panel usually means the shape is missing. An `Area2D`
detects bodies on its `body_entered` signal and other areas on `area_entered`; the
player here is a body, so the fallers use `body_entered`.

**Coordinates.** x grows to the right, y grows downward. "Falling" is adding to y. The
game window in this project is 720 by 540.

**Off camera first** (about an hour, once):

1. Install Godot 4, open it, create an empty project with the "Compatibility" renderer
   (it runs on any graphics card).
2. Add a `Node2D` root, add a `Polygon2D` child, draw four points with the polygon
   tool, press F6. You have drawn something.
3. Attach a script to a node with a `print("hello")` in `_ready`, run, find the text
   in Output.
4. Add a `Timer`, turn on Autostart, connect its `timeout` signal in the Node panel to
   your script, print something each time. That is signals.
5. Import the reference project (`example/project.godot`), press F5, play it, then
   read the three scripts. They are about 120 lines in total.
6. Stage the catch once (see "The catch") so the error panel is familiar.

## Before you film

- Install Godot 4 from the official Godot Engine site (standard build). Note the exact
  version shown in the title bar or the bottom of the editor; you will say it on camera
  and type it into prompts. The reference was run on 4.8.
- To see the reference: open Godot, choose Import in the Project Manager, pick
  `example/project.godot`, then press F5. If your Godot is newer than 4.8 it may ask to
  convert or update the project; accept.
- For filming, start a new empty project named "Shard Rush" (renderer: Compatibility).
  In Project Settings, Display, Window set the viewport width to 720 and height to
  540, and stretch mode to `canvas_items`.
- Editor font: in Editor Settings raise the code font size (about 20) and the editor
  display scale so text is readable in the recording.
- Have the two staged files open in a text editor: `example/catch/player_godot3.gd.txt`
  and `example/catch/main_godot3.gd.txt`.
- Start a fresh AI chat. Close anything with notifications.
- Optional headless check of the reference from a terminal, if the Godot program is on
  your path as `godot` (on Windows and macOS use the full path to the program):
  `godot --headless --path example --import` then
  `godot --headless --path example -s tests/test_game.gd` (expect 18 PASS lines and
  `0 failed`).

## Cold open (first 30 seconds)

The finished game running: the cyan square slides under a yellow shard, the score
ticks up, a red block lands on it, "Hit! Final score" appears, Enter restarts. Then cut
to the editor with a red error line and say: "An AI wrote most of this. Its first
answer did not run at all, for one reason you can prevent. I had never used this
engine before; here is the whole thing."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | Godot editor, empty project | What Godot is: free engine, a project is a folder of text files. Tour by purpose: tree, files, settings, errors, run. | Point at Scene, FileSystem, Inspector, bottom panel, play buttons. Say your exact Godot version. |
| 2 | 2:00-4:00 | AI chat, then editor building the player | Nodes and scenes in one minute: the player is a body with a drawing and a collision shape. Ask for a plan before code. | Send P1. Build `player.tscn` from the answer's node list (see "Reference solution" for the clicks). Paste the script. F6. Move with arrows. |
| 3 | 4:00-6:30 | AI chat, script editor with red error, bottom panel | The catch. A prompt without the version gets Godot 3 code. Read the error, do not guess. | Send P2 in a new chat. If it answers with Godot 3 code, paste it. Otherwise paste the staged file and say it is staged. Read the errors aloud. Send P3. Fix. F6 again. |
| 4 | 6:30-8:30 | Faller scene, then main scene | A second scene: one falling thing that is a shard or a block. The main scene holds the player, a timer and makes fallers. Instancing: one file, many copies. | Send P4. Build `faller.tscn` and `main.tscn`. Drag `player.tscn` into main. |
| 5 | 8:30-10:30 | Node panel with signals, script | Signals: the timer announces, main listens. Connect one in the editor, one in code. Green icon marks a connected function. | Connect `SpawnTimer.timeout` in the Node panel. Show the `connect` line in `spawn_faller`. F5, set main scene. Things fall. |
| 6 | 10:30-12:00 | HUD labels, game over, restart | A CanvasLayer keeps the interface on top. Game over is a flag that stops three things. Restart reloads the scene. | Send P5. Add the HUD nodes. F5. Collect, get hit, press Enter. |
| 7 | 12:00-13:30 | Game running, Inspector | Prove it: the steps under "Test it on camera". Change `speed` and `shard_chance` in the Inspector without touching code. | Run the test steps. Tweak two exported values. |
| 8 | 13:30-14:30 | Game, then the three scripts side by side | The one idea. Challenge. Next episode. | Say the closing lines. |

## Prompts

Replace `4.8` with the version you have installed, in every prompt.

**P1: plan and player**

> I am using Godot 4.8 (the standard build, GDScript, not C#). I am new to Godot.
> I want to make a small 2D game called Shard Rush in a 720x540 window: the player is a
> square moved with the arrow keys, things fall from the top, yellow shards give a
> point, red blocks end the game, Enter restarts.
> Rules for all your answers: Godot 4.8 only, no Godot 3 code. Built-in nodes only. No
> image or sound files: draw everything with Polygon2D or ColorRect. Use the built-in
> input actions ui_left, ui_right, ui_up, ui_down and ui_accept so I do not have to
> set up any input.
> First, list the scenes I need and the node tree of each (node type and name), in
> the order I should create them. Then give me only the player: the exact steps to
> build the player scene in the editor, and the full script for it. The player must
> stay inside the window. Do not write the rest yet.

A good answer has: three scenes (player, a falling object, main) or something close; a
player that is a `CharacterBody2D` with a `CollisionShape2D` and a visible shape; a
script that starts with `extends CharacterBody2D`, uses `Input.get_vector` or four
`is_action_pressed` checks, sets `velocity`, calls `move_and_slide()` with no
arguments, and clamps the position. If it uses an `Area2D` for the player and moves it
by changing `position`, that also works, but then fallers must use `area_entered`
instead of `body_entered`; tell it which you have. If it gives everything at once,
that is fine: use only the player part now.

**P2: the prompt that causes the catch (new chat, no version)**

> Write a Godot script for a 2D character that moves in four directions with the arrow
> keys.

You are hoping for a bad answer here. Godot 3 signs: `extends KinematicBody2D`,
`export var` without the `@`, `move_and_slide(velocity)`, `onready var`, `yield(`,
`connect("signal", self, "function_name")`. Many assistants now answer in Godot 4 even
without the version. If yours does, say so, and use the staged file.

**P3: the repair prompt**

> This script is for Godot 3. I am using Godot 4.8. Here is the script and the errors
> the Godot 4 editor shows. Convert it to Godot 4.8, tell me each line you changed and
> why, and do not change what the script does.
>
> (paste the script)
>
> (paste the red error text from the script editor or the Debugger)

A good answer changes exactly these things for the staged player: `KinematicBody2D` to
`CharacterBody2D`, `export var` to `@export var`, removes the script's own
`var velocity` (the body already has one), and `velocity = move_and_slide(velocity)` to
`move_and_slide()`. If it rewrites the whole script in a different style, ask again for
the smallest change.

**P4: falling things and the spawner**

> Still Godot 4.8, same rules. Now the falling things and the main scene.
> 1. A scene for one falling thing: an Area2D with a script. It has an exported
>    is_shard flag (true = yellow diamond to collect, false = red square to dodge) and
>    an exported fall_speed. It sets its own colour and shape in _ready, falls straight
>    down, and deletes itself when it is below the window.
> 2. The main scene: a dark ColorRect background, the player instance near the bottom,
>    and a Timer named SpawnTimer that makes a new falling thing at a random x every
>    0.6 seconds. About one in three is a shard.
> Tell me which signals to connect and how: connect the Timer's timeout signal in the
> editor, and connect each falling thing's body_entered signal in code when it is
> created, using the Godot 4 signal syntax. For now just print "shard" or "block"
> when the player touches one. Give me the node trees and the full scripts.

A good answer: `instantiate()` (not `instance()`), `randf_range` (not `rand_range`),
`faller.body_entered.connect(...)` (not a `connect` call with strings), `queue_free()`
when off screen, and a check that the body that entered is the player. If it connects
the signal inside the faller's own script instead and the faller calls a function on
main, that works too; the reference keeps all game rules in `main.gd`.

**P5: score, game over, restart**

> Still Godot 4.8. Finish the game.
> - A CanvasLayer named HUD with a Label named ScoreLabel (top left, "Score: 0") and a
>   Label named MessageLabel (centred, hidden at the start).
> - Touching a shard adds 1 to the score, updates the label and removes the shard.
> - Each point makes new things fall a little faster.
> - Touching a block ends the game: the player stops moving, nothing new spawns,
>   nothing scores any more, and the message shows the final score and "Press Enter to
>   play again".
> - Enter (ui_accept) after game over restarts by reloading the scene.
> Give me the node steps and the full main script.

A good answer has one `game_over` flag checked in the collision function, stops the
timer, tells the player to stop, and restarts with
`get_tree().reload_current_scene()`. If restart is built with a timer and `yield`, it
is Godot 3 again: send P3.

## Reference solution

Files in `example/` (a complete Godot project):

- `project.godot`: project settings: name, main scene, 720x540 window, Compatibility
  renderer.
- `player.tscn`, `player.gd`: the player scene and its script.
- `faller.tscn`, `faller.gd`: one falling thing.
- `main.tscn`, `main.gd`: the game: background, player, spawn timer, HUD, rules.
- `*.gd.uid`: small id files Godot creates next to each script. Keep them with the
  scripts; commit them.
- `.gitignore`: ignores `.godot/`, the editor's cache folder.
- `tests/test_game.gd`: an automated check that runs the real scenes without a window.
- `catch/player_godot3.gd.txt`, `catch/main_godot3.gd.txt`: staged Godot 3 versions.
- `preview/screenshot.png`: what the game looks like (720x540).

Run it: Import `example/project.godot` in the Project Manager, press F5.

Node trees to build on camera (type, then name):

```
player.tscn                      faller.tscn
CharacterBody2D  Player          Area2D  Faller
  Polygon2D  Body                  Polygon2D  Shape
  Polygon2D  Visor                 CollisionShape2D  (circle, radius 14)
  CollisionShape2D  (rectangle 36x36)

main.tscn
Node2D  Main
  ColorRect  Background   (720x540, dark, Mouse Filter: Ignore)
  Player                  (instance of player.tscn, at x 360, y 470)
  Timer  SpawnTimer       (Wait Time 0.6, Autostart on)
  CanvasLayer  HUD
    Label  ScoreLabel
    Label  MessageLabel   (hidden)
```

Editor clicks for the player, as a model for the others: Scene menu, New Scene; Other
Node; pick `CharacterBody2D`; rename to Player. In the Inspector set Motion Mode to
Floating (top-down movement, no floor). Add child `Polygon2D`, in the Inspector type
four points: (-18,-18), (18,-18), (18,18), (-18,18), and pick a colour. Add child
`CollisionShape2D`, set Shape to a new RectangleShape2D, size 36 by 36. Right click
Player, Attach Script, paste the code, save the scene as `player.tscn`.

`player.gd`, whole file:

```gdscript
extends CharacterBody2D

@export var speed: float = 320.0

const HALF_SIZE := 18.0

var alive := true


func _physics_process(_delta: float) -> void:
	if not alive:
		return

	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	velocity = direction * speed
	move_and_slide()

	var screen := get_viewport_rect().size
	position = position.clamp(
		Vector2(HALF_SIZE, HALF_SIZE),
		screen - Vector2(HALF_SIZE, HALF_SIZE)
	)
```

Point at: `extends CharacterBody2D` (the Godot 4 name); `get_vector` (four keys become
one direction, already evened out on diagonals); `velocity` is never declared because
the body owns it; `move_and_slide()` has empty brackets; `clamp` keeps the square in
the window.

The key part of `main.gd`:

```gdscript
func spawn_faller(is_shard: bool, at: Vector2) -> Area2D:
	var faller := FALLER_SCENE.instantiate()
	faller.is_shard = is_shard
	faller.fall_speed = start_fall_speed + speed_per_point * score
	faller.position = at
	faller.body_entered.connect(_on_faller_body_entered.bind(faller))
	add_child(faller)
	return faller


func _on_faller_body_entered(body: Node2D, faller: Area2D) -> void:
	if game_over or body != player:
		return
	if faller.is_shard:
		score += 1
		score_label.text = "Score: %d" % score
		faller.queue_free()
	else:
		end_game()
```

Point at: `instantiate()` makes a copy of the faller scene; the values are set before
`add_child`, so the faller's `_ready` sees them; `body_entered.connect(...)` is the
Godot 4 way to connect in code; `.bind(faller)` passes the faller along so the function
knows which one was touched; the first line of the handler is the guard that makes
"nothing scores after game over" true.

`end_game()` sets `game_over`, sets `player.alive = false`, stops the timer and shows
the message. `_unhandled_input` reloads the scene on `ui_accept` when `game_over` is
true.

A note for honesty on camera: while writing this reference, the first version of
`faller.gd` stored the polygon points in a `const` and Godot 4.8 refused it ("Assigned
value for constant ... isn't a constant expression"). The fix was to build the points
inside `_ready`. The error panel caught it in seconds, which is the point of the
episode.

## The catch

**The mistake:** the AI writes Godot 3 code for a Godot 4 project. It happens most when
the prompt does not name the version, and it can also slip into one function of an
otherwise correct answer later in a long chat.

**How it looks:** you paste the script and the script editor shows a red error at the
bottom and marks a line; the game will not start. With the staged player file, Godot
4.8 reported these, one stage at a time as each was fixed (the parser stops at the
first serious problem, so you see them in rounds):

1. `Parse Error: The "export" keyword was removed in Godot 4. Use an export annotation
   ("@export", "@export_range", etc.) instead.` (line 7)
2. After fixing that: `Parse Error: Could not find base class "KinematicBody2D".`
   (line 1)
3. After fixing that: `Parse Error: Member "velocity" redefined (original in native
   class 'CharacterBody2D')` and `Parse Error: Too many arguments for
   "move_and_slide()" call. Expected at most 0 but received 1.`
4. After fixing those: no errors, and the project's test script passes again.

The staged main file shows the rest of the family: `The "onready" keyword was removed
in Godot 4. Use the "@onready" annotation instead.`, `"yield" was removed in Godot 4.
Use "await" instead.`, `Invalid argument for "connect()" function: argument 2 should
be "Callable" but is "res://main.gd".`, and `Function "rand_range()" not found in base
self. Did you mean to use "randf_range()"?`.

**How to notice by reading, before you even paste:**

| Godot 3 (wrong here) | Godot 4 |
|---|---|
| `extends KinematicBody2D` | `extends CharacterBody2D` |
| `export var speed = 320` | `@export var speed = 320` |
| `onready var label = $Label` | `@onready var label = $Label` |
| `velocity = move_and_slide(velocity)` | `move_and_slide()` (uses the built-in `velocity`) |
| `timer.connect("timeout", self, "_on_timeout")` | `timer.timeout.connect(_on_timeout)` |
| `yield(get_tree().create_timer(1.0), "timeout")` | `await get_tree().create_timer(1.0).timeout` |
| `scene.instance()` | `scene.instantiate()` |
| `rand_range(a, b)` | `randf_range(a, b)` |

**The fix:** two habits. State the engine version in every prompt (P1 does; a standing
rule in the first message helps but repeat it, long chats drift). When an error
appears, copy the exact error text and the script into P3 instead of describing it.
Godot's messages for removed Godot 3 features often name the replacement; read them
before asking anything.

**If it does not happen on the day:** open `example/catch/player_godot3.gd.txt`, copy
all of it over the contents of `player.gd`, save. Say on camera: "The AI got it right
today, so this one is staged: it is the answer I would have got a while ago, and still
get when I forget the version." Read error 1, fix it by hand, show that error 2
appears, then use P3 for the rest. Afterwards restore `player.gd`. Use
`main_godot3.gd.txt` the same way if you want to show the signal and `yield` errors.

## Test it on camera

Run the project with F5. Expected results are from the reference on Godot 4.8 (see
"Verification status" for how each was observed).

1. Hold the right arrow for a moment. The square moves right at a steady speed
   (320 pixels a second: about 53 pixels in ten physics frames).
2. Keep holding right. The square stops flush with the right edge and does not leave
   the window (centre at x = 702 in a 720 wide window). Try all four edges.
3. Move under a yellow shard. Score goes from 0 to 1, the label changes, the shard
   disappears, the game continues.
4. Let a red block fall past without touching it. Nothing happens, and it is removed
   below the window (in the running game, open the Remote tab of the Scene panel and
   watch the list of fallers stay short).
5. Touch a red block. "Hit! Final score: 1" and "Press Enter to play again" appear,
   and no new things spawn.
6. Try to break it: after game over, hold an arrow key and sit under shards that are
   still falling. The square does not move and the score does not change.
7. Press Enter. A fresh game: score 0, things falling again.
8. Try to break it: press Enter during play, before game over. Nothing happens. (This
   one follows from the `if game_over and ...` line; it was read, not run.)

## The one idea

An AI's knowledge of a tool is a blend of every version it ever read about, like a
friend giving you directions from memory of a city that has since rebuilt its roads.
Tell it which version you are in, every time, and when the tool disagrees with the AI,
the tool's error message is the one that is right. Copy the message, do not paraphrase
it.

## Viewer challenge and next episode

Challenge: add three lives instead of instant game over. First prompt:

> I am using Godot 4.8, GDScript. Here are my main.gd and player.gd (pasted below).
> Change the game so the player has 3 lives: a block removes one life and the block
> disappears, the HUD shows the lives, and the game ends at 0. Change as little as
> possible and list the lines you changed.

Next episode: these squares and diamonds could use some real art. S6E04, game art
without an artist: sprites drawn by a few lines of code, and the rules to know before
using AI image tools in a game.

## Description, chapters, tags

- **Description:** A first game in the Godot 4 engine, built with an AI assistant by
  someone who had never opened Godot: nodes, scenes, GDScript, signals, a spawner, a
  score and a restart, with no art files. Includes the most common failure, AI writing
  Godot 3 code for Godot 4, and how to catch and fix it from the error panel.
- **Chapters:**
  - `0:00 The finished game`
  - `0:30 What Godot is and where things are`
  - `2:00 Nodes, scenes and the player`
  - `4:00 The catch: Godot 3 code in Godot 4`
  - `6:30 Falling things and the main scene`
  - `8:30 Signals`
  - `10:30 Score, game over, restart`
  - `12:00 Testing it and trying to break it`
  - `13:30 The one idea and a challenge`
- **Tags:** godot 4, godot tutorial, gdscript, first game, ai coding, game development,
  beginner game dev, 2d game

## Verification status

- **Run here:** Godot `4.8.stable.official.6b1d9928d`, the official Linux x86_64 build
  from the Godot Engine release downloads, run without a window (`--headless`) on the
  final files in `example/`:
  - `godot --headless --path example --import`: finished with exit code 0, no errors
    or warnings printed.
  - `godot --headless --path example --check-only --script res://player.gd` (and the
    same for `faller.gd` and `main.gd`): each printed only the engine banner, exit
    code 0.
  - `godot --headless --path example --quit-after 600`: the main scene ran 600 frames
    with the spawner active, printed only the banner, exit code 0.
  - `godot --headless --path example -s tests/test_game.gd`: 18 PASS lines, `0 failed`,
    exit code 0. This loads the real `main.tscn`, presses the real input actions and
    places fallers on the player. It is where the expected results of test steps 1 to
    7 come from (movement 53.3 px in ten frames, edge stop at x = 702.0, shard scores
    and is removed, missed block is removed off screen, block ends the game, no
    movement and no scoring after game over, Enter reloads to score 0).
  - With a real renderer (OpenGL through a software driver on a virtual display): the
    main scene ran 600 frames with exit code 0 and one warning about V-Sync from the
    virtual display; `preview/screenshot.png` was captured this way from the running
    scene, with fallers placed by a helper script for a clear picture.
  - The catch: each staged file was copied over the real script in a scratch copy of
    the project and checked with `--check-only`; the error texts quoted in "The catch"
    are what Godot 4.8 printed, in that order. After the four fixes to the staged
    player, the test script passed again.
- **Not run:** nobody played the game by hand with a keyboard, and the Godot editor
  window was never opened: the scenes were written as text files and loaded by the
  engine. So the editor click paths in "New to you?", "Before you film" and "Reference
  solution" (panel positions, menu names, the Node panel, the Remote tab, Motion Mode,
  the project-settings names) are written from knowledge of the Godot 4 editor, not
  exercised here; follow them once off camera and correct any that differ in your
  version. Test step 8 was read from the code, not run. Windows and macOS were not
  tried. Before filming: build the game from an empty project once by hand, and check
  how your version displays the staged errors in the script editor (the wording comes
  from the same engine, the placement on screen may differ).
- **Depends on the AI's answer:** whether P2 produces Godot 3 code at all (have the
  staged file ready); the node names and structure from P1, P4 and P5 (any structure
  that meets the "good answer" notes is fine; rename nodes to match the script the AI
  gave you, or tell it your names); whether it indents with tabs or spaces.
