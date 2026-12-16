-- WHERE THIS GOES: ServerScriptService > Leaderstats
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- STARTING POINT ONLY (what you had at the end of S4E04). No saving.
-- When you add CoinData, delete this script: CoinData makes leaderstats itself.

local Players = game:GetService("Players")

local function onPlayerAdded(player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = 0
	coins.Parent = leaderstats

	leaderstats.Parent = player
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
