-- roblox_mock.luau
-- A small stand-in for the parts of the Roblox API these example scripts use, so
-- their LOGIC can be run with the plain Luau command-line interpreter.
-- It is NOT Roblox: no physics, no rendering, no real client/server split, no
-- replication. It proves the scripts do what the plan says given the events the
-- plan describes. Engine behaviour still has to be confirmed in Studio.

local realOs = os
local now = 0
local os = setmetatable({ clock = function() return now end }, { __index = realOs })

---------------------------------------------------------------- scheduler
local timers = {}
local timerSeq = 0
local scriptErrors = {}

local function resume(co, ...)
	local ok, err = coroutine.resume(co, ...)
	if not ok then
		table.insert(scriptErrors, tostring(err))
	end
end

local task = {}
function task.wait(seconds)
	seconds = seconds or 0
	timerSeq += 1
	table.insert(timers, { at = now + seconds, seq = timerSeq, co = coroutine.running() })
	coroutine.yield()
	return seconds
end
function task.spawn(fn, ...)
	resume(coroutine.create(fn), ...)
end
function task.delay(seconds, fn, ...)
	local args = table.pack(...)
	task.spawn(function()
		task.wait(seconds)
		fn(table.unpack(args, 1, args.n))
	end)
end
task.defer = task.spawn

-- Move the fake clock forward, running everything that becomes due, in order.
local function advance(seconds)
	local target = now + seconds
	while true do
		local best
		for i, t in timers do
			if t.at <= target and (not best or t.at < timers[best].at
				or (t.at == timers[best].at and t.seq < timers[best].seq)) then
				best = i
			end
		end
		if not best then break end
		local t = table.remove(timers, best)
		now = t.at
		resume(t.co)
	end
	now = target
end

---------------------------------------------------------------- signals
local Signal = {}
Signal.__index = Signal
local function newSignal()
	return setmetatable({ handlers = {} }, Signal)
end
function Signal:Connect(fn)
	assert(type(fn) == "function", "Connect needs a function")
	local connection = { Connected = true }
	local handlers = self.handlers
	table.insert(handlers, connection)
	connection.fn = fn
	function connection:Disconnect()
		connection.Connected = false
	end
	return connection
end
function Signal:Fire(...)
	for _, connection in table.clone(self.handlers) do
		if connection.Connected then
			task.spawn(connection.fn, ...)
		end
	end
end

---------------------------------------------------------------- value types
local Vector3 = {}
local vectorMeta = {}
function Vector3.new(x, y, z)
	return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, vectorMeta)
end
vectorMeta.__sub = function(a, b)
	return Vector3.new(a.X - b.X, a.Y - b.Y, a.Z - b.Z)
end
vectorMeta.__add = function(a, b)
	return Vector3.new(a.X + b.X, a.Y + b.Y, a.Z + b.Z)
end
vectorMeta.__index = function(v, key)
	if key == "Magnitude" then
		return math.sqrt(v.X * v.X + v.Y * v.Y + v.Z * v.Z)
	end
	error(tostring(key) .. " is not a valid member of Vector3", 2)
end

local Color3 = {}
function Color3.fromRGB(r, g, b)
	return { R = r / 255, G = g / 255, B = b / 255, _type = "Color3" }
end
function Color3.new(r, g, b)
	return { R = r, G = g, B = b, _type = "Color3" }
end

local Enum = setmetatable({}, { __index = function(_, enumName)
	return setmetatable({}, { __index = function(_, item)
		return "Enum." .. enumName .. "." .. item
	end })
end })

---------------------------------------------------------------- instances
local SIGNALS = {
	Part = { "Touched" },
	SpawnLocation = { "Touched" },
	Players = { "PlayerAdded", "PlayerRemoving" },
	Player = { "CharacterAdded" },
	RemoteEvent = { "OnServerEvent", "OnClientEvent" },
	ProximityPrompt = { "Triggered" },
	TextButton = { "Activated" },
	UserInputService = { "InputBegan" },
	Humanoid = { "Died" },
}
local DEFAULTS = {
	Part = { Transparency = 0, CanCollide = true, CanTouch = true, Anchored = false },
	Humanoid = { Health = 100, MaxHealth = 100, WalkSpeed = 16 },
	IntValue = { Value = 0 },
	ProximityPrompt = { ActionText = "Interact", ObjectText = "", HoldDuration = 0,
		MaxActivationDistance = 10, Enabled = true },
	TextLabel = { Text = "Label", Visible = true },
	TextButton = { Text = "Button", Visible = true },
}
local PARTS = { Part = true, SpawnLocation = true }
local IS_A = {
	BasePart = PARTS,
	GuiObject = { TextLabel = true, TextButton = true },
}
-- Properties that may legitimately be nil.
local NILABLE = { Parent = true, Character = true, Position = true }

local methods = {}
local instanceMeta = {}
local allPlayers -- the Players service, set below
local localPlayer -- the single simulated client

instanceMeta.__index = function(self, key)
	local props = rawget(self, "_props")
	local value = props[key]
	if value ~= nil then return value end
	if methods[key] then return methods[key] end
	for _, child in rawget(self, "_children") do
		if child.Name == key then return child end
	end
	if NILABLE[key] then return nil end
	if key == "LocalPlayer" and props.ClassName == "Players" then return localPlayer end
	error(tostring(key) .. " is not a valid member of " .. props.ClassName
		.. ' "' .. props.Name .. '"', 2)
end

instanceMeta.__newindex = function(self, key, value)
	local props = rawget(self, "_props")
	if key == "Parent" then
		local old = props.Parent
		if old then
			local siblings = rawget(old, "_children")
			local index = table.find(siblings, self)
			if index then table.remove(siblings, index) end
		end
		props.Parent = value
		if value then
			table.insert(rawget(value, "_children"), self)
		end
		return
	end
	props[key] = value
end

instanceMeta.__tostring = function(self)
	return rawget(self, "_props").Name
end

local Instance = {}
function Instance.new(className, parent)
	local props = { ClassName = className, Name = className }
	for key, value in DEFAULTS[className] or {} do props[key] = value end
	for _, signalName in SIGNALS[className] or {} do props[signalName] = newSignal() end
	local instance = setmetatable({ _props = props, _children = {}, _attributes = {} },
		instanceMeta)
	if parent then instance.Parent = parent end
	return instance
end

function methods:GetChildren()
	return table.clone(rawget(self, "_children"))
end
function methods:FindFirstChild(name)
	for _, child in rawget(self, "_children") do
		if child.Name == name then return child end
	end
	return nil
end
function methods:FindFirstChildOfClass(className)
	for _, child in rawget(self, "_children") do
		if child.ClassName == className then return child end
	end
	return nil
end
function methods:WaitForChild(name, timeout)
	local child = methods.FindFirstChild(self, name)
	if not child and timeout then
		return nil -- real Roblox waits `timeout` seconds first
	end
	if not child then
		error("Infinite yield possible on " .. tostring(self) .. ':WaitForChild("'
			.. tostring(name) .. '")', 2)
	end
	return child
end
function methods:IsA(className)
	local own = self.ClassName
	if own == className then return true end
	local group = IS_A[className]
	return group ~= nil and group[own] == true
end
function methods:Destroy()
	self.Parent = nil
end
function methods:GetAttribute(name)
	return rawget(self, "_attributes")[name]
end
function methods:SetAttribute(name, value)
	rawget(self, "_attributes")[name] = value
end
function methods:GetService(name)
	return methods.WaitForChild(self, name)
end
-- Players
function methods:GetPlayers()
	return methods.GetChildren(self)
end
function methods:GetPlayerFromCharacter(character)
	for _, player in rawget(allPlayers, "_children") do
		if player.Character == character then return player end
	end
	return nil
end
-- RemoteEvent
local clientInbox = {} -- every FireClient call, for the tests to read
function methods:FireServer(...)
	assert(localPlayer, "FireServer called with no simulated client")
	self.OnServerEvent:Fire(localPlayer, ...)
end
function methods:FireClient(player, ...)
	assert(typeof(player) == "table" and player.ClassName == "Player",
		"FireClient: first argument must be a Player")
	table.insert(clientInbox, { remote = self.Name, player = player, args = table.pack(...) })
	if player == localPlayer then
		self.OnClientEvent:Fire(...)
	end
end

---------------------------------------------------------------- the place
local game = Instance.new("DataModel")
game.Name = "game"
local function service(name)
	local s = Instance.new(name, game)
	return s
end
local workspace = service("Workspace")
allPlayers = service("Players")
local ReplicatedStorage = service("ReplicatedStorage")
local ServerScriptService = service("ServerScriptService")
local ServerStorage = service("ServerStorage")
local StarterGui = service("StarterGui")
local UserInputService = service("UserInputService")

-- Helpers for tests ------------------------------------------------------
local mock = { errors = scriptErrors, inbox = clientInbox }

function mock.advance(seconds) advance(seconds) end

function mock.make(className, name, parent, props)
	local instance = Instance.new(className)
	instance.Name = name
	for key, value in props or {} do instance[key] = value end
	instance.Parent = parent
	return instance
end

function mock.spawnCharacter(player, position)
	local character = Instance.new("Model")
	character.Name = player.Name
	local humanoid = mock.make("Humanoid", "Humanoid", character)
	mock.make("Part", "HumanoidRootPart", character, { Position = position or Vector3.new(0, 3, 0) })
	mock.make("Part", "LeftFoot", character)
	mock.make("Part", "RightFoot", character)
	character.Parent = workspace
	local old = player.Character
	if old then old.Parent = nil end
	player.Character = character
	player.CharacterAdded:Fire(character)
	return character, humanoid
end

function mock.addPlayer(name, isLocal)
	local player = Instance.new("Player")
	player.Name = name
	player.UserId = #allPlayers:GetChildren() + 1
	mock.make("Folder", "PlayerGui", player)
	player.Parent = allPlayers
	if isLocal then localPlayer = player end
	allPlayers.PlayerAdded:Fire(player)
	mock.spawnCharacter(player)
	return player
end

function mock.removePlayer(player)
	allPlayers.PlayerRemoving:Fire(player)
	if player.Character then player.Character.Parent = nil end
	player.Parent = nil
end

-- A character part touching a part, the way Touched reports it.
function mock.touch(part, player, bodyPartName)
	local limb = player.Character:FindFirstChild(bodyPartName or "LeftFoot")
	part.Touched:Fire(limb)
end

-- Run one example script. `scriptInstance` is what `script` means inside it.
local SCRIPTS = {}
function mock.run(name, scriptInstance)
	local body = SCRIPTS[name]
	assert(body, "no script named " .. name .. " in this bundle")
	local before = #scriptErrors
	task.spawn(body, scriptInstance)
	return #scriptErrors == before
end

-- Tiny test framework ------------------------------------------------------
local passed, failed = 0, 0
local function check(label, condition, detail)
	if condition then
		passed += 1
		print("  ok    " .. label)
	else
		failed += 1
		print("  FAIL  " .. label .. (detail and ("  (" .. tostring(detail) .. ")") or ""))
	end
end
local function equal(label, got, want)
	check(label, got == want, "got " .. tostring(got) .. ", want " .. tostring(want))
end
local function finish()
	for _, message in scriptErrors do
		print("  SCRIPT ERROR: " .. message)
	end
	print(string.format("%d passed, %d failed, %d script errors", passed, failed, #scriptErrors))
	if failed > 0 or #scriptErrors > 0 then
		error("TESTS FAILED", 0)
	end
end

local warnings = {}
mock.warnings = warnings
local function warn(...)
	local parts = {}
	for i = 1, select("#", ...) do parts[i] = tostring((select(i, ...))) end
	table.insert(warnings, table.concat(parts, " "))
end
local realPrint = print
local printed = {}
mock.printed = printed
local function scriptPrint(...)
	local parts = {}
	for i = 1, select("#", ...) do parts[i] = tostring((select(i, ...))) end
	table.insert(printed, table.concat(parts, " "))
end
