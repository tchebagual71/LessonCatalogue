-- Checks for the reference Leaderboard + CoinService.
local folder = mock.make("Folder", "Coins", workspace)
local coinA = mock.make("Part", "Coin", folder)
local coinB = mock.make("Part", "Coin", folder)
local gold = mock.make("Part", "GoldCoin", folder)
mock.make("Folder", "Notes", folder) -- not a part: must be skipped
mock.make("Part", "Rock", folder) -- a part with no listed value: must warn, not crash

-- One player is already in the game before the scripts start.
local early = mock.addPlayer("EarlyBird", true)

check("Leaderboard runs without error", mock.run("Leaderboard"))
check("CoinService runs without error", mock.run("CoinService"))

local late = mock.addPlayer("LateComer")

local function coinsOf(player)
	return player.leaderstats.Coins.Value
end

check("player who joined before the script has leaderstats", early:FindFirstChild("leaderstats") ~= nil)
check("player who joined after has leaderstats", late:FindFirstChild("leaderstats") ~= nil)
equal("folder is named exactly leaderstats", early:FindFirstChild("leaderstats").Name, "leaderstats")
equal("only one leaderstats folder per player", #early:GetChildren() - 1, 1) -- minus PlayerGui
equal("Coins starts at 0", coinsOf(early), 0)
equal("the unknown part produced one warning", #mock.warnings, 1)

-- One walk through a coin: both feet touch in the same instant.
mock.touch(coinA, early, "LeftFoot")
mock.touch(coinA, early, "RightFoot")
equal("two touches in the same instant pay once", coinsOf(early), 1)
equal("collected coin is hidden", coinA.Transparency, 1)

mock.advance(1)
mock.touch(coinA, early)
equal("hidden coin does not pay again", coinsOf(early), 1)

-- The catch: a different coin, while the first is still away.
mock.touch(coinB, early)
equal("second coin pays while the first is still hidden", coinsOf(early), 2)

mock.touch(gold, early)
equal("gold coin pays 5", coinsOf(early), 7)

equal("other player's score is untouched", coinsOf(late), 0)

mock.advance(1.9)
equal("coin still hidden at 2.9 s", coinA.Transparency, 1)
mock.advance(0.2)
equal("coin is back after 3 s", coinA.Transparency, 0)
mock.touch(coinA, late)
equal("returned coin pays the player who touched it", coinsOf(late), 1)
equal("and nobody else", coinsOf(early), 7)

-- Things that are not players.
local crate = mock.make("Part", "Crate", workspace)
coinB.Touched:Fire(crate) -- loose part, parent is Workspace
local orphan = mock.make("Part", "Orphan", nil)
mock.advance(5)
coinB.Touched:Fire(orphan) -- part with no parent at all
equal("loose parts do not collect coins", coinB.Transparency, 0)

-- A player whose leaderstats is missing must not hide the coin or raise an error.
early.leaderstats.Parent = nil
mock.touch(coinB, early)
equal("coin stays when the player has no leaderstats", coinB.Transparency, 0)
