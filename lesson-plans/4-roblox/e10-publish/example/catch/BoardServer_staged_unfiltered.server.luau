-- STAGED VERSION WITH THE BUG. For the "catch" segment only. Never publish this.
-- WHERE THIS GOES (only while filming the catch): ServerScriptService > BoardServer
-- KIND OF SCRIPT:  Script. Disable the good BoardServer first, so only one runs.
-- Goes together with catch/BoardClient_staged_client_filter.client.luau
--
-- What is wrong: this server never calls Roblox's text filter. Search this file for
-- "TextService" and you will find it only in this comment. It trusts that the client
-- already "filtered" the text, and puts whatever arrives straight on the board.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local boardEvent = ReplicatedStorage:WaitForChild("BoardEvent")
local label = workspace:WaitForChild("MessageBoard"):WaitForChild("SurfaceGui"):WaitForChild("BoardText")

boardEvent.OnServerEvent:Connect(function(player, text)
	label.Text = player.DisplayName .. ": " .. text
	boardEvent:FireClient(player, "Posted.")
end)
