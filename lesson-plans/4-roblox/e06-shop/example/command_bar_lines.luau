-- WHERE THIS GOES: nowhere in the Explorer. This is not a script.
-- KIND OF SCRIPT:  one-line commands for Studio's Command Bar, pasted ONE LINE
--                  AT A TIME during a test, while Studio is showing the CLIENT
--                  view. Each line then runs as that test player's device.

-- 1. Fake wealth: set this client's own copy of Coins. The server is not told.
game.Players.LocalPlayer.leaderstats.Coins.Value = 999999

-- 2. Try to talk the shop into it. ShopMessage only carries text from the
--    server to a client; the server is not listening on it, so nothing happens.
game.ReplicatedStorage.ShopMessage:FireServer("SpeedBoost", 0)
