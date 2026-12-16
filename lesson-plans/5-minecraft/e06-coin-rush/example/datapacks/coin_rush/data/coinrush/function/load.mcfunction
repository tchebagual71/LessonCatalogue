# Make the scoreboards first, so every other function can use them.
scoreboard objectives add cr_coins dummy {text:"Coins",color:"gold"}
scoreboard objectives add cr_game dummy
# A helper number for turning ticks into seconds.
scoreboard players set #twenty cr_game 20
tellraw @a {text:"Coin Rush loaded! Type /function coinrush:start",color:"yellow"}
