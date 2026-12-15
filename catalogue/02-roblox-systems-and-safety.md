# Track 02: Roblox Game Systems and Safety

Track key: `roblox-safety`. Lessons: safe-01 to safe-12. For beginners of any age, from about 8 up.

Who it is for: kids, teens and adults who want to build real game systems and keep them safe from cheaters. Younger learners: work through this track with a parent or guardian.

You finished the foundations track (rbx-01 to rbx-14). You can make parts, events, loops, tables and a leaderboard. Now you learn how real games stay fair.

The big idea of this whole track: **a Roblox game runs on many computers at once.** One is the **server**. It is the referee. Every player's own device is a **client**. Clients are the players on the field. Players can ask. Only the referee decides.

Rules of this track:

- We only defend **our own** game. We never mess with other people's games.
- Sprocket the robot helps, but Sprocket is not always right. Every lesson has a **Sprocket Slip**. Your job is to catch it.
- AI tools have age limits. If you are under the limit, use one **with a parent or guardian, on their account**. That goes for every "Ask Sprocket" step.
- Names matter. Type every object name exactly as shown, with the same capital letters.

Words used in every lesson:

- **Script** = runs on the server (the referee).
- **LocalScript** = runs on one player's device (a client).
- **RemoteEvent** = a walkie-talkie between a client and the server.
- **Test** = the play button in Studio's testing menu. **Stop** ends the test.

---

## safe-01: Two Computers, One Game

### Hook
Sprocket paints a brick bright green. "Look!" But your friend's screen shows a plain grey brick. Who is right? Both. And that is the secret of every Roblox game.

### You will learn
A Roblox game runs on two kinds of computers. The **server** is the referee for everyone. Each **client** is one player's own device. A change made by a LocalScript stays on that one client.

### You will build
Two bricks. The server brick changes color for everybody. The client brick turns big and green only on your screen. You also peek into a server-only storage box.

### Before you start
Prerequisites: rbx-01, rbx-02, rbx-07 (loops).

Studio setup (start from a Baseplate):

1. In **Workspace**, insert a **Part**. Name it `ServerBrick`. Turn on **Anchored**. Put it near the spawn.
2. In **Workspace**, insert another **Part**. Name it `ClientBrick`. Turn on **Anchored**. Put it next to the first one.
3. In **ServerStorage**, insert a **Part**. Name it `SecretChest`.
4. In **ServerScriptService**, insert a **Script**. Name it `ServerPaint`.
5. In **StarterPlayer > StarterPlayerScripts**, insert a **LocalScript**. Name it `ClientPaint`.
6. Open the **Output** window (Window menu > Output).

### The code

```lua
-- Script: ServerScriptService > ServerPaint
local ServerStorage = game:GetService("ServerStorage")
local brick = workspace:WaitForChild("ServerBrick")

print("SERVER can see:", ServerStorage:FindFirstChild("SecretChest"))

while true do
	brick.BrickColor = BrickColor.Random()
	task.wait(2)
end
```

```lua
-- LocalScript: StarterPlayer > StarterPlayerScripts > ClientPaint
local ServerStorage = game:GetService("ServerStorage")
local brick = workspace:WaitForChild("ClientBrick")

print("CLIENT can see:", ServerStorage:FindFirstChild("SecretChest"))

brick.Color = Color3.fromRGB(0, 255, 0)
brick.Size = Vector3.new(8, 8, 8)
```

### How it works
- The **Script** runs on the server. When the server changes a part, Roblox copies that change to every client.
- The **LocalScript** runs on your device only. Its changes are not copied to the server or to other players.
- `ServerStorage` is a box only the server can open. The client looks inside and finds nothing, so it prints `nil`.
- `WaitForChild` waits until the brick has arrived on that computer.
- `task.wait(2)` pauses for 2 seconds so the loop does not run too fast.

### Ask Sprocket
Type this to your AI helper:

> I am learning Roblox Studio with Luau. I have two anchored parts in Workspace called ServerBrick and ClientBrick. I want a Script in ServerScriptService that changes ServerBrick to a random color every 2 seconds, and a LocalScript in StarterPlayerScripts that makes ClientBrick green and bigger. I will test by pressing Test and switching between Client view and Server view. Please write both scripts and explain which computer each one runs on.

### Sprocket Slip
Sprocket writes the server loop like this:

```lua
-- Sprocket's version (has a mistake!)
while true do
	brick.BrickColor = BrickColor.Random()
	wait(2)
end
```

How to notice: read the pause line. Plain `wait(2)` is the old way. It still runs, so the game will not warn you loudly. You have to spot it with your eyes. Current Roblox code uses the `task` library.

Correct version: `task.wait(2)`.

### Test it
1. Press **Test**. (One player is enough.)
2. Look at Output. You should see `SERVER can see: SecretChest` and `CLIENT can see: nil`.
3. Look at the bricks. `ServerBrick` changes color every 2 seconds. `ClientBrick` is big and green.
4. Click the **Client/Server** toggle button at the top of Studio to switch to the Server view.
5. In Server view, `ServerBrick` still changes color. `ClientBrick` is the small plain brick. The referee never saw the green paint!
6. Press **Stop**.

### Common mistake
Putting the LocalScript inside a part in Workspace. A LocalScript there does not run, so nothing happens and nothing prints. Fix: move it to **StarterPlayer > StarterPlayerScripts**.

### Safety and kindness note
Knowing who is the referee is how you keep your game fair for every player.

### Challenge
Make the LocalScript also turn `ServerBrick` invisible. Then check the Server view. Hint: set `Transparency` to 1 on the client, and think about which computer got the change.

### Quick quiz
Q: A LocalScript turns a brick green. Who sees the green brick?
A: Only the player whose device ran that LocalScript.

---

## safe-02: The Walkie-Talkie Button

### Hook
Your screen button wants to change a brick for everyone. But a button lives on the client, and only the server can change things for everyone. They need a walkie-talkie.

### You will learn
A **RemoteEvent** lets a client send a message to the server. The client **asks**. The server **does**.

### You will build
A button on your screen. Click it and the server gives `ServerBrick` a new random color that every player can see.

### Before you start
Prerequisites: safe-01, rbx-05 (events).

Studio setup:

1. Keep the anchored **Part** named `ServerBrick` in **Workspace**. Delete the `ServerPaint` script and the `ClientPaint` LocalScript from safe-01.
2. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `ChangeColorEvent`.
3. In **StarterGui**, insert a **ScreenGui**. Name it `ColorGui`.
4. Inside `ColorGui`, insert a **TextButton**. Name it `ColorButton`. Set its **Text** to `New color!`.
5. Inside `ColorButton`, insert a **LocalScript**. Name it `ButtonClient`.
6. In **ServerScriptService**, insert a **Script**. Name it `ColorServer`.

### The code

```lua
-- LocalScript: StarterGui > ColorGui > ColorButton > ButtonClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local changeColorEvent = ReplicatedStorage:WaitForChild("ChangeColorEvent")
local button = script.Parent

button.Activated:Connect(function()
	changeColorEvent:FireServer()
end)
```

```lua
-- Script: ServerScriptService > ColorServer
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local changeColorEvent = ReplicatedStorage:WaitForChild("ChangeColorEvent")
local brick = workspace:WaitForChild("ServerBrick")

changeColorEvent.OnServerEvent:Connect(function(player)
	print(player.Name .. " asked for a new color")
	brick.BrickColor = BrickColor.Random()
end)
```

### How it works
- `ReplicatedStorage` is a shelf both the client and the server can see. That is why the walkie-talkie lives there.
- `FireServer()` is the client pressing the talk button.
- `OnServerEvent` is the server listening.
- The server always gets the **player who sent the message** as the first thing in the brackets. Roblox adds it for you. The client does not send it.
- The server changes the brick, so everyone sees the new color.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have a RemoteEvent called ChangeColorEvent in ReplicatedStorage, a TextButton called ColorButton inside a ScreenGui, and an anchored part called ServerBrick in Workspace. I want a LocalScript in the button that asks the server to change the brick color, and a Script in ServerScriptService that does it. I will test by clicking the button and checking the Server view. Please write both scripts and explain what the first argument of OnServerEvent is.

### Sprocket Slip
You ask Sprocket to send a magic word too. Sprocket writes:

```lua
-- Sprocket's version (has a mistake!)
-- client
changeColorEvent:FireServer("please")
-- server
changeColorEvent.OnServerEvent:Connect(function(word)
	print("The magic word is " .. word)
end)
```

How to notice: click the button and read Output. You get a red error about joining a string with an Instance. The first thing the server receives is always the player, so `word` is really the player!

Correct version:

```lua
changeColorEvent.OnServerEvent:Connect(function(player, word)
	if typeof(word) ~= "string" then
		return
	end
	print(player.Name .. " said the magic word: " .. word)
end)
```

### Test it
1. Press **Test**. (One player is enough.)
2. Click the `New color!` button. The brick changes color.
3. Output shows your player name and `asked for a new color`.
4. Use the **Client/Server** toggle. In Server view the brick has the same new color. The referee did the painting.
5. Press **Stop**.

### Common mistake
The RemoteEvent name in the scripts does not match the name in the Explorer (for example `ChangeColourEvent`). `WaitForChild` then waits forever and you see a yellow "Infinite yield possible" warning. Fix: make the names match letter for letter.

### Safety and kindness note
Asking the referee instead of doing it yourself is what keeps a game fair.

### Challenge
Add a second button that makes the brick bigger for everyone. Hint: make a second RemoteEvent with its own name and a second `OnServerEvent` function.

### Quick quiz
Q: On the server, what is the first thing `OnServerEvent` gives your function?
A: The player who fired the event.

---

## safe-03: Never Trust the Client

### Hook
"Hello referee, I scored one million points. Please write it down." Would a real referee believe that? Sprocket's first coin button does!

### You will learn
The server must never believe numbers a client sends. The client says **what it wants to do**. The server decides **how much it is worth**.

### You will build
A coin button. Each click asks the server for a coin. The server picks the amount: exactly 1.

### Before you start
Prerequisites: safe-02, rbx-13 (leaderstats).

Studio setup (a fresh Baseplate is best):

1. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `CoinEvent`.
2. In **StarterGui**, insert a **ScreenGui**. Name it `CoinGui`.
3. Inside `CoinGui`, insert a **TextButton**. Name it `CoinButton`. Set its **Text** to `Get coin`.
4. Inside `CoinButton`, insert a **LocalScript**. Name it `CoinClient`.
5. In **ServerScriptService**, insert a **Script**. Name it `Leaderstats`.
6. In **ServerScriptService**, insert a **Script**. Name it `CoinServer`.

### The code

```lua
-- Script: ServerScriptService > Leaderstats
local Players = game:GetService("Players")

Players.PlayerAdded:Connect(function(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	leaderstats.Parent = player

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = 0
	coins.Parent = leaderstats
end)
```

```lua
-- LocalScript: StarterGui > CoinGui > CoinButton > CoinClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local coinEvent = ReplicatedStorage:WaitForChild("CoinEvent")
local button = script.Parent

button.Activated:Connect(function()
	coinEvent:FireServer()
end)
```

```lua
-- Script: ServerScriptService > CoinServer
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local coinEvent = ReplicatedStorage:WaitForChild("CoinEvent")
local COINS_PER_CLICK = 1

coinEvent.OnServerEvent:Connect(function(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += COINS_PER_CLICK
	end
end)
```

### How it works
- The client sends **no number at all**. It only says "I clicked".
- `COINS_PER_CLICK` lives in the server Script. Clients cannot change it.
- The server finds the coins of the player who fired the event. That player comes from Roblox, not from the client's message.
- `FindFirstChild` is a safe look. If the leaderboard is not ready yet, the function just does nothing.
- Anything a client sends is a **wish**, not a fact.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have a RemoteEvent called CoinEvent in ReplicatedStorage, a leaderstats folder with an IntValue called Coins, and a TextButton with a LocalScript. I want each click to give the player 1 coin. The server must decide the amount, not the client. I will test by clicking and watching the leaderboard. Please write the LocalScript and the server Script and explain why the client should not send the amount.

### Sprocket Slip
Sprocket's first try:

```lua
-- Sprocket's version (has a mistake!)
-- client
coinEvent:FireServer(1)
-- server
coinEvent.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount
end)
```

How to notice: ask "who picks the number?" Here the client does. A client's message can be changed before it is sent, so the server could be told any number at all. The referee is writing down whatever it hears.

Correct version: the client calls `coinEvent:FireServer()` with nothing inside, and the server adds its own `COINS_PER_CLICK`, like the code above.

### Test it
1. Press **Test**. (One player is enough.)
2. The leaderboard at the top right shows `Coins` with 0.
3. Click `Get coin` five times. Coins should be 5.
4. Toggle to **Server** view, click your player in the Explorer under Players, open `leaderstats`, and check `Coins`. It also says 5. The referee agrees.
5. Press **Stop**.

### Common mistake
Changing `Coins.Value` from the LocalScript. The number changes on your screen, but the server never knew, so it is not real. Fix: only the server Script changes coins.

### Safety and kindness note
Fair rules mean every player earns coins the same way, and that makes the game fun for all.

### Challenge
Make the button give a random 1, 2 or 3 coins. Hint: the server should call `math.random(1, 3)`. Where must that line live?

### Quick quiz
Q: Who should decide how many coins a click is worth?
A: The server.

---

## safe-04: Slow Down! Server Cooldowns

### Hook
Sprocket clicks the coin button 500 times a second. Robot fingers! The leaderboard goes wild. Time to give the referee a stopwatch.

### You will learn
A **cooldown** (also called a rate limit) is a waiting time. The server keeps a separate stopwatch for each player.

### You will build
The coin button from safe-03, but the server only pays one coin per second per player.

### Before you start
Prerequisites: safe-03, rbx-08 (debounce), rbx-11 (tables).

Studio setup:

1. Keep everything from safe-03: `CoinEvent`, `CoinGui > CoinButton > CoinClient`, and the `Leaderstats` Script. Do not change them.
2. Open the `CoinServer` Script in **ServerScriptService**. Delete all its code and type the new code below.

### The code

```lua
-- Script: ServerScriptService > CoinServer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local coinEvent = ReplicatedStorage:WaitForChild("CoinEvent")
local COINS_PER_CLICK = 1
local COOLDOWN = 1
local lastClaim = {}

coinEvent.OnServerEvent:Connect(function(player)
	local now = os.clock()
	local last = lastClaim[player]
	if last and now - last < COOLDOWN then
		return
	end
	lastClaim[player] = now

	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += COINS_PER_CLICK
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastClaim[player] = nil
end)
```

### How it works
- `lastClaim` is a table. Each player is a key. The value is the time of their last paid click.
- `os.clock()` is the server's stopwatch. It gives a number of seconds.
- If less than `COOLDOWN` seconds have passed, `return` stops the function. No coin.
- Each player has their own stopwatch, so one fast clicker does not block a friend.
- When a player leaves, we erase their entry so the table stays tidy.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio my server Script gives 1 coin when a RemoteEvent called CoinEvent fires. I want a cooldown of 1 second for each player, checked on the server, using a table and os.clock(). I will test by clicking very fast for 5 seconds and counting the coins. Please write the server Script and explain why the cooldown must be on the server and why each player needs their own timer.

### Sprocket Slip
Sprocket puts the cooldown in the button instead:

```lua
-- Sprocket's version (has a mistake!)
-- LocalScript
local ready = true
button.Activated:Connect(function()
	if not ready then return end
	ready = false
	coinEvent:FireServer()
	task.wait(1)
	ready = true
end)
```

How to notice: look at **which script** has the rule. It is the LocalScript. In your own test it looks perfect! But the rule lives on the client, and the server Script has no stopwatch at all. The referee would pay every message it gets.

Correct version: keep the stopwatch in the server Script, as in the code above. A client cooldown is fine as an extra, to make the button feel nice. It is never the real rule.

### Test it
1. Press **Test**. (One player is enough.)
2. Click `Get coin` as fast as you can for about 5 seconds.
3. You should have about 5 or 6 coins, not 50.
4. For a better check, use a 2-player test (testing menu > **Server & Clients**, 2 players). Click fast in one client window, then click once in the other. The second player still gets a coin right away.
5. Press **Stop** (or **End Session** in a 2-player test).

### Common mistake
Using one variable for everyone, like `local lastClaim = 0`. Then one player's click blocks all other players. Fix: use a table with the player as the key.

### Safety and kindness note
A cooldown keeps the game fair and also stops the server from getting tired.

### Challenge
Tell the player when they must wait. Hint: a second RemoteEvent and `FireClient(player, ...)` let the server talk back. You will see this in safe-10.

### Quick quiz
Q: Why does each player need their own cooldown timer?
A: So one player's clicks do not block other players.

---

## safe-05: Are You Really There?

### Hook
Sprocket opens the treasure chest from the other side of the map. Long robot arms? Nope. The referee forgot to look where Sprocket was standing.

### You will learn
A **sanity check** is the server asking "does this make sense?" Here the server checks the player is close enough to the chest.

### You will build
A treasure chest and an `Open chest` button. The server pays 5 coins only if your character is near the chest.

### Before you start
Prerequisites: safe-04.

Studio setup:

1. Keep the `Leaderstats` Script from safe-03.
2. In **Workspace**, insert a **Part**. Name it `TreasureChest`. Turn on **Anchored**. Make it about size 4, 3, 3. Put it about 40 studs away from the spawn.
3. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `ChestEvent`.
4. In **StarterGui**, insert a **ScreenGui**. Name it `ChestGui`.
5. Inside `ChestGui`, insert a **TextButton**. Name it `ChestButton`. Set its **Text** to `Open chest`.
6. Inside `ChestButton`, insert a **LocalScript**. Name it `ChestClient`.
7. In **ServerScriptService**, insert a **Script**. Name it `ChestServer`.

### The code

```lua
-- LocalScript: StarterGui > ChestGui > ChestButton > ChestClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local chestEvent = ReplicatedStorage:WaitForChild("ChestEvent")
local button = script.Parent

button.Activated:Connect(function()
	chestEvent:FireServer()
end)
```

```lua
-- Script: ServerScriptService > ChestServer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local chestEvent = ReplicatedStorage:WaitForChild("ChestEvent")
local chest = workspace:WaitForChild("TreasureChest")
local MAX_DISTANCE = 12
local COOLDOWN = 3
local lastOpen = {}
chestEvent.OnServerEvent:Connect(function(player)
	local now = os.clock()
	if lastOpen[player] and now - lastOpen[player] < COOLDOWN then return end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root then return end
	local distance = (root.Position - chest.Position).Magnitude
	if distance > MAX_DISTANCE then
		print(player.Name .. " is too far away: " .. math.floor(distance) .. " studs")
		return
	end
	lastOpen[player] = now
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += 5
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastOpen[player] = nil
end)
```

### How it works
- `HumanoidRootPart` is the middle of your character. Its `Position` tells the server where you are.
- Subtracting two positions and taking `.Magnitude` gives the distance in studs.
- The server looks up the position **itself**. It does not ask the client "where are you?"
- Too far? The server prints a note and stops. No coins.
- The cooldown from safe-04 is still here, because every reward needs one.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have an anchored part called TreasureChest in Workspace and a RemoteEvent called ChestEvent. When a player clicks a button, the server should give 5 coins only if that player's character is within 12 studs of the chest. The server must measure the distance itself. I will test by clicking far away and then close up. Please write the server Script and explain how Magnitude works.

### Sprocket Slip
Sprocket lets the client report where it is:

```lua
-- Sprocket's version (has a mistake!)
-- client
chestEvent:FireServer(root.Position)
-- server
chestEvent.OnServerEvent:Connect(function(player, position)
	if (position - chest.Position).Magnitude <= 12 then
		player.leaderstats.Coins.Value += 5
	end
end)
```

How to notice: ask "who measured?" The position comes from the client's message. That is a wish, not a fact. A client could say it is standing next to the chest when it is far away.

Correct version: send nothing, and let the server read `player.Character.HumanoidRootPart.Position` itself, like the code above.

### Test it
1. Press **Test**. (One player is enough.)
2. Stay at the spawn and click `Open chest`. No coins. Output says you are too far away and shows the distance.
3. Walk right up to the chest. Click again. You get 5 coins.
4. Click again at once. Nothing. Wait 3 seconds and click. 5 more coins.
5. Press **Stop**.

### Common mistake
Making `MAX_DISTANCE` too small. Distance is measured to the **middle** of the chest, so a big chest needs a bigger number. Fix: read the distance printed in Output while standing next to the chest, and pick a number a bit larger.

### Safety and kindness note
Sanity checks protect the honest players who really walked all the way there.

### Challenge
Make the chest turn gold for 1 second when it opens. Hint: change `chest.Color` on the server, use `task.wait(1)`, then change it back.

### Quick quiz
Q: Who should measure the distance between the player and the chest?
A: The server.

---

## safe-06: The Honest Shop

### Hook
Sprocket's shop sells a speed boost for 10 coins. Sprocket lets the customer type the price on the receipt. Guess what price customers pick?

### You will learn
In a shop, the server owns the **price list** and checks the **balance**. The player only says "I want this".

### You will build
A shop stand with a ProximityPrompt. Hold E near it to buy a speed boost for 10 coins. The server checks you can pay.

### Before you start
Prerequisites: safe-04, safe-05.

Studio setup:

1. Keep from safe-04: `Leaderstats`, `CoinServer`, `CoinEvent` and `CoinGui` (so you can earn coins).
2. In **Workspace**, insert a **Part**. Name it `ShopStand`. Turn on **Anchored**. Size about 4, 4, 4. Put it a short walk from the spawn.
3. Inside `ShopStand`, insert a **ProximityPrompt**. Name it `BuyPrompt`. Set **ActionText** to `Buy Speed Boost`, **ObjectText** to `Shop (10 coins)`, and **HoldDuration** to `0.5`.
4. In **ServerScriptService**, insert a **Script**. Name it `ShopServer`.

### The code

```lua
-- Script: ServerScriptService > ShopServer
local stand = workspace:WaitForChild("ShopStand")
local prompt = stand:WaitForChild("BuyPrompt")
local PRICE = 10
local BOOST_SPEED = 28

prompt.Triggered:Connect(function(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not coins or not humanoid then
		return
	end
	if humanoid.WalkSpeed >= BOOST_SPEED then
		print(player.Name .. " already has the boost")
		return
	end
	if coins.Value < PRICE then
		print(player.Name .. " needs more coins")
		return
	end
	coins.Value -= PRICE
	humanoid.WalkSpeed = BOOST_SPEED
	print(player.Name .. " bought the speed boost")
end)
```

### How it works
- A ProximityPrompt shows a "hold E" bubble when you are close. Its `Triggered` event tells the server **which player** used it.
- `PRICE` lives in the server Script. No client can edit it.
- The server checks three things in order: do you exist, do you already own it, can you pay?
- Only after all checks pass does the server take coins and give the boost.
- Normal walk speed is 16. The boost lasts until your character respawns.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have a part called ShopStand in Workspace with a ProximityPrompt called BuyPrompt inside it. Players have leaderstats with an IntValue called Coins. I want a server Script that sells a speed boost for 10 coins when the prompt is triggered. The server must hold the price and check the balance. I will test by trying to buy with 0 coins, then with 10 coins. Please write the Script and explain each check.

### Sprocket Slip
Sprocket builds the shop with a screen button and a RemoteEvent instead:

```lua
-- Sprocket's version (has a mistake!)
-- client
buyEvent:FireServer("SpeedBoost", 10)
-- server
buyEvent.OnServerEvent:Connect(function(player, item, price)
	player.leaderstats.Coins.Value -= price
	player.Character.Humanoid.WalkSpeed = 28
end)
```

How to notice: the price travels from the client. A client could send 0, or even a negative number, and subtracting a negative number **adds** coins! Also, nobody checks the balance.

Correct version: the client may send only the item name. The server checks it is a string, looks up the price in its own table, and checks the balance:

```lua
local PRICES = { SpeedBoost = 10 }
buyEvent.OnServerEvent:Connect(function(player, item)
	if typeof(item) ~= "string" then return end
	local price = PRICES[item]
	if not price then return end
	-- now check the balance, like the lesson code
end)
```

### Test it
1. Press **Test**. (One player is enough.)
2. Walk to the stand. Hold **E**. Output says you need more coins. Your speed is normal.
3. Click `Get coin` until you have 10 coins (one per second).
4. Hold **E** again. Coins drop to 0 and you run faster.
5. Earn 10 more coins and hold **E** again. Output says you already have the boost. No coins are taken.
6. Press **Stop**.

### Common mistake
Putting the ProximityPrompt in the wrong place, such as directly in Workspace. Then no bubble appears. Fix: the prompt must be **inside** the `ShopStand` part.

### Safety and kindness note
An honest shop treats every player the same, so nobody feels tricked.

### Challenge
Add the distance check from safe-05 so the server also makes sure the buyer is near the stand. Hint: compare `HumanoidRootPart.Position` with `stand.Position`.

### Quick quiz
Q: Where should the price of a shop item be stored?
A: In a server Script (or another server-only place).

---

## safe-07: Save My Coins!

### Hook
You collect 50 coins. You leave. You come back. Zero coins! Sprocket forgot to write anything in the notebook.

### You will learn
`DataStoreService` is the game's notebook in the cloud. Reading and writing it can **fail**, so we wrap each try in `pcall` and never save over good data with bad data.

### You will build
Coins that are loaded when you join and saved when you leave.

### Before you start
Prerequisites: safe-04, rbx-06 (functions).

Studio setup:

1. **Account step:** the place must be **published** (File > Publish to Roblox). Younger learners: do the two account steps with a parent or guardian.
2. **Account step:** open **File > Experience Settings > Security**. Turn on **Enable Studio Access to API Services**. Click **Save**. Without this, Studio is not allowed to use the notebook.
3. Keep from safe-04: `CoinServer`, `CoinEvent`, `CoinGui`.
4. **Delete** the old `Leaderstats` Script. The new `LoadCoins` Script makes the leaderboard now.
5. In **ServerScriptService**, insert a **Script**. Name it `LoadCoins`.
6. In **ServerScriptService**, insert a **Script**. Name it `SaveCoins`.

### The code

```lua
-- Script: ServerScriptService > LoadCoins
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local coinStore = DataStoreService:GetDataStore("CoinsV1")

local function onPlayerAdded(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Parent = leaderstats
	local ok, saved = pcall(function()
		return coinStore:GetAsync("Player_" .. player.UserId)
	end)
	if ok then
		if typeof(saved) == "number" then
			coins.Value = saved
		end
		player:SetAttribute("CoinsLoaded", true)
		print("Loaded coins for " .. player.Name)
	else
		warn("Could not load coins for " .. player.Name .. ": " .. tostring(saved))
	end
	leaderstats.Parent = player
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
```

```lua
-- Script: ServerScriptService > SaveCoins
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local coinStore = DataStoreService:GetDataStore("CoinsV1")
local saving = 0

local function save(player)
	if not player:GetAttribute("CoinsLoaded") then return end
	player:SetAttribute("CoinsLoaded", nil)
	local amount = player.leaderstats.Coins.Value
	saving += 1
	local ok, err = pcall(function()
		coinStore:SetAsync("Player_" .. player.UserId, amount)
	end)
	saving -= 1
	if ok then
		print("Saved " .. amount .. " coins for " .. player.Name)
	else
		warn("Could not save coins for " .. player.Name .. ": " .. tostring(err))
	end
end
Players.PlayerRemoving:Connect(save)
game:BindToClose(function()
	for _, player in Players:GetPlayers() do
		task.spawn(save, player)
	end
	while saving > 0 do
		task.wait()
	end
end)
```

### How it works
- `GetAsync` reads from the cloud notebook. `SetAsync` writes to it. Both travel over the internet, so they can fail.
- `pcall` means "try this, and tell me if it worked". If it fails, the game keeps running and we print a warning.
- Each player gets their own notebook page, named with their `UserId` number. Names can change. The number does not.
- `CoinsLoaded` is a sticky note on the player. We only save if loading worked. This stops a failed load from saving 0 over your real coins.
- `BindToClose` runs when the server shuts down. It waits until every save is finished.
- Only server Scripts can use data stores.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I want to save one number, a player's Coins from leaderstats, with DataStoreService. Load with GetAsync when the player joins and save with SetAsync when they leave, using the player's UserId in the key. Wrap every data store call in pcall, do not save if loading failed, and use BindToClose so saving finishes when the server closes. I will test by earning coins, pressing Stop, and pressing Test again. Please write the server code and explain why data store calls can fail.

### Sprocket Slip
Sprocket loads the coins like this:

```lua
-- Sprocket's version (has a mistake!)
local saved = coinStore:GetAsync("Player_" .. player.UserId)
coins.Value = saved or 0
```

How to notice: look for `pcall`. There is none. If the cloud is busy or the Studio setting is off, `GetAsync` throws an error. The function stops right there, and the player may get no leaderboard at all.

Correct version:

```lua
local ok, saved = pcall(function()
	return coinStore:GetAsync("Player_" .. player.UserId)
end)
```

Then check `ok` before using `saved`, like the lesson code.

### Test it
1. Do the two account steps first (publish, and turn on the Studio access setting).
2. Press **Test**. (One player is enough.) Output shows `Loaded coins for` and your name.
3. Click `Get coin` until you have 5 coins.
4. Press **Stop**. Output shows `Saved 5 coins for` and your name.
5. Press **Test** again. The leaderboard starts at 5, not 0.
6. If you see a yellow warning instead, read it. It tells you why the notebook said no.

### Common mistake
Forgetting to publish, or leaving the Studio access setting off. You will see an error or a yellow `Could not load coins` warning. Fix: go back and do the two account steps, then test again.

### Safety and kindness note
Players trust you with their progress, so save carefully and never wipe it by accident.

### Challenge
Give brand new players 10 welcome coins. Hint: a new player's `saved` value is `nil`, not a number. Add an `else` to the type check.

### Quick quiz
Q: Why do we put `GetAsync` inside `pcall`?
A: Because the call can fail, and `pcall` catches the error so the game keeps running.

---

## safe-08: Clean Words Only

### Hook
Your game has a sign that anyone can write on. Awesome! Until someone writes something mean on it. The referee needs a word filter.

### You will learn
Text typed by a player must go through **Roblox's text filter on the server** before other players see it.

### You will build
A name sign. Type a pet name, click send, and the server filters it and shows it on a sign in the world.

### Before you start
Prerequisites: safe-02, safe-04, safe-07 (pcall).

Studio setup:

1. In **Workspace**, insert a **Part**. Name it `NameSign`. Turn on **Anchored**. Size about 8, 4, 1. Put it near the spawn.
2. Inside `NameSign`, insert a **SurfaceGui**. Leave its name as `SurfaceGui`. If you cannot see the sign text later, change the SurfaceGui's **Face** until you can.
3. Inside the `SurfaceGui`, insert a **TextLabel**. Name it `SignText`. Set **Size** to `{1, 0},{1, 0}`, turn on **TextScaled**, and set **Text** to `Name me!`.
4. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `SignEvent`.
5. In **StarterGui**, insert a **ScreenGui**. Name it `SignGui`.
6. Inside `SignGui`, insert a **TextBox**. Name it `NameBox`.
7. Inside `SignGui`, insert a **TextButton**. Name it `SendButton`. Set **Text** to `Send`. Drag it so it does not cover the TextBox.
8. Inside `SignGui`, insert a **LocalScript**. Name it `SignClient`.
9. In **ServerScriptService**, insert a **Script**. Name it `SignServer`.

### The code

```lua
-- LocalScript: StarterGui > SignGui > SignClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local signEvent = ReplicatedStorage:WaitForChild("SignEvent")
local gui = script.Parent
local box = gui:WaitForChild("NameBox")
local button = gui:WaitForChild("SendButton")

button.Activated:Connect(function()
	signEvent:FireServer(box.Text)
end)
```

```lua
-- Script: ServerScriptService > SignServer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local signEvent = ReplicatedStorage:WaitForChild("SignEvent")
local sign = workspace:WaitForChild("NameSign")
local label = sign:WaitForChild("SurfaceGui"):WaitForChild("SignText")
local MAX_LENGTH = 20
local lastUse = {}

signEvent.OnServerEvent:Connect(function(player, text)
	if typeof(text) ~= "string" then return end
	if #text == 0 or #text > MAX_LENGTH then return end
	local now = os.clock()
	if lastUse[player] and now - lastUse[player] < 3 then return end
	lastUse[player] = now
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, player.UserId)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	if ok then
		label.Text = result
	else
		warn("Filter failed, so the sign did not change: " .. tostring(result))
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastUse[player] = nil
end)
```

### How it works
- This time the client really must send something: the words. So the server checks them hard.
- Check 1: is it a string? Check 2: is it between 1 and 20 long? (`#text` counts bytes, so emoji count as more than one.) Check 3: cooldown.
- `FilterStringAsync` takes the text and the `UserId` of the player who wrote it.
- `GetNonChatStringForBroadcastAsync` gives back the version that is safe to show to **everyone**.
- Both calls go over the internet, so they sit inside `pcall`.
- If the filter fails, the sign keeps its old text. We never show unfiltered words.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio a player types a short name in a TextBox and a RemoteEvent called SignEvent sends it to the server. The server should check it is a string of 1 to 20 characters, filter it with TextService:FilterStringAsync and GetNonChatStringForBroadcastAsync inside a pcall, and then show it on a TextLabel in a SurfaceGui. If filtering fails, show nothing new. I will test in Studio and later in a published game. Please write the server Script and explain why filtering has to happen on the server.

### Sprocket Slip
Sprocket builds its own filter in the LocalScript:

```lua
-- Sprocket's version (has a mistake!)
-- LocalScript
local badWords = { "meanword" }
for _, word in badWords do
	if string.find(box.Text, word) then return end
end
signEvent:FireServer(box.Text)
-- server
signEvent.OnServerEvent:Connect(function(player, text)
	label.Text = text
end)
```

How to notice: search the server code for `TextService`. It is not there! The server puts the raw text straight on the sign. A tiny home-made word list in a LocalScript is not a real filter, and client checks are only wishes.

Correct version: the server uses `FilterStringAsync` and `GetNonChatStringForBroadcastAsync` inside `pcall`, like the lesson code.

### Test it
1. Press **Test**. (One player is enough.)
2. Click the TextBox, type `Fluffy`, and click `Send`. The sign shows `Fluffy`.
3. Type a name longer than 20 letters and click `Send`. The sign does not change.
4. Click `Send` twice quickly with two different names. Only the first one shows. Wait 3 seconds and try again.
5. Good to know: inside Studio tests, the filter may let text through without changing it. The real filter test is in the published game. There, blocked words show up as `#` signs.
6. Press **Stop**.

### Common mistake
Leaving out the `pcall`. When the filter service has a hiccup, the script throws a red error. Fix: wrap both filter calls in one `pcall` and only use the result when `ok` is true.

### Safety and kindness note
Words can hurt, so we filter them, and we never type our real name, school or address into any game.

### Challenge
Show who named the pet, like `Fluffy (named by Player1)`. Hint: `player.DisplayName` comes from Roblox, so add it on the server after filtering.

### Quick quiz
Q: Where must player text be filtered?
A: On the server, with Roblox's TextService, before other players see it.

---

## safe-09: The Referee Counts the Damage

### Hook
"Ouch! I mean... no ouch! That lava did zero damage to me!" Nice try, Sprocket. In a fair game the player does not get to decide how much it hurts.

### You will learn
Health and damage are decided by the **server**. The server sees the touch, and the server takes the health away.

### You will build
A glowing lava pad that takes 20 health once per second from any player standing on it.

### Before you start
Prerequisites: safe-04, rbx-05 (Touched), rbx-08 (lava and debounce).

Studio setup:

1. In **Workspace**, insert a **Part**. Name it `LavaPart`. Turn on **Anchored**. Size about 12, 1, 12. Set **Material** to Neon and pick a red color. Put it on the ground near the spawn.
2. In **ServerScriptService**, insert a **Script**. Name it `LavaServer`.

### The code

```lua
-- Script: ServerScriptService > LavaServer
local Players = game:GetService("Players")
local lava = workspace:WaitForChild("LavaPart")
local DAMAGE = 20
local COOLDOWN = 1
local lastHit = {}

lava.Touched:Connect(function(hit)
	local character = hit.Parent
	if not character then return end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then return end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then return end
	local now = os.clock()
	if lastHit[player] and now - lastHit[player] < COOLDOWN then return end
	lastHit[player] = now
	humanoid:TakeDamage(DAMAGE)
	print(player.Name .. " health is now " .. humanoid.Health)
end)

Players.PlayerRemoving:Connect(function(player)
	lastHit[player] = nil
end)
```

### How it works
- `Touched` fires on the server when a body part bumps the lava. No RemoteEvent is needed, so there is no client message to trust.
- `GetPlayerFromCharacter` turns the touched character into a player. If it is not a player, we stop.
- `DAMAGE` is a server number. Players cannot pick their own damage.
- The per-player cooldown stops one step from counting as ten hits (a foot touches many times).
- `TakeDamage` lowers health. It does nothing while a player has a spawn shield (the sparkly ForceField).

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have an anchored part called LavaPart in Workspace. I want a server Script in ServerScriptService that takes 20 health from a player who touches it, at most once per second per player, using Humanoid:TakeDamage. The server must decide the damage. I will test by walking on the lava and watching my health bar. Please write the Script and explain why damage should not be decided by a LocalScript.

### Sprocket Slip
Sprocket lets the client report its own damage:

```lua
-- Sprocket's version (has a mistake!)
-- LocalScript
lava.Touched:Connect(function(hit)
	damageEvent:FireServer(20)
end)
-- server
damageEvent.OnServerEvent:Connect(function(player, amount)
	player.Character.Humanoid:TakeDamage(amount)
end)
```

How to notice: the amount comes from the client. A client could send 0 and never get hurt, or just never send the message at all. The player is being their own referee.

Correct version: no RemoteEvent. The server listens to `Touched` and uses its own `DAMAGE`, like the lesson code.

### Test it
1. Press **Test**. (One player is enough.)
2. Wait about 10 seconds until the sparkly spawn shield is gone.
3. Walk onto the lava and keep moving around on it. Your health bar drops by 20 about once a second.
4. Output shows your health going 80, 60, 40...
5. Step off. The damage stops.
6. Press **Stop**.

### Common mistake
Testing right after spawning and thinking the script is broken. The spawn ForceField blocks `TakeDamage`. Fix: wait for the sparkles to stop, then step on the lava.

### Safety and kindness note
Fair damage rules mean nobody can be unbeatable, so everyone gets a fair game.

### Challenge
Build a green healing pad that gives back 10 health per second. Hint: add to `humanoid.Health`, and use `math.min` so it never goes above `humanoid.MaxHealth`.

### Quick quiz
Q: Which computer should decide how much damage a player takes?
A: The server.

---

## safe-10: Keeping Secrets

### Hook
Sprocket hides the secret door code... on a sticky note taped to the door. "Nobody will look there!" Everybody looks there.

### You will learn
Every client gets a **copy** of LocalScripts and of everything in ReplicatedStorage. So secrets must live only on the server: in a Script in ServerScriptService, or in ServerStorage.

### You will build
A secret code door. You type a guess. The server checks it against a code only the server knows, opens the door, and tells you yes or no.

### Before you start
Prerequisites: safe-02, safe-04, safe-08 (checking text from a client).

Studio setup:

1. In **Workspace**, insert a **Part**. Name it `SecretDoor`. Turn on **Anchored**. Size about 6, 8, 1. Put it near the spawn.
2. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `CodeEvent`.
3. In **StarterGui**, insert a **ScreenGui**. Name it `CodeGui`.
4. Inside `CodeGui`, insert a **TextBox**. Name it `CodeBox`.
5. Inside `CodeGui`, insert a **TextButton**. Name it `TryButton`. Set **Text** to `Try code`. Drag it so it does not cover the TextBox.
6. Inside `CodeGui`, insert a **LocalScript**. Name it `CodeClient`.
7. In **ServerScriptService**, insert a **Script**. Name it `DoorServer`.

### The code

```lua
-- LocalScript: StarterGui > CodeGui > CodeClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local codeEvent = ReplicatedStorage:WaitForChild("CodeEvent")
local gui = script.Parent
local box = gui:WaitForChild("CodeBox")
local button = gui:WaitForChild("TryButton")

button.Activated:Connect(function()
	codeEvent:FireServer(box.Text)
end)

codeEvent.OnClientEvent:Connect(function(isCorrect)
	if isCorrect then
		button.Text = "Door open!"
	else
		button.Text = "Nope. Try again"
	end
end)
```

```lua
-- Script: ServerScriptService > DoorServer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local codeEvent = ReplicatedStorage:WaitForChild("CodeEvent")
local door = workspace:WaitForChild("SecretDoor")
local SECRET_CODE = "banana42"
local lastGuess = {}

local function openDoor()
	door.Transparency = 0.7
	door.CanCollide = false
	task.wait(5)
	door.Transparency = 0
	door.CanCollide = true
end

codeEvent.OnServerEvent:Connect(function(player, guess)
	if typeof(guess) ~= "string" or #guess > 20 then return end
	local now = os.clock()
	if lastGuess[player] and now - lastGuess[player] < 2 then return end
	lastGuess[player] = now
	local isCorrect = guess == SECRET_CODE
	codeEvent:FireClient(player, isCorrect)
	if isCorrect then openDoor() end
end)

Players.PlayerRemoving:Connect(function(player)
	lastGuess[player] = nil
end)
```

### How it works
- `SECRET_CODE` is written only in a Script in ServerScriptService. That code is never sent to players.
- The client sends a guess. The server checks the type and length, then compares.
- `FireClient(player, isCorrect)` is the server talking back to **one** player. On the server, the player goes first in the brackets.
- `OnClientEvent` on the client receives only `isCorrect`. There is no player argument on this side.
- The server sends back only yes or no. It never sends the code.
- The 2-second cooldown stops someone from guessing thousands of codes very quickly.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I want a door that opens when a player types the right code. I have a part called SecretDoor, a RemoteEvent called CodeEvent, and a TextBox and TextButton in a ScreenGui. The secret code must stay on the server only. The server checks the guess, has a 2 second cooldown per player, opens the door for 5 seconds, and uses FireClient to tell the player true or false. I will test with a wrong code and then the right one. Please write both scripts and explain where secrets are safe and where they are not.

### Sprocket Slip
Sprocket checks the code on the client:

```lua
-- Sprocket's version (has a mistake!)
-- a StringValue called SecretCode sits in ReplicatedStorage
-- LocalScript
local secret = ReplicatedStorage.SecretCode.Value
if box.Text == secret then
	openEvent:FireServer()
end
-- server
openEvent.OnServerEvent:Connect(function(player)
	openDoor()
end)
```

How to notice: two clues. First, the secret is in ReplicatedStorage, and every client gets a copy of that shelf. Second, the server opens the door for anyone who sends the message. It never checks a code at all!

Correct version: the code lives in the server Script, the client sends its guess, and the server compares, like the lesson code.

### Test it
1. Press **Test**. (One player is enough.)
2. Type `apple` and click `Try code`. The button says `Nope. Try again`. The door stays solid.
3. Type `banana42` and click. The button says `Door open!`. The door turns see-through and you can walk through for 5 seconds.
4. Toggle to **Client** view and look in the Explorer. Open ServerScriptService. It is empty on the client. The secret is not there.
5. Press **Stop**.

### Common mistake
Mixing up the brackets. On the server it is `FireClient(player, value)`. On the client, `OnClientEvent` gets only `value`. If you write `function(player, isCorrect)` on the client, `isCorrect` will be `nil`. Fix: remove `player` from the client function.

### Safety and kindness note
Keep secrets on the server, and in real life never share your passwords. A younger learner's parent or guardian is the one exception.

### Challenge
Give each player only 5 guesses. Hint: keep a second table on the server that counts guesses per player.

### Quick quiz
Q: Name one place where a secret is NOT safe.
A: A LocalScript (or ReplicatedStorage, StarterGui, or anything else clients get a copy of).

---

## safe-11: Testing Like a Pro

### Hook
"It works on my computer!" says Sprocket proudly. Then a second player joins, and the coin pad stops working for them. Pros test with more than one player.

### You will learn
How to test like a real developer: start a **local server with two players**, read the **Output** window, and check what the client sees and what the server sees.

### You will build
A coin pad with detective messages, and a 2-player test that proves it is fair for both players.

### Before you start
Prerequisites: safe-01, safe-04, safe-09.

Studio setup (a fresh Baseplate is best):

1. In **ServerScriptService**, add the simple `Leaderstats` Script from safe-03. (If you use `LoadCoins` and `SaveCoins` from safe-07 instead, do not also add `Leaderstats`. Use one or the other.)
2. In **Workspace**, insert a **Part**. Name it `CoinPad`. Turn on **Anchored**. Size about 8, 1, 8. Color it yellow. Put it on the ground near the spawn.
3. In **ServerScriptService**, insert a **Script**. Name it `PadServer`.
4. In **StarterPlayer > StarterPlayerScripts**, insert a **LocalScript**. Name it `CoinWatcher`.
5. Open the **Output** window (Window menu > Output).

### The code

```lua
-- Script: ServerScriptService > PadServer
local Players = game:GetService("Players")
local pad = workspace:WaitForChild("CoinPad")
local COOLDOWN = 2
local lastTouch = {}

pad.Touched:Connect(function(hit)
	local character = hit.Parent
	if not character then return end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then return end
	local now = os.clock()
	if lastTouch[player] and now - lastTouch[player] < COOLDOWN then return end
	lastTouch[player] = now
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += 1
		print("[SERVER] " .. player.Name .. " now has " .. coins.Value)
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastTouch[player] = nil
end)
```

```lua
-- LocalScript: StarterPlayer > StarterPlayerScripts > CoinWatcher
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local leaderstats = player:WaitForChild("leaderstats")
local coins = leaderstats:WaitForChild("Coins")

coins.Changed:Connect(function(newValue)
	print("[CLIENT] I see my coins change to " .. newValue)
end)
```

### How it works
- `print` is your detective tool. We label each message `[SERVER]` or `[CLIENT]` so we know who is talking.
- The server changes the coins. Roblox copies the new value to the client, and the client's `Changed` event fires.
- In a **Server & Clients** test, Studio opens one server window and one window for each player. The players are called Player1 and Player2.
- Each window has its own Output. The server window shows the `[SERVER]` messages.
- Red text in Output is an error. Yellow text is a warning. Click an error to jump to the broken line.

### Ask Sprocket
Type this to your AI helper:

> In Roblox Studio I have a part called CoinPad and a server Script that gives 1 coin on touch with a 2 second cooldown per player. I want to test it properly with the Server and Clients test mode using 2 players. Please give me a step-by-step test plan that says what I should see in each window's Output, and explain what kind of bug only shows up with two players.

### Sprocket Slip
Sprocket writes the pad with one shared switch and says "I tested it alone, it works!":

```lua
-- Sprocket's version (has a mistake!)
local busy = false
pad.Touched:Connect(function(hit)
	local player = Players:GetPlayerFromCharacter(hit.Parent)
	if not player or busy then return end
	busy = true
	player.leaderstats.Coins.Value += 1
	task.wait(5)
	busy = false
end)
```

How to notice: with one player it really does work. Run a 2-player test. Player1 steps on the pad and gets a coin. Player2 steps on right after and gets **nothing** for 5 seconds. One `busy` switch is shared by everybody.

Correct version: a table with one stopwatch per player, `lastTouch[player]`, like the lesson code.

### Test it
This lesson needs a **2-player local test**.

1. Open the testing menu at the top of Studio and choose **Server & Clients**. Set the number of players to **2**. Start the test.
2. Wait. Three windows open: one server and two clients.
3. In the Player1 window, walk onto the pad. Player1's Output shows `[CLIENT] I see my coins change to 1`.
4. Quickly switch to the Player2 window and walk onto the pad. Player2 also gets a coin right away.
5. Look at the server window's Output. It shows `[SERVER] Player1 now has 1` and `[SERVER] Player2 now has 1`.
6. Both leaderboards show both players' coins.
7. Click **End Session** in any window to close them all.

### Common mistake
Reading the wrong Output. In a 2-player test, `[SERVER]` prints do not appear in a client window. Fix: click the server window and read its Output there.

### Safety and kindness note
Testing with two players is how you make sure your game is fair to friends, not just to you.

### Challenge
Use the solo **Test** mode and the **Client/Server** toggle to change your `Coins` value by hand in Client view. Does the server's value change? Hint: check the same value again in Server view.

### Quick quiz
Q: What kind of bug can a 2-player test find that a solo test cannot?
A: A bug where players share something they should each have their own copy of, like one cooldown for everybody.

---

## safe-12: Capstone: The Safe Coin Shop

### Hook
Sprocket hands you a hard hat. "Today we build the whole thing. Coins, a shop, and saving. And this time, the referee is in charge of everything."

### You will learn
How to put the track together: the server gives rewards, checks distance and price, sends messages to the client, and saves safely.

### You will build
A mini game. Step on the coin pad to earn coins. Buy a speed boost at the shop. Your coins are saved for next time.

### Before you start
Prerequisites: safe-01 to safe-11.

Studio setup (a fresh Baseplate is best):

1. **Account steps:** publish the place, then turn on **File > Experience Settings > Security > Enable Studio Access to API Services** and click **Save** (same as safe-07).
2. In **Workspace**, insert a **Part**. Name it `CoinPad`. Anchored. Size about 8, 1, 8. Yellow. Near the spawn.
3. In **Workspace**, insert a **Part**. Name it `ShopStand`. Anchored. Size about 4, 4, 4. A short walk from the pad.
4. Inside `ShopStand`, insert a **ProximityPrompt**. Name it `BuyPrompt`. **ActionText** `Buy Speed Boost`, **ObjectText** `Shop (10 coins)`, **HoldDuration** `0.5`.
5. In **ReplicatedStorage**, insert a **RemoteEvent**. Name it `ShopMessage`.
6. In **StarterGui**, insert a **ScreenGui**. Name it `MessageGui`. Inside it, insert a **TextLabel**. Name it `MessageLabel`. Make it wide enough for a sentence. Inside the label, insert a **LocalScript**. Name it `MessageClient`.
7. In **ServerScriptService**, insert four **Scripts**. Name them `LoadCoins`, `SaveCoins`, `PadServer` and `ShopServer`.

### The code

```lua
-- Script: ServerScriptService > LoadCoins
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local coinStore = DataStoreService:GetDataStore("CoinsV1")

local function onPlayerAdded(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Parent = leaderstats
	local ok, saved = pcall(function()
		return coinStore:GetAsync("Player_" .. player.UserId)
	end)
	if ok then
		if typeof(saved) == "number" then
			coins.Value = saved
		end
		player:SetAttribute("CoinsLoaded", true)
		print("Loaded coins for " .. player.Name)
	else
		warn("Could not load coins for " .. player.Name .. ": " .. tostring(saved))
	end
	leaderstats.Parent = player
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
```

```lua
-- Script: ServerScriptService > SaveCoins
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local coinStore = DataStoreService:GetDataStore("CoinsV1")
local saving = 0

local function save(player)
	if not player:GetAttribute("CoinsLoaded") then return end
	player:SetAttribute("CoinsLoaded", nil)
	local amount = player.leaderstats.Coins.Value
	saving += 1
	local ok, err = pcall(function()
		coinStore:SetAsync("Player_" .. player.UserId, amount)
	end)
	saving -= 1
	if ok then
		print("Saved " .. amount .. " coins for " .. player.Name)
	else
		warn("Could not save coins for " .. player.Name .. ": " .. tostring(err))
	end
end
Players.PlayerRemoving:Connect(save)
game:BindToClose(function()
	for _, player in Players:GetPlayers() do
		task.spawn(save, player)
	end
	while saving > 0 do
		task.wait()
	end
end)
```

```lua
-- Script: ServerScriptService > PadServer
local Players = game:GetService("Players")
local pad = workspace:WaitForChild("CoinPad")
local COINS_PER_TOUCH = 1
local COOLDOWN = 2
local lastTouch = {}

pad.Touched:Connect(function(hit)
	local character = hit.Parent
	if not character then return end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then return end
	local now = os.clock()
	if lastTouch[player] and now - lastTouch[player] < COOLDOWN then return end
	lastTouch[player] = now
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += COINS_PER_TOUCH
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastTouch[player] = nil
end)
```

```lua
-- Script: ServerScriptService > ShopServer
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local shopMessage = ReplicatedStorage:WaitForChild("ShopMessage")
local stand = workspace:WaitForChild("ShopStand")
local prompt = stand:WaitForChild("BuyPrompt")
local PRICE = 10
local BOOST_SPEED = 28
local MAX_DISTANCE = 15

prompt.Triggered:Connect(function(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not coins or not humanoid or not root then return end
	if (root.Position - stand.Position).Magnitude > MAX_DISTANCE then return end
	if humanoid.WalkSpeed >= BOOST_SPEED then
		shopMessage:FireClient(player, "You already have the boost!")
	elseif coins.Value < PRICE then
		shopMessage:FireClient(player, "You need " .. PRICE .. " coins.")
	else
		coins.Value -= PRICE
		humanoid.WalkSpeed = BOOST_SPEED
		shopMessage:FireClient(player, "Zoom! Speed boost bought.")
	end
end)
```

```lua
-- LocalScript: StarterGui > MessageGui > MessageLabel > MessageClient
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local shopMessage = ReplicatedStorage:WaitForChild("ShopMessage")
local label = script.Parent
label.Text = ""

shopMessage.OnClientEvent:Connect(function(text)
	label.Text = text
	task.wait(3)
	label.Text = ""
end)
```

### How it works
- **Rewards (safe-03, safe-04):** the pad's coin amount and cooldown live on the server, one stopwatch per player.
- **Sanity check (safe-05):** the shop measures the distance itself before selling.
- **Honest shop (safe-06):** the price and the balance check are on the server.
- **Messages (safe-02, safe-10):** `ShopMessage` only goes from server to client. The client never sends anything, so there is nothing to trust.
- **Saving (safe-07):** load with `pcall`, mark `CoinsLoaded`, and save only if the mark is there.
- **Client job:** the one LocalScript only shows words on the screen. It makes no rules.

### Ask Sprocket
Type this to your AI helper:

> Here is my Roblox mini game: a CoinPad that gives 1 coin per touch with a 2 second cooldown per player, a ShopStand with a ProximityPrompt that sells a speed boost for 10 coins, a RemoteEvent called ShopMessage that the server uses to send text to the player, and DataStore saving of Coins with pcall. I will paste my five scripts. Please review them like a safety inspector: list anything where the server trusts the client, any data store call without pcall, and any old API like wait(). Explain each finding and how I should test the fix with a 2-player test.

### Sprocket Slip
Sprocket "tidies up" the save function:

```lua
-- Sprocket's version (has a mistake!)
local function save(player)
	local amount = player.leaderstats.Coins.Value
	pcall(function()
		coinStore:SetAsync("Player_" .. player.UserId, amount)
	end)
end
```

How to notice: the `CoinsLoaded` check is gone. Imagine loading failed when you joined. Your leaderboard shows 0, but the notebook still says 50. Now you leave, and this code saves 0 over your 50. Coins wiped! It also throws away the `pcall` answer, so you never find out a save failed.

Correct version: keep `if not player:GetAttribute("CoinsLoaded") then return end` at the top, and keep `local ok, err = pcall(...)` with the warning, like the lesson code.

### Test it
Part A, solo:

1. Do the account steps first. Press **Test**. Output shows `Loaded coins for` and your name.
2. Walk around on the pad. You get 1 coin every 2 seconds.
3. With fewer than 10 coins, hold **E** at the shop. The label says `You need 10 coins.`
4. Earn 12 coins. Hold **E**. Coins drop to 2, you run faster, and the label says `Zoom! Speed boost bought.`
5. Hold **E** again. The label says `You already have the boost!`
6. Press **Stop**. Output shows `Saved 2 coins for` and your name. Press **Test** again. You start with 2 coins.

Part B, **2-player local test** (Server & Clients, 2 players):

7. Step on the pad with Player1, then quickly with Player2. Both get a coin. Buying with one player does not change the other player's coins or speed.
8. Click **End Session**.

### Common mistake
Leaving the old `Leaderstats` Script in the game next to `LoadCoins`. Then each player gets two `leaderstats` folders, and the coins seem stuck or wrong. Fix: delete `Leaderstats`. Only `LoadCoins` should build the leaderboard.

### Safety and kindness note
You built a game where the rules are the same for everyone, and that is what makes a game worth sharing.

### Challenge
Add a second shop item, a jump boost for 15 coins. Hint: give it its own stand and prompt, and keep its price in the server Script. Think about which humanoid property to change, and check your choice in the Properties window first.

### Quick quiz
Q: In this game, which script is allowed to change a player's coins?
A: Only server Scripts. The LocalScript just shows messages.

---

## Verification notes

None of this code could be run, because Roblox Studio is not available in the writing environment. Every script was re-read line by line against the setup steps (names, parents, `end`s, RemoteEvent names and argument order). The creator should run each lesson once in Studio before recording. Items to check first:

**All lessons**
- Studio menu and button names were taken from the official docs as fetched in December 2026: testing menu entries **Test**, **Server & Clients**, **End Session**, **Stop**, the **Client/Server** toggle, Output under the **Window** menu, and **File > Experience Settings > Security > Enable Studio Access to API Services**. Studio's toolbar gets rearranged often; confirm the on-screen labels match before recording.
- Scripts that use `Players.PlayerAdded:Connect` without a catch-up loop (safe-03 `Leaderstats`) rely on the server script starting before the first player joins. This is the normal behaviour in Studio tests but was not confirmed from docs. `LoadCoins` (safe-07, safe-12) has the catch-up loop.

**safe-01**
- That a LocalScript sees `ServerStorage` as empty and prints `nil` is standard behaviour, not re-confirmed from docs in this session.
- The lesson claims plain `wait()` still runs and gives no loud warning. Not confirmed whether the current script editor underlines it.
- The Client/Server toggle description (ClientBrick small and plain in Server view) is expected behaviour; confirm visually.

**safe-02**
- The exact wording of the error in the Sprocket Slip (joining a string with an Instance) and of the "Infinite yield possible" warning were not confirmed from docs.

**safe-05**
- The server reads the character position that the player's own device reports for movement. The distance check is the standard sanity check, but it is not a perfect guarantee. The lesson does not go into this.

**safe-06 / safe-12**
- Docs confirm `ProximityPrompt.Triggered` passes the player; the code sample there uses it from a server-side script. Docs fetched did not state default values (hold key E, activation distance). The lessons say "hold E"; confirm on screen. `MAX_DISTANCE = 15` in safe-12 assumes the default activation distance is smaller than that; if legitimate buys get silently ignored, raise it.
- Not confirmed whether the engine itself re-checks prompt distance on the server, so the lessons make no claim either way and add their own check in safe-12.
- Default WalkSpeed of 16 and reset on respawn are from general knowledge, not re-confirmed.

**safe-07 / safe-12**
- Confirmed from docs: `GetDataStore`, `GetAsync`, `SetAsync`, the `pcall` pattern, server-only access, and the Studio access setting path. The docs' steps assume a published experience.
- Not confirmed: exactly what an unpublished place does (it may throw at `GetDataStore`, outside any `pcall`, which would stop the script with a red error). The lesson tells viewers to publish first.
- Not confirmed: that `PlayerRemoving` plus `BindToClose` reliably finishes the `SetAsync` when you press **Stop** in a solo Studio test, and that the `Saved ...` print shows in Output after stopping. The docs' own `BindToClose` sample skips saving in Studio. If the save does not land on Stop, test with Server & Clients or in the published game, and adjust the Test steps.
- Not confirmed: how long the server waits for `BindToClose` functions.
- In a Server & Clients test, players have test UserIds, so their saved coins are separate from the creator's real account. Not confirmed from docs.
- `SetAsync` is used for simplicity. `UpdateAsync` is safer for bigger games; this is out of scope for the lesson.
- Enabling Studio API access on a live game lets Studio tests write real data. Use a test place.

**safe-08**
- Confirmed from docs: `TextService:FilterStringAsync(text, fromUserId)` returning a `TextFilterResult`, `GetNonChatStringForBroadcastAsync()` for text everyone sees, and wrapping both in `pcall`.
- NOT confirmed from official docs: the statement that Studio tests may pass text through unfiltered and that blocked words appear as `#` in a published game. This matches long-standing community reports but the docs pages fetched said nothing about it. Check in Studio and in a private published test before saying it on camera, or soften the line.
- The lesson calls `FilterStringAsync` with two arguments, as the docs sample does (the third, `textContext`, has a default).
- Roblox's rules about custom text features can change, and the docs warn that text features outside the built-in chat may be limited for some players. Read the current text filtering guidance (younger learners: with a parent or guardian) before publishing a game with a writable sign.

**safe-09**
- That `TakeDamage` is blocked by a spawn ForceField, and that the default spawn shield lasts about 10 seconds, are from general knowledge, not re-confirmed.
- `Touched` may not keep firing for a player standing perfectly still, so the Test step says to keep moving.

**safe-10**
- The Test step says ServerScriptService looks empty in Client view. Expected behaviour, not re-confirmed.

**safe-11**
- Player names `Player1` / `Player2` and "three windows" in a Server & Clients test are from general knowledge. The Output colors (red errors, yellow warnings) were not stated on the docs page fetched.
- The Challenge (editing Coins by hand in Client view) assumes the Properties window allows edits during a solo test.

**safe-12**
- Same DataStore and ProximityPrompt caveats as above.
- `MessageClient` clears the label 3 seconds after each message, so two quick messages can clear early. Cosmetic only.
