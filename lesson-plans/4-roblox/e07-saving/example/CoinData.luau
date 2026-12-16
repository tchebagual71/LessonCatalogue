-- WHERE THIS GOES: ServerScriptService > CoinData
-- KIND OF SCRIPT:  Script (a normal server Script, not a LocalScript or ModuleScript)
--
-- Loads each player's coins when they join and saves them when they leave.
-- It also makes the leaderstats folder, so delete the old Leaderstats script.

local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")

local STORE_NAME = "CoinsV1"
local ATTEMPTS = 3

-- Test switch. Set to true to pretend the data store is down when loading.
-- Always set it back to false before you publish.
local SIMULATE_LOAD_FAILURE = false

local coinStore = DataStoreService:GetDataStore(STORE_NAME)

-- One entry per player in this server: { coins = the IntValue, loaded = true/false }
local sessions = {}
local savesInProgress = 0

local function keyFor(player)
	-- UserId never changes. Names can.
	return "Player_" .. player.UserId
end

-- Returns true and a number when we know what is saved (0 for a new player).
-- Returns false when we do not know. "Do not know" is not the same as zero.
local function loadCoins(player)
	for attempt = 1, ATTEMPTS do
		local ok, result = pcall(function()
			if SIMULATE_LOAD_FAILURE then
				error("simulated load failure (test switch is on)")
			end
			return coinStore:GetAsync(keyFor(player))
		end)

		if ok then
			if result == nil then
				return true, 0 -- nothing saved yet: a new player
			elseif typeof(result) == "number" then
				return true, result
			end
			warn("Saved data for " .. player.Name .. " is not a number. Leaving it alone.")
			return false
		end

		warn("Load attempt " .. attempt .. " failed for " .. player.Name .. ": " .. tostring(result))
		if attempt < ATTEMPTS then
			task.wait(attempt) -- wait 1 second, then 2, before trying again
		end
	end
	return false
end

local function onPlayerAdded(player)
	local ok, saved = loadCoins(player)

	if player.Parent ~= Players then
		return -- they left while we were loading; nothing to set up, nothing to save
	end

	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = if ok then saved else 0
	coins.Parent = leaderstats

	sessions[player] = { coins = coins, loaded = ok }

	-- Other scripts (CoinPad) read this before they give out coins.
	player:SetAttribute("CoinsLoaded", ok)

	-- Parent last, so nobody sees the leaderboard before the loaded number is in it.
	leaderstats.Parent = player

	if ok then
		print("Loaded " .. coins.Value .. " coins for " .. player.Name)
	else
		warn("Could not load coins for " .. player.Name .. ". Nothing will be saved for them in this server.")
	end
end

local function saveCoins(player)
	local session = sessions[player]
	if not session then
		return -- still loading, or already saved
	end
	sessions[player] = nil -- take it now, so PlayerRemoving and BindToClose cannot both save

	if not session.loaded then
		warn("Not saving for " .. player.Name .. ": their coins never loaded.")
		return
	end

	local amount = session.coins.Value
	savesInProgress += 1

	local saved = false
	for attempt = 1, ATTEMPTS do
		local ok, err = pcall(function()
			coinStore:SetAsync(keyFor(player), amount)
		end)
		if ok then
			saved = true
			break
		end
		warn("Save attempt " .. attempt .. " failed for " .. player.Name .. ": " .. tostring(err))
		if attempt < ATTEMPTS then
			task.wait(attempt)
		end
	end

	savesInProgress -= 1

	if saved then
		print("Saved " .. amount .. " coins for " .. player.Name)
	else
		warn("Gave up saving for " .. player.Name .. ". Their last saved amount is unchanged.")
	end
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(saveCoins)

-- Catch-up: anyone who joined before this script started.
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end

-- Runs when the server is shutting down (and when you press Stop in Studio).
-- The server stays alive until this function returns, up to a time limit.
game:BindToClose(function()
	for _, player in Players:GetPlayers() do
		task.spawn(saveCoins, player)
	end
	while savesInProgress > 0 do
		task.wait()
	end
end)
