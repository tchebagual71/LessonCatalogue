-- WHERE THIS GOES: StarterGui > CoinHud > CoinHudScript   (in place of the good one)
-- KIND OF SCRIPT:  LocalScript
--
-- STAGED: the second common answer, for "The catch". It looks fine on screen.
-- What is wrong with it: it rewrites the label every single frame, forever,
-- whether or not anything changed, and there is no moment where you could hook
-- an effect to "the number just went up". Listen for the change instead.

local Players = game:GetService("Players")

local player = Players.LocalPlayer
local label = script.Parent:WaitForChild("CoinLabel")
local coins = player:WaitForChild("leaderstats"):WaitForChild("Coins")

while true do
	label.Text = "Coins: " .. coins.Value
	task.wait()
end
