-- WHERE THIS GOES: ServerScriptService > CoinService
-- KIND OF SCRIPT:  Script (a normal server Script, not a LocalScript)
--
-- One script runs every coin in the Workspace > Coins folder.
-- A coin is any Part in that folder named "Coin" or "GoldCoin".
-- Touch one: you get its value, it disappears, and it comes back later.

local Players = game:GetService("Players")

local coinsFolder = workspace:WaitForChild("Coins")

local RESPAWN_SECONDS = 3

-- A table used as a lookup: the coin's name is the key, its worth is the value.
local COIN_VALUES = {
	Coin = 1,
	GoldCoin = 5,
}

-- A second lookup, built while the game runs: one entry PER COIN.
-- available[thatCoin] is true while that coin can be picked up.
local available = {}

local function getCoinsValue(player)
	local leaderstats = player:FindFirstChild("leaderstats")
	return leaderstats and leaderstats:FindFirstChild("Coins")
end

local function onCoinTouched(coin, hit)
	-- Already taken and waiting to come back? Ignore the touch.
	if not available[coin] then
		return
	end

	-- hit is the single part that touched the coin, for example a foot.
	-- Its Parent is the character model, if a character did the touching.
	local character = hit.Parent
	if not character then
		return
	end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return -- something that is not a player touched the coin
	end

	local coins = getCoinsValue(player)
	if not coins then
		return -- the Leaderboard script has not set this player up yet
	end

	-- Close the gate BEFORE anything that takes time. One walk through a coin
	-- fires Touched several times (feet, legs...), and only the first may count.
	available[coin] = false

	coins.Value += COIN_VALUES[coin.Name]

	coin.Transparency = 1 -- hide it
	task.wait(RESPAWN_SECONDS)
	coin.Transparency = 0 -- bring it back
	available[coin] = true
end

local function setUpCoin(coin)
	if not coin:IsA("BasePart") then
		return -- a stray folder or script in the Coins folder; skip it
	end
	if COIN_VALUES[coin.Name] == nil then
		warn("Coins folder: no value listed for a part named " .. coin.Name)
		return
	end

	available[coin] = true
	coin.Touched:Connect(function(hit)
		onCoinTouched(coin, hit)
	end)
end

-- GetChildren gives a list (a table) of everything in the folder.
for _, coin in coinsFolder:GetChildren() do
	setUpCoin(coin)
end
