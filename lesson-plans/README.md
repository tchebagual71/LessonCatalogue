# Lesson plans (the show you film)

Shooting plans for an educational channel about **using AI for everyday things and for
making games**. You record the narration and the screen; each plan tells you what to
build, what to type to the AI, what to show, what to say, and how to prove on camera
that it works.

Audience: anyone who wants to learn to code and make things with AI. Teens and adults,
complete beginners welcome. Not directed at children. Tone: a friend who is one step
ahead showing how they actually do it, mistakes included.

The older `catalogue/` (58 short lessons from the kids' classes) is the source material
for the Roblox and Minecraft series here. `episodes/` and `pipeline/` are the earlier
auto-video experiment; the uploader, captions and checks there can still be reused.

## How to use a plan

1. Read `plan.md` top to bottom once. Do the "Before you film" checklist.
2. Build the example yourself off camera first, using the prompts in the plan. AI
   answers differ every time; `example/` holds a reference solution that was run
   (see each plan's "Verification status"), so you always have a working fallback.
3. Film segment by segment. Talking points are prompts for you, not a script.
4. Do the "Test it on camera" steps for real. If something behaves differently from the
   plan, that is good footage: show it, fix it, and update the plan.

## Format rules (for whoever writes or edits plans)

- One folder per episode: `<series>/eNN-slug/plan.md` plus `example/` with every file
  the viewer ends up with. Follow `TEMPLATE.md` exactly: same headings, same order.
- The example must really work. Run it, write tests where they make sense, and record
  exactly what was run under "Verification status". Never write "tested" for something
  that was not run. Roblox Studio and Minecraft cannot be run by the writing tools, so
  those plans say so and list what to confirm before filming.
- Prompts are written to work with any capable AI assistant. Do not depend on one
  product's buttons or menus, and do not state prices, limits or model names.
- Every episode has a "catch": a real kind of mistake AI makes on this task, how to
  notice it, and how to fix it. If the AI does not make it on the day, the plan gives a
  staged version; say on camera that it is staged.
- No web addresses in plans; name the official site or docs page in words. No secrets in
  examples: keys come from environment variables. Nothing that touches files or sends
  anything without a dry run first.
- Original games only: genres and mechanics are fine, copies of existing games are not.
- Roblox code is current Luau (`task.wait`, never `wait`/`spawn`). Minecraft is Java
  Edition, pinned to the version at the top of `catalogue/03-minecraft-datapacks.md`.

## Syllabus

Runtime target for every episode: 8 to 15 minutes.

### Series 1: Working with AI (`1-working-with-ai/`)
The habits everything else relies on. Each one builds something small and real.

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S1E01 | e01-how-i-ask | How I actually ask an AI for code | Bill splitter, one HTML file |
| S1E02 | e02-never-trust-always-test | Never trust, always test | Python date/"days until" helper with tests that catch a wrong answer |
| S1E03 | e03-make-it-explain | Make it explain code you did not write | Password-strength checker (JS), explained line by line then changed |
| S1E04 | e04-debug-loop | The debug loop: error message to fix | Broken Python word counter, fixed step by step |
| S1E05 | e05-give-it-context | Context is everything: project briefs | A project brief file that makes answers consistent; small recipe scaler |
| S1E06 | e06-what-not-to-paste | What never to paste, and keeping keys safe | Script that reads a key from the environment, plus a secret scanner |

### Series 2: AI for everyday things (`2-everyday-ai/`)

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S2E01 | e01-meal-planner | Week of dinners and one grocery list | Python meal planner from a recipes file |
| S2E02 | e02-messy-spreadsheet | Fix a messy spreadsheet | CSV cleaner and monthly spending summary |
| S2E03 | e03-tidy-folder | Tidy a chaotic downloads folder, safely | File organizer with dry run and undo log |
| S2E04 | e04-flashcards | Turn your notes into a quiz | Flashcard web app, one HTML file, saves progress |
| S2E05 | e05-trip-planner | Plan a trip and check the facts | Itinerary and packing list builder; what AI cannot know |
| S2E06 | e06-weekly-report | Automate a boring weekly report | CSV to formatted HTML report |
| S2E07 | e07-habit-tracker | A habit tracker that is yours | Web page with streaks, saved in the browser |
| S2E08 | e08-game-night | Game night trivia machine | Trivia game from a question file, with scoring |

### Series 3: Make games in your browser (`3-browser-games/`)
No installs: one HTML file and a browser. Three small original games.

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S3E01 | e01-first-game | Your first game in 15 minutes | "Star Catcher": move, catch, score |
| S3E02 | e02-lives-and-difficulty | Lives, speed-up, game over, restart | Star Catcher, finished |
| S3E03 | e03-juice | Sound and juice | Star Catcher with sound, particles, screen shake |
| S3E04 | e04-tile-maze | A maze from a grid of numbers | "Lantern Maze": tile map, walls, collectables |
| S3E05 | e05-enemies | Enemies that think (a little) | Lantern Maze with patrol and chase states |
| S3E06 | e06-platformer | Jumping feels: gravity and collisions | "Moss Hopper": platformer movement |
| S3E07 | e07-levels-as-data | Levels as data | Moss Hopper with levels in JSON and a level select |
| S3E08 | e08-ship-it | Put your game online for friends | Publishing a static game with GitHub Pages |

### Series 4: Roblox games with AI (`4-roblox/`)
Built from the Roblox tracks in `catalogue/`.

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S4E01 | e01-studio-and-first-script | Studio tour and your first script | Output messages, a part changed from code |
| S4E02 | e02-events-and-pads | Events: things that happen when you touch them | Speed pad and ghost wall |
| S4E03 | e03-obby-essentials | Obby essentials | Fair lava (debounce) and checkpoints |
| S4E04 | e04-coins-and-leaderboard | Coins and a leaderboard | leaderstats and collectable coins |
| S4E05 | e05-client-and-server | Client, server, and why cheaters win | RemoteEvent done wrong, then right |
| S4E06 | e06-shop | A shop players cannot cheat | Server-checked purchases |
| S4E07 | e07-saving | Saving progress | DataStore with pcall and safe loading |
| S4E08 | e08-hud | A HUD: showing coins on screen | ScreenGui that follows the server value |
| S4E09 | e09-round-loop | A round-based mini-game | Lobby, round timer, winner |
| S4E10 | e10-publish | Publish and playtest | Text filtering, final checklist |

### Series 5: Minecraft datapacks with AI (`5-minecraft/`)
Built from `catalogue/03-minecraft-datapacks.md`.

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S5E01 | e01-commands-and-selectors | Commands and target selectors | Chat commands that pick exactly who |
| S5E02 | e02-first-datapack | Your first datapack | A pack that loads and says hello |
| S5E03 | e03-load-and-tick | Functions that run by themselves | load and tick tags |
| S5E04 | e04-scoreboards | Scoreboards and execute | Coins, conditions, a launch pad |
| S5E05 | e05-loot-recipes-advancements | Loot, recipes, advancements | Custom drops and a custom recipe |
| S5E06 | e06-coin-rush | Capstone: a mini-game | Timed coin rush game |

### Series 6: Level up (`6-level-up/`)
New tools and ideas, for the presenter as much as the viewer.

| Ep | Folder | Episode | Example you build |
|---|---|---|---|
| S6E01 | e01-git-safety-net | Git: the undo button for everything | A repo, commits, undoing an AI's bad change |
| S6E02 | e02-coding-agents | Coding agents: AI that works in your folder | A task brief, review of the diff, guard rails |
| S6E03 | e03-godot-first-game | Your first Godot game with AI | Small 2D Godot 4 game in GDScript |
| S6E04 | e04-art-without-an-artist | Game art without an artist | Sprites drawn by code; rules for AI-made art |
| S6E05 | e05-talking-npc | An NPC that talks back | Text adventure with an LLM-backed character and a no-key fallback |
| S6E06 | e06-procedural-worlds | Worlds from a seed | Procedural dungeon generator |
| S6E07 | e07-robot-playtester | A robot that playtests your game | Automated browser test of a web game |
| S6E08 | e08-balance-by-simulation | Balance a game with 10,000 fake players | Monte Carlo simulation of a loot or combat rule |
| S6E09 | e09-design-doc | From idea to plan: a one-page design doc | Design doc and task list for a small game |
