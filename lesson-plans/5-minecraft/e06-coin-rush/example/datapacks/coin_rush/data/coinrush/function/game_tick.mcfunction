# Runs every tick while the game is on.
scoreboard players remove #time cr_game 1
scoreboard players remove #spawn cr_game 1
execute if score #spawn cr_game matches ..0 run function coinrush:spawn_coin
# Count the nuggets each player is holding. The 0 means "count, do not take".
execute as @a[tag=cr_player] store result score @s cr_coins run clear @s minecraft:gold_nugget 0
# Turn ticks into seconds for the display.
scoreboard players operation #seconds cr_game = #time cr_game
scoreboard players operation #seconds cr_game /= #twenty cr_game
title @a[tag=cr_player] actionbar [{text:"Time left: ",color:"yellow"},{score:{name:"#seconds",objective:"cr_game"}}]
execute if score #time cr_game matches ..0 run function coinrush:stop
