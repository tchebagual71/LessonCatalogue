-- WHERE THIS GOES: Workspace > CoinPad > CoinPadScript   (CoinPad is a Part)
-- KIND OF SCRIPT:  Script (a normal server Script)
--
-- STARTING POINT ONLY (the S4E04 kind of pad). Gives 1 coin per second while
-- you keep stepping on it. It does not know about loading yet; the finished
-- version in the folder above adds the CoinsLoaded check.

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
