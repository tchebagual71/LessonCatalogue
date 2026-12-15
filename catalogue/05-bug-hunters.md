# Track 05: Bug Hunters

Welcome, detective. This is a game show about broken code.

**How the game works**

1. SPROCKET the robot wrote some code. Sprocket is friendly and fast. Sprocket is not always right.
2. The code has exactly ONE bug. That bug is the "Sprocket Slip".
3. We run the code and watch what goes wrong.
4. **PAUSE the video.** Hunt the bug. Stuck? Use the hint ladder. Hint 1 is gentle. Hint 3 nearly tells you.
5. We fix it together and learn the idea behind it.

**The Bug Hunter's three questions.** Ask them every single time:

1. What did I expect?
2. What happened instead?
3. What does the Output window say? (In Minecraft: what does the chat say?)

**Three kinds of bug.** Every case is one of these:

- **Syntax error**: the code is written in a way the computer cannot read. The script will not run at all.
- **Runtime error**: the script starts fine, then crashes when something happens. You get a red message with a line number.
- **Logic bug**: no red message at all. The code runs. It just does the wrong thing.

**Who it is for.** Beginners of any age, from about 8 up: kids, teens and adults who have written a few scripts and want to get good at finding and fixing bugs. Younger learners: work through this with a parent or guardian.

**What you need.** Lessons 1 to 8 use Roblox Studio and the Luau language. Lessons 9 and 10 use Minecraft Java Edition. When a lesson says "Ask Sprocket", that means asking an AI assistant for help. AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. In Studio, open the Output window first: View tab, then Output. Unless a lesson says something else, every Roblox lesson starts from a new Baseplate, and every Part we add has Anchored switched ON.

Everybody writes bugs. Pros write bugs every day. Finding them is the fun part.

---

## bug-01: The Case of the Brick With the Wrong Name

### Hook

Sprocket wrote a script to make a brick glow like lava. Sprocket pressed Play. The brick stayed grey and boring. Who is to blame? One tiny letter.

### You will learn

Computers are very picky about spelling and capital letters. `LavaBrick` and `Lavabrick` are two different names.

### Before you start

- Roblox Studio, new Baseplate. Output window open.
- Insert a Part into Workspace. Name it exactly `LavaBrick` (capital L, capital B, no space). Turn Anchored ON.
- In ServerScriptService, insert a **Script** (not a LocalScript). Leave its name as `Script`.
- Delete the starter line in the script and type the code below.

### The broken code

```lua
local brick = workspace.Lavabrick
brick.BrickColor = BrickColor.new("Bright red")
brick.Material = Enum.Material.Neon
print("The brick is glowing!")
```

### What goes wrong

Press Play. The brick stays grey. A red message shows up in Output:

`ServerScriptService.Script:1: Lavabrick is not a valid member of Workspace "Workspace"`

This is a **runtime error**. The script started, then crashed on line 1. Lines 2, 3 and 4 never ran, so "The brick is glowing!" never printed.

### Hint ladder

1. Read the red message. What number comes right after the word `Script`?
2. The message says something "is not a valid member of Workspace". Look in the Explorer. What is in Workspace?
3. Put the name in the code next to the name in the Explorer. Check each letter, one at a time. Look hard at the letter b.

### The bug

Line 1. The part is named `LavaBrick` with a capital **B**. The code says `Lavabrick` with a small **b**. To a computer those are different names. It looked in Workspace for `Lavabrick`, found nothing with that name, and stopped.

### The fixed code

```lua
local brick = workspace.LavaBrick
brick.BrickColor = BrickColor.new("Bright red")
brick.Material = Enum.Material.Neon
print("The brick is glowing!")
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
I am learning Roblox Luau. My script should turn a part red and make it glow.
Instead the part stays grey.
The Output window says:
ServerScriptService.Script:1: Lavabrick is not a valid member of Workspace "Workspace"
My part is in Workspace. Its name in the Explorer is LavaBrick.
Here is my whole script:
(paste the script here)
What is wrong on line 1? Please explain it simply and change only what is needed.
```

### Test it

1. Stop the game if it is running.
2. Change line 1 so it says `workspace.LavaBrick`.
3. Press Play.
4. Expected: the brick is bright red and glowing. Output prints `The brick is glowing!` and shows no red message.

### Detective tip

Do not trust your memory for names. Click the object in the Explorer, copy its name, and check it against your code letter by letter.

### Safety and kindness note

A spelling slip is the most common bug in the world, so never tease anyone for one. That includes robots.

### Challenge

Sprocket fixed line 1, then slipped somewhere new. Find it. The part is still named `LavaBrick`.

```lua
local brick = workspace.LavaBrick
brick.Brickcolor = BrickColor.new("Bright red")
brick.Material = Enum.Material.Neon
print("The brick is glowing!")
```

**Answer**

Line 2. The property is `BrickColor` with a capital **C**. Sprocket wrote `Brickcolor`. Output will say that `Brickcolor` is not a valid member of the Part, and it will point at line 2.

### Quick quiz

**Q:** Are `LavaBrick` and `lavabrick` the same name to Roblox?
**A:** No. Capital letters count, so they are two different names.

---

## bug-02: The Case of the Brick That Would Not Burn

### Hook

Sprocket built a lava brick. You jump on it and... nothing. You are fine. The lava is as cold as soup from last week. The script never even woke up.

### You will learn

Every `function`, `if` and loop needs its own `end` to close it. Leave one out and the whole script cannot run.

### Before you start

- You have done bug-01.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `LavaBrick`. Anchored ON.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
end)
```

### What goes wrong

Press Play and walk onto the brick. Nothing happens. In Output there is a red error. It talks about line 8 and says the computer expected the word `end`. You may also see a red squiggly line in the script editor before you even press Play.

This is a **syntax error**. The computer could not read the script, so it ran none of it. Not even line 1.

### Hint ladder

1. The error says something was expected. What word does it ask for?
2. Count the things that need closing: one `function` and one `if`. Now count the `end` words.
3. The `end)` on line 8 closes the `function`. So which `end` closes the `if` on line 5?

### The bug

There is a missing `end`. The `if` that starts on line 5 is never closed. It should be closed after the `print` on line 7. Here is the tricky part: the error points at line 8, the last line, because that is where the computer finally got confused. The real gap is one line above it.

### The fixed code

```lua
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
    end
end)
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau script will not run at all.
I expected my character to reset when it touches the part named LavaBrick.
Instead nothing happens.
Here is the exact red error from the Output window:
(paste the error here)
Here is my whole script:
(paste the script here)
Which block is not closed? Please show me where the missing word goes and explain why.
```

### Test it

1. Stop the game. Add the missing `end` on its own line after the `print` line.
2. Press Play. Walk onto the brick.
3. Expected: your character falls apart and respawns. Output prints `Ouch! Lava!`. No red error.

### Detective tip

Use the Tab key to push code inward each time you open a block. Then every `end` lines up under the word that it closes. A missing `end` leaves a gap in the staircase that you can see.

### Safety and kindness note

Take turns being the detective when you hunt bugs with a friend or a family member.

### Challenge

All the `end` words are here now. Something else is not closed. Find it.

```lua
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
    end
end
```

**Answer**

The last line. `:Connect(` opened a round bracket on line 3 and it never gets closed. The last line must be `end)` with a `)` after it. This is a syntax error too, so the script will not run at all.

### Quick quiz

**Q:** A script has one `function`, one `if` and one `for` loop. How many `end` words does it need?
**A:** Three. One for each.

---

## bug-03: The Case of the Door That Wanted Three Knocks

### Hook

Sprocket built a secret door. Click it three times and it should open. You click three times. You click thirty times. The door does not care.

### You will learn

One equals sign `=` means "put this in the box". Two equals signs `==` mean "are these the same?". An `if` asks a question, so it needs `==`.

### Before you start

- You have done bug-02.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `SecretDoor`. Anchored ON. Make it tall like a door if you want.
- Inside `SecretDoor`, insert a **ClickDetector**. Leave its name as `ClickDetector`.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local door = workspace.SecretDoor
local clickDetector = door.ClickDetector
local clicks = 0

clickDetector.MouseClick:Connect(function(player)
    clicks = clicks + 1
    print("Clicks: " .. clicks)
    if clicks = 3 then
        door.Transparency = 0.5
        door.CanCollide = false
        print("The secret door is open!")
    end
end)
```

### What goes wrong

Press Play and click the door. Nothing prints. Not even `Clicks: 1`. In Output there is a red error that points at line 8. It says the computer expected the word `then` and found an `=` sign.

This is a **syntax error**. In Luau, a single `=` inside an `if` is not allowed, so the whole script refuses to run.

### Hint ladder

1. Which line number does the red error name?
2. That line has an `if`. An `if` asks a question. Is line 8 asking, or is it telling?
3. Count the equals signs on line 8. Then look at how many you need to ask "is it the same?".

### The bug

Line 8 says `if clicks = 3 then`. One `=` means "make clicks equal 3". That is a command, not a question. To ask "is clicks equal to 3?" you need two: `==`.

### The fixed code

```lua
local door = workspace.SecretDoor
local clickDetector = door.ClickDetector
local clicks = 0

clickDetector.MouseClick:Connect(function(player)
    clicks = clicks + 1
    print("Clicks: " .. clicks)
    if clicks == 3 then
        door.Transparency = 0.5
        door.CanCollide = false
        print("The secret door is open!")
    end
end)
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau script should open a door after 3 clicks.
I expected "Clicks: 1" to print when I click the door.
Instead nothing prints at all.
Here is the exact red error from the Output window:
(paste the error here)
Here is my whole script:
(paste the script here)
What is wrong on the line the error names? Please explain the difference between = and ==.
```

### Test it

1. Stop the game. Change line 8 to use `==`.
2. Press Play. Click the door three times.
3. Expected: Output prints `Clicks: 1`, `Clicks: 2`, `Clicks: 3`, then `The secret door is open!`. The door turns see-through and you can walk through it.

### Detective tip

Read your `if` lines out loud. Say "gets" for `=` and "is the same as" for `==`. "If clicks gets 3" sounds wrong. Your ears catch it.

### Safety and kindness note

AI helpers mix up `=` and `==` too, so always read the code before you run it.

### Challenge

This time Sprocket went the other way. Find the slip.

```lua
local door = workspace.SecretDoor
local clickDetector = door.ClickDetector
local clicks = 0

clickDetector.MouseClick:Connect(function(player)
    clicks == clicks + 1
    print("Clicks: " .. clicks)
    if clicks == 3 then
        door.Transparency = 0.5
        door.CanCollide = false
        print("The secret door is open!")
    end
end)
```

**Answer**

Line 6. `clicks == clicks + 1` asks a question and then does nothing with the answer. Luau does not allow that, so it is a syntax error and the script will not run. To add one to the box you need a single `=`: `clicks = clicks + 1`.

### Quick quiz

**Q:** Which one asks a question: `=` or `==`?
**A:** `==` asks "are these the same?". `=` puts a value in a box.

---

## bug-04: The Case of the Nil Surprise

### Hook

The lava brick works great when you walk on it. Then a ball rolls onto it and the Output window turns red. What scared the script? A ball has no health.

### You will learn

`nil` means "nothing here". If you look for something and get nothing, you must check before you use it.

### Before you start

- You have done bug-02.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `LavaBrick`. Anchored ON. Leave it sitting on the baseplate.
- A second Part in Workspace named `Ball`. Turn its Anchored **OFF**. Move it up so it floats right above `LavaBrick`. When you press Play it will fall onto the brick.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    humanoid.Health = 0
    print("Ouch! Lava!")
end)
```

### What goes wrong

Press Play. The ball drops onto the brick. A red message shows up in Output:

`ServerScriptService.Script:5: attempt to index nil with 'Health'`

You may see it more than once. This is a **runtime error**. The script ran fine until something touched the brick that was not a character.

### Hint ladder

1. The error has the word `nil` in it. `nil` means "nothing". What on line 5 could be nothing?
2. Line 4 looks for a Humanoid. A Humanoid lives inside a character. Does a ball have one?
3. When the ball touches, `humanoid` is nil. Line 5 tries to change the Health of nothing. What question should we ask before line 5?

### The bug

Line 5 uses `humanoid` without checking it first. `hit` is whatever touched the brick. When `hit` is the ball, there is no Humanoid to find. So `FindFirstChildOfClass` hands back `nil`. Then `humanoid.Health` means "the Health of nothing", and the script crashes.

Fun fact: a hat can do this too. A hat's part sits inside the hat, not straight inside the character.

### The fixed code

```lua
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
    end
end)
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau lava brick should reset a player who touches it.
It works when my character touches it.
But when a loose part named Ball falls on it, the Output window says:
ServerScriptService.Script:5: attempt to index nil with 'Health'
Here is my whole script:
(paste the script here)
Why is something nil on line 5? Please explain it simply and show the smallest fix.
```

### Test it

1. Stop the game. Wrap lines 5 and 6 in `if humanoid then` and `end`.
2. Press Play. Let the ball land on the brick.
3. Expected: no red error.
4. Walk your character onto the brick.
5. Expected: your character resets and Output prints `Ouch! Lava!`.

### Detective tip

When you see "attempt to index nil", look at the thing just before the dot on that line. That thing is nil. Add `print(humanoid)` one line earlier and watch what it prints.

### Safety and kindness note

Test your game with things other than yourself, because other players will do things you did not plan for.

### Challenge

Sprocket wants to print the name of the player who touched the brick. It works for you. It crashes for the ball. Find the slip.

```lua
local Players = game:GetService("Players")
local brick = workspace.LavaBrick

brick.Touched:Connect(function(hit)
    local player = Players:GetPlayerFromCharacter(hit.Parent)
    print(player.Name .. " touched the lava!")
end)
```

**Answer**

Line 6. `GetPlayerFromCharacter` gives back `nil` when the thing that touched is not a player's character. Then `player.Name` is the name of nothing. Fix it by wrapping line 6 in `if player then` and `end`.

### Quick quiz

**Q:** What does `nil` mean?
**A:** Nothing. No value at all.

---

## bug-05: The Case of the Loop That Froze Studio

### Hook

Sprocket made a disco brick that changes colour forever. Sprocket pressed Play. Then the mouse stopped. The window stopped. Everything stopped. The disco was TOO fast.

### You will learn

A loop that runs forever must take a tiny rest with `task.wait`. If it never rests, nothing else gets a turn.

### Before you start

- You have done bug-01.
- **Save the place first** (File, then Save to File). Younger learners: ask a parent or guardian to help with this one. This bug makes Studio stop answering for a while. If it does not come back, close Studio and open your saved file. You can also just watch this one on the video and skip running the broken code.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `DiscoBrick`. Anchored ON.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local brick = workspace.DiscoBrick

while true do
    brick.BrickColor = BrickColor.Random()
end
```

### What goes wrong

Press Play. Studio freezes. You cannot move, click, or even press Stop. After a while Studio notices that the script has run for far too long without a rest. It stops the script and puts a red error in Output that talks about a timeout and running out of time. Then Studio starts answering again.

There is no line number that tells you what to fix. This is a **logic bug** that ends in a runtime error. Every line is spelled right. The loop just never lets go.

### Hint ladder

1. `while true do` means "do this forever". How long does one trip around this loop take?
2. Roblox can only draw the screen and move your character when the script takes a rest. Where does this script rest?
3. Something is missing between line 4 and `end`. It starts with `task.`

### The bug

The loop has no `task.wait`. It changes the colour millions of times and never pauses. While it runs, Studio cannot do anything else. It cannot even draw the next picture on the screen. Add a `task.wait` inside the loop, before the `end`.

### The fixed code

```lua
local brick = workspace.DiscoBrick

while true do
    brick.BrickColor = BrickColor.Random()
    task.wait(0.5)
end
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau script should make a part change colour again and again.
Instead Roblox Studio froze when I pressed Play.
After a while the Output window showed this red error:
(paste the error here)
Here is my whole script:
(paste the script here)
Why did it freeze? Please explain it simply and show the smallest fix.
```

### Test it

1. Add `task.wait(0.5)` inside the loop, on the line before `end`.
2. Save again.
3. Press Play.
4. Expected: the brick changes to a new colour about twice a second. You can walk around. The Stop button works. No red error.

### Detective tip

Before you press Play, put your finger on every `while` loop. Follow it round. If you cannot find a `task.wait` inside, do not press Play yet.

### Safety and kindness note

Save your work before you test, so a freeze never costs you more than a minute.

### Challenge

Solve this one by reading. Do NOT run it. Sprocket says "but I DID add a wait!"

```lua
local brick = workspace.DiscoBrick

while true do
    brick.BrickColor = BrickColor.Random()
end
task.wait(0.5)
```

**Answer**

The `task.wait(0.5)` is on the last line, after the `end`. That puts it outside the loop. The loop never finishes, so the script never reaches it. Move the wait up one line so it sits inside the loop.

### Quick quiz

**Q:** What must every forever loop have inside it?
**A:** A `task.wait`, so the rest of the game gets a turn.

---

## bug-06: The Case of the Brick That Paid Too Much

### Hook

Step on the coin brick, get one coin. That was the plan. You stepped on it once and now you are rich. Sprocket's brick cannot count. Or can it count TOO well?

### You will learn

A touch is not one tap. It fires again and again. A "debounce" is a little switch that says "wait, I am busy".

### Before you start

- You have done bug-04.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `CoinBrick`. Anchored ON. Make it flat and wide so it is easy to stand on.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local brick = workspace.CoinBrick
local coins = 0

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        coins = coins + 1
        print("Coins: " .. coins)
    end
end)
```

### What goes wrong

Press Play. Walk onto the brick once and stand there or shuffle about. Output fills up: `Coins: 1`, `Coins: 2`, `Coins: 3` and on and on. You get lots of coins for one visit.

There is no red error. This is a **logic bug**. The code does just what it says. It is not what we wanted.

### Hint ladder

1. How many parts does your character have? Think feet, legs, body.
2. `Touched` fires each time any part bumps the brick. Even while you are walking on it. How many times is that?
3. The script needs a switch that turns off after one coin and turns back on a second later.

### The bug

Nothing in the function stops it from running again straight away. `Touched` fires for your left foot, your right foot, and every little bump while you move. Each one adds a coin. We need a debounce: a true-or-false box that says whether the brick is ready.

### The fixed code

```lua
local brick = workspace.CoinBrick
local coins = 0
local canCollect = true

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid and canCollect then
        canCollect = false
        coins = coins + 1
        print("Coins: " .. coins)
        task.wait(1)
        canCollect = true
    end
end)
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau coin brick should give 1 coin each time I step on it.
Instead it gives lots of coins from one step.
There is no red error in the Output window. It just prints
Coins: 1, Coins: 2, Coins: 3 and keeps going very fast.
Here is my whole script:
(paste the script here)
Why does Touched run so many times? Please show me how to add a debounce and explain each new line.
```

### Test it

1. Stop the game. Add the `canCollect` lines.
2. Press Play. Walk onto the brick and stand still.
3. Expected: Output prints `Coins: 1` and then stops.
4. Walk off, count to two, walk back on.
5. Expected: `Coins: 2`. If you keep walking about on the brick, you get at most one coin each second.

### Detective tip

When there is no red error, add a `print` and count how many times it shows up. If you expected 1 and you see 30, you have found your clue.

### Safety and kindness note

A brick that pays too much is not fair to other players, so fixing it is a kind thing to do.

### Challenge

Sprocket added a debounce. Now the brick gives one coin and then never gives another. Find the slip.

```lua
local brick = workspace.CoinBrick
local coins = 0
local canCollect = true

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid and canCollect then
        canCollect = false
        coins = coins + 1
        print("Coins: " .. coins)
        task.wait(1)
    end
end)
```

**Answer**

The switch is turned off but never turned back on. After `task.wait(1)` there should be a line that says `canCollect = true`. Without it, `canCollect` stays false forever. This is a logic bug, so there is no red error.

### Quick quiz

**Q:** You step on a brick one time. Does `Touched` fire one time?
**A:** No. It can fire many times, once for each part that bumps it.

---

## bug-07: The Case of the Missing Number Zero

### Hook

Sprocket made a traffic light brick: red, yellow, green. It should count through three colours. It crashes before it shows even one. Sprocket started counting in the wrong place.

### You will learn

In Luau, a list starts at number 1. There is nothing at number 0.

### Before you start

- You have done bug-04, so you know what `nil` means.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `TrafficBrick`. Anchored ON.
- A **Script** in ServerScriptService with the code below.

### The broken code

```lua
local brick = workspace.TrafficBrick
local colors = {"Bright red", "Bright yellow", "Bright green"}

for i = 0, #colors do
    print("Color " .. i .. " is " .. colors[i])
    brick.BrickColor = BrickColor.new(colors[i])
    task.wait(1)
end
```

### What goes wrong

Press Play. The brick does not change colour at all. A red message shows up in Output:

`ServerScriptService.Script:5: attempt to concatenate string with nil`

"Concatenate" is a big word for "glue together". The `..` is the glue. This is a **runtime error**. It happens on the very first trip around the loop.

### Hint ladder

1. The error says `nil` again. Something on line 5 is nothing. Which thing could it be?
2. `colors[i]` means "the item at place number i". What is `i` on the first trip around the loop?
3. Count the list on your fingers: red is 1, yellow is 2, green is 3. What is at place 0?

### The bug

Line 4 says `for i = 0, #colors do`. So `i` starts at 0. Luau lists start at 1. `colors[0]` is `nil`. Line 5 tries to glue `nil` onto some words and crashes. The loop should start at 1.

Many other coding languages do start at 0. AI helpers know lots of languages and sometimes mix them up. This is a classic Sprocket Slip.

### The fixed code

```lua
local brick = workspace.TrafficBrick
local colors = {"Bright red", "Bright yellow", "Bright green"}

for i = 1, #colors do
    print("Color " .. i .. " is " .. colors[i])
    brick.BrickColor = BrickColor.new(colors[i])
    task.wait(1)
end
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau script should change a part to red, then yellow, then green.
Instead the part does not change at all.
The Output window says:
ServerScriptService.Script:5: attempt to concatenate string with nil
Here is my whole script:
(paste the script here)
What is nil on line 5, and why? Remember this is Luau, not another language.
```

### Test it

1. Stop the game. Change the `0` on line 4 to `1`.
2. Press Play.
3. Expected: the brick goes red, then yellow, then green, one second apart. Output prints:
   `Color 1 is Bright red`
   `Color 2 is Bright yellow`
   `Color 3 is Bright green`
4. No red error. The brick stays green at the end.

### Detective tip

For any loop, check the FIRST trip and the LAST trip by hand. Write down what `i` is each time. Most loop bugs hide at the two ends.

### Safety and kindness note

If an AI helper gives you code from the wrong language, it is not being sneaky; it just needs you to check its work.

### Challenge

No red error this time. But the brick never turns green. Find the slip.

```lua
local brick = workspace.TrafficBrick
local colors = {"Bright red", "Bright yellow", "Bright green"}

for i = 1, #colors - 1 do
    print("Color " .. i .. " is " .. colors[i])
    brick.BrickColor = BrickColor.new(colors[i])
    task.wait(1)
end
```

**Answer**

Line 4. `#colors` is 3, so `#colors - 1` is 2. The loop stops after place 2 and never gets to green at place 3. Take away the `- 1`. This is a logic bug: the code runs with no error but stops one short.

### Quick quiz

**Q:** `local pets = {"cat", "dog", "fish"}`. What is `pets[1]`?
**A:** `"cat"`. Luau lists start at 1.

---

## bug-08: The Case of the Script That Never Woke Up

### Hook

The lava code is perfect. Every letter is right. Every `end` is there. You jump on the brick and nothing happens. The Output window is empty. Not one word. The code is fine. So what is wrong?

### You will learn

There are two kinds of script. A **Script** runs on the server, the big computer that runs the game for everyone. A **LocalScript** runs on one player's own device, and only when it is in certain places. Pick the wrong kind or the wrong place and your code never runs.

### Before you start

- You have done bug-02 and bug-04.
- New Baseplate. Output window open.
- A Part in Workspace named exactly `LavaBrick`. Anchored ON.
- This time the script goes **inside the part**. Hover over `LavaBrick` in the Explorer, click the plus, and insert a **LocalScript**. Yes, a LocalScript. That is what Sprocket did.
- Put the code below in it.

### The broken code

```lua
-- This code is inside a LocalScript, inside the part named LavaBrick
print("Lava script is awake!")
local brick = script.Parent

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
    end
end)
```

### What goes wrong

Press Play and walk onto the brick. Nothing happens. Now look at Output. There is no red error. There is no `Lava script is awake!` either. Line 2 never ran.

This is not a syntax error, a runtime error, or a logic bug in the code. The script never started at all. It is in the wrong kind of container.

### Hint ladder

1. Line 2 prints a message as soon as the script starts. Did you see that message?
2. If the very first line did not run, the problem is not inside the code. Look in the Explorer. What kind of script is it?
3. A LocalScript does not run when it sits inside a part in Workspace. Which kind of script does?

### The bug

No line of the code is wrong. The bug is the **kind of script**. A LocalScript only runs in a few places that belong to a player. Those places are StarterPlayerScripts, StarterCharacterScripts, StarterGui and StarterPack. A brick in Workspace is not one of them, so Roblox never starts the script. A lava brick should work for every player, so it belongs in a normal **Script**, which runs on the server.

### The fixed code

Delete the LocalScript. Insert a **Script** into `LavaBrick`. Put the same code in it. Only the comment on line 1 changes.

```lua
-- This code is inside a Script, inside the part named LavaBrick
print("Lava script is awake!")
local brick = script.Parent

brick.Touched:Connect(function(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0
        print("Ouch! Lava!")
    end
end)
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
My Roblox Luau lava brick does nothing when I touch it.
I expected my character to reset.
There is no red error in the Output window.
The print on line 2 never shows up, so I think the script is not running.
My code is in a LocalScript. The LocalScript is inside a Part named LavaBrick in Workspace.
Here is my whole script:
(paste the script here)
Is this the right kind of script and the right place for it? Please explain why or why not.
```

### Test it

1. Stop the game. Delete the LocalScript. Insert a Script into `LavaBrick` and paste the code.
2. Press Play.
3. Expected: Output prints `Lava script is awake!` straight away.
4. Walk onto the brick.
5. Expected: your character resets and Output prints `Ouch! Lava!`.

### Detective tip

Put a `print` on the first line of a new script. If you never see it, stop reading the code. Check what kind of script it is and where it lives.

### Safety and kindness note

Things that must be fair for everyone, like lava and coins, belong on the server, where every player gets the same rules.

### Challenge

Sprocket wants to say hello to the player. This code is in a **Script** in ServerScriptService. It crashes. The code would be fine somewhere else. Where?

```lua
local Players = game:GetService("Players")
local player = Players.LocalPlayer
print("Hello, " .. player.Name)
```

**Answer**

`Players.LocalPlayer` means "the player on this device". The server is not any player's device, so on the server `LocalPlayer` is `nil`. Line 3 then crashes with an "attempt to index nil" error. The fix is the kind of script again: put this code in a **LocalScript** inside StarterPlayer, then StarterPlayerScripts.

### Quick quiz

**Q:** You put a LocalScript inside a part in Workspace. Does it run?
**A:** No. Use a Script there.

---

## bug-09: The Case of the Scoreboard That Was Never There

### Hook

New game, new world. Sprocket wants a coin counter on the side of the screen in Minecraft. Sprocket types the commands. The chat turns red. Twice. Where is the scoreboard? Maybe it was never there.

### You will learn

You have to make a thing before you can use it. A scoreboard needs an "objective" created first. An objective is the list that holds the scores.

### Before you start

- **Minecraft Java Edition 26.4.** These commands were checked for that version. This lesson is not for Bedrock Edition.
- Create a new world: Game Mode **Creative**, Allow Commands **ON**. A Superflat world is nice and tidy for this.
- Press T to open chat. Commands in chat start with a `/`.
- No command blocks and no datapack needed. Type each command in chat, one at a time, in order.

### The broken code

```mcfunction
/scoreboard objectives setdisplay sidebar coins
/scoreboard players add @s coins 1
```

### What goes wrong

Both commands fail. Each time, chat shows a red message that says the scoreboard objective named `coins` is unknown. Under it, chat shows your command again, with a marker at the spot where things went wrong. No scoreboard shows up on the screen.

There is another clue before you even press Enter. The word `coins` turns red as you type it.

This is like a **runtime error**. The commands are spelled right. They fail because something they need does not exist yet.

### Hint ladder

1. Read the red message. Which word does Minecraft not know?
2. Line 1 says "show `coins` on the sidebar". Line 2 says "add 1 to `coins`". Which line says "make `coins`"?
3. A command is missing from the very top. It starts with `/scoreboard objectives add`.

### The bug

No line is wrong. A line is **missing**. Sprocket used the objective `coins` but never created it. Minecraft cannot show or change a score list that does not exist. Create it first with `/scoreboard objectives add coins dummy`. The word `dummy` means "this score only changes when a command changes it".

### The fixed code

```mcfunction
/scoreboard objectives add coins dummy
/scoreboard objectives setdisplay sidebar coins
/scoreboard players add @s coins 1
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
I am using Minecraft Java Edition 26.4. I type commands in chat. No datapack.
I want a coin counter on the sidebar.
I typed these two commands in this order:
/scoreboard objectives setdisplay sidebar coins
/scoreboard players add @s coins 1
I expected a scoreboard on the right of the screen.
Instead both commands failed with this red message:
(type the red message here, word for word)
What did I forget to do first? Please give me the commands in the right order for my version.
```

### Test it

1. Type the first fixed command. Expected: a normal message that says a new objective was created.
2. Type the second. Expected: a normal message about the display slot. Nothing on the side of the screen yet. That is fine. The list is still empty.
3. Type the third. Expected: a scoreboard shows up on the right side of the screen with your player name and the number 1.
4. Type the third command again. Expected: the number goes up to 2.
5. To tidy up when you are done: `/scoreboard objectives remove coins`

### Detective tip

Watch the colours while you type a command. If a word turns red before you press Enter, Minecraft already has a problem with that word. Stop and fix it there.

### Safety and kindness note

Only run commands in your own world or where the owner says you may, because commands can change things for everyone.

### Challenge

You removed the old objective to start again. Then Sprocket typed these three commands. The first one works. The next two fail. Find the slip.

```mcfunction
/scoreboard objectives add coins dummy
/scoreboard objectives setdisplay sidebar Coins
/scoreboard players add @s Coins 1
```

**Answer**

The objective was made as `coins` with a small c. Lines 2 and 3 say `Coins` with a capital C. Minecraft is as picky about capital letters as Roblox is. `Coins` was never created, so it is unknown. Use `coins` in every line.

### Quick quiz

**Q:** Which must come first: showing an objective on the sidebar, or creating it?
**A:** Creating it. You cannot show something that does not exist.

---

## bug-10: The Case of the Glowing Everything

### Hook

Sprocket wanted to make the sheep glow so they are easy to find at night. One command later the sheep glow. So do the cows. So does a slime hopping past. So do YOU. Sprocket asked for too much.

### You will learn

`@e` means EVERY entity: every animal, every monster, and every player. Add a filter in square brackets to pick only the ones you want.

### Before you start

- You have done bug-09.
- **Minecraft Java Edition 26.4.** Not for Bedrock Edition.
- A world in Creative with Allow Commands ON. Stand in an open flat spot.
- Type these four commands in chat to set the scene. `~2 ~ ~` means "two blocks to the side of me".

```mcfunction
/summon minecraft:sheep ~2 ~ ~
/summon minecraft:sheep ~2 ~ ~
/summon minecraft:cow ~-2 ~ ~
/summon minecraft:cow ~-2 ~ ~
```

### The broken code

```mcfunction
/effect give @e minecraft:glowing 30
```

### What goes wrong

The command works. There is no red message. That is the problem. Chat says the effect was given to a lot more than two targets. The sheep get a bright outline. The cows get one too. So does any other mob close by. You also get the effect: look for the effect icon on your screen, or press F5 to see yourself glow.

This is a **logic bug**. Minecraft did just what the command said. The command said the wrong thing.

### Hint ladder

1. How many sheep did you make? How many targets does the chat message count?
2. The word that picks the targets is `@e`. What do you think the `e` stands for?
3. `@e` is every entity. You can add a filter after it, like this: `@e[type=...]`. What type do we want?

### The bug

The selector `@e` has no filter. It picks every entity in the loaded world, and players count as entities too. Sprocket only wanted sheep. Add `[type=minecraft:sheep]` straight after `@e`, with no space.

### The fixed code

```mcfunction
/effect give @e[type=minecraft:sheep] minecraft:glowing 30
```

### Ask Sprocket

AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account. Type this:

```text
I am using Minecraft Java Edition 26.4. I type commands in chat. No datapack.
I typed this command:
/effect give @e minecraft:glowing 30
I expected only the sheep to glow.
Instead the cows, the other mobs and my own player all glow too.
There was no red error. The chat message was:
(type the chat message here, word for word)
How do I change the target selector so it only picks sheep? Please explain each part.
```

### Test it

1. Clear the old glow first: `/effect clear @e`
2. Type the fixed command.
3. Expected: chat counts 2 targets (more if other sheep live close by). Only sheep have an outline. The cows do not. You have no new effect icon.
4. The glow ends by itself after 30 seconds.

### Detective tip

Read the number in the chat message after a command. If you expected 2 targets and it says 14, your selector is too wide. You can test a selector safely first with `/say`, like this: `/say @e[type=minecraft:sheep]` lists what it picks.

### Safety and kindness note

Try a wide selector with something harmless like glowing first, because `@e` with a stronger command could wreck a world you or a friend worked hard on.

### Challenge

There are two sheep. Sprocket wants to teleport to the nearest one and types this. Chat turns red and nothing happens. Find the slip.

```mcfunction
/tp @s @e[type=minecraft:sheep]
```

**Answer**

You can only teleport to ONE place. `@e[type=minecraft:sheep]` could pick many sheep, so Minecraft refuses the command. Tell it to pick just one, the nearest:

```mcfunction
/tp @s @e[type=minecraft:sheep,sort=nearest,limit=1]
```

There is a short cut too. `@n` means "the nearest entity", so `/tp @s @n[type=minecraft:sheep]` does the same job.

### Quick quiz

**Q:** Does `@e` include players?
**A:** Yes. `@e` is every entity, and players are entities. Use `@a` for all players only, or add a `type=` filter.

---

## Verification notes

Nothing in this track was run. Studio and Minecraft were not available, so every script was traced by hand, line by line, for both the broken and the fixed version. Please run each lesson once before recording. The items below are the ones most worth checking.

**All Roblox lessons**

- Error lines are written for a script named `Script` in ServerScriptService. If the script has another name or place, the start of the line changes. Output also adds "Stack Begin / Stack End" lines under an error.
- `Touched` only fires when something is moving, so every touch test needs the character to walk on, or (bug-04) the unanchored `Ball` to fall.

**Per lesson**

- **bug-01**: Quoted error `Lavabrick is not a valid member of Workspace "Workspace"`. Confident in the format; check the exact punctuation on screen. Same for the challenge (`Brickcolor is not a valid member of Part "Workspace.LavaBrick"`), which is described, not quoted.
- **bug-02**: Syntax error. Wording is described, not quoted. Expect something close to `Expected 'end' (to close 'function' at line 3), got ')'`, maybe with a "did you forget to close" hint that names line 5. Check which line number Studio reports (line 8 expected) and adjust the narration if needed.
- **bug-03**: Syntax error. Described, not quoted. Expect something close to `Expected 'then' when parsing if statement, got '='` on line 8. Check that the challenge (`clicks == clicks + 1` as a statement) reports a syntax error on line 6 as claimed.
- **bug-04**: Quoted error `attempt to index nil with 'Health'`. Confident. Make sure the ball really lands on the brick; if the error does not show, the ball missed. A character with accessories can also trigger the error when walking on the brick, which is fine, but it means the broken version may error for the player too.
- **bug-05**: Highest risk to record. Save first. The timeout error is described, not quoted; I believe it reads close to `Script timeout: exhausted allowed execution time`, and the wait before it appears depends on a Studio setting (script timeout length), so time it on your machine. Check that Studio recovers by itself on your build; if it does not, show the broken run as recorded footage only.
- **bug-06**: Logic bug, no error. The number of coins from one step varies by avatar and movement; do not promise "30" on screen. The counter is one shared number for the whole server, which is fine for a solo test but is not a per-player coin system.
- **bug-07**: Quoted error `attempt to concatenate string with nil`. Confident (the `..` chain is evaluated right to left, so the string-with-nil pair is what fails). The print was put before the BrickColor line on purpose, so the lesson does not depend on what `BrickColor.new(nil)` does.
- **bug-08**: Checked against the official script locations page: LocalScripts run from StarterPlayerScripts, StarterCharacterScripts, StarterGui and StarterPack, and not from Workspace or ServerScriptService. One exception not mentioned in the lesson: a LocalScript inside the player's own character model does run, and the character is in Workspace. Also not mentioned: a Script has a RunContext property; the lesson assumes the default (Legacy). Confirm the silent no-run on a part in Workspace in your Studio build.
- **bug-09**: Version pinned to Java Edition 26.4, listed on the Minecraft Wiki as the latest stable release (8 December 2026); a 26.4.1 release candidate existed when this was written, so re-check the version on recording day. Syntax for `scoreboard objectives add`, `objectives setdisplay` and `players add` was checked on the wiki. The wiki confirms these fail when the objective does not exist but does not give the message text, so it is described, not quoted; I believe it is `Unknown scoreboard objective 'coins'`. Also check: the red colouring of `coins` while typing, that the sidebar stays hidden until a score exists, and the label "Allow Commands" on the create-world screen.
- **bug-10**: Wiki confirms `@e` includes players, `type=`, `sort=nearest`, `limit=1`, and `@n` (added in 1.21). The chat messages are described, not quoted. Check: the target count wording, that the glowing icon shows on the player's HUD, and that a Superflat world has stray mobs (slimes) for the "everything glows" reveal. The challenge relies on `/tp` refusing a destination selector that could match more than one entity; the wiki says such a command cannot be parsed but gives no message text, so test it and read the real message.
- **Minecraft formatting**: commands in the `mcfunction` fences are written with a leading `/` because they are typed in chat. Strip the `/` if they are ever pasted into a function file.
