-- SCRIPT: BoardServer.server.luau as BoardServer
-- Things a modified client could send. None may reach the filter or the board.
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
local cases = {
	{ "a number", 12345 },
	{ "a table", { "x" } },
	{ "nothing", nil },
	{ "true", true },
	{ "an empty string", "" },
	{ "only spaces", "     " },
	{ "41 characters", string.rep("a", 41) },
	{ "100000 characters", string.rep("a", 100000) },
	{ "bytes that are not valid text", "\255\254\253" },
}
for _, case in cases do
	post(case[2])
	check(label.Text == "Write something!" and lastReply() == "Messages are 1 to 40 characters.",
		case[1] .. " -> rejected, board unchanged")
end
check(mock.filterCalls == 0, "the filter was never called for any of them")
post(string.rep("a", 40))
check(label.Text == "Ann: " .. string.rep("a", 40), "exactly 40 characters is accepted")
check(#mock.errors == 0, "no script errors")
finish()
