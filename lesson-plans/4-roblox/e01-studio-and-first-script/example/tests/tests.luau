-- Checks for S4E01, run by run_tests.py against mock_roblox.luau (not Roblox Studio).
local grey = Color3.fromRGB(163, 162, 165) -- a new part's default grey in the stand-in

local function world()
	Mock.reset()
	local brick = Mock.part("MagicBrick", workspace, { Anchored = true, Position = Vector3.new(0, 10, -15) })
	return brick, game:GetService("ServerScriptService")
end

Mock.section("HelloScript")
do
	local _, serverScripts = world()
	Mock.runScript(SCRIPTS.HelloScript, "HelloScript", serverScripts)
	Mock.check("prints three lines, in order", #Mock.output == 3
		and Mock.output[1] == "Hello from my first script"
		and Mock.output[2] == "Two plus three is 5"
		and Mock.output[3] == "Joined together")
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("BrickScript_step1")
do
	local brick, serverScripts = world()
	Mock.runScript(SCRIPTS.BrickScript_step1, "BrickScript", serverScripts)
	Mock.advance(4.9)
	Mock.check("nothing changes in the first 5 seconds", brick.Color == grey and brick.Anchored == true)
	Mock.advance(0.2)
	Mock.check("at 5 s: red and neon", brick.Color == Color3.fromRGB(255, 0, 0) and brick.Material == Enum.Material.Neon)
	Mock.check("at 5 s: still solid", brick.Transparency == 0)
	Mock.advance(2)
	Mock.check("at 7 s: half see-through, still anchored", brick.Transparency == 0.5 and brick.Anchored == true)
	Mock.advance(2)
	Mock.check("at 9 s: no longer anchored", brick.Anchored == false)
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("BrickScript (finished)")
do
	local brick, serverScripts = world()
	Mock.runScript(SCRIPTS.BrickScript, "BrickScript", serverScripts)
	Mock.advance(4.9)
	Mock.check("nothing changes or prints in the first 5 seconds", brick.Color == grey and #Mock.output == 0)
	Mock.advance(0.2)
	Mock.check("at 5 s: red and neon, first message", brick.Color == Color3.fromRGB(255, 0, 0)
		and brick.Material == Enum.Material.Neon
		and Mock.output[1] == "Starting the show for MagicBrick")
	Mock.advance(2)
	Mock.check("at 7 s: 6 x 6 x 6", brick.Size == Vector3.new(6, 6, 6))
	Mock.check("at 7 s: prints the size and its double", Mock.output[2] == "Each side is now 6 studs"
		and Mock.output[3] == "Twice that would be 12")
	Mock.advance(2)
	Mock.check("at 9 s: half see-through, still anchored", brick.Transparency == 0.5 and brick.Anchored == true)
	Mock.advance(2)
	Mock.check("at 11 s: let go", brick.Anchored == false and Mock.output[4] == "Let go!")
	Mock.check("four lines printed, no errors", #Mock.output == 4 and #Mock.errors == 0)
end

Mock.section("The catch: script.Parent guessed (catch_script_parent_guess)")
do
	local brick, serverScripts = world()
	Mock.runScript(SCRIPTS.catch_script_parent_guess, "BrickScript", serverScripts)
	Mock.advance(4.9)
	Mock.check("no error before 5 s", #Mock.errors == 0)
	Mock.advance(10)
	Mock.check("error names Color and ServerScriptService",
		Mock.sawError('Color is not a valid member of ServerScriptService "ServerScriptService"'))
	Mock.check("exactly one error: the script stopped there", #Mock.errors == 1)
	Mock.check("the brick never changed", brick.Color == grey and brick.Transparency == 0 and brick.Anchored == true)
end

Mock.section("The same wrong code is right when the script is inside the brick")
do
	local brick = world()
	Mock.runScript(SCRIPTS.catch_script_parent_guess, "BrickScript", brick)
	Mock.advance(20)
	Mock.check("works with no error", #Mock.errors == 0 and brick.Anchored == false
		and brick.Color == Color3.fromRGB(255, 0, 0))
end

Mock.section("Test step 6: one wrong capital in the brick's name")
do
	local brick, serverScripts = world()
	Mock.runScript(function(script)
		local wrong = workspace.Magicbrick -- small b
		wrong.Anchored = false
	end, "BrickScript", serverScripts)
	Mock.check("error straight away, before any wait",
		Mock.sawError('Magicbrick is not a valid member of Workspace "Workspace"'))
	Mock.check("the brick is untouched", brick.Anchored == true)
end

Mock.finish()
