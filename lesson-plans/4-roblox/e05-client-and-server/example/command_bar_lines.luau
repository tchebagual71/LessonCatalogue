-- WHERE THIS GOES: nowhere in the Explorer. This is not a script.
-- KIND OF SCRIPT:  one-line commands for Studio's Command Bar (View > Command Bar),
--                  pasted ONE LINE AT A TIME during a test, while Studio is showing
--                  the CLIENT view. Each line then runs as that test player's
--                  device, which is exactly what a dishonest client can do.

-- 1. Two computers: paint the floor red on this client only.
workspace.Baseplate.Color = Color3.new(1, 0, 0)

-- 2. Give yourself coins on this client only. The server never hears about it.
game.Players.LocalPlayer.leaderstats.Coins.Value = 999999

-- 3. Send the bonus request with a number of your choosing.
game.ReplicatedStorage.BonusEvent:FireServer(1000000)

-- 4. Send 1,000 honest-looking requests in one go.
for i = 1, 1000 do game.ReplicatedStorage.BonusEvent:FireServer(5) end

-- 5. Send something that is not a number at all.
game.ReplicatedStorage.BonusEvent:FireServer("lots")
