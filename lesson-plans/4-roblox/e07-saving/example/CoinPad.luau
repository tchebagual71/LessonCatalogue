-- WHERE THIS GOES: Workspace > CoinPad > CoinPadScript   (CoinPad is a Part)
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- Gives 1 coin when a player steps on the pad, at most once per second each.
-- It gives nothing until CoinData says that player's coins have loaded.

local Players = game:GetService("Players")

local pad = script.Parent
local COOLDOWN = 1 -- seconds between coins, per player

local lastAward = {}

pad.Touched:Connect(function(hit)
	local character = hit.Parent
	if not character then
		return
	end

	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return -- something that is not a player touched the pad
	end

	if player:GetAttribute("CoinsLoaded") ~= true then
		return -- still loading, or loading failed: do not hand out coins we cannot keep
	end

	local now = os.clock()
	local last = lastAward[player]
	if last and now - last < COOLDOWN then
		return
	end
	lastAward[player] = now

	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if coins then
		coins.Value += 1
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastAward[player] = nil
end)
