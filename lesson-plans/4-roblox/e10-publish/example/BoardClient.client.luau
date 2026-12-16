-- WHERE THIS GOES: StarterGui > BoardGui > BoardClient
-- KIND OF SCRIPT:  LocalScript
-- NEEDS (see SETUP.md): StarterGui > BoardGui > MessageBox (TextBox), SendButton (TextButton),
--                       FeedbackLabel (TextLabel); ReplicatedStorage > BoardEvent (RemoteEvent)
--
-- Sends what the player typed to the server and shows the server's reply.
-- It does NOT filter, and it does NOT put the text on the board. Only the server does.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local boardEvent = ReplicatedStorage:WaitForChild("BoardEvent")
local gui = script.Parent
local box = gui:WaitForChild("MessageBox")
local button = gui:WaitForChild("SendButton")
local feedback = gui:WaitForChild("FeedbackLabel")

local function send()
	local text = box.Text
	if text == "" then
		return -- saves a pointless trip; the server checks again anyway
	end
	feedback.Text = "Checking..."
	boardEvent:FireServer(text)
	box.Text = ""
end

button.Activated:Connect(send)

boardEvent.OnClientEvent:Connect(function(message)
	if typeof(message) == "string" then
		feedback.Text = message
	end
end)
