-- A small stand-in for the parts of Roblox that this episode's scripts use.
-- It is NOT Roblox. It lets the game logic run on the plain Luau command-line tool
-- with a fake clock, so the round loop can be checked without opening Studio.
-- run_tests.py glues this file, the scripts under test and a scenario file together.

local mock = { errors = {}, warnings = {}, clock = 0, localPlayer = nil, filterFails = false }

-- ---------- fake clock and task library ----------
local queue, sequence = {}, 0

local function resume(co, ...)
	local ok, err = coroutine.resume(co, ...)
	if not ok then
		table.insert(mock.errors, tostring(err)) -- in Studio: red text, and that thread is dead
	end
end

local task = {}
function task.spawn(fn, ...)
	local co = coroutine.create(fn)
	resume(co, ...)
	return co
end
task.defer = task.spawn
function task.wait(seconds)
	sequence += 1
	table.insert(queue, { at = mock.clock + math.max(seconds or 0, 1 / 60), order = sequence, co = coroutine.running() })
	return coroutine.yield()
end
function task.delay(seconds, fn, ...)
	sequence += 1
	local args = table.pack(...)
	local co = coroutine.create(function()
		fn(table.unpack(args, 1, args.n))
	end)
	table.insert(queue, { at = mock.clock + math.max(seconds or 0, 1 / 60), order = sequence, co = co })
end

-- Let `seconds` of fake time pass, waking every waiting thread in order.
function mock.advance(seconds)
	local target = mock.clock + seconds
	while true do
		local best
		for index, entry in queue do
			if entry.at <= target + 1e-9 then
				local current = best and queue[best]
				if not current or entry.at < current.at or (entry.at == current.at and entry.order < current.order) then
					best = index
				end
			end
		end
		if not best then
			break
		end
		local entry = table.remove(queue, best)
		mock.clock = math.max(mock.clock, entry.at)
		resume(entry.co)
	end
	mock.clock = target
end

local os = { clock = function()
	return mock.clock
end, time = function()
	return math.floor(mock.clock)
end }

local function warn(...)
	local parts = {}
	for _, value in { ... } do
		table.insert(parts, tostring(value))
	end
	table.insert(mock.warnings, table.concat(parts, " "))
end

-- ---------- signals ----------
local Signal = {}
Signal.__index = Signal
local function newSignal()
	return setmetatable({ handlers = {} }, Signal)
end
function Signal:Connect(fn)
	local connection = { fn = fn, Connected = true }
	table.insert(self.handlers, connection)
	function connection.Disconnect()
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

-- ---------- value types ----------
local Vector3 = {}
Vector3.__index = Vector3
function Vector3.new(x, y, z)
	return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, Vector3)
end
Vector3.__add = function(a, b)
	return Vector3.new(a.X + b.X, a.Y + b.Y, a.Z + b.Z)
end
Vector3.__sub = function(a, b)
	return Vector3.new(a.X - b.X, a.Y - b.Y, a.Z - b.Z)
end
Vector3.__eq = function(a, b)
	return a.X == b.X and a.Y == b.Y and a.Z == b.Z
end
Vector3.zero = Vector3.new(0, 0, 0)

local CFrame = {}
CFrame.__index = CFrame
function CFrame.new(x, y, z)
	local position = if type(x) == "table" then x else Vector3.new(x, y, z)
	return setmetatable({ Position = position }, CFrame)
end
CFrame.__add = function(a, b)
	return CFrame.new(a.Position + b)
end

local Color3 = {}
function Color3.fromRGB(r, g, b)
	return { R = r, G = g, B = b }
end
local UDim2 = {}
function UDim2.new(...)
	return { ... }
end
UDim2.fromScale = UDim2.new

local function enumPath(path)
	return setmetatable({}, {
		__index = function(_, key)
			return enumPath(path .. "." .. key)
		end,
		__tostring = function()
			return path
		end,
	})
end
local Enum = enumPath("Enum")

-- ---------- instances ----------
local SIGNAL_NAMES = { Changed = true, Touched = true, Activated = true, FocusLost = true, Died = true,
	PlayerAdded = true, PlayerRemoving = true, OnServerEvent = true, OnClientEvent = true,
	ChildAdded = true, ChildRemoved = true, CharacterAdded = true }

local methods = {}
local meta = {}
local function new(className, name, parent)
	local self = setmetatable({ _props = { ClassName = className, Name = name or className }, _children = {},
		_attributes = {}, _signals = {}, _attributeSignals = {}, _propertySignals = {} }, meta)
	if className == "Part" or className == "SpawnLocation" then
		self._props.Position = Vector3.zero
	end
	if parent then
		self.Parent = parent
	end
	return self
end
mock.new = new

meta.__index = function(self, key)
	if methods[key] then
		return methods[key]
	end
	local props = rawget(self, "_props")
	if props[key] ~= nil then
		return props[key]
	end
	if key == "CFrame" and props.Position then
		return CFrame.new(props.Position)
	end
	if SIGNAL_NAMES[key] then
		local signals = rawget(self, "_signals")
		signals[key] = signals[key] or newSignal()
		return signals[key]
	end
	for _, child in rawget(self, "_children") do
		if child.Name == key then
			return child
		end
	end
	if key == "Parent" or key == "Character" or key == "Text" or key == "Value" then
		return nil
	end
	error(key .. " is not a valid member of " .. props.ClassName .. ' "' .. props.Name .. '"', 2)
end

meta.__newindex = function(self, key, value)
	local props = rawget(self, "_props")
	if key == "Parent" then
		if rawget(self, "_destroyed") then
			error("The Parent property of " .. props.Name .. " is locked", 2)
		end
		local old = props.Parent
		if old then
			local list = rawget(old, "_children")
			local index = table.find(list, self)
			if index then
				table.remove(list, index)
			end
		end
		props.Parent = value
		if value then
			table.insert(rawget(value, "_children"), self)
		end
		return
	end
	if key == "CFrame" then
		props.Position = value.Position
		return
	end
	if props[key] == value then
		return
	end
	props[key] = value
	local signals = rawget(self, "_signals")
	if signals.Changed then
		-- Value objects pass the new value; other instances pass the property name.
		signals.Changed:Fire(if string.sub(props.ClassName, -5) == "Value" then value else key)
	end
	local propertySignal = rawget(self, "_propertySignals")[key]
	if propertySignal then
		propertySignal:Fire()
	end
end

function methods:FindFirstChild(name)
	for _, child in rawget(self, "_children") do
		if child.Name == name then
			return child
		end
	end
	return nil
end
function methods:WaitForChild(name)
	local child = self:FindFirstChild(name)
	if not child then
		error("Infinite yield possible on " .. self.Name .. ':WaitForChild("' .. name .. '")', 2)
	end
	return child
end
function methods:FindFirstChildOfClass(className)
	for _, child in rawget(self, "_children") do
		if child.ClassName == className then
			return child
		end
	end
	return nil
end
function methods:GetChildren()
	return table.clone(rawget(self, "_children"))
end
function methods:GetDescendants()
	local list = {}
	local function walk(instance)
		for _, child in rawget(instance, "_children") do
			table.insert(list, child)
			walk(child)
		end
	end
	walk(self)
	return list
end
function methods:IsA(className)
	return self.ClassName == className
end
function methods:Destroy()
	for _, child in self:GetChildren() do
		child:Destroy()
	end
	if not rawget(self, "_destroyed") then
		self.Parent = nil
		rawset(self, "_destroyed", true)
	end
end
function methods:SetAttribute(name, value)
	local attributes = rawget(self, "_attributes")
	if attributes[name] == value then
		return
	end
	attributes[name] = value
	local signal = rawget(self, "_attributeSignals")[name]
	if signal then
		signal:Fire()
	end
end
function methods:GetAttribute(name)
	return rawget(self, "_attributes")[name]
end
function methods:GetAttributeChangedSignal(name)
	local signals = rawget(self, "_attributeSignals")
	signals[name] = signals[name] or newSignal()
	return signals[name]
end
function methods:GetPropertyChangedSignal(name)
	local signals = rawget(self, "_propertySignals")
	signals[name] = signals[name] or newSignal()
	return signals[name]
end
-- Models (characters)
function methods:GetPivot()
	return CFrame.new(self._props.Pivot or Vector3.zero)
end
function methods:PivotTo(cframe)
	self._props.Pivot = cframe.Position
	local root = self:FindFirstChild("HumanoidRootPart")
	if root then
		root.Position = cframe.Position
	end
end
-- Players service
function methods:GetPlayers()
	local list = {}
	for _, child in rawget(self, "_children") do
		if child.ClassName == "Player" then
			table.insert(list, child)
		end
	end
	return list
end
function methods:GetPlayerFromCharacter(character)
	for _, player in self:GetPlayers() do
		if player.Character == character then
			return player
		end
	end
	return nil
end
-- RemoteEvent
function methods:FireServer(...)
	self.OnServerEvent:Fire(mock.localPlayer, ...)
end
function methods:FireClient(player, ...)
	local sent = rawget(self, "_sent") or {}
	rawset(self, "_sent", sent)
	table.insert(sent, { player = player, args = { ... } })
	if player == mock.localPlayer then
		self.OnClientEvent:Fire(...)
	end
end
function methods:FireAllClients(...)
	local sent = rawget(self, "_sent") or {}
	rawset(self, "_sent", sent)
	table.insert(sent, { player = "all", args = { ... } })
	self.OnClientEvent:Fire(...)
end
-- TextService: the fake filter turns the word "rudeword" into hashes, and can be told to fail.
mock.filterCalls = 0
function methods:FilterStringAsync(text, userId)
	mock.filterCalls += 1
	if mock.filterFails then
		error("HTTP 503 (fake filter outage)")
	end
	assert(type(text) == "string" and type(userId) == "number", "FilterStringAsync(text, userId)")
	local result = {}
	function result:GetNonChatStringForBroadcastAsync()
		return (string.gsub(text, "rudeword", "########"))
	end
	return result
end

-- ---------- the fake game ----------
local game = new("DataModel", "game")
local workspace = new("Workspace", "Workspace", game)
local services = { Workspace = workspace }
for _, name in { "Players", "ReplicatedStorage", "ServerScriptService", "StarterGui", "TextService" } do
	services[name] = new(name, name, game)
end
function methods:GetService(name)
	return services[name] or error("no fake service called " .. name)
end
local Instance = { new = function(className, parent)
	return new(className, className, parent)
end }

-- ---------- helpers for scenarios ----------
local nextUserId = 100
function mock.addPlayer(name)
	nextUserId += 1
	local player = new("Player", name)
	player.DisplayName = name
	player.UserId = nextUserId
	mock.spawnCharacter(player)
	player.Parent = services.Players
	services.Players.PlayerAdded:Fire(player)
	return player
end
function mock.spawnCharacter(player)
	local character = new("Model", player.Name, workspace)
	local humanoid = new("Humanoid", "Humanoid", character)
	humanoid.Health = 100
	local root = new("Part", "HumanoidRootPart", character)
	root.AssemblyLinearVelocity = Vector3.zero
	local spawn = workspace:FindFirstChild("LobbySpawn")
	character:PivotTo(CFrame.new((spawn and spawn.Position or Vector3.zero) + Vector3.new(0, 3, 0)))
	player.Character = character
	return character
end
function mock.removePlayer(player) -- the player closes the game
	services.Players.PlayerRemoving:Fire(player)
	local character = player.Character
	player.Character = nil
	if character then
		character:Destroy()
	end
	player.Parent = nil
end
function mock.kill(player)
	local humanoid = player.Character:FindFirstChildOfClass("Humanoid")
	humanoid.Health = 0
	humanoid.Died:Fire()
end
function mock.dropBelow(player, y) -- the player falls off
	player.Character:PivotTo(CFrame.new(0, y, 0))
end
function mock.countParts(root) -- Parts only; characters and the SpawnLocation are not counted
	local count = 0
	for _, item in root:GetDescendants() do
		if item.ClassName == "Part" and item.Name ~= "HumanoidRootPart" then
			count += 1
		end
	end
	return count
end

local passed, failed = 0, 0
local function check(condition, label)
	if condition then
		passed += 1
		print("  ok    " .. label)
	else
		failed += 1
		print("  FAIL  " .. label)
	end
end
local function finish()
	print(string.format("%d passed, %d failed", passed, failed))
	if failed > 0 then
		error("TESTS FAILED", 0)
	end
end
