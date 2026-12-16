-- STAGED MISTAKE for "The catch". Do not keep this in your game.
-- WHERE THIS GOES: ServerScriptService > ShopService (in place of the real one)
-- KIND OF SCRIPT:  Script
--
-- The price and the balance check are on the server, so it looks right, and the
-- first purchase works. The mistake: the server keeps no record of the purchase.
-- It changes the CURRENT character and forgets. Respawn and the boost is gone;
-- buy again and you are charged again.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local shopFolder = workspace:WaitForChild("Shop")
local shopMessage = ReplicatedStorage:WaitForChild("ShopMessage")

local PRICE = 10
local BOOST_SPEED = 28

local stand = shopFolder:WaitForChild("SpeedBoost")
local prompt = stand:WaitForChild("BuyPrompt")

prompt.ActionText = "Buy"
prompt.ObjectText = "Speed Boost (" .. PRICE .. " coins)"
prompt.HoldDuration = 0.5
prompt.RequiresLineOfSight = false

prompt.Triggered:Connect(function(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not coins or not humanoid then
		return
	end

	if coins.Value < PRICE then
		shopMessage:FireClient(player, "Speed Boost costs " .. PRICE .. " coins.")
		return
	end

	coins.Value -= PRICE
	humanoid.WalkSpeed = BOOST_SPEED -- <-- only this character, and nothing remembers
	shopMessage:FireClient(player, "Bought Speed Boost for " .. PRICE .. " coins.")
end)
