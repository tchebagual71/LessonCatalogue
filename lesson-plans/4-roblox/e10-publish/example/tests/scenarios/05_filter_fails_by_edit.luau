-- SCRIPT: BoardServer.server.luau as BoardServer
-- REPLACE: 	local ok, result = pcall(function() => 	local ok, result = pcall(function() error("test: pretend the filter is down")
-- The on-camera way to fake an outage: one temporary error() line inside the pcall.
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
post("hello")
check(label.Text == "Write something!", "board unchanged")
check(lastReply() == "Could not check that message. Nothing was posted. Try again in a few seconds.", "sender is told nothing was posted")
check(#mock.warnings == 1 and string.find(mock.warnings[1], "pretend the filter is down") ~= nil, "warning carries the reason: " .. tostring(mock.warnings[1]))
check(#mock.errors == 0 and mock.filterCalls == 0, "no red error")
finish()
