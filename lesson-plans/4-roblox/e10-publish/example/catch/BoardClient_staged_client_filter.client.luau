-- STAGED VERSION WITH THE BUG. For the "catch" segment only. Never publish this.
-- WHERE THIS GOES (only while filming the catch): StarterGui > BoardGui > BoardClient
-- KIND OF SCRIPT:  LocalScript. Disable the good BoardClient first.
-- Goes together with catch/BoardServer_staged_unfiltered.server.luau
--
-- What is wrong: the "filter" is a home-made word list running on the player's own
-- device. A word list misses almost everything, and anything a client checks can be
-- skipped by a modified client, which can fire the RemoteEvent directly.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local boardEvent = ReplicatedStorage:WaitForChild("BoardEvent")
local gui = script.Parent
local box = gui:WaitForChild("MessageBox")
local button = gui:WaitForChild("SendButton")
local feedback = gui:WaitForChild("FeedbackLabel")

local BLOCKED_WORDS = { "rudeword", "meanword" }

button.Activated:Connect(function()
	local text = box.Text
	for _, word in BLOCKED_WORDS do
		if string.find(string.lower(text), word, 1, true) then
			feedback.Text = "That message is not allowed."
			return
		end
	end
	if #text > 40 then
		feedback.Text = "Too long."
		return
	end
	boardEvent:FireServer(text)
	box.Text = ""
end)

boardEvent.OnClientEvent:Connect(function(message)
	feedback.Text = message
end)
