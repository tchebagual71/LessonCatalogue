# Wait 20 ticks (1 second) until the next coin.
scoreboard players set #spawn cr_game 20
# Roll a dice from 1 to 6 to pick a spot.
execute store result score #spot cr_game run random value 1..6
execute if score #spot cr_game matches 1 at @a[tag=cr_player] run summon minecraft:item ~5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 2 at @a[tag=cr_player] run summon minecraft:item ~-5 ~1 ~ {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 3 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 4 at @a[tag=cr_player] run summon minecraft:item ~ ~1 ~-5 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 5 at @a[tag=cr_player] run summon minecraft:item ~3 ~1 ~3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
execute if score #spot cr_game matches 6 at @a[tag=cr_player] run summon minecraft:item ~-3 ~1 ~-3 {Item:{id:"minecraft:gold_nugget",count:1},Tags:["cr_coin"]}
