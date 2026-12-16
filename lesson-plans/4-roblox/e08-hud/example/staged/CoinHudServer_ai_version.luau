-- WHERE THIS GOES: ServerScriptService > CoinHudServer
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- STAGED: the version with the mistake, for "The catch". Do not ship it.
-- To use it: disable CoinHudScript (the LocalScript) and add this instead.
--
-- What is wrong with it: it writes to StarterGui.CoinHud.CoinLabel. StarterGui
-- is only the template. What each player sees is a COPY inside their own
-- PlayerGui, made when they spawn. So the label on screen never follows the
-- coins, and there is one template for everybody, not one per player.

local Players = game:GetService("Players")
local StarterGui = game:GetService("StarterGui")

Players.PlayerAdded:Connect(function(player)
	local leaderstats = player:WaitForChild("leaderstats")
	local coins = leaderstats:WaitForChild("Coins")
	local label = StarterGui.CoinHud.CoinLabel

	label.Text = "Coins: " .. coins.Value

	coins.Changed:Connect(function(newValue)
		label.Text = "Coins: " .. newValue
	end)
end)
