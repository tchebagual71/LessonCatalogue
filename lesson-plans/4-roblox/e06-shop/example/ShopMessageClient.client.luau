-- WHERE THIS GOES: StarterGui > ShopGui > ShopMessageClient
-- KIND OF SCRIPT:  LocalScript (runs on each player's own device)
--
-- Shows whatever the server says about a purchase in ShopGui > MessageLabel,
-- then hides it again. It only displays. It decides nothing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local shopMessage = ReplicatedStorage:WaitForChild("ShopMessage")
local label = script.Parent:WaitForChild("MessageLabel")

local SHOW_SECONDS = 3

local messageCount = 0
label.Visible = false

shopMessage.OnClientEvent:Connect(function(text)
	if typeof(text) ~= "string" then
		return
	end

	messageCount += 1
	local thisMessage = messageCount

	label.Text = text
	label.Visible = true
	task.wait(SHOW_SECONDS)

	-- Only hide if no newer message arrived while this one was waiting.
	if messageCount == thisMessage then
		label.Visible = false
	end
end)
