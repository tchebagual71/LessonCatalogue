-- STAGED MISTAKE, server half. Do not keep this in your game.
-- WHERE THIS GOES: ServerScriptService > BonusServer
-- KIND OF SCRIPT:  Script
--
-- The mistake: the server adds whatever number the message contains.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")

bonusEvent.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount -- <-- believes the client
end)
