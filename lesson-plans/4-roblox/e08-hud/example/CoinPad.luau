-- WHERE THIS GOES: Workspace > CoinPad > CoinPadScript   (CoinPad is a Part)
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- Gives 1 coin when a player steps on the pad, at most once per second each.
-- The coin is added on the server, which is the only place it counts.
-- If your place already has the CoinPad from S4E07, keep that one instead.

local Players = game:GetService("Players")

local pad = script.Parent
local COOLDOWN = 1

local lastAward = {}

pad.Touched:Connect(function(hit)
	local character = hit.Parent
	if not character then
		return
	end

	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return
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
