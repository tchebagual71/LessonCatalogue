-- SCRIPT: BoardServer.server.luau as BoardServer
-- The filter service is down. Nothing may be shown.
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
post("before the outage")
mock.advance(5)
mock.filterFails = true
post("during the outage")
check(label.Text == "Ann: before the outage", "board keeps the old text")
check(lastReply() == "Could not check that message. Nothing was posted. Try again in a few seconds.", "sender is told nothing was posted")
check(#mock.warnings == 1 and string.find(mock.warnings[1], "text filter failed") ~= nil, "one warning in Output: " .. tostring(mock.warnings[1]))
check(#mock.errors == 0, "no red error: pcall caught it")
mock.filterFails = false
mock.advance(5)
post("after the outage")
check(label.Text == "Ann: after the outage", "works again when the filter is back")
finish()
