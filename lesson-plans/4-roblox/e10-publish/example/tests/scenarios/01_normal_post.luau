-- SCRIPT: BoardServer.server.luau as BoardServer
-- Ordinary messages go through the filter and onto the board.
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

task.spawn(BoardServer, mock.new("Script", "BoardServer"))
post("Good game everyone")
check(label.Text == "Ann: Good game everyone", "board shows: " .. label.Text)
check(lastReply() == "Posted.", "sender is told: Posted.")
check(mock.filterCalls == 1, "the text filter was called once")
mock.advance(5)
post("  that was a   rudeword\n\nround  ")
check(label.Text == "Ann: that was a ######## round", "filtered and tidied: " .. label.Text)
mock.advance(5)
post(string.rep("é", 40))
check(label.Text == "Ann: " .. string.rep("é", 40), "40 accented characters (80 bytes) are accepted")
check(#mock.errors == 0 and #mock.warnings == 0, "no errors, no warnings")
finish()
