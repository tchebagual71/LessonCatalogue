-- STAGED MISTAKE for "The catch". Do not keep this in your game.
-- WHERE THIS GOES: ServerScriptService > CoinService (in place of the real one)
-- KIND OF SCRIPT:  Script
--
-- It looks reasonable and one coin works perfectly. The mistake: ONE `ready`
-- flag is shared by every coin. While any coin is waiting to come back, no
-- other coin can be collected.

local Players = game:GetService("Players")

local coinsFolder = workspace:WaitForChild("Coins")

local RESPAWN_SECONDS = 3

local COIN_VALUES = {
	Coin = 1,
	GoldCoin = 5,
}

local ready = true -- <-- one flag for all the coins

local function onCoinTouched(coin, hit)
	if not ready then
		return
	end

	local character = hit.Parent
	if not character then
		return
	end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return
	end

	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	if not coins then
		return
	end

	ready = false
	coins.Value += COIN_VALUES[coin.Name]

	coin.Transparency = 1
	task.wait(RESPAWN_SECONDS)
	coin.Transparency = 0
	ready = true
end

for _, coin in coinsFolder:GetChildren() do
	if coin:IsA("BasePart") and COIN_VALUES[coin.Name] then
		coin.Touched:Connect(function(hit)
			onCoinTouched(coin, hit)
		end)
	end
end
