# Game over. Stop the loop, clean up, and show the score.
scoreboard players set #running cr_game 0
kill @e[type=minecraft:item,tag=cr_coin]
# Set a new subtitle first, so the one from start cannot show up again under "Time's up!".
title @a[tag=cr_player] subtitle {text:"Your score is in chat"}
title @a[tag=cr_player] title {text:"Time's up!",color:"red"}
tellraw @a[tag=cr_player] [{text:"You grabbed ",color:"gold"},{score:{name:"*",objective:"cr_coins"}},{text:" coins!"}]
# Best score since the pack was added: ">" keeps whichever number is bigger.
execute as @a[tag=cr_player] run scoreboard players operation #best cr_game > @s cr_coins
tellraw @a[tag=cr_player] [{text:"Best so far: ",color:"yellow"},{score:{name:"#best",objective:"cr_game"}}]
clear @a[tag=cr_player] minecraft:gold_nugget
tag @a remove cr_player
