-- Scenarios for S4E08. Run with run_mock_tests.py (see that file).

local HUD = "CoinHud.luau"
local SERVER_HUD = "staged/CoinHudServer_ai_version.luau"
local POLLING_HUD = "staged/CoinHud_polling_ai_version.luau"

-- Build the GUI the way SETUP.md says, and return the template in StarterGui.
local function makeTemplate(world)
	local gui = world.newInstance("ScreenGui", { Name = "CoinHud" })
	local label = world.newInstance("TextLabel", { Name = "CoinLabel", Text = "Coins: ..." })
	label.Parent = gui
	gui.Parent = world.StarterGui
	return gui
end

-- What Roblox does when a character spawns: copy the template into PlayerGui.
local function copyToPlayerGui(world, player)
	local gui = world.newInstance("ScreenGui", { Name = "CoinHud" })
	local label = world.newInstance("TextLabel", { Name = "CoinLabel", Text = world.StarterGui.CoinHud.CoinLabel.Text })
	label.Parent = gui
	gui.Parent = player.PlayerGui
	return gui, label
end

local function setLocalPlayer(world, player)
	rawget(world.Players, "_props").LocalPlayer = player
end

print("--- reference solution ---")

do -- 1. the client script follows the server's value
	local world = newWorld()
	makeTemplate(world)
	world.runScript(SCRIPTS["Leaderstats.luau"])
	local pad = world.newPad()
	world.runScript(SCRIPTS["CoinPad.luau"], pad)

	local p = world.addPlayer("Ana", 101)
	setLocalPlayer(world, p)
	local gui, label = copyToPlayerGui(world, p)
	world.runScript(SCRIPTS[HUD], gui)
	world.advance(0.5)
	check("label shows Coins: 0 at the start", label.Text == "Coins: 0", label.Text)

	world.touch(pad, p)
	world.advance(0.1)
	check("one step on the pad: label shows Coins: 1", label.Text == "Coins: 1", label.Text)
	check("the pop tween played once", world.tweenPlays == 1, world.tweenPlays)
	check("pop ends back at scale 1", label.Pop.Scale == 1, label.Pop.Scale)

	world.advance(1.1)
	world.touch(pad, p)
	world.advance(0.1)
	check("second step: Coins: 2, second pop", label.Text == "Coins: 2" and world.tweenPlays == 2, label.Text)

	p.leaderstats.Coins.Value = 0 -- the server spends the coins
	world.advance(0.1)
	check("going down updates the text without a pop", label.Text == "Coins: 0" and world.tweenPlays == 2, label.Text)

	p.leaderstats.Coins.Value = 1234
	world.advance(0.1)
	check("bigger numbers show as they are", label.Text == "Coins: 1234", label.Text)
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 2. it waits for leaderstats if the server is slow, and does not spin
	local world = newWorld()
	makeTemplate(world)
	local p = world.addPlayer("Ana", 101)
	setLocalPlayer(world, p)
	local gui, label = copyToPlayerGui(world, p)
	world.runScript(SCRIPTS[HUD], gui)
	world.advance(2)
	check("no leaderstats yet: label keeps its placeholder, no error", label.Text == "Coins: ..." and #world.errors == 0, label.Text)

	world.runScript(SCRIPTS["Leaderstats.luau"]) -- the server catches up
	world.advance(0.5)
	check("leaderstats arrives: label shows Coins: 0", label.Text == "Coins: 0", label.Text)

	local before = world.waitCalls
	world.advance(10)
	check("ten quiet seconds: the script did not wake up once", world.waitCalls == before, world.waitCalls - before)
	check("no script errors", #world.errors == 0, world.errors[1])
end

print("--- staged AI versions (these checks confirm that they really go wrong) ---")

do -- A. server Script writing to StarterGui
	local world = newWorld()
	makeTemplate(world)
	world.runScript(SCRIPTS["Leaderstats.luau"])
	world.runScript(SCRIPTS[SERVER_HUD])
	local pad = world.newPad()
	world.runScript(SCRIPTS["CoinPad.luau"], pad)

	local p = world.addPlayer("Ana", 101)
	local _, label = copyToPlayerGui(world, p)
	local onScreenAtStart = label.Text
	world.advance(0.5)
	for _ = 1, 3 do
		world.touch(pad, p)
		world.advance(1.1)
	end
	check("server version: the player really has 3 coins", world.coinsOf(p) == 3, world.coinsOf(p))
	check("server version: the label on screen never changed", label.Text == onScreenAtStart, label.Text)
	check("server version: the template in StarterGui says Coins: 3", world.StarterGui.CoinHud.CoinLabel.Text == "Coins: 3", world.StarterGui.CoinHud.CoinLabel.Text)

	local q = world.addPlayer("Ben", 202) -- a second player joins with 0 coins
	world.advance(0.5)
	world.touch(pad, p) -- Ana earns one more
	world.advance(0.1)
	local _, labelQ = copyToPlayerGui(world, q) -- Ben respawns and gets a fresh copy
	check("server version: Ben has 0 coins but his fresh copy shows Ana's 4", world.coinsOf(q) == 0 and labelQ.Text == "Coins: 4", labelQ.Text)
end

do -- B. polling LocalScript
	local world = newWorld()
	makeTemplate(world)
	world.runScript(SCRIPTS["Leaderstats.luau"])
	local p = world.addPlayer("Ana", 101)
	setLocalPlayer(world, p)
	local gui, label = copyToPlayerGui(world, p)
	world.runScript(SCRIPTS[POLLING_HUD], gui)
	world.advance(0.5)
	p.leaderstats.Coins.Value = 4
	world.advance(0.1)
	check("polling version: the label does follow the value", label.Text == "Coins: 4", label.Text)
	local before = world.waitCalls
	world.advance(10)
	local wakeups = world.waitCalls - before
	check("polling version: about 600 wake-ups in ten quiet seconds", wakeups >= 590 and wakeups <= 610, wakeups)
end

summary()
