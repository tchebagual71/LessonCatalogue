-- WHERE THIS GOES: StarterGui > BonusGui > BonusButton > BonusClient
-- KIND OF SCRIPT:  LocalScript (runs on each player's own device)
--
-- The button's whole job: tell the server "this player pressed Claim".
-- It sends no number. The server decides what a claim is worth.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")
local button = script.Parent

local BUTTON_TEXT = "Claim bonus"
local WAIT_SECONDS = 3 -- for looks only; the real rule is in BonusServer

local waiting = false
button.Text = BUTTON_TEXT

button.Activated:Connect(function()
	if waiting then
		return
	end
	waiting = true

	bonusEvent:FireServer() -- a request, with nothing attached

	-- Being polite: grey the button out while the server would say no anyway.
	-- This is comfort for honest players. It stops nobody who skips this script.
	button.Text = "Wait..."
	task.wait(WAIT_SECONDS)
	button.Text = BUTTON_TEXT
	waiting = false
end)
