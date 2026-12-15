# Lesson catalogue

58 lessons for beginners of any age, from about 8 up through teens and young adults, in five tracks. Younger learners should work with a parent or guardian. Every lesson has a hook, one concept, full code, an "Ask Sprocket" AI prompt, a "Sprocket Slip" (an AI mistake you catch), test steps, a challenge and a quiz question.

**Status: written and hand-traced, not yet run in Roblox Studio or Minecraft.** Each track file ends with verification notes listing what to test before recording.

## Roblox Studio Foundations (14 lessons)

File: `catalogue/01-roblox-foundations.md`

| ID | Lesson | Concept and build |
|---|---|---|
| rbx-01 | Hello, Studio! Your First Script | Learn what a script is and where it goes by making secret messages show up in the Output window with print. |
| rbx-02 | The Magic Brick | Learn that parts have properties by changing a floating brick's color, material, transparency and anchoring from code. |
| rbx-03 | Name It! Variables | Learn variables by building a brick control panel where changing one number resizes the whole brick. |
| rbx-04 | The Ghost Wall | Learn to write and call functions by building a wall that turns ghostly so you can walk through it, then turns solid again. |
| rbx-05 | Touch and Go | Learn events by connecting a function to Touched so a brick turns green and reports what touched it. |
| rbx-06 | The Speed Pad | Learn if statements by checking for a Humanoid so a pad speeds up players but ignores loose parts. |
| rbx-07 | Disco Floor | Learn while loops with task.wait by building a floor that changes color forever. |
| rbx-08 | Lava That Plays Fair | Learn debounce by building a lava brick that hurts once per second instead of dozens of times per touch. |
| rbx-09 | Make It Rain | Learn Instance.new by making a script that builds falling balls on its own and cleans them up. |
| rbx-10 | Rain Everywhere | Learn random numbers with math.random by making rainbow rain fall in a different spot every time. |
| rbx-11 | Color List Disco | Learn tables by storing a list of favorite colors and letting the disco floor pick from it. |
| rbx-12 | Runway Lights | Learn for loops over GetChildren by lighting up every part in a folder, one after another. |
| rbx-13 | Coin Collector | Learn leaderstats by building a scoreboard and coins that add to it when a player touches them. |
| rbx-14 | Capstone: Checkpoint Obby | Combine functions, events, if statements, loops and folders to build a small obby with lava and checkpoints. |

## Roblox Game Systems and Safety (12 lessons)

File: `catalogue/02-roblox-systems-and-safety.md`

| ID | Lesson | Concept and build |
|---|---|---|
| safe-01 | Two Computers, One Game | Learn that a game runs on a server and many clients by building one brick the server recolors for everyone and one brick a LocalScript changes only on your screen. |
| safe-02 | The Walkie-Talkie Button | Learn how a RemoteEvent lets a client ask the server to act by building a screen button that makes the server recolor a brick for everyone. |
| safe-03 | Never Trust the Client | Learn that the server must never trust numbers from a client by building a coin button where the server alone picks the amount. |
| safe-04 | Slow Down! Server Cooldowns | Learn per-player server cooldowns by limiting the coin button to one coin per second for each player. |
| safe-05 | Are You Really There? | Learn server sanity checks by building a treasure chest that only pays when the server measures the player standing close to it. |
| safe-06 | The Honest Shop | Learn that the server owns prices and balances by building a ProximityPrompt shop that sells a speed boost for 10 coins. |
| safe-07 | Save My Coins! | Learn to save and load with DataStoreService and pcall by making coins load on join and save on leave without wiping data on a failed load. |
| safe-08 | Clean Words Only | Learn to filter player text on the server with TextService and pcall by building a pet-name sign everyone can read. |
| safe-09 | The Referee Counts the Damage | Learn that the server decides health and damage by building a lava pad that takes 20 health per second with a per-player cooldown. |
| safe-10 | Keeping Secrets | Learn that secrets must live only on the server by building a code door where the server checks the guess and replies with FireClient. |
| safe-11 | Testing Like a Pro | Learn to test with a two-player local server and the Output window by proving a coin pad is fair for both players. |
| safe-12 | Capstone: The Safe Coin Shop | Combine server rewards, cooldowns, distance and price checks, server-to-client messages and safe saving into one coin-and-shop mini game. |

## Minecraft Java: Commands and Datapacks (12 lessons)

File: `catalogue/03-minecraft-datapacks.md`

| ID | Lesson | Concept and build |
|---|---|---|
| mc-01 | Commands Are Code | Learn that a command is an instruction with parts (name, target, details, coordinates) and build a five-command super start with a named Magic Wand. |
| mc-02 | Target Selectors - Picking Who | Learn how target selectors and filters choose who a command affects and build a pig party where only chosen pigs glow, float, and teleport. |
| mc-03 | Your First Datapack | Learn that a datapack is a folder with a pack.mcmeta file and build an empty pack that shows up in /datapack list. |
| mc-04 | Your First Function File | Learn that a function is a file of commands run in order and build a hello function you call with /function. |
| mc-05 | Load and Tick - Once or Forever | Learn the load tag (runs once) and the tick tag (runs 20 times a second) and build a pack that greets you and feeds you XP nonstop. |
| mc-06 | Scoreboards Are Variables | Learn that a scoreboard objective is a number you can set, add to, and remove from, and build an on-screen coin counter with a coin function. |
| mc-07 | Execute - If, Unless, As, At | Learn how execute makes decisions and chooses who and where, and build a gold block launch pad. |
| mc-08 | A Custom Crafting Recipe | Learn that a recipe is a JSON file with a pattern, a key, and a result, and build a dirt-to-diamond crafting recipe. |
| mc-09 | A Loot Table | Learn how a loot table picks random items using rolls and weights and build a treasure table with a rare diamond. |
| mc-10 | Advancements as Triggers | Learn that an advancement can watch for a player action and run a function, and build Cookie Power, a speed boost every time you eat a cookie. |
| mc-11 | Timers and Cooldowns | Learn that a cooldown is a score counting down each tick and build a right-click Zap Wand with a 5 second recharge. |
| mc-12 | Capstone - Coin Rush | Learn how a start function, tick loop, timer, score, and ending fit together and build Coin Rush, a 60 second coin-collecting minigame datapack. |

## AI Sidekick Skills (10 lessons)

File: `catalogue/04-ai-sidekick-skills.md`

| ID | Lesson | Concept and build |
|---|---|---|
| ai-01 | What Is an AI Sidekick? | Learn that an AI assistant predicts likely text and can sound sure while being wrong, while building a block that turns blue and prints hello. |
| ai-02 | The Prompt Recipe: What, Where, How | Learn to write a prompt that says what you want, where it goes, and how you will test it, while building a pad that turns green when touched. |
| ai-03 | Explain It Like I Am Ten | Learn to ask for a line-by-line explanation and explain it back in your own words, while building a ghost block that fades out and returns. |
| ai-04 | Spot the Made-Up Answer | Learn to check that a property or function really exists before trusting it, while building a glowing neon lantern block. |
| ai-05 | Debugging Together | Learn to report a bug with the exact red error, what you expected, and what happened, while building a speed boost pad. |
| ai-06 | Small Steps Beat Giant Asks | Learn to ask for one small piece, test it, and then ask for the next, while building a door that opens on touch and closes again. |
| ai-07 | Keep It Private | Learn what is safe to share with an AI assistant and what you never type, while building a welcome message that uses a made-up nickname. |
| ai-08 | You Are the Boss | Learn that the AI gives ideas and you decide, including saying no to extras, while building a coin that disappears when collected. |
| ai-09 | Honest Work | Learn when AI help is fine, when it is cheating, and how to say what you got help with, while building an honest credits list. |
| ai-10 | Train Your Own Brain | Learn to try first for five minutes, then ask, then rewrite the answer from memory, while building a countdown launch pad. |

## Bug Hunters (10 lessons)

File: `catalogue/05-bug-hunters.md`

| ID | Lesson | Concept and build |
|---|---|---|
| bug-01 | The Case of the Brick With the Wrong Name | Spelling and capital letters: the viewer fixes a part name with one wrong capital letter that causes a 'not a valid member' runtime error. |
| bug-02 | The Case of the Brick That Would Not Burn | Unclosed blocks: the viewer adds the missing 'end' that stops a lava brick script from running at all (syntax error). |
| bug-03 | The Case of the Door That Wanted Three Knocks | Assign versus compare: the viewer changes '=' to '==' inside an if so a click-counting door script can run (syntax error in Luau). |
| bug-04 | The Case of the Nil Surprise | Nil values: the viewer adds an 'if humanoid then' check so a Touched script stops crashing when a non-player part touches the brick (runtime error). |
| bug-05 | The Case of the Loop That Froze Studio | Loops that never yield: the viewer adds task.wait inside a while-true loop that freezes Studio until the script times out. |
| bug-06 | The Case of the Brick That Paid Too Much | Repeated events: the viewer adds a debounce so a coin brick gives one coin per visit instead of many (logic bug, no error). |
| bug-07 | The Case of the Missing Number Zero | Off-by-one: the viewer changes a for loop to start at 1 because Luau tables have nothing at index 0 (runtime error from a nil item). |
| bug-08 | The Case of the Script That Never Woke Up | Wrong kind of script: the viewer swaps a LocalScript inside a Workspace part for a Script so correct code actually runs. |
| bug-09 | The Case of the Scoreboard That Was Never There | Use before create: the viewer adds the missing 'scoreboard objectives add' command so Minecraft Java 26.4 scoreboard commands stop failing. |
| bug-10 | The Case of the Glowing Everything | Target selectors: the viewer narrows a bare @e to @e[type=minecraft:sheep] so a Minecraft Java 26.4 command stops hitting every entity (logic bug). |

## Suggested release order

Alternate tracks so the channel is not one long course: rbx-01 to rbx-04, then ai-01 and ai-02, then bug-01, then continue Roblox Foundations with an AI or Bug Hunters episode every third upload. Start Minecraft (mc-01) as a second playlist once the first ten videos are out. Roblox Systems and Safety needs Foundations finished first.
