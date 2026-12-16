-- STAGED MISTAKE, the "half fix". Do not keep this in your game.
-- WHERE THIS GOES: ServerScriptService > BonusServer
-- KIND OF SCRIPT:  Script
--
-- A common second attempt: still take the amount from the client, but refuse
-- big numbers. It stops the one-million message and nothing else: there is no
-- limit on how OFTEN a client may ask, so a loop of 1,000 requests pays 5,000.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")

local MAX_AMOUNT = 5

bonusEvent.OnServerEvent:Connect(function(player, amount)
	if typeof(amount) ~= "number" or amount > MAX_AMOUNT then
		return
	end
	player.leaderstats.Coins.Value += amount
end)
