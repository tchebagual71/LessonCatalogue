-- mock_roblox.luau
-- A small stand-in for the parts of the Roblox API that this episode's scripts use,
-- so their logic can be run outside Roblox Studio with the plain `luau` program.
--
-- THIS IS NOT ROBLOX. It is a hand-written model: no physics, no rendering, no real
-- characters. It can show that a script's logic does what the plan says (which lines
-- print, which properties change, how many times a touch handler runs). It cannot
-- show that Studio behaves the way this model assumes. Studio is the real test.
--
-- What it models:
--   * Instances with a class, a name, a parent, children and a fixed list of properties.
--     Reading or writing a name that is neither a property nor a child raises
--     `X is not a valid member of Class "Name"`, like Roblox does.
--   * Events (Touched, PlayerAdded) with :Connect. Every fired handler runs in its own
--     thread, like Roblox does.
--   * task.wait / task.spawn / task.delay on a virtual clock that tests move forward
--     with Mock.advance(seconds).
--   * Debris:AddItem, Instance.new, Color3.fromRGB, Vector3.new, Enum.<anything>.

local realPrint = print

local Mock = {}
Mock.output = {} -- every print() line and every script error, in order
Mock.errors = {} -- just the errors

----------------------------------------------------------------------------------------
-- Virtual clock and scheduler
----------------------------------------------------------------------------------------
local now = 0
local queue = {}
local sequence = 0

local function resume(thread, ...)
	local ok, message = coroutine.resume(thread, ...)
	if not ok then
		table.insert(Mock.errors, tostring(message))
		table.insert(Mock.output, "ERROR: " .. tostring(message))
	end
end

local function schedule(delaySeconds, thread, ...)
	sequence += 1
	table.insert(queue, { time = now + delaySeconds, order = sequence, thread = thread, args = { ... } })
end

task = {}

function task.wait(seconds)
	local duration = math.max(seconds or 0, 1 / 60) -- at least one frame
	local started = now
	schedule(duration, coroutine.running())
	coroutine.yield()
	return now - started
end

function task.spawn(callback, ...)
	local thread = coroutine.create(callback)
	resume(thread, ...)
	return thread
end

function task.delay(seconds, callback, ...)
	local thread = coroutine.create(callback)
	schedule(math.max(seconds or 0, 1 / 60), thread, ...)
	return thread
end

-- Move the clock forward, running everything that becomes due, in time order.
function Mock.advance(seconds)
	local target = now + seconds
	while true do
		local bestIndex = nil
		for index, entry in queue do
			if entry.time <= target + 1e-9 then
				local best = bestIndex and queue[bestIndex]
				if not best or entry.time < best.time or (entry.time == best.time and entry.order < best.order) then
					bestIndex = index
				end
			end
		end
		if not bestIndex then
			break
		end
		local entry = table.remove(queue, bestIndex)
		now = math.max(now, entry.time)
		resume(entry.thread, table.unpack(entry.args))
	end
	now = target
end

function Mock.now()
	return now
end

print = function(...)
	local pieces = {}
	for index = 1, select("#", ...) do
		pieces[index] = tostring((select(index, ...)))
	end
	table.insert(Mock.output, table.concat(pieces, " "))
end

----------------------------------------------------------------------------------------
-- Value types
----------------------------------------------------------------------------------------
local Vector3Meta = {}
Vector3Meta.__index = Vector3Meta
Vector3Meta.__add = function(a, b)
	return Vector3.new(a.X + b.X, a.Y + b.Y, a.Z + b.Z)
end
Vector3Meta.__sub = function(a, b)
	return Vector3.new(a.X - b.X, a.Y - b.Y, a.Z - b.Z)
end
Vector3Meta.__mul = function(a, b)
	if type(a) == "number" then
		return Vector3.new(a * b.X, a * b.Y, a * b.Z)
	elseif type(b) == "number" then
		return Vector3.new(a.X * b, a.Y * b, a.Z * b)
	end
	return Vector3.new(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
Vector3Meta.__eq = function(a, b)
	return a.X == b.X and a.Y == b.Y and a.Z == b.Z
end
Vector3Meta.__tostring = function(v)
	return v.X .. ", " .. v.Y .. ", " .. v.Z
end

Vector3 = {}
function Vector3.new(x, y, z)
	return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0, __type = "Vector3" }, Vector3Meta)
end

local Color3Meta = {}
Color3Meta.__index = Color3Meta
Color3Meta.__eq = function(a, b)
	return a.r255 == b.r255 and a.g255 == b.g255 and a.b255 == b.b255
end
Color3Meta.__tostring = function(c)
	return "rgb(" .. c.r255 .. ", " .. c.g255 .. ", " .. c.b255 .. ")"
end

Color3 = {}
function Color3.fromRGB(r, g, b)
	r, g, b = r or 0, g or 0, b or 0
	return setmetatable(
		{ R = r / 255, G = g / 255, B = b / 255, r255 = r, g255 = g, b255 = b, __type = "Color3" },
		Color3Meta
	)
end

-- Enum.Material.Neon and friends become plain strings such as "Enum.Material.Neon".
Enum = setmetatable({}, {
	__index = function(_, enumName)
		return setmetatable({}, {
			__index = function(_, itemName)
				return "Enum." .. enumName .. "." .. itemName
			end,
		})
	end,
})

local function typeName(value)
	if type(value) == "table" and rawget(value, "__type") then
		return rawget(value, "__type")
	end
	return type(value)
end

----------------------------------------------------------------------------------------
-- Events
----------------------------------------------------------------------------------------
local function newSignal()
	local signal = { handlers = {} }
	function signal:Connect(callback)
		if type(callback) ~= "function" then
			error("Attempt to connect failed: Passed value is not a function", 2)
		end
		local connection = { Connected = true }
		table.insert(self.handlers, { callback = callback, connection = connection })
		function connection:Disconnect()
			self.Connected = false
		end
		return connection
	end
	function signal:Fire(...)
		-- Copy first: a handler may connect or disconnect while we are firing.
		local snapshot = table.clone(self.handlers)
		for _, handler in snapshot do
			if handler.connection.Connected then
				task.spawn(handler.callback, ...)
			end
		end
	end
	function signal:DisconnectAll()
		for _, handler in self.handlers do
			handler.connection.Connected = false
		end
		self.handlers = {}
	end
	return signal
end

----------------------------------------------------------------------------------------
-- Instances
----------------------------------------------------------------------------------------
local PART_PROPERTIES = {
	Anchored = false,
	CanCollide = true,
	CanTouch = true,
	Transparency = 0,
	Color = "COLOR",
	Material = "Enum.Material.Plastic",
	Size = "SIZE",
	Position = "POSITION",
	Shape = "Enum.PartType.Block",
}

local function withExtra(base, extra)
	local result = table.clone(base)
	for key, value in extra do
		result[key] = value
	end
	return result
end

-- class name -> { properties = {name = default}, events = {names}, creatable = bool }
local CLASSES = {
	Part = { properties = PART_PROPERTIES, events = { "Touched" }, creatable = true },
	SpawnLocation = {
		properties = withExtra(PART_PROPERTIES, { Neutral = true, Duration = 10, Enabled = true, Anchored = true }),
		events = { "Touched" },
		creatable = true,
	},
	Folder = { properties = {}, events = {}, creatable = true },
	Model = { properties = {}, events = {}, creatable = true },
	Accessory = { properties = {}, events = {}, creatable = true },
	Script = { properties = {}, events = {}, creatable = true },
	LocalScript = { properties = {}, events = {}, creatable = true },
	Humanoid = { properties = { Health = 100, MaxHealth = 100, WalkSpeed = 16 }, events = {}, creatable = true },
	Player = { properties = { RespawnLocation = "NIL", Character = "NIL" }, events = {}, creatable = false },
	Workspace = { properties = {}, events = {}, creatable = false },
	ServerScriptService = { properties = {}, events = {}, creatable = false },
	Players = { properties = {}, events = { "PlayerAdded" }, creatable = false },
	Debris = { properties = {}, events = {}, creatable = false },
	DataModel = { properties = {}, events = {}, creatable = false },
}

local state = setmetatable({}, { __mode = "k" }) -- instance -> private data
local InstanceMeta = {}
local methods = {}

local function describe(instance)
	local data = state[instance]
	return data.class .. ' "' .. data.name .. '"'
end

local function findChild(instance, name)
	for _, child in state[instance].children do
		if state[child].name == name then
			return child
		end
	end
	return nil
end

local function setParent(instance, newParent)
	local data = state[instance]
	if data.destroyed and newParent ~= nil then
		error("The Parent property of " .. data.name .. " is locked", 3)
	end
	if data.parent then
		local siblings = state[data.parent].children
		local index = table.find(siblings, instance)
		if index then
			table.remove(siblings, index)
		end
	end
	data.parent = newParent
	if newParent then
		table.insert(state[newParent].children, instance)
	end
end

local function create(className, name)
	local class = CLASSES[className]
	local instance = setmetatable({}, InstanceMeta)
	local data = {
		class = className,
		name = name or className,
		parent = nil,
		children = {},
		properties = {},
		events = {},
		destroyed = false,
	}
	for key, default in class.properties do
		if default == "COLOR" then
			data.properties[key] = Color3.fromRGB(163, 162, 165)
		elseif default == "SIZE" then
			data.properties[key] = Vector3.new(4, 1, 2)
		elseif default == "POSITION" then
			data.properties[key] = Vector3.new(0, 0, 0)
		elseif default == "NIL" then
			data.properties[key] = nil
		else
			data.properties[key] = default
		end
	end
	for _, eventName in class.events do
		data.events[eventName] = newSignal()
	end
	state[instance] = data
	return instance
end

InstanceMeta.__index = function(instance, key)
	local data = state[instance]
	local class = CLASSES[data.class]
	if key == "Name" then
		return data.name
	elseif key == "Parent" then
		return data.parent
	elseif key == "ClassName" then
		return data.class
	end
	local method = methods[key]
	if method and (not method.class or method.class == data.class) then
		return method.call
	end
	if class.properties[key] ~= nil then
		return data.properties[key]
	end
	if data.events[key] then
		return data.events[key]
	end
	local child = findChild(instance, key)
	if child then
		return child
	end
	error(tostring(key) .. " is not a valid member of " .. describe(instance), 2)
end

InstanceMeta.__newindex = function(instance, key, value)
	local data = state[instance]
	local class = CLASSES[data.class]
	if key == "Name" then
		data.name = value
		return
	elseif key == "Parent" then
		setParent(instance, value)
		return
	end
	if class.properties[key] == nil then
		error(tostring(key) .. " is not a valid member of " .. describe(instance), 2)
	end
	if key == "Color" and typeName(value) ~= "Color3" then
		error("Unable to assign property Color. Color3 expected, got " .. typeName(value), 2)
	elseif (key == "Size" or key == "Position") and typeName(value) ~= "Vector3" then
		error("Unable to assign property " .. key .. ". Vector3 expected, got " .. typeName(value), 2)
	elseif key == "RespawnLocation" then
		local isSpawn = value == nil or (state[value] ~= nil and state[value].class == "SpawnLocation")
		if not isSpawn then
			error("Unable to assign property RespawnLocation. SpawnLocation expected, got " .. typeName(value), 2)
		end
	elseif key == "Health" then
		value = math.clamp(value, 0, data.properties.MaxHealth)
	end
	data.properties[key] = value
end

InstanceMeta.__tostring = function(instance)
	return state[instance].name
end

local function method(name, class, call)
	methods[name] = { class = class, call = call }
end

method("FindFirstChild", nil, function(self, name)
	return findChild(self, name)
end)

method("FindFirstChildOfClass", nil, function(self, className)
	for _, child in state[self].children do
		if state[child].class == className then
			return child
		end
	end
	return nil
end)

method("GetChildren", nil, function(self)
	return table.clone(state[self].children)
end)

method("IsA", nil, function(self, className)
	local class = state[self].class
	return class == className or (className == "BasePart" and (class == "Part" or class == "SpawnLocation"))
end)

method("Destroy", nil, function(self)
	local data = state[self]
	for _, child in table.clone(data.children) do
		child:Destroy()
	end
	setParent(self, nil)
	data.destroyed = true
	for _, signal in data.events do
		signal:DisconnectAll()
	end
end)

method("GetService", "DataModel", function(self, serviceName)
	local service = findChild(self, serviceName)
	if not service then
		error("'" .. tostring(serviceName) .. "' is not a valid Service name", 2)
	end
	return service
end)

method("GetPlayers", "Players", function(self)
	return table.clone(state[self].children)
end)

method("GetPlayerFromCharacter", "Players", function(self, character)
	if character == nil then
		error("Argument 1 missing or nil", 2)
	end
	for _, player in state[self].children do
		if state[player].properties.Character == character then
			return player
		end
	end
	return nil
end)

method("AddItem", "Debris", function(_, item, lifetime)
	task.delay(lifetime or 10, function()
		if not state[item].destroyed then
			item:Destroy()
		end
	end)
end)

Instance = {}
function Instance.new(className, parent)
	local class = CLASSES[className]
	if not class or not class.creatable then
		error('Unable to create an Instance of type "' .. tostring(className) .. '"', 2)
	end
	local instance = create(className)
	if parent then
		instance.Parent = parent
	end
	return instance
end

----------------------------------------------------------------------------------------
-- World set-up helpers for tests
----------------------------------------------------------------------------------------
function Mock.reset()
	now = 0
	queue = {}
	Mock.output = {}
	Mock.errors = {}

	game = create("DataModel", "Game")
	workspace = create("Workspace", "Workspace")
	workspace.Parent = game
	for _, serviceName in { "ServerScriptService", "Players", "Debris" } do
		create(serviceName, serviceName).Parent = game
	end
	local baseplate = Mock.part("Baseplate", workspace, { Anchored = true })
	return baseplate
end

-- Make an instance the way you would in the Explorer.
function Mock.make(className, name, parent, properties)
	local instance = create(className, name)
	for key, value in properties or {} do
		instance[key] = value
	end
	instance.Parent = parent
	return instance
end

function Mock.part(name, parent, properties)
	return Mock.make("Part", name, parent, properties)
end

-- A player with an R15-style character. Fires Players.PlayerAdded.
local BODY_PARTS = { "HumanoidRootPart", "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg", "Head" }

function Mock.addPlayer(name)
	local players = game:GetService("Players")
	local character = Mock.make("Model", name, workspace)
	Mock.make("Humanoid", "Humanoid", character)
	for _, partName in BODY_PARTS do
		Mock.part(partName, character)
	end
	local hat = Mock.make("Accessory", "Hat", character)
	Mock.part("Handle", hat)

	local player = create("Player", name)
	state[player].properties.Character = character
	player.Parent = players
	players.PlayerAdded:Fire(player)
	return player, character
end

-- One part touches another: both parts' Touched events fire, as in Roblox.
function Mock.touch(partA, partB)
	if partA.CanTouch and partB.CanTouch then
		partA.Touched:Fire(partB)
		partB.Touched:Fire(partA)
	end
end

-- A character stepping on a part: several body parts touch it in the same instant.
-- (In Studio the exact number and names vary. The point is that it is more than one.)
function Mock.stepOn(part, character)
	for _, partName in { "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg" } do
		Mock.touch(character[partName], part)
	end
end

-- Run one of the example scripts as if it sat inside `parent` in the Explorer.
-- kind is "Script" (default) or "LocalScript". A LocalScript under ServerScriptService
-- or Workspace does not run at all, which is what Roblox does.
function Mock.runScript(source, name, parent, kind)
	kind = kind or "Script"
	local scriptInstance = Mock.make(kind, name, parent)
	if kind == "LocalScript" then
		return scriptInstance
	end
	task.spawn(source, scriptInstance)
	return scriptInstance
end

function Mock.count(text)
	local total = 0
	for _, line in Mock.output do
		if line == text then
			total += 1
		end
	end
	return total
end

function Mock.sawError(fragment)
	for _, message in Mock.errors do
		if string.find(message, fragment, 1, true) then
			return true
		end
	end
	return false
end

----------------------------------------------------------------------------------------
-- Tiny test reporter
----------------------------------------------------------------------------------------
local passed, failed = 0, 0

function Mock.check(label, condition)
	if condition then
		passed += 1
		realPrint("  ok    " .. label)
	else
		failed += 1
		realPrint("  FAIL  " .. label)
		for _, line in Mock.output do
			realPrint("        output: " .. line)
		end
	end
end

function Mock.section(title)
	realPrint(title)
end

function Mock.finish()
	realPrint(string.format("%d passed, %d failed", passed, failed))
	if failed > 0 then
		error("some checks failed")
	end
end
