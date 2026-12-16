-- STAGED VERSION: A LOOP WITH NO task.wait. For the "catch" segment only. Do not ship this.
-- WHERE THIS GOES (only while filming, and only if you want to show the freeze for real):
--   ServerScriptService > FreezeDemo
-- KIND OF SCRIPT:  Script
--
-- SAVE YOUR PLACE FIRST. Pressing Test with this script makes Studio stop responding for
-- a while, because the loop never gives the server a chance to do anything else.
-- Safer option: show this file on screen, point at the loop, and do not run it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MIN_PLAYERS = 2
local status = ReplicatedStorage:WaitForChild("RoundStatus")

-- Spot the problem: nothing inside this loop waits.
while #Players:GetPlayers() < MIN_PLAYERS do
	status.Value = "Waiting for players"
end

print("This line is never reached while fewer than 2 players are in the game.")
