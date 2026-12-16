# Start a new 60 second game for everyone.
# Remove coins left on the ground by a game that was restarted halfway.
kill @e[type=minecraft:item,tag=cr_coin]
clear @a minecraft:gold_nugget
tag @a add cr_player
scoreboard players set @a cr_coins 0
# 60 seconds x 20 ticks = 1200 ticks.
scoreboard players set #time cr_game 1200
scoreboard players set #spawn cr_game 0
scoreboard players set #running cr_game 1
scoreboard objectives setdisplay sidebar cr_coins
title @a subtitle {text:"Grab the gold nuggets. 60 seconds!"}
title @a title {text:"Coin Rush!",color:"gold"}
