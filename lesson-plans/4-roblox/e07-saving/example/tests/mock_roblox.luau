-- A small stand-in for the parts of Roblox these scripts use, so their logic can
-- be run outside Roblox Studio. It is NOT Roblox: it encodes our understanding of
-- how Players, DataStoreService, BindToClose and task behave. Passing here means
-- the logic is right under those assumptions; Studio is still the real test.

local function newWorld(storeData)
	local world = { now = 0, log = {}, errors = {}, storeData = storeData or {} }
	local queue = {}
	local seq = 0
	local dead = false

	local function record(kind, ...)
		local parts = {}
		for i = 1, select("#", ...) do
			parts[i] = tostring((select(i, ...)))
		end
		table.insert(world.log, kind .. ": " .. table.concat(parts, " "))
	end

	local function resume(co, ...)
		local ok, err = coroutine.resume(co, ...)
		if not ok then
			table.insert(world.errors, tostring(err))
			record("error", err)
		end
	end

	local function schedule(t, co, ...)
		seq += 1
		table.insert(queue, { t = t, seq = seq, co = co, args = table.pack(...) })
	end

	local task = {}
	world.waitCalls = 0
	function task.spawn(f, ...)
		local co = coroutine.create(f)
		resume(co, ...)
		return co
	end
	function task.defer(f, ...)
		local co = coroutine.create(f)
		schedule(world.now, co, ...)
		return co
	end
	function task.delay(d, f, ...)
		local co = coroutine.create(f)
		schedule(world.now + d, co, ...)
		return co
	end
	function task.wait(d)
		world.waitCalls += 1
		d = d or 0
		if d < 1 / 60 then
			d = 1 / 60 -- one frame
		end
		local started = world.now
		schedule(world.now + d, coroutine.running())
		coroutine.yield()
		return world.now - started
	end
	world.task = task

	-- Run everything that is due up to time t (seconds of pretend time).
	function world.runUntil(t)
		while not dead do
			local best
			for i, item in queue do
				if item.t <= t and (not best or item.t < queue[best].t or (item.t == queue[best].t and item.seq < queue[best].seq)) then
					best = i
				end
			end
			if not best then
				break
			end
			local item = table.remove(queue, best)
			world.now = item.t
			resume(item.co, table.unpack(item.args, 1, item.args.n))
		end
		if world.now < t then
			world.now = t
		end
	end
	function world.advance(seconds)
		world.runUntil(world.now + seconds)
	end

	-- Signals ------------------------------------------------------------
	local function Signal()
		local s = { handlers = {} }
		function s:Connect(f)
			table.insert(self.handlers, f)
			local handlers = self.handlers
			return {
				Disconnect = function()
					local i = table.find(handlers, f)
					if i then
						table.remove(handlers, i)
					end
				end,
			}
		end
		function s:Fire(...)
			for _, f in table.clone(self.handlers) do
				task.spawn(f, ...)
			end
		end
		return s
	end

	-- Instances ----------------------------------------------------------
	local methods = {}
	local meta = {}

	local function newInstance(className, props)
		local self = setmetatable({ _props = { ClassName = className, Name = className }, _children = {}, _attrs = {}, _signals = {} }, meta)
		self._props.Changed = Signal()
		if props then
			for k, v in props do
				self[k] = v
			end
		end
		return self
	end

	meta.__index = function(self, key)
		if methods[key] then
			return methods[key]
		end
		local props = rawget(self, "_props")
		if props[key] ~= nil then
			return props[key]
		end
		if key == "Parent" then
			return nil
		end
		for _, child in rawget(self, "_children") do
			if child.Name == key then
				return child
			end
		end
		error(tostring(key) .. " is not a valid member of " .. props.ClassName .. ' "' .. tostring(props.Name) .. '"', 2)
	end

	meta.__newindex = function(self, key, value)
		local props = rawget(self, "_props")
		if key == "Parent" then
			local old = props.Parent
			if old then
				local i = table.find(rawget(old, "_children"), self)
				if i then
					table.remove(rawget(old, "_children"), i)
				end
			end
			props.Parent = value
			if value then
				table.insert(rawget(value, "_children"), self)
			end
			return
		end
		if props[key] == value then
			return
		end
		props[key] = value
		local sig = rawget(self, "_signals")[key]
		if sig then
			sig:Fire()
		end
		if key == "Value" then
			props.Changed:Fire(value) -- value objects pass the new value
		else
			props.Changed:Fire(key)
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
		while true do
			local child = self:FindFirstChild(name)
			if child then
				return child
			end
			task.wait()
		end
	end
	function methods:GetChildren()
		return table.clone(rawget(self, "_children"))
	end
	function methods:SetAttribute(name, value)
		rawget(self, "_attrs")[name] = value
	end
	function methods:GetAttribute(name)
		return rawget(self, "_attrs")[name]
	end
	function methods:GetPropertyChangedSignal(name)
		local signals = rawget(self, "_signals")
		if not signals[name] then
			signals[name] = Signal()
		end
		return signals[name]
	end
	function methods:IsA(className)
		return rawget(self, "_props").ClassName == className
	end
	function methods:Destroy()
		self.Parent = nil
	end

	world.newInstance = newInstance
	world.Instance = {
		new = function(className)
			local inst = newInstance(className)
			if className == "IntValue" then
				rawget(inst, "_props").Value = 0
			elseif className == "UIScale" then
				rawget(inst, "_props").Scale = 1
			end
			return inst
		end,
	}

	-- Services -----------------------------------------------------------
	local Players = newInstance("Players", { Name = "Players" })
	rawget(Players, "_props").PlayerAdded = Signal()
	rawget(Players, "_props").PlayerRemoving = Signal()
	local characters = {}
	rawset(Players, "GetPlayers", function(self)
		return self:GetChildren()
	end)
	rawset(Players, "GetPlayerFromCharacter", function(_, character)
		return characters[character]
	end)
	world.Players = Players

	-- Data store: every call takes `latency` seconds and can be made to fail.
	local store = { latency = 0.2, failGets = 0, failSets = 0, getCalls = 0, setCalls = 0 }
	world.store = store
	local dataStore = {}
	function dataStore:GetAsync(key)
		store.getCalls += 1
		task.wait(store.latency)
		if store.failGets > 0 then
			store.failGets -= 1
			error("502: API Services rejected request (mock failure)")
		end
		return world.storeData[key]
	end
	function dataStore:SetAsync(key, value)
		store.setCalls += 1
		task.wait(store.latency)
		if store.failSets > 0 then
			store.failSets -= 1
			error("502: API Services rejected request (mock failure)")
		end
		world.storeData[key] = value
	end
	local DataStoreService = {
		GetDataStore = function(_, _name)
			return dataStore
		end,
	}

	-- Tweens: record what was asked for; Play jumps straight to the goal.
	world.tweenPlays = 0
	local TweenService = {
		Create = function(_, instance, _info, goal)
			local tween = {}
			function tween:Play()
				world.tweenPlays += 1
				for k, v in goal do
					instance[k] = v
				end
			end
			function tween:Cancel() end
			return tween
		end,
	}
	world.TweenInfo = {
		new = function(...)
			return { ... }
		end,
	}
	world.Enum = setmetatable({}, {
		__index = function(_, enumName)
			return setmetatable({}, {
				__index = function(_, item)
					return enumName .. "." .. item
				end,
			})
		end,
	})

	local StarterGui = newInstance("StarterGui", { Name = "StarterGui" })
	world.StarterGui = StarterGui
	local Workspace = newInstance("Workspace", { Name = "Workspace" })
	world.Workspace = Workspace

	local services = {
		Players = Players,
		DataStoreService = DataStoreService,
		TweenService = TweenService,
		StarterGui = StarterGui,
		Workspace = Workspace,
	}

	local closeCallbacks = {}
	local game = {}
	function game:GetService(name)
		local service = services[name]
		if not service then
			error("mock has no service " .. tostring(name))
		end
		return service
	end
	function game:BindToClose(f)
		table.insert(closeCallbacks, f)
	end
	world.game = game

	world.os = {
		clock = function()
			return world.now
		end,
	}
	world.print = function(...)
		record("print", ...)
	end
	world.warn = function(...)
		record("warn", ...)
	end

	-- Helpers for scenarios ------------------------------------------------
	function world.addPlayer(name, userId)
		local player = newInstance("Player", { Name = name })
		rawget(player, "_props").UserId = userId
		local character = newInstance("Model", { Name = name })
		character.Parent = Workspace
		rawget(player, "_props").Character = character
		characters[character] = player
		local foot = newInstance("Part", { Name = "LeftFoot" })
		foot.Parent = character
		rawget(player, "_props")._foot = foot
		local playerGui = newInstance("PlayerGui", { Name = "PlayerGui" })
		playerGui.Parent = player
		player.Parent = Players
		Players.PlayerAdded:Fire(player)
		return player
	end

	function world.removePlayer(player)
		Players.PlayerRemoving:Fire(player)
		player.Parent = nil
	end

	function world.newPad()
		local pad = newInstance("Part", { Name = "CoinPad" })
		rawget(pad, "_props").Touched = Signal()
		pad.Parent = Workspace
		return pad
	end

	function world.touch(pad, player)
		pad.Touched:Fire(rawget(player, "_props")._foot)
	end

	function world.coinsOf(player)
		local ls = player:FindFirstChild("leaderstats")
		local coins = ls and ls:FindFirstChild("Coins")
		return coins and coins.Value
	end

	-- Our model of a server shutdown: BindToClose functions start, players are
	-- removed, and the server stays alive only until every BindToClose function
	-- has returned (30 second limit). Then everything still waiting is dropped.
	function world.shutdown()
		local pending = #closeCallbacks
		for _, f in closeCallbacks do
			task.spawn(function()
				f()
				pending -= 1
			end)
		end
		for _, player in Players:GetPlayers() do
			world.removePlayer(player)
		end
		local deadline = world.now + 30
		while pending > 0 and world.now < deadline do
			world.advance(1 / 60)
		end
		dead = true
		queue = {}
	end

	function world.logHas(text)
		for _, line in world.log do
			if string.find(line, text, 1, true) then
				return true
			end
		end
		return false
	end

	-- Run a script body (wrapped by run_mock_tests.py) as Roblox would start it.
	function world.runScript(body, scriptParent)
		local scriptInstance = newInstance("Script", { Name = "Script" })
		if scriptParent then
			scriptInstance.Parent = scriptParent
		end
		task.spawn(body, game, scriptInstance, task, world.os, world.warn, world.print, world.Instance, world.Enum, world.TweenInfo)
	end

	return world
end

-- Tiny test helper ---------------------------------------------------------
local passed, failed = 0, 0
local function check(name, condition, detail)
	if condition then
		passed += 1
		print("PASS  " .. name)
	else
		failed += 1
		print("FAIL  " .. name .. (if detail then "  (" .. tostring(detail) .. ")" else ""))
	end
end
local function summary()
	print(string.format("%d passed, %d failed", passed, failed))
	if failed > 0 then
		error("TESTS FAILED", 0)
	end
end
