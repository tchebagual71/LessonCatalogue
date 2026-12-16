-- WHERE THIS GOES: ServerScriptService > CoinData   (in place of the good one)
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- STAGED: this is the version with the mistakes, for "The catch".
-- Do not ship it. Use it with start/CoinPad.luau (the pad with no loading check).
--
-- What is wrong with it:
--   1. If loading fails it shows 0 coins and carries on as if 0 were the truth.
--   2. It saves when the player leaves no matter what, so that 0 is written
--      over the real saved number.
--   3. The leaderboard appears before loading finishes, so coins earned in that
--      gap are thrown away when the loaded number arrives.
--   4. No BindToClose: when the server shuts down, the save may never finish.

local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")

local coinStore = DataStoreService:GetDataStore("CoinsV1")

-- Added by us (not by the AI) so the failure can be shown on demand.
local SIMULATE_LOAD_FAILURE = false

Players.PlayerAdded:Connect(function(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	leaderstats.Parent = player

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = 0
	coins.Parent = leaderstats

	local success, data = pcall(function()
		if SIMULATE_LOAD_FAILURE then
			error("simulated load failure (test switch is on)")
		end
		return coinStore:GetAsync("Player_" .. player.UserId)
	end)

	if success and data then
		coins.Value = data
	else
		coins.Value = 0
	end
end)

Players.PlayerRemoving:Connect(function(player)
	local success, err = pcall(function()
		coinStore:SetAsync("Player_" .. player.UserId, player.leaderstats.Coins.Value)
	end)
	if success then
		print("Saved " .. player.leaderstats.Coins.Value .. " coins for " .. player.Name)
	else
		warn("Failed to save data: " .. tostring(err))
	end
end)
