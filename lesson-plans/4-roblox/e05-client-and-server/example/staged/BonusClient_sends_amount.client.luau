-- STAGED MISTAKE, client half. Do not keep this in your game.
-- WHERE THIS GOES: StarterGui > BonusGui > BonusButton > BonusClient
-- KIND OF SCRIPT:  LocalScript
--
-- Works fine when you click it. The mistake: the client says how much it is owed.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")
local button = script.Parent

local BONUS_AMOUNT = 5

button.Text = "Claim bonus"

button.Activated:Connect(function()
	bonusEvent:FireServer(BONUS_AMOUNT) -- <-- the amount travels from the client
end)
