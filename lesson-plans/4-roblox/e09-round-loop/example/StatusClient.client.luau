-- WHERE THIS GOES: StarterGui > RoundGui > StatusClient
-- KIND OF SCRIPT:  LocalScript
-- NEEDS (see SETUP.md): StarterGui > RoundGui > StatusLabel (a TextLabel),
--                       ReplicatedStorage > RoundStatus (a StringValue)
--
-- Shows the server's round status on this player's screen. It only reads.
-- It never decides anything about the round.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local status = ReplicatedStorage:WaitForChild("RoundStatus")
local label = script.Parent:WaitForChild("StatusLabel")

local STATE_COLORS = {
	Waiting = Color3.fromRGB(90, 90, 90),
	Intermission = Color3.fromRGB(40, 90, 160),
	Playing = Color3.fromRGB(30, 130, 70),
	Ended = Color3.fromRGB(170, 120, 20),
}

local function refresh()
	label.Text = status.Value
	local color = STATE_COLORS[status:GetAttribute("State")]
	if color then
		label.BackgroundColor3 = color
	end
end

status.Changed:Connect(refresh)
status:GetAttributeChangedSignal("State"):Connect(refresh)
refresh() -- show the current status right away, for players who join mid-round
