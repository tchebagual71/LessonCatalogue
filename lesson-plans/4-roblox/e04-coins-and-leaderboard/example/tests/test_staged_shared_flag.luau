-- Confirms the staged mistake really misbehaves the way the plan says:
-- the first coin works, a second coin grabbed within 3 seconds pays nothing.
local folder = mock.make("Folder", "Coins", workspace)
local coinA = mock.make("Part", "Coin", folder)
local coinB = mock.make("Part", "Coin", folder)

mock.run("Leaderboard")
mock.run("staged/CoinService_shared_flag")
local player = mock.addPlayer("Tester", true)

mock.touch(coinA, player)
equal("staged: first coin pays 1", player.leaderstats.Coins.Value, 1)
mock.advance(1)
mock.touch(coinB, player)
equal("staged: second coin within 3 s pays NOTHING (the bug)", player.leaderstats.Coins.Value, 1)
equal("staged: second coin is still visible", coinB.Transparency, 0)
mock.advance(2.1)
mock.touch(coinB, player)
equal("staged: after the wait the second coin works", player.leaderstats.Coins.Value, 2)
