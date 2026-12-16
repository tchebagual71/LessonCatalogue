# STAGED for the catch segment: line 4 is a Bedrock Edition command.
# Do not keep this file in your pack.
scoreboard players set #spawn cr_game 20
scoreboard players random #spot cr_game 1 6
execute if score #spot cr_game matches 1 at @a[tag=cr_player] run summon minecraft:item ~5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 2 at @a[tag=cr_player] run summon minecraft:item ~-5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 3 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 4 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~-5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 5 at @a[tag=cr_player] run summon minecraft:item ~3 ~1 ~3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 6 at @a[tag=cr_player] run summon minecraft:item ~-3 ~1 ~-3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
