# Track 01: Roblox Studio Foundations

**Who it is for:** Beginners of any age, from about 8 up: kids, teens and adults who have played Roblox games and now want to make their own. Younger learners should work through it with a parent or guardian.

**What you can build by the end:** A small obby (obstacle course) with lava, checkpoints, coins and a scoreboard. You will write every script yourself and understand each line.

**What you need:** Roblox Studio on a computer (Windows or Mac). Studio does not run on phones or tablets. If you are a younger learner, ask a parent or guardian to help install it.

**How each lesson works:**

- Start each lesson from a fresh **Baseplate** place unless the lesson says to reuse an old one. (When Studio opens, look for the Baseplate template.)
- To add a script: in the **Explorer** window, hover over the object, click the **+** button, and pick **Script**. A new script has one line of code in it already. Delete that line first.
- To test: press **Play** (the Test mode, F5). To stop: press **Stop** (Shift+F5).
- To see messages and errors: open the **Output** window. Look for it in Studio's **Window** menu.
- All scripts in this track are the plain **Script** kind (they run on the server). We never use a LocalScript here.
- **Sprocket** is our robot AI sidekick. Sprocket is friendly and fast, but not always right. In every lesson there is a **Sprocket Slip**. Your job is to catch it.
- AI tools have age limits. If you are under the limit, use one **with a parent or guardian, on their account**.

---

## rbx-01: Hello, Studio! Your First Script

### Hook
Your computer is about to say hello to you, because you told it to. Can you make it say something sillier?

### You will learn
A script is a list of instructions. The computer reads it from the top line to the bottom line.

### You will build
A script that prints three secret messages in the Output window when the game starts.

### Before you start
- Needs: nothing. This is the first lesson.
- Open a new Baseplate place.
- Open the Output window (look in the Window menu).
- In Explorer, hover over **ServerScriptService**, click **+**, pick **Script**. Rename it `HelloScript` (right-click it and look for Rename).
- Delete the line that is already in the script.

### The code
Script `HelloScript` in ServerScriptService:

```lua
-- Lines that start with two dashes are notes for humans.
print("Hello, world!")
print("I made this script myself.")
print(2 + 3)
```

### How it works
- Line 1 is a **comment**. The computer skips it.
- `print` (lines 2-4) writes a message in the Output window.
- Words go inside quote marks. That is called a **string**.
- Line 4 has no quote marks, so the computer does the math and prints `5`.
- The lines run in order, top to bottom.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a Script in ServerScriptService with three print lines. I want to add a line that prints how many days are in 3 weeks using math. I will test it by pressing Play and reading the Output window. Please show the line and explain what each part does.

### Sprocket Slip
Sprocket says: "Easy! Add a **LocalScript** to ServerScriptService and put your print lines in it."

How to notice: you press Play and nothing prints. No error either. Spooky.

Why: a LocalScript only runs in places that belong to a player's own computer. ServerScriptService belongs to the server, so a LocalScript there never runs.

Correct version: use a plain **Script** in ServerScriptService.

### Test it
1. Press Play.
2. Look at the Output window.
3. Expect three lines: `Hello, world!`, `I made this script myself.`, and `5`.
4. Press Stop.

### Common mistake
Forgetting a quote mark, like `print("Hello)`. Studio underlines the line in red and the script will not run. Fix: every string needs a quote mark at the start and at the end.

### Safety and kindness note
Do not put your real name, school or address in a print message. Games get shared.

### Challenge
Make the script print a three-line joke, with the punchline last. Hint: one `print` per line, and remember the order.

### Quick quiz
**Q:** What does `print("2 + 3")` show: `5` or `2 + 3`?
**A:** `2 + 3`. The quote marks make it a string, so no math happens.

---

## rbx-02: The Magic Brick

### Hook
A brick floats in the air. It turns glowing red. It goes see-through. Then it drops like a rock. Nobody touched it.

### You will learn
Every part has **properties** (like color and see-through-ness), and a script can change them.

### You will build
A floating brick that changes color, glows, fades and then falls, all from code.

### Before you start
- Needs: rbx-01.
- New Baseplate place.
- Insert a part (look for the **Part** button on the Home toolbar). Rename it `MagicBrick`. The capital letters matter.
- Move it up so it floats above the ground, a little away from the spawn.
- In the **Properties** window, tick **Anchored**. (Anchored means "stay put".)
- Add a **Script** to ServerScriptService. Rename it `BrickScript`.

### The code
Script `BrickScript` in ServerScriptService:

```lua
task.wait(5) -- wait 5 seconds so you can get ready to watch

workspace.MagicBrick.Color = Color3.fromRGB(255, 0, 0) -- red
workspace.MagicBrick.Material = Enum.Material.Neon -- glow

task.wait(2)
workspace.MagicBrick.Transparency = 0.5 -- half see-through

task.wait(2)
workspace.MagicBrick.Anchored = false -- let go!
```

### How it works
- `workspace.MagicBrick` is a path. It means "in Workspace, find the thing named MagicBrick".
- The dot after it picks a property: `.Color`, `.Material`, `.Transparency`, `.Anchored`.
- The `=` sign means "set it to".
- `Color3.fromRGB(255, 0, 0)` mixes red, green and blue. Each number goes from 0 to 255.
- `Transparency` goes from 0 (solid) to 1 (invisible).
- `task.wait(2)` is a helper that pauses for 2 seconds so you can see each change.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named MagicBrick in Workspace and a Script in ServerScriptService. I want the script to turn the brick bright blue and make it glow. I will test it by pressing Play and watching the brick. Please show the code and explain each line.

### Sprocket Slip
Sprocket writes:

```lua
workspace.MagicBrick.Color = "red"
```

How to notice: the brick does not change. The Output window shows a red error on that line saying it expected a Color3.

Why: `Color` needs a Color3 value, not a word in quotes.

Correct version:

```lua
workspace.MagicBrick.Color = Color3.fromRGB(255, 0, 0)
```

### Test it
1. Press Play and walk over to look at the brick.
2. After 5 seconds, expect it to turn glowing red.
3. Two seconds later, expect it to go half see-through.
4. Two seconds later, expect it to fall to the ground.
5. Press Stop. The brick goes back to where it was.

### Common mistake
Spelling the name differently, like `workspace.Magicbrick` or `workspace.magicBrick`. The Output window says it "is not a valid member of Workspace". Fix: the name in the code must match the name in Explorer exactly, capitals too.

### Safety and kindness note
Flashing and glowing things can bother some people's eyes. Keep changes slow.

### Challenge
Make the brick turn invisible instead of half see-through. Hint: which Transparency number means "all the way"?

### Quick quiz
**Q:** What does `Anchored = false` do to a part floating in the air?
**A:** It lets go of the part, so gravity makes it fall.

---

## rbx-03: Name It! Variables

### Hook
What if you could change one number and the whole brick grew into a giant? Let's build a control panel made of names.

### You will learn
A **variable** is a name that holds something, so you can use it again and again.

### You will build
A "control panel" at the top of a script. Change one number and the brick changes size.

### Before you start
- Needs: rbx-02.
- New Baseplate place.
- Insert a Part. Rename it `MagicBrick`. Tick **Anchored** in Properties. Leave it sitting on the ground.
- Add a **Script** to ServerScriptService. Rename it `ControlPanel`.

### The code
Script `ControlPanel` in ServerScriptService:

```lua
-- The control panel: change these!
local brick = workspace.MagicBrick
local size = 6
local seeThrough = 0.3
local message = "I am a medium brick."

-- The work: these lines use the names above.
brick.Size = Vector3.new(size, size, size)
brick.Transparency = seeThrough
print(message)
print(size * 2)
```

### How it works
- `local` makes a new variable. `local size = 6` means "the name size now holds 6".
- `brick` holds the part itself, so we do not have to type `workspace.MagicBrick` every time.
- `Vector3.new(size, size, size)` is three numbers together: how wide, how tall, how deep.
- `size` is used four times (three in Size, once in the last print). Change it once at the top and all four change.
- `message` holds a string. `seeThrough` holds a number.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named MagicBrick in Workspace, and a Script in ServerScriptService that uses variables for the brick, its size and its transparency. I want to add a variable for the brick's color and use it. I will test it by pressing Play and looking at the brick. Please show the new lines and explain what a variable is.

### Sprocket Slip
Sprocket writes the first line like this:

```lua
local brick = script.Parent
```

How to notice: the brick does not change. The Output window shows a red error saying Size is not a valid member of ServerScriptService.

Why: `script.Parent` means "the thing this script is inside". Our script is inside ServerScriptService, not inside the brick. Sprocket guessed where the script was.

Correct version (for a script in ServerScriptService):

```lua
local brick = workspace.MagicBrick
```

### Test it
1. Press Play.
2. Expect a brick 6 studs wide, tall and deep, a little see-through.
3. Expect the Output window to show `I am a medium brick.` and `12`.
4. Press Stop. Change `size` to `12`. Press Play again. Expect a much bigger brick and `24`.

### Common mistake
Making a variable with one spelling and using another, like `local size = 6` then `Vector3.new(Size, Size, Size)`. Capital `Size` is a different name that holds nothing. Fix: copy the name exactly.

### Safety and kindness note
Good names are kind to the next reader. `size` is better than `x7`.

### Challenge
Add three variables, `wide`, `tall` and `deep`, and make a long flat bridge. Hint: Vector3.new takes them in that order.

### Quick quiz
**Q:** If `local size = 6`, what does `print(size * 2)` show?
**A:** `12`.

---

## rbx-04: The Ghost Wall

### Hook
There is a wall in your way. In five seconds it turns into a ghost, and you can walk right through it. Then it slams shut.

### You will learn
A **function** is a set of instructions with a name. You write it once and **call** it whenever you want.

### You will build
A wall that goes ghostly (see-through and walk-through) and then solid again.

### Before you start
- Needs: rbx-03.
- New Baseplate place.
- Insert a Part. Rename it `GhostWall`. Tick **Anchored**.
- Make it wall-shaped (wide and tall, thin). Stand it on the ground near the spawn.
- Add a **Script** to ServerScriptService. Rename it `WallScript`.

### The code
Script `WallScript` in ServerScriptService:

```lua
local wall = workspace.GhostWall

-- Teach the computer a new trick called goGhost.
local function goGhost()
    wall.Transparency = 0.7
    wall.CanCollide = false -- things pass through
    print("Wall is a ghost!")
end

-- Teach it another trick called goSolid.
local function goSolid()
    wall.Transparency = 0
    wall.CanCollide = true -- things bump into it
    print("Wall is solid!")
end

-- Now use the tricks.
task.wait(5)
goGhost()
task.wait(5)
goSolid()
```

### How it works
- `local function goGhost()` starts a function. `end` finishes it.
- The lines inside do **not** run when the computer reads them. They wait.
- `goGhost()` with brackets **calls** the function. That is when the inside lines run.
- `CanCollide = false` means players and parts pass through.
- The functions are written above the place where we call them. The computer has to learn the trick before it can do it.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named GhostWall in Workspace and a Script in ServerScriptService with two functions, goGhost and goSolid. I want a third function called goGold that turns the wall yellow and glowing. I will test it by pressing Play and watching the wall. Please show the function, show where to call it, and explain it.

### Sprocket Slip
Sprocket tidies up your script and moves the calls to the top:

```lua
local wall = workspace.GhostWall

task.wait(5)
goGhost()

local function goGhost()
    wall.Transparency = 0.7
    wall.CanCollide = false
end
```

How to notice: after 5 seconds nothing happens to the wall. The Output window shows a red error about trying to call a nil value.

Why: the script runs top to bottom. On the `goGhost()` line, the function has not been made yet, so the name holds nothing ("nil").

Correct version: put the `local function` part first and the call after it, like in The code.

### Test it
1. Press Play. Walk into the wall. Expect to bump into it.
2. After 5 seconds, expect the wall to go see-through and `Wall is a ghost!` in the Output window.
3. Walk through the wall. Expect it to work.
4. After 5 more seconds, expect the wall to be solid again and `Wall is solid!` in the Output window.

### Common mistake
Writing the function but never calling it. Nothing happens and there is no error. Fix: add a line with the function's name and brackets, like `goGhost()`.

### Safety and kindness note
If you stand inside the wall when it turns solid you may get pushed out. That is fine in your own test, but do not use it to trap other players.

### Challenge
Make the wall go ghost, solid, ghost, solid. Hint: you already have the functions. You only need more calls and more waits.

### Quick quiz
**Q:** What is the difference between `local function goGhost()` and `goGhost()`?
**A:** The first one makes (defines) the function. The second one runs (calls) it.

---

## rbx-05: Touch and Go

### Hook
So far our scripts only run at the start. Now the game will listen for something to happen. Step on the brick and see who gets caught.

### You will learn
An **event** tells your script when something happens. You **connect** a function to it, and Roblox calls that function for you.

### You will build
A brick that turns green when anything touches it, and prints the name of the thing that touched it.

### Before you start
- Needs: rbx-04.
- New Baseplate place.
- Insert a Part. Rename it `TouchBrick`. Tick **Anchored**. Leave it on the ground near the spawn.
- This time the script goes **inside the brick**: in Explorer, hover over `TouchBrick`, click **+**, pick **Script**. Rename it `TouchScript`.

### The code
Script `TouchScript` inside the part `TouchBrick`:

```lua
local brick = script.Parent -- the part this script is inside

-- This runs every time something touches the brick.
local function onTouch(hit)
    print(hit.Name .. " touched the brick")
    brick.Color = Color3.fromRGB(0, 255, 0)
end

-- Tell the brick: when you are touched, call onTouch.
brick.Touched:Connect(onTouch)
```

### How it works
- `script.Parent` is the thing the script sits inside. Here that is `TouchBrick`. (This is the right time to use it.)
- `Touched` is an event that every part has.
- `brick.Touched:Connect(onTouch)` means "when Touched happens, call onTouch".
- Roblox hands our function one thing: the part that did the touching. We named it `hit`.
- `..` glues two strings together.
- Notice there are no brackets after `onTouch` on the last line. We hand over the function. We do not call it ourselves.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named TouchBrick with a Script inside it. The script connects a function called onTouch to the Touched event. I want the brick to also become half see-through when touched. I will test it by pressing Play and walking onto the brick. Please show the code and explain how Connect works.

### Sprocket Slip
Sprocket writes the last line like this:

```lua
brick.Touched:Connect(onTouch())
```

How to notice: a red error shows up in the Output window right when the game starts, before you touch anything. It says something about indexing nil with 'Name'. The brick never turns green.

Why: `onTouch()` with brackets calls the function right now, with nothing for `hit`. So `hit.Name` breaks.

Correct version:

```lua
brick.Touched:Connect(onTouch)
```

### Test it
1. Press Play. Walk onto the brick.
2. Expect the brick to turn green.
3. Expect lines in the Output window such as `LeftFoot touched the brick`. The names are body parts of your character.
4. Count the lines. There are lots! One for each body part, each time it touches. Remember this. We fix it in rbx-08.

### Common mistake
Forgetting to tick **Anchored** on the brick. Then the Output window may show `Baseplate touched the brick`, because the loose brick bumps the ground. Fix: tick Anchored on the brick. Two anchored parts do not fire Touched on each other.

### Safety and kindness note
A touch brick that surprises players is fun. One that traps them is not. Build games you would enjoy playing.

### Challenge
What happens if you un-tick Anchored and lift the brick into the air before pressing Play? Guess first, then try it. Hint: read the Output window.

### Quick quiz
**Q:** In `local function onTouch(hit)`, what is `hit`?
**A:** The part that touched the brick, like a foot or a ball.

---

## rbx-06: The Speed Pad

### Hook
Step on the yellow pad and you run twice as fast. But what if a ball rolls onto the pad? Will the script panic?

### You will learn
An **if statement** asks a yes-or-no question. The code inside only runs when the answer is yes.

### You will build
A speed pad that makes players fast, and safely ignores anything that is not a player character.

### Before you start
- Needs: rbx-05.
- New Baseplate place.
- Insert a Part. Rename it `SpeedPad`. Tick **Anchored**. Make it flat and wide. Leave it on the ground.
- Insert a second Part. Rename it `TestBall`. Do **not** anchor it. Lift it into the air right above the pad, so it will fall on the pad when the game starts.
- Add a **Script** inside `SpeedPad`. Rename it `PadScript`.

### The code
Script `PadScript` inside the part `SpeedPad`:

```lua
local pad = script.Parent

local function onTouch(hit)
    -- A foot's parent is the whole character.
    local character = hit.Parent
    -- Look for a Humanoid. Characters have one. Balls do not.
    local humanoid = character:FindFirstChildOfClass("Humanoid")

    if humanoid then
        humanoid.WalkSpeed = 32 -- normal speed is 16
        pad.Color = Color3.fromRGB(255, 255, 0)
        print("Zoom!")
    end
end

pad.Touched:Connect(onTouch)
```

### How it works
- `hit` is one body part, like a foot. `hit.Parent` is the thing the foot belongs to: the character.
- A **Humanoid** is the object inside a character that holds its health and speed.
- `FindFirstChildOfClass("Humanoid")` looks for one. If there is none, it gives back `nil`, which means "nothing".
- `if humanoid then` asks: "did we find one?" The lines up to `end` only run if yes.
- When the ball touches the pad, no Humanoid is found, so the script calmly does nothing.
- There are two `end`s. One closes the `if`. One closes the `function`. Each `if` and each `function` needs its own `end`.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named SpeedPad with a Script inside it. On Touched it finds the Humanoid with FindFirstChildOfClass and sets WalkSpeed to 32. I want a second pad that makes players jump higher instead. I will test it by pressing Play, stepping on the pad and jumping. Please show the code, keep the Humanoid check, and explain which Humanoid property you used and why.

### Sprocket Slip
Sprocket says "we can make this shorter!" and writes:

```lua
local function onTouch(hit)
    hit.Parent.Humanoid.WalkSpeed = 32
end
```

How to notice: press Play. The ball lands on the pad and a red error appears in the Output window saying Humanoid is not a valid member of Workspace.

Why: Sprocket forgot the check. The ball's parent is Workspace, and Workspace has no Humanoid. The code only works when the toucher is a character.

Correct version: find the Humanoid first and use `if humanoid then`, like in The code.

### Test it
1. Press Play. The ball drops on the pad.
2. Expect **no** red error and no `Zoom!` yet.
3. Walk onto the pad. Expect `Zoom!` in the Output window, a yellow pad, and a much faster character.
4. Press Stop.

### Common mistake
Forgetting an `end`. Studio underlines code in red and the script will not run. Fix: count them. One `end` for the `if`, one `end` for the `function`.

### Safety and kindness note
Super speed is fun, but too fast makes a game hard to control. Test that your game is still playable.

### Challenge
Add a second pad named `SlowPad` that sets the speed back to normal. Hint: normal WalkSpeed is 16, and the pad needs its own script.

### Quick quiz
**Q:** Why do we check `if humanoid then` before changing WalkSpeed?
**A:** Because not everything that touches the pad is a character. Without the check, the script breaks when something else touches it.

---

## rbx-07: Disco Floor

### Hook
One floor. Three colors. It never, ever stops. Time to dance.

### You will learn
A **while loop** repeats the same lines over and over.

### You will build
A glowing disco floor that changes color forever.

### Before you start
- Needs: rbx-06.
- New Baseplate place.
- Insert a Part. Rename it `DiscoFloor`. Tick **Anchored**. Make it flat and wide like a dance floor.
- In Properties, set its **Material** to Neon.
- Add a **Script** inside `DiscoFloor`. Rename it `DiscoScript`.

### The code
Script `DiscoScript` inside the part `DiscoFloor`:

```lua
local floor = script.Parent

-- "while true do" means: keep going forever.
while true do
    floor.Color = Color3.fromRGB(255, 0, 0) -- red
    task.wait(0.5)
    floor.Color = Color3.fromRGB(0, 255, 0) -- green
    task.wait(0.5)
    floor.Color = Color3.fromRGB(0, 0, 255) -- blue
    task.wait(0.5)
end
```

### How it works
- `while true do` starts the loop. `end` marks the bottom of it.
- When the computer reaches `end`, it jumps back up to the `while` line and goes again.
- `task.wait(0.5)` pauses for half a second. Without the pauses, the colors would change too fast to see.
- The waits also give the rest of the game time to run. A loop with no wait hogs the computer.
- Any line you put **after** the loop's `end` would never run, because the loop never finishes.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored neon Part named DiscoFloor with a Script inside it. The script uses a while true do loop with task.wait to switch between three colors. I want to add yellow and purple and make it change faster. I will test it by pressing Play and watching the floor. Please show the code and explain how the loop repeats.

### Sprocket Slip
Sprocket writes the pauses like this:

```lua
wait(0.5)
```

How to notice: it still runs, so you have to catch this one by reading. Look for a plain `wait(` with no `task.` in front.

Why: `wait` is the old way. Roblox replaced it with `task.wait`, which is more exact. Lots of old tutorials use `wait`, and AI helpers learned from old tutorials.

Correct version:

```lua
task.wait(0.5)
```

### Test it
1. Press Play.
2. Expect the floor to go red, green, blue, red, green, blue, changing every half second.
3. Watch for 10 seconds. Expect it to keep going.
4. Press Stop.

### Common mistake
Writing a `while true do` loop with no `task.wait` inside. The loop spins so fast that Studio freezes or stops the script with an error. Fix: every forever-loop needs at least one `task.wait`. Do not test this one on purpose.

### Safety and kindness note
Fast flashing lights can make some people feel sick. Keep the wait at 0.3 seconds or longer.

### Challenge
Make the floor fade away and come back while it changes color. Hint: Transparency is a property too, so you can set it between the waits.

### Quick quiz
**Q:** What happens when the computer reaches the `end` of a `while true do` loop?
**A:** It jumps back to the top of the loop and runs the lines again.

---

## rbx-08: Lava That Plays Fair

### Hook
Remember how one step on the touch brick printed a pile of lines? If that brick were lava, one step would zap you dozens of times. Let's make lava that plays fair.

### You will learn
A **debounce** is a little on/off switch (a variable) that stops code from running again too soon.

### You will build
A lava brick that takes away 20 health, at most once per second.

### Before you start
- Needs: rbx-07 (and remember what you saw in rbx-05).
- New Baseplate place.
- Insert a Part. Rename it `Lava`. Tick **Anchored**. Make it flat. Set its Color to orange and its Material to Neon in Properties.
- Add a **Script** inside `Lava`. Rename it `LavaScript`.

### The code
Script `LavaScript` inside the part `Lava`:

```lua
local lava = script.Parent
local canBurn = true -- the switch. true means "ready".

local function onTouch(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")

    -- Only burn if it is a character AND the switch is on.
    if humanoid and canBurn then
        canBurn = false -- switch off right away
        humanoid.Health = humanoid.Health - 20
        print("Ouch! Lava!")
        task.wait(1) -- cool down
        canBurn = true -- switch back on
    end
end

lava.Touched:Connect(onTouch)
```

### How it works
- `canBurn` holds `true` or `false`. It lives outside the function, so it is remembered between touches.
- `if humanoid and canBurn then` needs **both** things to be yes.
- The very first thing inside the `if` is `canBurn = false`. Now every other touch is turned away.
- `humanoid.Health - 20` takes the health now and subtracts 20. Full health is 100.
- After `task.wait(1)`, the switch goes back to `true` and the lava is ready again.
- This lava has one switch for everybody. That is fine for testing alone.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have an anchored Part named Lava with a Script inside it. On Touched it checks for a Humanoid and uses a debounce variable called canBurn so it only takes 20 health once per second. I want the lava to flash white for a moment each time it burns someone. I will test it by pressing Play, stepping on the lava and watching my health bar. Please show the code, keep the debounce, and explain why the debounce is needed.

### Sprocket Slip
Sprocket says: "You do not need a switch. I just added a wait, so it can only run once a second!"

```lua
local function onTouch(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = humanoid.Health - 20
        print("Ouch! Lava!")
        task.wait(1)
    end
end
```

How to notice: step on the lava. `Ouch! Lava!` prints many times at once and your character is gone almost straight away.

Why: every touch starts its **own** run of the function. A wait at the end of one run does not hold back the others. Only a shared switch can do that.

Correct version: use the `canBurn` variable, like in The code.

### Test it
1. Press Play. Look for your health bar (it shows up once you are hurt).
2. Step onto the lava and stay there.
3. Expect `Ouch! Lava!` about once per second, and health dropping by 20 each time.
4. Step off. Expect the damage to stop. Your health slowly grows back.

### Common mistake
Forgetting to switch it back with `canBurn = true`. The lava burns once and then never again. Fix: make sure the last line inside the `if` turns the switch back on.

### Safety and kindness note
Give players a fair chance. Lava they can see and dodge is fun. Invisible lava is just mean.

### Challenge
Make the lava hurt more but less often. Hint: two numbers in the script control this.

### Quick quiz
**Q:** Why do we set `canBurn = false` *before* the wait and not after?
**A:** So the other touches are blocked straight away, while the cool-down is still counting.

---

## rbx-09: Make It Rain

### Hook
Until now you put every part in the game by hand. Today the script builds the parts. One new ball every half second. Forever.

### You will learn
`Instance.new` lets a script create brand-new objects while the game is running.

### You will build
A machine that drops blue balls from the sky and cleans them up after 5 seconds.

### Before you start
- Needs: rbx-08.
- New Baseplate place. No parts to insert. The script makes them!
- Add a **Script** to ServerScriptService. Rename it `RainScript`.

### The code
Script `RainScript` in ServerScriptService:

```lua
local Debris = game:GetService("Debris") -- the clean-up helper

while true do
    local drop = Instance.new("Part") -- make a new part
    drop.Shape = Enum.PartType.Ball
    drop.Size = Vector3.new(2, 2, 2)
    drop.Color = Color3.fromRGB(0, 170, 255)
    drop.Position = Vector3.new(0, 50, 0) -- high above the middle
    drop.Parent = workspace -- put it in the world, last of all

    Debris:AddItem(drop, 5) -- remove it after 5 seconds
    task.wait(0.5)
end
```

### How it works
- `Instance.new("Part")` makes a new part. `"Part"` must be the real name of a kind of object.
- A new part starts off nowhere. It only shows up when we set its `Parent` to `workspace`.
- We set the look and position first and the Parent **last**. That way the part appears already finished.
- `Position` is where the part is: left-right, up-down, forward-back. `50` is high in the air.
- `game:GetService("Debris")` fetches a helper. `Debris:AddItem(drop, 5)` removes the drop 5 seconds later so the game does not fill up.
- The `while true do` loop from rbx-07 makes a new drop every half second.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a Script in ServerScriptService that uses Instance.new("Part") in a while loop to drop a ball from the sky every half second, and uses the Debris service to remove each ball after 5 seconds. I want the drops to be glowing cubes instead of balls. I will test it by pressing Play and watching them fall. Please show the code, set Parent last, and explain each property you set.

### Sprocket Slip
Sprocket writes:

```lua
local drop = Instance.new("Ball")
```

How to notice: no rain at all. The Output window shows a red error saying it is unable to create an Instance of type "Ball".

Why: there is no kind of object called "Ball". Sprocket made up a name that sounded right. AI helpers do this sometimes. A ball is a `Part` with its `Shape` set to Ball.

Correct version:

```lua
local drop = Instance.new("Part")
drop.Shape = Enum.PartType.Ball
```

### Test it
1. Press Play. Look up above the middle of the map (near the spawn).
2. Expect a blue ball to fall every half second.
3. Expect each ball to vanish about 5 seconds after it appears.
4. Stand under them. They bounce off your head. Press Stop.

### Common mistake
Forgetting `drop.Parent = workspace`. The script runs with no errors, but nothing appears, because the parts are never put in the world. Fix: add the Parent line.

### Safety and kindness note
Always clean up parts you create. Thousands of leftover parts make a game slow for everyone.

### Challenge
Right now every ball falls on the same spot. Make them fall from twice as high. Hint: which of the three Position numbers is up-down?

### Quick quiz
**Q:** Why do we set `Parent` last?
**A:** So the part shows up in the world already finished, with its size, color and position set.

---

## rbx-10: Rain Everywhere

### Hook
Our rain has a problem. Every drop lands in the same boring spot. Let's roll some dice and let the computer surprise us.

### You will learn
`math.random` picks a **random number** between two numbers you choose.

### You will build
Rainbow rain: balls of random colors falling in random places all over the map.

### Before you start
- Needs: rbx-09.
- New Baseplate place (or reuse your rbx-09 place and replace the code in `RainScript`).
- Add a **Script** to ServerScriptService. Rename it `RainScript`.

### The code
Script `RainScript` in ServerScriptService:

```lua
local Debris = game:GetService("Debris")

while true do
    local drop = Instance.new("Part")
    drop.Shape = Enum.PartType.Ball
    drop.Size = Vector3.new(2, 2, 2)

    -- Roll the dice for a place.
    local x = math.random(-40, 40)
    local z = math.random(-40, 40)
    drop.Position = Vector3.new(x, 50, z)

    -- Roll the dice three times for a color.
    local red = math.random(0, 255)
    local green = math.random(0, 255)
    local blue = math.random(0, 255)
    drop.Color = Color3.fromRGB(red, green, blue)

    drop.Parent = workspace
    Debris:AddItem(drop, 5)
    task.wait(0.2)
end
```

### How it works
- `math.random(-40, 40)` gives a whole number from -40 to 40. It can be either end, or anything between.
- The small number goes first and the big number second.
- `x` and `z` are new every time the loop goes around, so each drop gets its own spot.
- The height stays `50`, so all drops start at the same height.
- Three random numbers from 0 to 255 make a random color.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a Script in ServerScriptService that makes ball parts in a while loop and uses math.random to give each one a random position and color. I want each ball to also be a random size between 1 and 4. I will test it by pressing Play and looking at the balls. Please show the code and explain what math.random gives back.

### Sprocket Slip
Sprocket writes:

```lua
local x = math.random(40, -40)
```

How to notice: no rain. The Output window shows a red error on that line saying the interval is empty.

Why: the numbers are backwards. `math.random` needs the smaller number first. There are no numbers that start at 40 and go up to -40.

Correct version:

```lua
local x = math.random(-40, 40)
```

### Test it
1. Press Play.
2. Expect balls of many colors falling all around the spawn, about five per second.
3. Expect no two in a row to land in the same spot (almost never).
4. Press Stop, then Play again. Expect a different pattern.

### Common mistake
Rolling the dice **above** the loop instead of inside it. Then `x` and `z` are picked once and every drop lands in the same place. Fix: the `math.random` lines must be between `while true do` and its `end`.

### Safety and kindness note
Random is fair to everyone. Nobody, not even you, knows where the next drop lands.

### Challenge
Turn this into "Dodge the Meteors": make the drops hurt when they touch a player. Hint: inside the loop, each drop is a part, so it has a `Touched` event. Reuse your lava function from rbx-08 and connect it before the wait.

### Quick quiz
**Q:** What are the smallest and biggest numbers `math.random(1, 6)` can give?
**A:** 1 and 6. It works like a dice.

---

## rbx-11: Color List Disco

### Hook
Our disco floor only knew three colors, always in the same order. What if the floor had a list of your favorite colors and picked one by surprise?

### You will learn
A **table** is a list. It holds many things under one name, and each thing has a number.

### You will build
A disco floor that picks a random color from your own list.

### Before you start
- Needs: rbx-10 (and rbx-07 for the floor).
- New Baseplate place.
- Insert a Part. Rename it `DiscoFloor`. Tick **Anchored**. Make it flat and wide. Set **Material** to Neon.
- Add a **Script** inside `DiscoFloor`. Rename it `DiscoScript`.

### The code
Script `DiscoScript` inside the part `DiscoFloor`:

```lua
local floor = script.Parent

-- A table: a list inside curly brackets, with commas between.
local colors = {
    Color3.fromRGB(255, 0, 0), -- number 1: red
    Color3.fromRGB(255, 255, 0), -- number 2: yellow
    Color3.fromRGB(0, 255, 0), -- number 3: green
    Color3.fromRGB(0, 170, 255), -- number 4: blue
    Color3.fromRGB(170, 0, 255), -- number 5: purple
}

print("My list has " .. #colors .. " colors")

while true do
    local pick = math.random(1, #colors) -- a number from 1 to 5
    floor.Color = colors[pick] -- the color with that number
    task.wait(0.5)
end
```

### How it works
- The curly brackets `{ }` make a table. Commas go between the items.
- Items are numbered starting at **1**. `colors[1]` is red. `colors[5]` is purple.
- `#colors` means "how many items are in the list". Here it is 5.
- `math.random(1, #colors)` picks a number that is always on the list, even if you add more colors.
- `colors[pick]` gets the item with that number.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a neon Part named DiscoFloor with a Script inside it. The script has a table called colors with five Color3 values and a while loop that picks one with math.random(1, #colors). I want to add pink and orange to the list. I will test it by pressing Play and watching for the new colors. Please show the new table and explain how the script knows how long the list is.

### Sprocket Slip
Sprocket writes the pick like this:

```lua
local pick = math.random(0, #colors - 1)
```

How to notice: the floor changes color for a little while and then freezes on one color. The Output window shows a red error saying it expected a Color3 and got nil.

Why: in many other coding languages, lists start at 0. In Roblox, they start at **1**. When the dice rolls 0, `colors[0]` is nothing (nil), and the script breaks. Purple (number 5) also never gets picked.

Correct version:

```lua
local pick = math.random(1, #colors)
```

### Test it
1. Press Play.
2. Expect `My list has 5 colors` in the Output window.
3. Expect the floor to jump between your five colors in a random order, every half second. Sometimes the same color comes twice in a row. That is normal.
4. Watch for 30 seconds. Expect no red errors.

### Common mistake
Leaving out a comma between two items in the table. Studio underlines the code in red and the script will not run. Fix: every item needs a comma after it (the last one may have one too).

### Safety and kindness note
Bright colors that swap quickly can be hard on the eyes. Keep the wait at 0.3 seconds or longer.

### Challenge
Make a second table called `messages` with three silly strings and print a random one each time the color changes. Hint: it works just like `colors`, with its own `#`.

### Quick quiz
**Q:** If `local pets = {"cat", "dog", "fish"}`, what is `pets[2]`?
**A:** `"dog"`. Lists start at 1.

---

## rbx-12: Runway Lights

### Hook
Ten lights in a row. You could write ten scripts. Or you could write one tiny loop that says "do this to every one of them".

### You will learn
A **for loop** goes through a list and runs the same lines once for each item.

### You will build
A row of runway lights that light up one after another, go dark, and start again.

### Before you start
- Needs: rbx-11.
- New Baseplate place.
- In Explorer, hover over **Workspace**, click **+**, and pick **Folder**. Rename it `Lights`.
- Insert a Part. Tick **Anchored**. Drag it into the `Lights` folder in Explorer.
- Duplicate it (look for Duplicate when you right-click it) until there are 6 to 10 parts in the folder. Move them into a row.
- Put **only parts** in the `Lights` folder. The names of the parts do not matter.
- Add a **Script** to ServerScriptService. Rename it `LightScript`.

### The code
Script `LightScript` in ServerScriptService:

```lua
local lights = workspace.Lights

while true do
    -- Turn them on, one at a time.
    for _, light in lights:GetChildren() do
        light.Material = Enum.Material.Neon
        light.Color = Color3.fromRGB(255, 255, 0)
        task.wait(0.2)
    end

    task.wait(1)

    -- Turn them all off together.
    for _, light in lights:GetChildren() do
        light.Material = Enum.Material.SmoothPlastic
        light.Color = Color3.fromRGB(80, 80, 80)
    end

    task.wait(1)
end
```

### How it works
- `lights:GetChildren()` makes a table of everything inside the folder.
- `for _, light in ... do` goes through that table. Each time around, `light` is the next part.
- The `_` is a spot for the item's number. We do not need it, so we give it a throwaway name.
- The first for loop has a wait inside, so the lights come on one by one.
- The second for loop has no wait, so they all go dark together. A for loop always finishes, so it is safe without a wait.
- The `while true do` around both makes the show repeat.
- In older tutorials you may see `ipairs(...)` or `pairs(...)` around the list. That works too.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a Folder named Lights in Workspace with anchored Parts in it, and a Script in ServerScriptService that uses a for loop over lights:GetChildren() to light them up one at a time. I want the lights to also switch off one at a time. I will test it by pressing Play and watching the row. Please show the code and explain what GetChildren gives back.

### Sprocket Slip
Sprocket writes the loop like this:

```lua
for i = 1, #lights do
    lights[i].Material = Enum.Material.Neon
end
```

How to notice: no lights come on. The Output window shows a red error about trying to get the length of an Instance.

Why: `lights` is a Folder, not a table. You cannot use `#` on a folder. You have to ask the folder for a table of its children first.

Correct version:

```lua
for _, light in lights:GetChildren() do
    light.Material = Enum.Material.Neon
end
```

### Test it
1. Press Play. Look at your row of parts.
2. Expect them to turn glowing yellow one at a time, 0.2 seconds apart.
3. One second after the last one, expect them all to turn dark gray together.
4. One second later, expect the show to start again.
5. If the lights come on in a jumbled order, that is okay. The order is usually the order you made them in, not where they sit.

### Common mistake
Putting something that is not a part in the `Lights` folder, such as the script. The loop reaches it and breaks with an error saying Material is not a valid member. Fix: keep only parts in the folder, and keep the script in ServerScriptService.

### Safety and kindness note
Folders keep your Explorer tidy. A tidy project is easier to share with a friend or a helper.

### Challenge
Give every light a random color from a table instead of yellow. Hint: you built exactly that pick in rbx-11. Do it inside the first for loop.

### Quick quiz
**Q:** If the `Lights` folder has 8 parts, how many times do the lines inside `for _, light in lights:GetChildren() do` run?
**A:** 8 times. Once for each part.

---

## rbx-13: Coin Collector

### Hook
A game feels real when it keeps score. Let's put your name on a scoreboard and fill the map with coins to grab.

### You will learn
**leaderstats** is a specially named folder. Put a number in it and Roblox shows it on the scoreboard.

### You will build
A scoreboard with a `Coins` score, and coins that vanish when you grab them and come back 3 seconds later.

### Before you start
- Needs: rbx-12 (and rbx-08 for the debounce).
- New Baseplate place.
- Add a **Script** to ServerScriptService. Rename it `Leaderboard`.
- Insert a Part. Rename it `Coin`. Tick **Anchored**. Un-tick **CanCollide**. Make it small and yellow. In Properties, set **Shape** to Cylinder if you like.
- Add a **Script** inside `Coin`. Rename it `CoinScript`. Finish that script **before** you duplicate the coin, so every copy gets it.

### The code
Script `Leaderboard` in ServerScriptService:

```lua
local Players = game:GetService("Players")

local function onPlayerAdded(player)
    local leaderstats = Instance.new("Folder")
    leaderstats.Name = "leaderstats" -- must be spelled exactly like this

    local coins = Instance.new("IntValue") -- holds a whole number
    coins.Name = "Coins"
    coins.Value = 0
    coins.Parent = leaderstats

    leaderstats.Parent = player
end

Players.PlayerAdded:Connect(onPlayerAdded)

-- Also set up anyone who got here before this script started.
for _, player in Players:GetPlayers() do
    onPlayerAdded(player)
end
```

Script `CoinScript` inside the part `Coin`:

```lua
local Players = game:GetService("Players")
local coin = script.Parent
local ready = true

local function onTouch(hit)
    -- Which player owns the character that touched me?
    local player = Players:GetPlayerFromCharacter(hit.Parent)

    if player and ready then
        ready = false
        local coins = player.leaderstats.Coins
        coins.Value = coins.Value + 1
        coin.Transparency = 1 -- hide the coin
        task.wait(3)
        coin.Transparency = 0 -- bring it back
        ready = true
    end
end

coin.Touched:Connect(onTouch)
```

### How it works
- `Players.PlayerAdded` is an event. It fires each time a player joins.
- `onPlayerAdded` makes a Folder named `leaderstats` and puts it inside the player. Roblox looks for that exact name, all lowercase.
- An `IntValue` is an object that holds one whole number. Its name, `Coins`, is the title on the scoreboard.
- In `CoinScript`, `Players:GetPlayerFromCharacter(hit.Parent)` gives the player who owns the character. If the toucher is not a player, it gives nil.
- `player.leaderstats.Coins` is a path to that player's score. We add 1 to its `Value`.
- `ready` is a debounce, just like `canBurn` in rbx-08. It stops one grab from counting many times.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I have a Script in ServerScriptService that creates a leaderstats folder with an IntValue named Coins for each player. I also have a Part named Coin with a Script inside it that adds 1 to the player's Coins on touch, with a debounce. I want a rare red coin that is worth 5. I will test it by pressing Play, touching the coin and reading the scoreboard. Please show the code for a normal Script (not a LocalScript) and explain how the script finds the right player.

### Sprocket Slip
Sprocket writes the coin function like this:

```lua
local function onTouch(hit)
    local player = game.Players.LocalPlayer
    player.leaderstats.Coins.Value = player.leaderstats.Coins.Value + 1
end
```

How to notice: touch the coin. The score stays at 0. The Output window shows a red error about indexing nil with 'leaderstats'.

Why: `LocalPlayer` only exists inside a LocalScript, which runs on one player's own computer. Our script is a server Script. On the server there is no "local player", so it is nil. Sprocket mixed up the two kinds of script.

Correct version: find the player from the thing that touched the coin.

```lua
local player = Players:GetPlayerFromCharacter(hit.Parent)
```

### Test it
1. Press Play. Look at the top right of the screen. Expect a scoreboard with your name and `Coins` at 0.
2. Walk into the coin. Expect it to vanish and `Coins` to go to 1. Not 2, not 14. Exactly 1.
3. Wait 3 seconds. Expect the coin to come back.
4. Press Stop. Duplicate the coin a few times, spread the copies out, and Play again. Expect each coin to work by itself.

### Common mistake
Naming the folder `Leaderstats` or `leaderStats`. No error, but no scoreboard either. Fix: the name must be exactly `leaderstats`, all lowercase.

### Safety and kindness note
Real games never ask for your password or promise free Robux for points. If a game or a person does, tell a parent, guardian or another adult you trust.

### Challenge
Make each coin worth a random amount from 1 to 3. Hint: `math.random` from rbx-10 can replace the `1`.

### Quick quiz
**Q:** What exact name must the folder have for the scoreboard to show up?
**A:** `leaderstats`, all lowercase.

---

## rbx-14: Capstone: Checkpoint Obby

### Hook
Thirteen lessons. One game. Lava below, jumps ahead, and checkpoints so one slip does not send you back to the start.

### You will learn
How to put the ideas you already know together into one working game. (One small new thing: a player's `RespawnLocation` is where they come back.)

### You will build
A small obby with a start, jumping platforms, lava that sends you back, and checkpoints that save your place.

### Before you start
- Needs: rbx-06, rbx-08, rbx-12 and rbx-13.
- New Baseplate place.
- Find the **SpawnLocation** that is already in Workspace. Rename it `Start`.
- Make a **Folder** in Workspace. Rename it `Lava`. Put anchored parts in it for everything that should be deadly. A good first one: a big flat part lying on the ground under your course. Keep it away from `Start`, so it does not touch the start pad. Only parts go in this folder.
- Build 6 to 10 anchored platforms to jump across, above the lava. Put the first one close to `Start`. These can have any names and need no script.
- Checkpoints: hover over Workspace, click **+**, and pick **SpawnLocation**. Rename it `Checkpoint1`. Tick **Anchored** and leave **Neutral** ticked. Put it partway along the course. Add a **Script** inside it, named `CheckpointScript`. Finish the script, then duplicate the checkpoint for `Checkpoint2` and so on.
- Add two **Scripts** to ServerScriptService: `StartScript` and `LavaScript`.
- Optional: add your `Leaderboard` script and coins from rbx-13.

### The code
Script `StartScript` in ServerScriptService:

```lua
local Players = game:GetService("Players")
local start = workspace.Start

-- Everyone begins at Start, not at a random checkpoint.
local function onPlayerAdded(player)
    player.RespawnLocation = start
end

Players.PlayerAdded:Connect(onPlayerAdded)

for _, player in Players:GetPlayers() do
    onPlayerAdded(player)
end
```

Script `LavaScript` in ServerScriptService:

```lua
local lavaFolder = workspace.Lava

local function onLavaTouch(hit)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.Health = 0 -- back to your checkpoint!
    end
end

-- Paint every lava part and make it deadly.
for _, brick in lavaFolder:GetChildren() do
    brick.Color = Color3.fromRGB(255, 80, 0)
    brick.Material = Enum.Material.Neon
    brick.Touched:Connect(onLavaTouch)
end
```

Script `CheckpointScript` inside each checkpoint SpawnLocation:

```lua
local Players = game:GetService("Players")
local checkpoint = script.Parent

local function onTouch(hit)
    local player = Players:GetPlayerFromCharacter(hit.Parent)
    local humanoid = hit.Parent:FindFirstChildOfClass("Humanoid")

    -- Must be a player, and must still be alive.
    if player and humanoid and humanoid.Health > 0 then
        if player.RespawnLocation ~= checkpoint then
            player.RespawnLocation = checkpoint
            checkpoint.Color = Color3.fromRGB(0, 255, 0)
            print(player.Name .. " reached " .. checkpoint.Name)
        end
    end
end

checkpoint.Touched:Connect(onTouch)
```

### How it works
- `StartScript` uses the PlayerAdded pattern from rbx-13. It sets each new player's `RespawnLocation` to `Start`.
- `RespawnLocation` is a property of a player. It must be set to a SpawnLocation object. That is why checkpoints are SpawnLocations and not plain parts.
- `LavaScript` uses the for loop from rbx-12 to connect **one** function to **every** part in the `Lava` folder. No debounce is needed, because health goes straight to 0.
- `CheckpointScript` uses the checks from rbx-06 and rbx-13. `humanoid.Health > 0` means "still alive", so a character that just touched lava cannot grab a checkpoint while falling over.
- `~=` means "is not equal to". The inside `if` only runs the first time you reach a new checkpoint, so it works like a debounce.
- When health hits 0, Roblox brings the player back at their `RespawnLocation` a few seconds later.

### Ask Sprocket
Type this to an AI helper. (If you are under its age limit, do this with a parent or guardian, on their account.)

> I am learning Roblox Studio. I built an obby. It has a SpawnLocation named Start, a Folder named Lava with parts that set Humanoid.Health to 0 on touch, and SpawnLocation checkpoints with a Script inside each one that sets player.RespawnLocation on touch. I want a finish pad at the end that prints the player's name and "finished!" once per player visit. I will test it by pressing Play and running the course. Please show a normal Script that goes inside the finish part, and explain each check you use.

### Sprocket Slip
Sprocket writes the checkpoint line like this:

```lua
player.RespawnLocation = checkpoint.Position
```

How to notice: touch a checkpoint. It does not turn green. The Output window shows a red error on that line. Fall in the lava and you are back at Start.

Why: the word "location" fooled Sprocket. `RespawnLocation` does not want a position (three numbers). It wants the SpawnLocation object itself.

Correct version:

```lua
player.RespawnLocation = checkpoint
```

### Test it
1. Press Play. Expect to appear at `Start`. Expect every part in the `Lava` folder to be glowing orange.
2. Touch the lava on purpose. Expect to fall over and come back at `Start`.
3. Jump to `Checkpoint1`. Expect it to turn green and the Output window to show your name and `reached Checkpoint1`.
4. Touch the lava again. Expect to come back at `Checkpoint1`, not at `Start`.
5. Stand on the checkpoint and wiggle. Expect the message to print only once.
6. Press Stop and Play three more times. Expect to begin at `Start` every time.

### Common mistake
Using a plain Part for a checkpoint. The script breaks on the `RespawnLocation` line. Fix: checkpoints must be SpawnLocation objects (pick SpawnLocation from the **+** menu).

### Safety and kindness note
Ask a friend or family member to try your obby. If they cannot pass a jump after a few tries, make it easier. A fair game is a fun game.

### Challenge
Add a moving-color "warning platform" that turns red for 2 seconds, and only hurts while it is red. Hint: a while loop changes the color (rbx-07), and the touch function can check `platform.Color` or, easier, a true/false variable like `canBurn` (rbx-08).

### Quick quiz
**Q:** Why does `LavaScript` need only one `onLavaTouch` function for all the lava parts?
**A:** Because the for loop connects the same function to every part in the folder.

---

## Verification notes

None of these scripts were run in Roblox Studio while writing this file. Each script was traced line by line against the setup in its lesson, and API names were checked against the official Roblox creator docs where noted. Please play-test every lesson once in a current Studio build before recording. Items that most need a real test:

**All lessons (Studio UI)**
- Confirmed from docs: Output window is opened from the Window menu (or Script tab toolbar); Test mode is F5; Stop is Shift+F5; scripts are added with the **+** button next to an object in Explorer.
- Not confirmed: the exact toolbar spot of the Part button, the right-click Rename and Duplicate entries, and the name of the Baseplate template. The lessons say "look for" on these. Check the wording against the Studio version you record with.
- The exact text of every error message quoted in the Sprocket Slips is from memory, so lessons describe the errors loosely ("a red error saying..."). Trigger each slip in Studio and read the real message on camera.

**rbx-01**
- Slip: a LocalScript in ServerScriptService prints nothing. Confirm it is fully silent (no warning) in your build.

**rbx-02**
- Slip: assigning the string "red" to Color should error ("Color3 expected, got string" or similar). Confirm.
- The 5-second opening wait assumes the character has loaded by then. Lengthen it on a slow computer.

**rbx-03**
- The brick is resized around its center, so a large `size` sinks it partly into the baseplate. Harmless, but visible on camera.

**rbx-05**
- "Common mistake" says two anchored parts do not fire Touched on each other. This is long-standing behavior; confirm the Baseplate line appears when the brick is unanchored and resting or falling.
- Body part names in Output (LeftFoot etc.) assume an R15 avatar. R6 avatars print "Left Leg" etc.

**rbx-06**
- `hit.Parent` is assumed to exist. If a touching part is destroyed in the same moment, `hit.Parent` can be nil and the line errors. Not expected in these lessons (rbx-10's challenge is the one place where short-lived parts and Touched meet). Same assumption in rbx-08, rbx-13, rbx-14.
- Accessories (hats, hair) touching the pad are ignored, because their parent is the Accessory, not the character. That is intended.
- Slip: expected error is "Humanoid is not a valid member of Workspace" when TestBall lands. Confirm the ball actually lands on the pad in your layout.

**rbx-07**
- Slip: `wait()` is deprecated but still runs. Whether Studio shows an underline or warning for it varies; the lesson does not claim it does.
- Common mistake: a loop with no wait normally ends with a "script timeout" style error after freezing for a while. Not tested; the lesson tells learners not to try it.

**rbx-08**
- Uses `humanoid.Health = humanoid.Health - 20` rather than `TakeDamage` on purpose: `TakeDamage` is blocked by the spawn ForceField, which would make the first seconds of a test look broken.
- Slip: check on camera that the no-switch version really does fire many times per second with your avatar.

**rbx-09 / rbx-10**
- Drop position (0, 50, 0) and the -40 to 40 range assume the default Baseplate template with the spawn near the center.
- rbx-09 slip: `Instance.new("Ball")` should throw "Unable to create an Instance of type" error. Confirm text.
- rbx-10 slip: `math.random(40, -40)` should throw an "interval is empty" error. Confirm text.

**rbx-11**
- Slip: with `math.random(0, #colors - 1)` the script errors only when 0 is rolled (about 1 time in 5), so it may take a few color changes to break. Confirm the error text ("Color3 expected, got nil" or similar).

**rbx-12**
- `GetChildren` order is not promised by the docs. In practice it is insertion order. The lesson warns the order may look jumbled.
- Uses generalized iteration (`for _, x in list do`) with no `ipairs`. This is current Luau; confirm it matches the style used in other tracks.
- Slip: expected error is "attempt to get length of a Instance value" or similar. Confirm.

**rbx-13**
- `Players:GetPlayerFromCharacter(hit.Parent)` is assumed to return nil (not error) for non-character parents such as Workspace. Standard usage, but test by dropping a loose part on a coin.
- The debounce is per coin, not per player. Fine for solo testing; in multiplayer, a second player cannot grab a hidden coin, which is the intended behavior.

**rbx-14 (test this one most carefully)**
- Follows the official docs pattern for `Player.RespawnLocation` (SpawnLocations as checkpoints; set new players' RespawnLocation to the first spawn in PlayerAdded). Could not confirm from the docs pages fetched: (a) that setting RespawnLocation inside PlayerAdded always lands before the very first spawn, and (b) the rule Roblox uses to choose among several neutral SpawnLocations when RespawnLocation is not set. If a player ever starts at a checkpoint instead of Start, that is the cause. Test step 6 covers it; run it at least 5 times.
- Checkpoints give a short ForceField on respawn (the SpawnLocation's Duration property). Setting Health to 0 directly is expected to ignore the ForceField; confirm lava still works right after respawning.
- Slip: assigning a Vector3 to RespawnLocation should error. Confirm the error text.
- Common mistake: assigning a plain Part to RespawnLocation is expected to error (wrong object type). Confirm it errors rather than failing silently, and adjust the wording if needed.
- If the Baseplate itself is put in the Lava folder it turns orange and deadly everywhere, including under Start. The setup tells learners to add a separate lava part; make sure it does not touch the Start pad.
