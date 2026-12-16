-- SCRIPT: BoardServer.server.luau as BoardServer
-- One post per player every 5 seconds.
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
local ben = mock.addPlayer("Ben")
post("first")
post("second")
check(label.Text == "Ann: first" and lastReply() == "Wait a few seconds between messages.", "second post straight away is refused")
mock.localPlayer = ben
post("hello from Ben")
check(label.Text == "Ben: hello from Ben", "another player has their own cooldown")
mock.localPlayer = ann
mock.advance(4.9)
post("third")
check(label.Text == "Ben: hello from Ben", "4.9 seconds later: still refused")
mock.advance(0.2)
post("fourth")
check(label.Text == "Ann: fourth", "after 5 seconds: accepted")
check(mock.filterCalls == 3, "refused posts never reached the filter (3 filter calls)")
check(#mock.errors == 0, "no script errors")
finish()
