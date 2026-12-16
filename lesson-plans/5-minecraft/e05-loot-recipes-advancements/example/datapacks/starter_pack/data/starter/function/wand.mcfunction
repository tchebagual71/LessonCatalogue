# @s just right-clicked with the wand.
scoreboard players set @s wand_use 0
execute if score @s cooldown matches 1.. run tellraw @s {text:"Wand is recharging...",color:"gray"}
execute unless score @s cooldown matches 1.. run function starter:wand_treasure
