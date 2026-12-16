-- WHERE THIS GOES: ServerScriptService > BonusServer
-- KIND OF SCRIPT:  Script (a normal server Script, not a LocalScript)
--
-- Listens for BonusEvent and pays the bonus. Every rule lives here, on the
-- server: how much a claim is worth and how often one player may claim.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")

local BONUS_AMOUNT = 5
local COOLDOWN_SECONDS = 3

-- lastClaim[player] = the os.clock() time of that player's last PAID claim.
-- One entry per player, so one person's clicking never blocks anyone else.
local lastClaim = {}

-- Roblox itself fills in `player`: it is whoever's device sent the message, and
-- the sender cannot fake it. Anything else the client attached is deliberately
-- not even given a name here, so it cannot be used by accident.
bonusEvent.OnServerEvent:Connect(function(player)
	local now = os.clock()
	local last = lastClaim[player]
	if last and now - last < COOLDOWN_SECONDS then
		return -- too soon; ignore the request
	end

	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if not coins then
		return
	end

	lastClaim[player] = now
	coins.Value += BONUS_AMOUNT
end)

-- Forget players who leave, so the table does not grow forever.
Players.PlayerRemoving:Connect(function(player)
	lastClaim[player] = nil
end)
