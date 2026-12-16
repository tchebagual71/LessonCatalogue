# The wand works. Roll the treasure table, then start a 5 second cooldown.
# 5 seconds x 20 ticks = 100 ticks.
loot give @s loot starter:treasure
tellraw @s {text:"Treasure!",color:"aqua"}
scoreboard players set @s cooldown 100
