-- WHERE THIS GOES: ServerScriptService > Leaderboard
-- KIND OF SCRIPT:  Script (a normal server Script, not a LocalScript)
--
-- Gives every player a "Coins" number that Roblox shows in the player list
-- at the top right of the screen.

local Players = game:GetService("Players")

local function onPlayerAdded(player)
	-- Roblox looks for a folder with exactly this name, all lowercase.
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"

	-- An IntValue holds one whole number. Its Name is the column title.
	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = 0
	coins.Parent = leaderstats

	-- Parent the folder last, so it arrives on the player complete.
	leaderstats.Parent = player
end

Players.PlayerAdded:Connect(onPlayerAdded)

-- Anyone who joined before this script started running missed the event,
-- so set them up now.
for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end
