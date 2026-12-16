-- HazardScript
-- WHERE: Explorer > ServerScriptService > HazardScript
-- KIND:  Script (the plain one. Not a LocalScript.)
-- NEEDS: in Workspace, a Folder named Lava holding anchored parts, and an anchored
--        part named MeteorZone (not rotated). See SETUP.md.

local Debris = game:GetService("Debris") -- the clean-up service

local lavaFolder = workspace.Lava
local meteorZone = workspace.MeteorZone

local damage = 25 -- health lost per burn. Full health is 100.
local cooldown = 1 -- seconds before the same character can be burned again
local meteorEvery = 1.5 -- seconds between meteors
local meteorLifetime = 6 -- seconds before a meteor is removed
local meteorHeight = 40 -- studs above the zone where meteors appear

-- The debounce. A list of characters who were burned a moment ago.
-- cooling[humanoid] is true while that character is cooling down, and empty otherwise.
local cooling = {}

-- One function for every hazard: lava parts and meteors both use it.
local function onHazardTouched(hit)
	local character = hit.Parent
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	-- Burn only if: it is a character, it is alive, and it is not cooling down.
	if humanoid and humanoid.Health > 0 and not cooling[humanoid] then
		cooling[humanoid] = true -- switch off FIRST, before anything that takes time
		humanoid.Health -= damage
		print("Ouch! " .. character.Name .. " got burned")
		task.wait(cooldown)
		cooling[humanoid] = nil -- ready again, and the list stays small
	end
end

-- A for loop: do the same thing once for each part in the Lava folder.
for _, lava in lavaFolder:GetChildren() do
	lava.Color = Color3.fromRGB(255, 80, 0)
	lava.Material = Enum.Material.Neon
	lava.Touched:Connect(onHazardTouched)
end

-- A while loop: keep making meteors for as long as the game runs.
-- This must be the LAST thing in the script. Nothing below a forever-loop ever runs.
local halfX = math.floor(meteorZone.Size.X / 2)
local halfZ = math.floor(meteorZone.Size.Z / 2)

while true do
	local meteor = Instance.new("Part") -- a new part, not in the world yet
	meteor.Name = "Meteor"
	meteor.Shape = Enum.PartType.Ball
	meteor.Size = Vector3.new(3, 3, 3)
	meteor.Color = Color3.fromRGB(255, 120, 0)
	meteor.Material = Enum.Material.Neon
	meteor.Position = meteorZone.Position
		+ Vector3.new(math.random(-halfX, halfX), meteorHeight, math.random(-halfZ, halfZ))
	meteor.Touched:Connect(onHazardTouched)
	meteor.Parent = workspace -- put it in the world last, when it is finished
	Debris:AddItem(meteor, meteorLifetime) -- and book its removal straight away

	task.wait(meteorEvery) -- every forever-loop needs a wait
end
