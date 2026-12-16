-- SCRIPT: BoardServer.server.luau as BoardServer
-- SCRIPT: BoardClient.client.luau as BoardClient
-- The real client script talking to the real server script.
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
typeAndSend("")
check(mock.filterCalls == 0 and rawget(boardEvent, "_sent") == nil, "empty box: nothing is sent")
typeAndSend("nice round")
check(label.Text == "Ann: nice round", "board shows: " .. label.Text)
check(box.Text == "" and feedback.Text == "Posted.", "box cleared, feedback says Posted.")
typeAndSend("again")
check(feedback.Text == "Wait a few seconds between messages." and label.Text == "Ann: nice round", "too soon: feedback explains, board unchanged")
mock.advance(5)
typeAndSend("a rudeword here")
check(label.Text == "Ann: a ######## here", "typed through the real client, the server still filters: " .. label.Text)
check(#mock.errors == 0, "no script errors")
finish()
