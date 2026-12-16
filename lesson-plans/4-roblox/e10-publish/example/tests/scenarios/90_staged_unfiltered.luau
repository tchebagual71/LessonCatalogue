-- SCRIPT: catch/BoardServer_staged_unfiltered.server.luau as BoardServer
-- SCRIPT: catch/BoardClient_staged_client_filter.client.luau as BoardClient
-- Confirms the staged pair really has the bug, and that the plan's checks expose it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local boardEvent = mock.new("RemoteEvent", "BoardEvent", ReplicatedStorage)
local board = mock.new("Part", "MessageBoard", workspace)
local label = mock.new("TextLabel", "BoardText", mock.new("SurfaceGui", "SurfaceGui", board))
label.Text = "Write something!"
local ann = mock.addPlayer("Ann")
mock.localPlayer = ann
local function lastReply()
	local sent = rawget(boardEvent, "_sent")
	return sent and sent[#sent].args[1] or nil
end
local function post(text) -- what a client does, with no client-side checks at all
	boardEvent:FireServer(text)
end

local gui = mock.new("ScreenGui", "BoardGui")
local box = mock.new("TextBox", "MessageBox", gui)
box.Text = ""
local button = mock.new("TextButton", "SendButton", gui)
local feedback = mock.new("TextLabel", "FeedbackLabel", gui)
feedback.Text = ""
local function typeAndSend(text)
	box.Text = text
	button.Activated:Fire()
end

task.spawn(BoardServer, mock.new("Script", "BoardServer"))
task.spawn(BoardClient, mock.new("LocalScript", "BoardClient", gui))
typeAndSend("a rudeword here")
check(label.Text == "Write something!" and feedback.Text == "That message is not allowed.", "typed normally, the client word list blocks it (so it LOOKS safe)")
typeAndSend("a rude word here")
check(label.Text == "Ann: a rude word here", "one space beats the word list: " .. label.Text)
post("a rudeword here")
check(label.Text == "Ann: a rudeword here", "sent straight to the RemoteEvent, raw text is on the board: " .. label.Text)
check(mock.filterCalls == 0, "Roblox's filter was never called")
post(string.rep("long ", 200))
check(#label.Text > 1000, "no length limit on the server either (" .. #label.Text .. " characters on the board)")
post({ "not text" })
check(#mock.errors == 1, "a table instead of text throws on the server: " .. tostring(mock.errors[1]))
finish()
