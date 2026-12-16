# Runs 20 times every second.
# Launch pad: any player standing on a gold block gets a big jump.
execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true
# VIP pad: a diamond block gives a bigger jump, but only to players with enough coins.
execute as @a at @s if block ~ ~-1 ~ minecraft:diamond_block if score @s coins >= #rich_at vars run effect give @s minecraft:jump_boost 1 9 true
# Rich check. The tag makes each function run once, at the moment a player crosses the line.
execute as @a[tag=!rich] if score @s coins >= #rich_at vars run function starter:rich
execute as @a[tag=rich] unless score @s coins >= #rich_at vars run function starter:not_rich
