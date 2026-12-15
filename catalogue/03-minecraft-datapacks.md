# Track 03: Minecraft Java Edition - Commands and Datapacks

**Version pin: Minecraft Java Edition 26.4. Datapack pack format 129.**

This track is for **Java Edition**, not Bedrock Edition. Bedrock (phones, tablets, consoles, and the Windows "Bedrock" app) uses different commands and different add-on files. The lessons here will not work there.

**Who it is for:** beginners of any age, from about 8 up. Kids, teens and adults who play Minecraft Java Edition and want to bend it with commands and datapacks. Younger learners: work through this with a parent or guardian, for example for finding the world folder and editing files.

**On another version?** Type `/version` in chat. If it does not say 26.4, check three things before you copy code: the pack format number for your version, the folder names inside `data`, and the loot table field names (they changed in 26.3).

No Java programming here and no mods. Just commands, function files, and small JSON files.

## What you need

- Minecraft Java Edition 26.4.
- A world just for coding. Make a new world: Game Mode **Creative**, **Allow Commands: ON**. A Superflat world is best (lots of open space).
- A plain text editor. Notepad on Windows works. TextEdit on Mac works if you choose Format > Make Plain Text. A code editor is nicer, if you want to set one up.
- Turn on file extensions on your computer, so `hello.mcfunction` does not secretly become `hello.mcfunction.txt`.

## Where the datapacks folder is

Each world has its own `datapacks` folder.

- **Windows:** `%appdata%\.minecraft\saves\YOUR WORLD NAME\datapacks`
- **Mac:** `~/Library/Application Support/minecraft/saves/YOUR WORLD NAME/datapacks`
- **Shortcut inside the game:** Singleplayer > click your world > Edit > Open World Folder. Then open `datapacks`.

## How the lessons fit together

- Lessons mc-01 and mc-02 are typed in chat. No files.
- Lessons mc-03 to mc-11 grow ONE datapack called `kidcode_pack`. Its namespace is `kidcode`.
- Lesson mc-12 makes a second datapack called `coin_rush`.
- In chat, commands start with `/`. Inside function files they do NOT.
- Sprocket is our robot sidekick. Sprocket is friendly and fast, but not always right. Every lesson has a **Sprocket Slip** for you to catch.
- **AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account.**

---

## mc-01: Commands Are Code

### Hook
What if you could type one line and fly 20 blocks into the sky? You can. That line is code.

### You will learn
A command is an instruction with parts: the command name, who it is for, and the details.

### You will build
A "super start" set of five commands: a hello message, a stack of cookies, a sky jump, a trip to an exact spot, and a named Magic Wand.

### Before you start
- Prerequisites: none.
- Open your coding world (Creative, Allow Commands ON).
- Press `T` to open chat. Press `F3` to see your coordinates (the line that starts with `XYZ`).
- No files in this lesson.

### The code

**Type in chat (one line at a time):**

```mcfunction
/say Hello! I am learning to code.
/give @s minecraft:cookie 5
/tp @s ~ ~20 ~
/tp @s 0 100 0
/give @s minecraft:stick[minecraft:custom_name={text:"Magic Wand",color:"light_purple",italic:false}]
```

### How it works
- `/say` prints a message in chat for everyone in the world.
- `/give @s minecraft:cookie 5` has three parts: who (`@s` means "me"), what (`minecraft:cookie`), how many (`5`).
- Coordinates are three numbers: X (east and west), Y (up and down), Z (north and south).
- `~` means "from where I am now". So `~ ~20 ~` means same X, 20 blocks up, same Z.
- `0 100 0` has no `~`, so it is an exact spot in the world.
- The square brackets after `minecraft:stick` hold **item components**. They are extra facts about the item, like its name.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a Creative world with commands on. I want one /give command that gives me a diamond sword named "Dragon Blade" in gold text. Please use the item component syntax with square brackets, not the old NBT curly-bracket syntax. I will test it by typing it in chat and reading the item name. Please explain each part of the command.

### Sprocket Slip
Sprocket writes:

```mcfunction
/give @p diamond_sword{display:{Name:'{"text":"Dragon Blade","color":"gold"}'}} 1
```

How to notice: there are curly brackets `{ }` right after the item name, and the word `display`. That is the old way, from before version 1.20.5. In 26.4 the chat box turns the command red and it will not run.

The correct version for 26.4:

```mcfunction
/give @p minecraft:diamond_sword[minecraft:custom_name={text:"Dragon Blade",color:"gold",italic:false}] 1
```

### Test it
1. Type the `/say` line. Expected: your message shows in chat with your name in front.
2. Type the cookie line. Expected: 5 cookies in your inventory.
3. Type `/tp @s ~ ~20 ~`. Expected: you pop 20 blocks up. In Creative you float down safely or can fly.
4. Type `/tp @s 0 100 0`. Expected: F3 shows XYZ close to `0 100 0`.
5. Type the wand line. Expected: a stick named Magic Wand in light purple letters.

### Common mistake
Typing `~20` with a space, like `~ 20`. The game reads that as too many numbers. Keep the `~` and the number stuck together: `~20`.

### Safety and kindness note
Only run commands in your own world. On a shared world or server, ask the owner first.

### Challenge
Teleport yourself 5 blocks east and 3 blocks up in one command. Hint: east is the X number getting bigger.

### Quick quiz
**Q:** What does `~` mean in a coordinate?
**A:** "Start from where I am right now."

---

## mc-02: Target Selectors - Picking Who

### Hook
Six pigs. One command. Only two of them float into the air. How does the game pick which ones?

### You will learn
A target selector picks WHO a command happens to, and filters in square brackets make the pick more exact.

### You will build
A pig party: summon pigs, make the near ones glow, make two random ones float, and bring the nearest one to you.

### Before you start
- Prerequisites: mc-01.
- Stand in an open, flat place in your coding world.
- No files in this lesson.

### The code

**Type in chat. Run the first line 6 times (press the Up arrow in chat to repeat it):**

```mcfunction
/summon minecraft:pig
```

**Then type these, one at a time:**

```mcfunction
/effect give @e[type=minecraft:pig,distance=..10] minecraft:glowing 10
/effect give @e[type=minecraft:pig,limit=2,sort=random] minecraft:levitation 3
/tp @e[type=minecraft:pig,limit=1,sort=nearest] @s
/give @p minecraft:carrot 3
/say Hello @a
```

### How it works
- `@s` is yourself. `@p` is the nearest player. `@a` is all players. `@e` is every entity (pigs, items, arrows, you).
- `type=minecraft:pig` keeps only pigs.
- `distance=..10` keeps only things 10 blocks away or closer. The two dots mean "up to".
- `limit=2` keeps only 2. `sort=random` picks them by chance. `sort=nearest` picks the closest first.
- `@e` with no filters means EVERYTHING, so always add filters to `@e`.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a Creative world with some cows and pigs near me. I want one command that gives the glowing effect to only the 3 cows closest to me, and only if they are within 15 blocks. Please use Java target selector arguments. I will test it by standing near the animals and counting how many glow. Please explain each selector argument.

### Sprocket Slip
Sprocket writes:

```mcfunction
/effect @e[type=cow,r=15,c=3] glowing 10
```

How to notice: `r=` and `c=` are Bedrock Edition selector words. Java does not know them, so the command turns red. Also, Java needs the word `give` after `/effect`.

The correct version for Java 26.4:

```mcfunction
/effect give @e[type=minecraft:cow,distance=..15,limit=3,sort=nearest] minecraft:glowing 10
```

### Test it
1. Summon 6 pigs. Expected: 6 pigs around you.
2. Run the glowing line. Expected: pigs within 10 blocks get a white outline for 10 seconds.
3. Run the levitation line. Expected: exactly 2 pigs float up for 3 seconds, then drop.
4. Run the `/tp` line. Expected: the closest pig jumps to where you stand.
5. Run `/say Hello @a`. Expected: chat shows Hello and the name of every player.

### Common mistake
Writing `distance=10`. That means EXACTLY 10 blocks away, which almost never matches. Use `distance=..10` for "10 or closer".

### Safety and kindness note
Never run `/kill @e` with no filters. It removes everything in the world, including pets and you.

### Challenge
Make every pig that is MORE than 5 blocks away glow. Hint: the dots can go on the other side of the number.

### Quick quiz
**Q:** Which selector means "all players"?
**A:** `@a`

---

## mc-03: Your First Datapack

### Hook
Today you make a folder, and Minecraft treats it like part of the game. No mods. Just a folder and one tiny file.

### You will learn
A datapack is a folder with a `pack.mcmeta` file that tells Minecraft "I am a pack, and here is the version I am made for".

### You will build
An empty but real datapack called `kidcode_pack` that shows up in the game's datapack list.

### Before you start
- Prerequisites: mc-01.
- Open your world's `datapacks` folder (see the top of this track).
- Make these folders and this file. Names are all lowercase.

```text
datapacks/
  kidcode_pack/
    pack.mcmeta
    data/
```

(`data` is an empty folder for now.)

### The code

**File: `datapacks/kidcode_pack/pack.mcmeta`**

```json
{
  "pack": {
    "description": "My first datapack",
    "min_format": 129,
    "max_format": 129
  }
}
```

**Type in chat:**

```mcfunction
/reload
/datapack list
```

### How it works
- `pack.mcmeta` is a JSON file. JSON is a tidy way to write facts with curly brackets, quotes, and commas.
- `description` is the text people see for your pack.
- `min_format` and `max_format` say which pack format numbers the pack is made for. Version 26.4 uses 129, so both say 129.
- The `data` folder is where all your code will live.
- `/reload` tells the game to read every datapack again. `/datapack list` shows which packs are on.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). I am making my first datapack in a folder called kidcode_pack. Please write the pack.mcmeta file for this exact version. I know newer versions use min_format and max_format, so please tell me which fields you are using and why. I will test it by typing /reload and then /datapack list. Please explain each line.

### Sprocket Slip
Sprocket writes:

```json
{
  "pack": {
    "pack_format": 48,
    "description": "My first datapack"
  }
}
```

How to notice: there is one `pack_format` number, and it is 48. That was right for version 1.21. Since version 1.21.9 the game wants `min_format` and `max_format`, and 26.4 is format 129. With the old file the pack will not load correctly.

The correct version for 26.4:

```json
{
  "pack": {
    "description": "My first datapack",
    "min_format": 129,
    "max_format": 129
  }
}
```

### Test it
1. Save `pack.mcmeta`. Check the file name is not `pack.mcmeta.txt`.
2. In the game, type `/reload`.
3. Type `/datapack list`.
4. Expected: the list of enabled packs includes `[file/kidcode_pack]`. Hover your mouse over it to see "My first datapack".
5. If it shows under available packs instead, type `/datapack enable "file/kidcode_pack"`.

### Common mistake
Putting a folder inside a folder by accident, like `datapacks/kidcode_pack/kidcode_pack/pack.mcmeta`. The `pack.mcmeta` file must sit directly inside `kidcode_pack`.

### Safety and kindness note
Only add datapacks to your own worlds, and only packs you made yourself or packs from someone you trust. Younger learners: have a parent or guardian check any pack you did not make.

### Challenge
Change the description to your own pack slogan and make it show in the list. Hint: you need to save the file and do one command again.

### Quick quiz
**Q:** Which file makes a folder count as a datapack?
**A:** `pack.mcmeta`

---

## mc-04: Your First Function File

### Hook
Typing three commands is fine. Typing them fifty times is boring. Let's save them in a file and run them all with one line.

### You will learn
A function is a text file full of commands that run top to bottom when you call its name.

### You will build
A `hello` function that says hi, gives you cookies, and makes you fast.

### Before you start
- Prerequisites: mc-03 (you have `kidcode_pack` working).
- Add the new folders and file. The folder is called `function` (no s).

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (from mc-03, no change)
    data/
      kidcode/
        function/
          hello.mcfunction              (new)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/function/hello.mcfunction`**

```mcfunction
# My first function. Lines that start with # are notes for humans.
say Hello from my first function!
give @s minecraft:cookie 3
effect give @s minecraft:speed 10 1
```

**Type in chat:**

```mcfunction
/reload
/function kidcode:hello
```

### How it works
- `kidcode` is your **namespace**. It is like your last name for code, so your files do not mix with anyone else's.
- The file `function/hello.mcfunction` gets the name `kidcode:hello`.
- Commands in a function file have NO slash at the start.
- The game runs the lines in order, from the top down.
- `@s` inside the function is whoever ran it. When you type `/function`, that is you.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). I have a working datapack called kidcode_pack with the namespace kidcode. I want a function called party that gives me 5 firework rockets and the night vision effect for 30 seconds. Please tell me the full path where the file goes, using the folder names for version 26.4. I will test it with /reload and /function kidcode:party. Please explain each line.

### Sprocket Slip
Sprocket says: "Save it at `kidcode_pack/data/kidcode/functions/party.mcfunction`."

How to notice: the folder is spelled `functions` with an s. That was the name before version 1.21. In 26.4 the game looks in `function`, so it never finds the file. `/function kidcode:party` will not even show up when you press Tab.

The correct path for 26.4:

```text
kidcode_pack/data/kidcode/function/party.mcfunction
```

### Test it
1. Save `hello.mcfunction`.
2. Type `/reload`.
3. Type `/function kidcode:hello` (press Tab while typing and the game should offer the name).
4. Expected: a chat message, 3 cookies, the Speed effect for 10 seconds, and a line saying 3 commands ran.

### Common mistake
Leaving the `/` in front of a line in the function file. The game then refuses to load that function. Delete the slashes, save, and `/reload`.

### Safety and kindness note
Read every line of a function before you run it, even one Sprocket wrote. It is your world, so you decide what runs in it.

### Challenge
Add a line so the function also teleports you 10 blocks up. Hint: you did this in mc-01 with `~`.

### Quick quiz
**Q:** In a function file, do commands start with a slash?
**A:** No.

---

## mc-05: Load and Tick - Once or Forever

### Hook
Your XP bar is about to fill up all by itself. Nobody is typing anything. Who is running the code?

### You will learn
A function in the `load` tag runs once when packs load, and a function in the `tick` tag runs 20 times every second.

### You will build
A pack that says "loaded!" once, and then feeds you XP nonstop.

### Before you start
- Prerequisites: mc-04.
- Add four new files. Look closely: the two tag files go under `data/minecraft`, not `data/kidcode`.

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/
        tags/
          function/
            load.json                   (new)
            tick.json                   (new)
      kidcode/
        function/
          hello.mcfunction              (no change)
          load.mcfunction               (new)
          tick.mcfunction               (new)
```

### The code

**File: `datapacks/kidcode_pack/data/minecraft/tags/function/load.json`**

```json
{
  "values": [
    "kidcode:load"
  ]
}
```

**File: `datapacks/kidcode_pack/data/minecraft/tags/function/tick.json`**

```json
{
  "values": [
    "kidcode:tick"
  ]
}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/load.mcfunction`**

```mcfunction
# Runs one time, when datapacks load.
tellraw @a {text:"Kidcode pack loaded!",color:"green"}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/tick.mcfunction`**

```mcfunction
# Runs 20 times every second.
xp add @a 1 points
```

**Type in chat:**

```mcfunction
/reload
```

### How it works
- A **tag** is a list. `load.json` is the list of functions to run once. `tick.json` is the list to run every tick.
- A **tick** is one heartbeat of the game. There are 20 ticks in one second.
- The two tag files live in the `minecraft` namespace because they are the game's own special lists. Your functions still live in `kidcode`.
- `tellraw` sends a fancy chat message. The part in curly brackets sets the words and the color.
- `xp add @a 1 points` gives 1 XP point. At 20 times a second, that is 20 points every second.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack is kidcode_pack with namespace kidcode. I want one function to run once when the pack loads and one function to run every tick. Please give me the full paths of the two tag files and their JSON, using the folder names for version 26.4. I will test with /reload and watch chat and my XP bar. Please explain why the tag files go where they go.

### Sprocket Slip
Sprocket says: "Put the tick tag at `kidcode_pack/data/kidcode/tags/function/tick.json`."

How to notice: the path says `data/kidcode/tags`. That makes a new tag called `#kidcode:tick`. The game only runs the special tag `#minecraft:tick` by itself. So nothing happens, and there is no error message to help you.

The correct path for 26.4:

```text
kidcode_pack/data/minecraft/tags/function/tick.json
```

### Test it
1. Save all four files.
2. Type `/reload`.
3. Expected: green text "Kidcode pack loaded!" shows one time.
4. Expected: your XP bar keeps filling and your level number keeps climbing.
5. To stop the XP, put a `#` at the start of the `xp` line, save, and `/reload`.

### Common mistake
"My load message did not show when I opened the world!" That is normal. Load runs before you finish joining, so nobody is there to read it. Type `/reload` and you will see it.

### Safety and kindness note
Tick functions run forever. Keep them small so you do not slow down a world other people are playing in.

### Challenge
Make the tick function show a tiny green sparkle at every player instead of giving XP. Hint: look up the `particle` command and the particle called `minecraft:happy_villager`. You will also want `execute at @a run` in front (we meet it properly in mc-07).

### Quick quiz
**Q:** How many times does a tick function run in one second?
**A:** 20

---

## mc-06: Scoreboards Are Variables

### Hook
Games remember things: your coins, your lives, your high score. Where does Minecraft keep a number? On a scoreboard.

### You will learn
A scoreboard objective is a named number for each player that you can set, add to, and take away from.

### You will build
A gold "Coins" counter on the side of the screen, and a `coin` function that pays you one coin each time you run it.

### Before you start
- Prerequisites: mc-05.
- One file changes and one is new.

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/
        tags/
          function/
            load.json                   (no change)
            tick.json                   (no change)
      kidcode/
        function/
          hello.mcfunction              (no change)
          load.mcfunction               (changed)
          tick.mcfunction               (no change)
          coin.mcfunction               (new)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/function/load.mcfunction`** (whole file, replace the old one)

```mcfunction
# Runs one time, when datapacks load.
scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
scoreboard objectives setdisplay sidebar coins
tellraw @a {text:"Kidcode pack loaded!",color:"green"}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/coin.mcfunction`**

```mcfunction
# Pay one coin to whoever runs this.
scoreboard players add @s coins 1
tellraw @s {text:"Ka-ching! +1 coin",color:"gold"}
```

**Type in chat to play with the number:**

```mcfunction
/reload
/scoreboard players set @s coins 10
/scoreboard players add @s coins 5
/scoreboard players remove @s coins 3
/scoreboard players get @s coins
/function kidcode:coin
```

### How it works
- `scoreboard objectives add coins dummy` makes a new number called `coins`. `dummy` means only commands can change it.
- The part in curly brackets is the nice name shown on screen.
- `setdisplay sidebar coins` shows it on the right side of the screen.
- `set` makes the number exactly that. `add` makes it bigger. `remove` makes it smaller.
- The objective is made in `load`, so it exists before any other function uses it. If it already exists, that line just does nothing.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack kidcode_pack has a scoreboard objective called coins (type dummy), created in my load function. I want a command that says "You are rich!" only when my coins score is 10 or more. I will test it by setting my score to 9 and then to 10. Please use current Java syntax and explain each part.

### Sprocket Slip
Sprocket writes:

```mcfunction
/scoreboard players test @s coins 10 *
```

How to notice: `scoreboard players test` was removed from Java a long time ago (version 1.13). The word `test` turns red in chat. And it never said what to DO when the test passes.

The correct version for 26.4:

```mcfunction
/execute if score @s coins matches 10.. run say You are rich!
```

(`10..` means "10 or more". We learn `execute` properly in the next lesson.)

### Test it
1. Save both files and type `/reload`. Expected: the green loaded message.
2. Type the `set` line. Expected: a gold "Coins" box on the right side of the screen with your name and 10.
3. Type the `add` line. Expected: 15. Type the `remove` line. Expected: 12.
4. Type the `get` line. Expected: chat tells you that you have 12.
5. Type `/function kidcode:coin`. Expected: "Ka-ching!" and the number goes to 13.

### Common mistake
Using a score before the objective exists. You get "Unknown scoreboard objective". Fix: make sure the `scoreboard objectives add` line is in `load.mcfunction`, then `/reload`.

### Safety and kindness note
On a shared world, do not change other players' scores without asking. It is their number.

### Challenge
Make a second objective that counts your jumps all by itself. Hint: instead of `dummy`, use the criterion `minecraft.custom:minecraft.jump`.

### Quick quiz
**Q:** Your coins are 7. You run `scoreboard players remove @s coins 2`. What is the number now?
**A:** 5

---

## mc-07: Execute - If, Unless, As, At

### Hook
Step on a gold block and BOING, you launch into the sky. Step on dirt and nothing happens. The game just made a decision.

### You will learn
`execute` lets a command make a decision (`if` / `unless`) and choose who does it (`as`) and where (`at`).

### You will build
A gold launch pad: any gold block in the world becomes a super jump pad.

### Before you start
- Prerequisites: mc-05 (tick) and mc-06 (the `coins` objective).
- One file changes. The XP line from mc-05 is gone now, because we need tick for the launch pad.

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/
        tags/
          function/
            load.json                   (no change)
            tick.json                   (no change)
      kidcode/
        function/
          hello.mcfunction              (no change)
          load.mcfunction               (no change)
          coin.mcfunction               (no change)
          tick.mcfunction               (changed)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/function/tick.mcfunction`** (whole file, replace the old one)

```mcfunction
# Runs 20 times every second.
# Launch pad: any player standing on a gold block gets a big jump.
execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true
```

**Type in chat to try each part by itself (summon a few pigs first):**

```mcfunction
/reload
/execute as @e[type=minecraft:pig] run say Oink!
/execute at @e[type=minecraft:pig] run particle minecraft:heart ~ ~1 ~ 0.3 0.3 0.3 0 5
/execute if score @s coins matches 10.. run say I am rich!
/execute unless score @s coins matches 10.. run say I need more coins.
```

### How it works
- `as @a` means "do this once for each player, and that player is now `@s`".
- `at @s` means "do it at the spot where that player is standing".
- `if block ~ ~-1 ~ minecraft:gold_block` asks a yes or no question: is the block under my feet gold?
- `run` is the last part. It is the command that happens only when the answer is yes.
- `unless` is the opposite of `if`. It runs when the answer is no.
- `as` changes WHO. `at` changes WHERE. They are different, so we often use both.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack kidcode_pack has a tick function at data/kidcode/function/tick.mcfunction. I want one line for that file: any player standing on a minecraft:emerald_block gets the speed effect for 2 seconds. Please use the modern Java /execute syntax with as, at, if block, and run. I will test by placing an emerald block and walking onto it. Please explain each part of the line.

### Sprocket Slip
Sprocket writes:

```mcfunction
execute @a ~ ~ ~ detect ~ ~-1 ~ minecraft:emerald_block -1 effect @s speed 2
```

How to notice: the word `detect`, and coordinates right after `@a`. That is the very old `execute` from Java 1.12 (old Bedrock used it too). There is no `as`, `at`, `if`, or `run`. In 26.4 the function will not load.

The correct version for 26.4:

```mcfunction
execute as @a at @s if block ~ ~-1 ~ minecraft:emerald_block run effect give @s minecraft:speed 2 1 true
```

### Test it
1. Save `tick.mcfunction` and type `/reload`.
2. Place a gold block on the ground. Switch to flying off (double-tap Space) so you are standing.
3. Walk onto the gold block and jump. Expected: you leap many blocks high.
4. Walk off and jump. Expected: a normal jump (after about 1 second).
5. Try the chat lines. Expected: each pig says Oink, hearts show above each pig, and only ONE of the two coin lines talks.

### Common mistake
Forgetting `at @s`. Then `~ ~-1 ~` is not under the player. It is under the world spawn point, so the pad never works. Use `as @a at @s` together.

### Safety and kindness note
Launch pads are a fun surprise in your world. Do not hide them to trick people on a shared world.

### Challenge
Make a second pad: standing on a `minecraft:slime_block` gives slow falling. Hint: copy the line and change two things.

### Quick quiz
**Q:** Which word changes WHERE a command runs: `as` or `at`?
**A:** `at`

---

## mc-08: A Custom Crafting Recipe

### Hook
Three blocks of dirt in a row. Out pops a diamond. Today the crafting table follows YOUR rules.

### You will learn
A recipe is a JSON file that tells the crafting table a pattern to look for and what to give back.

### You will build
A "dirt to diamond" crafting recipe.

### Before you start
- Prerequisites: mc-03 (your pack works). mc-04 to mc-07 files stay as they are.
- Add one new folder and file. The folder is `recipe` (no s).

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/                        (no change)
      kidcode/
        function/                       (no change)
        recipe/
          dirt_to_diamond.json          (new)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/recipe/dirt_to_diamond.json`**

```json
{
  "type": "minecraft:crafting_shaped",
  "category": "misc",
  "pattern": [
    "DDD"
  ],
  "key": {
    "D": "minecraft:dirt"
  },
  "result": {
    "id": "minecraft:diamond",
    "count": 1
  }
}
```

**Type in chat:**

```mcfunction
/reload
/give @s minecraft:dirt 9
/give @s minecraft:crafting_table
```

### How it works
- `type` says what kind of recipe this is. `crafting_shaped` means the shape matters.
- `pattern` is a drawing of the crafting grid. `"DDD"` is three of the same thing in one row.
- `key` explains the letters. Here `D` means dirt.
- `result` is what you get: the item `id` and how many (`count`).
- JSON is picky. Every quote, comma, and bracket has to be right or the file will not load.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack is kidcode_pack with namespace kidcode. I want a shaped crafting recipe: a plus shape made of 5 cobblestone gives 1 iron ingot. Please give me the full file path and the JSON, using the recipe format for version 26.4 (plain item ID strings in the key, and "id" in the result). I will test with /reload and a crafting table. Please explain pattern, key, and result.

### Sprocket Slip
Sprocket writes this, and says to save it in a folder called `recipes`:

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    " C ",
    "CCC",
    " C "
  ],
  "key": {
    "C": { "item": "minecraft:cobblestone" }
  },
  "result": {
    "item": "minecraft:iron_ingot",
    "count": 1
  }
}
```

How to notice: three old things. The folder `recipes` has an s. The key uses `{ "item": ... }` instead of a plain name. The result says `"item"` instead of `"id"`. That is how recipes looked before version 1.20.5 and 1.21. In 26.4 the recipe does not load.

The correct version for 26.4, saved in the `recipe` folder:

```json
{
  "type": "minecraft:crafting_shaped",
  "category": "misc",
  "pattern": [
    " C ",
    "CCC",
    " C "
  ],
  "key": {
    "C": "minecraft:cobblestone"
  },
  "result": {
    "id": "minecraft:iron_ingot",
    "count": 1
  }
}
```

### Test it
1. Save the file and type `/reload`.
2. Place the crafting table and open it.
3. Put 3 dirt in a row, side by side (any row).
4. Expected: a diamond shows in the result box. Take it.
5. Try 3 dirt going DOWN in a column. Expected: no diamond, because the pattern is a row.

### Common mistake
A missing or extra comma in the JSON. The recipe just does not work, with no message in chat. Compare your file to the lesson one line at a time. The last item inside any `{ }` or `[ ]` has no comma after it.

### Safety and kindness note
Free-diamond recipes are great in your own test world. Do not add them to a shared survival world unless everyone agrees.

### Challenge
Change the recipe so the dirt must be in a column of three, top to bottom. Hint: the pattern can have three short rows.

### Quick quiz
**Q:** In a recipe, what does the `key` part do?
**A:** It says which item each letter in the pattern stands for.

---

## mc-09: A Loot Table

### Hook
Open a treasure chest and you never know what you will get. Maybe cookies. Maybe gold. Maybe, just maybe, a diamond. Let's build the luck machine.

### You will learn
A loot table is a JSON file that picks random items, and `weight` decides how likely each one is.

### You will build
A `treasure` loot table: mostly cookies, sometimes gold, rarely a diamond.

### Before you start
- Prerequisites: mc-03 (your pack works), mc-08 (you have seen JSON).
- Add one new folder and file. The folder is `loot_table` (no s).

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/                        (no change)
      kidcode/
        function/                       (no change)
        recipe/                         (no change)
        loot_table/
          treasure.json                 (new)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/loot_table/treasure.json`**

```json
{
  "pools": [
    {
      "rolls": 2,
      "entries": [
        {
          "type": "minecraft:item",
          "name": "minecraft:cookie",
          "weight": 6,
          "modifier": [
            {
              "type": "minecraft:set_count",
              "count": {
                "type": "minecraft:uniform",
                "min": 2,
                "max": 5
              }
            }
          ]
        },
        {
          "type": "minecraft:item",
          "name": "minecraft:gold_ingot",
          "weight": 3,
          "modifier": [
            {
              "type": "minecraft:set_count",
              "count": {
                "type": "minecraft:uniform",
                "min": 1,
                "max": 3
              }
            }
          ]
        },
        {
          "type": "minecraft:item",
          "name": "minecraft:diamond",
          "weight": 1
        }
      ]
    }
  ]
}
```

**Type in chat:**

```mcfunction
/reload
/loot give @s loot kidcode:treasure
```

### How it works
- A **pool** is like a bag of tickets. `rolls: 2` means "pull 2 tickets".
- Each **entry** is one kind of ticket. `weight` is how many of that ticket are in the bag: 6 cookie tickets, 3 gold tickets, 1 diamond ticket.
- So out of 10 tickets, only 1 is a diamond. Rare!
- `modifier` changes the item after it is picked. `set_count` changes how many you get.
- `uniform` with `min` and `max` means "any whole number from min to max, all equally likely".

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack is kidcode_pack with namespace kidcode. I want a loot table called pet_snacks that gives 1 roll: usually 1 to 4 carrots, sometimes 1 golden carrot. Loot table JSON changed in version 26.3, so please use the 26.3 and later names ("modifier" on entries, "type" inside each modifier, and a "type" on the count). Give me the full file path too. I will test with /reload and /loot give @s loot kidcode:pet_snacks about 10 times. Please explain weight and rolls.

### Sprocket Slip
Sprocket writes this entry for the carrots:

```json
{
  "type": "minecraft:item",
  "name": "minecraft:carrot",
  "weight": 5,
  "functions": [
    {
      "function": "minecraft:set_count",
      "count": {
        "min": 1,
        "max": 4
      }
    }
  ]
}
```

How to notice: the words `functions` and `function`, and a `count` with no `type`. That was correct for years, right up to version 26.2. Version 26.3 renamed them. In 26.4 the old words do not work, so the table will not give the right loot.

The correct entry for 26.4:

```json
{
  "type": "minecraft:item",
  "name": "minecraft:carrot",
  "weight": 5,
  "modifier": [
    {
      "type": "minecraft:set_count",
      "count": {
        "type": "minecraft:uniform",
        "min": 1,
        "max": 4
      }
    }
  ]
}
```

### Test it
1. Save the file and type `/reload`.
2. Empty your inventory so it is easy to see new items.
3. Type `/loot give @s loot kidcode:treasure`. Press Up arrow and Enter to run it 10 times.
4. Expected: each run gives 2 picks. Lots of cookies (2 to 5 at a time), some gold ingots (1 to 3), and a diamond only once in a while.
5. If you get nothing at all, the JSON has a mistake. Check commas and brackets.

### Common mistake
Thinking `weight` is a percent. It is not. It is a share. Weights 6, 3, and 1 add up to 10, so the diamond is 1 out of 10.

### Safety and kindness note
Random prizes are for fun in your own world. Never use them to trick someone into trading real things.

### Challenge
Make the diamond even rarer without touching the diamond entry. Hint: what happens to 1 ticket when the other piles get bigger?

### Quick quiz
**Q:** Weights are cookie 6, gold 3, diamond 1. Out of 10 picks, about how many are gold?
**A:** About 3.

---

## mc-10: Advancements as Triggers

### Hook
Eat a cookie. ZOOM. You are suddenly super fast. You did not type a command. The game was watching and waiting.

### You will learn
An advancement can watch for something a player does and then run a function as a reward.

### You will build
Cookie Power: every time you eat a cookie, you get a speed boost.

### Before you start
- Prerequisites: mc-04 (functions).
- Add one new folder with one file, and one new function. The folder is `advancement` (no s).

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/                        (no change)
      kidcode/
        recipe/                         (no change)
        loot_table/                     (no change)
        advancement/
          eat_cookie.json               (new)
        function/
          cookie_power.mcfunction       (new)
          (all other functions: no change)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/advancement/eat_cookie.json`**

```json
{
  "criteria": {
    "ate_cookie": {
      "trigger": "minecraft:consume_item",
      "conditions": {
        "item": {
          "items": "minecraft:cookie"
        }
      }
    }
  },
  "rewards": {
    "function": "kidcode:cookie_power"
  }
}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/cookie_power.mcfunction`**

```mcfunction
# Runs when a player eats a cookie. @s is that player.
# Take the advancement away again, so it can fire next time too.
advancement revoke @s only kidcode:eat_cookie
effect give @s minecraft:speed 10 2
tellraw @s {text:"Cookie power!",color:"gold"}
```

**Type in chat:**

```mcfunction
/reload
/give @s minecraft:cookie 8
```

### How it works
- `criteria` is the list of things the game watches for. Ours has one, named `ate_cookie`.
- `trigger` is the kind of event. `minecraft:consume_item` fires when a player finishes eating or drinking.
- `conditions` narrows it down: only when the item is a cookie.
- `rewards` with `function` runs your function. Inside it, `@s` is the player who ate.
- An advancement can only be earned once. So the function takes it back with `advancement revoke`, ready for the next cookie.
- This advancement has no `display` part, so there is no pop-up. It is a secret helper.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack is kidcode_pack with namespace kidcode. I want a hidden advancement (no display) that runs a function every time a player eats a golden carrot. The function should give night vision for 30 seconds. It must work every time, not just the first time. Please give full file paths for version 26.4. I will test by eating 3 golden carrots in a row. Please explain how it repeats.

### Sprocket Slip
Sprocket writes this reward function:

```mcfunction
effect give @s minecraft:night_vision 30 0
tellraw @s {text:"Carrot eyes!",color:"yellow"}
```

How to notice: test it the way the prompt said, 3 carrots in a row. The first carrot works. The second and third do nothing. Sprocket forgot that an advancement only happens once per player.

The correct version (the advancement is called `kidcode:eat_golden_carrot` here):

```mcfunction
advancement revoke @s only kidcode:eat_golden_carrot
effect give @s minecraft:night_vision 30 0
tellraw @s {text:"Carrot eyes!",color:"yellow"}
```

### Test it
1. Save both files and type `/reload`.
2. Hold a cookie and hold right-click until you finish eating it. In Creative mode you can eat even when you are not hungry.
3. Expected: gold text "Cookie power!" and the Speed effect for 10 seconds.
4. Eat a second cookie. Expected: it works again.
5. If you cannot eat, type `/gamemode survival`, sprint and jump until your food bar drops a little, then eat.

### Common mistake
The name in `advancement revoke` does not match the file. The file `advancement/eat_cookie.json` in namespace `kidcode` is called `kidcode:eat_cookie`. Spell it exactly the same, with no `.json`.

### Safety and kindness note
Secret triggers should be nice surprises. Tell friends what your pack does before they play in your world.

### Challenge
Make eating an apple give jump boost. Hint: you need a second advancement file and a second function, and each needs its own name.

### Quick quiz
**Q:** Why does the function start with `advancement revoke`?
**A:** So the advancement can be earned again next time.

---

## mc-11: Timers and Cooldowns

### Hook
A wand that shoots you into the air every time you click would be too strong. Real games make you wait. Let's build the "recharging..." part.

### You will learn
A cooldown is a score that counts down by 1 every tick, and the power only works when it reaches 0.

### You will build
A Zap Wand: right-click to float up, then wait 5 seconds before it works again.

### Before you start
- Prerequisites: mc-05 (tick), mc-06 (scoreboards), mc-07 (execute).
- Two files change and two are new.

```text
datapacks/
  kidcode_pack/
    pack.mcmeta                         (no change)
    data/
      minecraft/
        tags/
          function/
            load.json                   (no change)
            tick.json                   (no change)
      kidcode/
        recipe/                         (no change)
        loot_table/                     (no change)
        advancement/                    (no change)
        function/
          hello.mcfunction              (no change)
          coin.mcfunction               (no change)
          cookie_power.mcfunction       (no change)
          load.mcfunction               (changed)
          tick.mcfunction               (changed)
          wand.mcfunction               (new)
          wand_zap.mcfunction           (new)
```

### The code

**File: `datapacks/kidcode_pack/data/kidcode/function/load.mcfunction`** (whole file, replace the old one)

```mcfunction
# Runs one time, when datapacks load.
scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
scoreboard objectives setdisplay sidebar coins
scoreboard objectives add wand_use minecraft.used:minecraft.carrot_on_a_stick
scoreboard objectives add cooldown dummy
tellraw @a {text:"Kidcode pack loaded!",color:"green"}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/tick.mcfunction`** (whole file, replace the old one)

```mcfunction
# Runs 20 times every second.
# Launch pad: any player standing on a gold block gets a big jump.
execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true
# Cooldown: count down by 1 each tick, but only while it is above 0.
scoreboard players remove @a[scores={cooldown=1..}] cooldown 1
# Wand: anyone who just used the wand runs the wand function.
execute as @a[scores={wand_use=1..}] run function kidcode:wand
```

**File: `datapacks/kidcode_pack/data/kidcode/function/wand.mcfunction`**

```mcfunction
# @s just right-clicked with the wand.
scoreboard players set @s wand_use 0
execute if score @s cooldown matches 1.. run tellraw @s {text:"Wand is recharging...",color:"gray"}
execute unless score @s cooldown matches 1.. run function kidcode:wand_zap
```

**File: `datapacks/kidcode_pack/data/kidcode/function/wand_zap.mcfunction`**

```mcfunction
# The wand works! Float up, then start a 5 second cooldown.
# 5 seconds x 20 ticks = 100 ticks.
effect give @s minecraft:levitation 2 3
tellraw @s {text:"ZAP!",color:"aqua"}
scoreboard players set @s cooldown 100
```

**Type in chat:**

```mcfunction
/reload
/give @s minecraft:carrot_on_a_stick[minecraft:custom_name={text:"Zap Wand",color:"aqua",italic:false}]
```

### How it works
- `wand_use` is a special objective. The game adds 1 to it by itself each time you right-click with a carrot on a stick.
- Tick sees `wand_use` is 1 or more and runs `kidcode:wand` as that player.
- `wand` first sets `wand_use` back to 0, so one click counts only once.
- If `cooldown` is 1 or more, you get the "recharging" message. Otherwise `wand_zap` runs.
- `wand_zap` sets `cooldown` to 100. Tick takes away 1 each tick. 100 ticks is 5 seconds.
- All three objectives are made in `load`, before tick ever uses them.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). My datapack kidcode_pack has load and tick functions in the kidcode namespace. I want to detect a right-click with a carrot on a stick using a scoreboard objective, and add an 8 second cooldown using a second scoreboard objective that counts down each tick. Please use the current Java criterion name for "used carrot on a stick" and tell me how many ticks 8 seconds is. I will test by clicking twice fast, then waiting 8 seconds. Please explain each line.

### Sprocket Slip
Sprocket writes:

```mcfunction
scoreboard objectives add wand_use stat.useItem.minecraft.carrot_on_a_stick
```

How to notice: the criterion starts with `stat.useItem`. That is the Java 1.12 name. In 26.4 it is not a real criterion, so the objective is never made. Then every line that uses `wand_use` fails too, and the wand does nothing.

The correct version for 26.4:

```mcfunction
scoreboard objectives add wand_use minecraft.used:minecraft.carrot_on_a_stick
```

### Test it
1. Save all four files and type `/reload`.
2. Give yourself the Zap Wand and hold it.
3. Right-click once. Expected: "ZAP!" and you float up for 2 seconds.
4. Right-click again right away. Expected: "Wand is recharging..." and no float.
5. Count to 5, then right-click. Expected: "ZAP!" again.

### Common mistake
Setting the cooldown to `5` and thinking it means 5 seconds. Scores count ticks, so 5 is only a quarter of a second. Seconds times 20 gives ticks: 5 x 20 = 100.

### Safety and kindness note
Do not zap other players into the air without asking. Powers are for fun, not for annoying people.

### Challenge
Run the `hello` function from mc-04 five seconds after the zap, with no scoreboard at all. Hint: look up the `schedule function` command. It understands times like `5s`.

### Quick quiz
**Q:** How many ticks is a 3 second cooldown?
**A:** 60

---

## mc-12: Capstone - Coin Rush

### Hook
Sixty seconds on the clock. Gold coins popping up all around you. Grab as many as you can before time runs out. And YOU built the whole game.

### You will learn
A game is small pieces working together: a start function, a tick loop, a timer, a score, and an ending.

### You will build
Coin Rush: a one-minute minigame datapack with a countdown, coins that appear around you, and a final score.

### Before you start
- Prerequisites: mc-03 to mc-07 and mc-11.
- Use a flat, open place (Superflat is perfect). Coins can get stuck inside hills.
- This is a NEW datapack next to `kidcode_pack`. Both packs can be on at the same time. The game joins the load and tick lists from both packs.

```text
datapacks/
  kidcode_pack/                         (from earlier lessons, no change)
  coin_rush/
    pack.mcmeta                         (new)
    data/
      minecraft/
        tags/
          function/
            load.json                   (new)
            tick.json                   (new)
      coinrush/
        function/
          load.mcfunction               (new)
          tick.mcfunction               (new)
          start.mcfunction              (new)
          game_tick.mcfunction          (new)
          spawn_coin.mcfunction         (new)
          stop.mcfunction               (new)
```

### The code

**File: `datapacks/coin_rush/pack.mcmeta`**

```json
{
  "pack": {
    "description": "Coin Rush minigame",
    "min_format": 129,
    "max_format": 129
  }
}
```

**File: `datapacks/coin_rush/data/minecraft/tags/function/load.json`**

```json
{
  "values": [
    "coinrush:load"
  ]
}
```

**File: `datapacks/coin_rush/data/minecraft/tags/function/tick.json`**

```json
{
  "values": [
    "coinrush:tick"
  ]
}
```

**File: `datapacks/coin_rush/data/coinrush/function/load.mcfunction`**

```mcfunction
# Make the scoreboards first, so every other function can use them.
scoreboard objectives add cr_coins dummy {text:"Coins",color:"gold"}
scoreboard objectives add cr_game dummy
# A helper number for turning ticks into seconds.
scoreboard players set #twenty cr_game 20
tellraw @a {text:"Coin Rush loaded! Type /function coinrush:start",color:"yellow"}
```

**File: `datapacks/coin_rush/data/coinrush/function/tick.mcfunction`**

```mcfunction
# Only run the game loop while a game is on.
execute if score #running cr_game matches 1 run function coinrush:game_tick
```

**File: `datapacks/coin_rush/data/coinrush/function/start.mcfunction`**

```mcfunction
# Start a new 60 second game for everyone.
clear @a minecraft:gold_nugget
tag @a add cr_player
scoreboard players set @a cr_coins 0
# 60 seconds x 20 ticks = 1200 ticks.
scoreboard players set #time cr_game 1200
scoreboard players set #spawn cr_game 0
scoreboard players set #running cr_game 1
scoreboard objectives setdisplay sidebar cr_coins
title @a subtitle {text:"Grab the gold nuggets. 60 seconds!"}
title @a title {text:"Coin Rush!",color:"gold"}
```

**File: `datapacks/coin_rush/data/coinrush/function/game_tick.mcfunction`**

```mcfunction
# Runs every tick while the game is on.
scoreboard players remove #time cr_game 1
scoreboard players remove #spawn cr_game 1
execute if score #spawn cr_game matches ..0 run function coinrush:spawn_coin
# Count the nuggets each player is holding. The 0 means "count, do not take".
execute as @a[tag=cr_player] store result score @s cr_coins run clear @s minecraft:gold_nugget 0
# Turn ticks into seconds for the display.
scoreboard players operation #seconds cr_game = #time cr_game
scoreboard players operation #seconds cr_game /= #twenty cr_game
title @a[tag=cr_player] actionbar [{text:"Time left: ",color:"yellow"},{score:{name:"#seconds",objective:"cr_game"}}]
execute if score #time cr_game matches ..0 run function coinrush:stop
```

**File: `datapacks/coin_rush/data/coinrush/function/spawn_coin.mcfunction`**

```mcfunction
# Wait 20 ticks (1 second) until the next coin.
scoreboard players set #spawn cr_game 20
# Roll a dice from 1 to 6 to pick a spot.
execute store result score #spot cr_game run random value 1..6
execute if score #spot cr_game matches 1 at @a[tag=cr_player] run summon minecraft:item ~5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 2 at @a[tag=cr_player] run summon minecraft:item ~-5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 3 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 4 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~-5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 5 at @a[tag=cr_player] run summon minecraft:item ~3 ~1 ~3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 6 at @a[tag=cr_player] run summon minecraft:item ~-3 ~1 ~-3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
```

**File: `datapacks/coin_rush/data/coinrush/function/stop.mcfunction`**

```mcfunction
# Game over. Stop the loop, clean up, and show the score.
scoreboard players set #running cr_game 0
kill @e[type=minecraft:item,tag=cr_coin]
title @a[tag=cr_player] title {text:"Time's up!",color:"red"}
tellraw @a[tag=cr_player] [{text:"You grabbed ",color:"gold"},{score:{name:"*",objective:"cr_coins"}},{text:" coins!"}]
clear @a[tag=cr_player] minecraft:gold_nugget
tag @a remove cr_player
```

**Type in chat:**

```mcfunction
/reload
/function coinrush:start
```

### How it works
- `load` makes two objectives: `cr_coins` (each player's coins) and `cr_game` (the game's own numbers).
- Names like `#time` and `#running` are not real players. They are pretend names that hold a number for the game. This is how datapacks make variables that belong to nobody.
- `tick` asks one question every tick: is `#running` equal to 1? Only then does `game_tick` run.
- `game_tick` counts `#time` down, drops a coin once a second, counts your nuggets, and shows the seconds left.
- `spawn_coin` rolls a random number from 1 to 6 and drops a nugget at one of six spots near each player.
- `stop` runs when `#time` hits 0. It sets `#running` to 0, removes leftover coins, and tells you your score.

### Ask Sprocket
AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Then type this:

> I am using Minecraft Java Edition 26.4 (not Bedrock). I built a datapack called coin_rush with namespace coinrush. It has a scoreboard objective cr_game (dummy) and a fake player called #spot. In my spawn_coin function I want to put a random whole number from 1 to 6 into #spot on cr_game. Please use Java commands only. I will test by running the function many times and checking the score with /scoreboard players get #spot cr_game. Please explain how the random number gets into the score.

### Sprocket Slip
Sprocket writes:

```mcfunction
scoreboard players random #spot cr_game 1 6
```

How to notice: `scoreboard players random` is a Bedrock Edition command. Java does not have it, so the function will not load, and the whole game stops spawning coins.

The correct version for Java 26.4:

```mcfunction
execute store result score #spot cr_game run random value 1..6
```

### Test it
1. Save all files. Check `/datapack list` shows `[file/coin_rush]` after `/reload`.
2. Expected on reload: yellow text "Coin Rush loaded!".
3. Stand in an open flat area and type `/function coinrush:start`.
4. Expected: a big "Coin Rush!" title, "Time left: 59" counting down above your hotbar, and a gold nugget dropping near you every second.
5. Run over nuggets to pick them up. Expected: the Coins number on the sidebar goes up.
6. When time hits 0. Expected: "Time's up!", a chat line with your score, leftover nuggets vanish, and the nuggets leave your inventory.
7. Type `/function coinrush:start` again. Expected: a fresh game starting from 0.

### Common mistake
Running `/function coinrush:start` before `/reload` has made the objectives. You see "Unknown scoreboard objective" errors. Fix: `/reload` first, look for the yellow loaded message, then start.

### Safety and kindness note
If friends join your world, tell them the rules first and cheer for every score, not just the top one.

### Challenge
Add a rare bonus coin: a gold ingot worth 5 nuggets. Hint: you need a second kind of item to spawn, a second count, and a way to multiply by 5 (remember the `#twenty` helper trick).

### Quick quiz
**Q:** What does the pretend player `#running` do in this game?
**A:** It remembers if a game is on (1) or off (0), so the tick loop knows when to run.

---

## Verification notes

**Pinned version:** Minecraft Java Edition 26.4 (released 8 December 2026). **Datapack pack format: 129** (129.0). Resource pack format for the same release is 104, not used in this track. A 26.4.1 build was listed as in development but not yet a full release when this was written.

**Sources checked (December 2026):** Minecraft Wiki (minecraft.wiki) pages for Pack format, pack.mcmeta, Data pack, Java Edition 26.1 / 26.2 / 26.3 / 26.4, 26.3 Snapshot 4, Loot table, Item modifier, Context int provider, Recipe (Java Edition), Advancement definition, Function (Java Edition), Text component format, Data component format, Target selectors, Scoreboard, and the command pages for give, execute, scoreboard, schedule, title, effect, loot, clear, summon, random, datapack, spreadplayers. The official 26.3 Snapshot 4 changelog on minecraft.net. The vanilla data files mirrored in the misode/mcmeta repository on GitHub (zombie and diamond_ore loot tables, cake recipe, balanced_diet advancement), read to confirm real field names.

**Nothing here was run in the game.** No Minecraft client was available, so every file was checked by reading it against the sources above. All JSON blocks in this file were machine-parsed. The creator should load both packs in a real 26.4 world before recording.

**What was confirmed from sources**
- pack.mcmeta: `min_format` and `max_format` are required since 1.21.9; each may be an integer or a `[major, minor]` pair; `pack_format` is optional and `supported_formats` is gone.
- Folder names are singular: `function`, `tags/function`, `recipe`, `loot_table`, `advancement` (since 1.21).
- `/give` uses item components in square brackets (since 1.20.5). `custom_name` example matches the wiki's own.
- Text components in commands are SNBT (since 1.21.5): `{text:"...",color:"..."}`; score component is `{score:{name:"...",objective:"..."}}`; `"*"` as name shows the reader's own score in `/tellraw`.
- Recipes: key values are plain item ID strings; result uses `id` and `count` (matches vanilla cake recipe).
- Loot tables (changed in 26.3): entries use `modifier` (was `functions`), each modifier uses `type` (was `function`), `conditions` became `condition`, and inline number providers must state `type` (for example `minecraft:uniform`). A bare number for `rolls` is still used by vanilla files.
- Advancements: `minecraft:consume_item` with `conditions.item.items` matches a vanilla file; `rewards.function` takes one function ID. 26.3 added a rule that a ROOT advancement WITH a `display` needs a `background`; ours has no display, so it does not apply.
- `/random value <range>` can be stored with `execute store result score`. `/clear ... 0` counts without removing. `/effect`, `/schedule`, `/scoreboard`, `/execute` syntax as used has no listed 26.x changes.

**Please test in game first (could not fully confirm)**
- **Track intro:** the in-game path "Singleplayer > Edit > Open World Folder" and the "Allow Commands" label were written from memory of recent versions, not re-checked for 26.4.
- **mc-01:** the exact error look when old NBT `/give` syntax is typed (described as red text that will not run).
- **mc-03:** integers (`129`) for `min_format` / `max_format` are allowed per the wiki, but vanilla writes them as `[129, 0]`; if 129 alone is rejected, use `[129, 0]` for both. Also unconfirmed: exactly how 26.4 reacts to a pack with only `"pack_format": 48` (the lesson says it "will not load correctly"), and whether a brand-new folder pack is auto-enabled on `/reload` (the lesson gives the `/datapack enable` fallback).
- **mc-04:** the count message after `/function` ("3 commands ran") and that a leading slash stops the function loading (the wiki says a leading slash is not allowed, without describing the failure).
- **mc-05:** that the load message is visible on `/reload` but not on first world open (wiki says load runs before players join).
- **mc-06:** sidebar appearance; that a repeated `scoreboard objectives add` in load fails quietly with no chat spam.
- **mc-07:** jump height with Jump Boost level 6 (amplifier 5); it should be high but harmless in Creative.
- **mc-08:** that the recipe works without first being unlocked in the recipe book (standard behavior unless a limited-crafting game rule is on).
- **mc-09:** the loot table has no root `type` (the wiki says it is optional and defaults to generic). 26.4 tightened loot validation; if `/loot give` complains, add `"type": "minecraft:chest"` at the top and retest. This is the highest-risk file in the track because the format changed in 26.3 and the vanilla samples read were from October 2026 (26.3-era).
- **mc-10:** that a Creative-mode player can eat a cookie when not hungry (believed true: Creative players can always eat). The lesson includes a Survival fallback.
- **mc-11:** that `minecraft.used:minecraft.carrot_on_a_stick` still increases on a plain right-click in 26.4 (long-standing behavior, not re-confirmed for this version), and that stats count in Creative.
- **mc-12:** summoned item entities should be pickable at once (default pickup delay 0); `Tags` on the item entity; the `title ... actionbar` score display for a `#` fake player; coin spots are fixed offsets from the player, so play on flat ground. In multiplayer each player gets a coin at the same relative spot. The `clear ... 0` count returns 0 when a player holds no nuggets (expected, since a failed command stores 0).
- **All Sprocket Slips:** the "wrong" code is real older-version or Bedrock syntax, but the exact way 26.4 fails on each (red text, silent skip, or load error) was described from general knowledge and should be seen on screen before it is narrated.
