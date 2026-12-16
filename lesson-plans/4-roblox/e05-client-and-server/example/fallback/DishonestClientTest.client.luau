-- FALLBACK for filming, only if the Command Bar will not run on the client in
-- your version of Studio. Delete it from the place when you are done.
-- WHERE THIS GOES: StarterPlayer > StarterPlayerScripts > DishonestClientTest
-- KIND OF SCRIPT:  LocalScript
--
-- It plays the part of a client that does not follow your button's rules.
-- During a test, with the game window focused:
--   G = send one bonus request asking for 1,000,000
--   H = send 1,000 bonus requests asking for 5 each
--   J = set this client's own copy of Coins to 999,999 (the server is not told)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local bonusEvent = ReplicatedStorage:WaitForChild("BonusEvent")
local player = Players.LocalPlayer

UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return -- the key press was for chat or another text box
	end

	if input.KeyCode == Enum.KeyCode.G then
		bonusEvent:FireServer(1000000)
	elseif input.KeyCode == Enum.KeyCode.H then
		for _ = 1, 1000 do
			bonusEvent:FireServer(5)
		end
	elseif input.KeyCode == Enum.KeyCode.J then
		local leaderstats = player:FindFirstChild("leaderstats")
		local coins = leaderstats and leaderstats:FindFirstChild("Coins")
		if coins then
			coins.Value = 999999
		end
	end
end)
