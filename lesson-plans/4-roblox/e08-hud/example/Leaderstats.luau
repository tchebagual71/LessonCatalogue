-- WHERE THIS GOES: ServerScriptService > Leaderstats
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- Minimal leaderboard so this example stands alone: a Coins number per player,
-- owned by the server. No saving. If your place already has the CoinData script
-- from S4E07, do NOT add this one: CoinData makes leaderstats itself.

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
