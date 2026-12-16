# STAGED for the catch segment. This is what you get when the prompt does not say
# "Java Edition" and a version: a mix of Bedrock commands and Java 1.12 commands.
# Do not keep this file in your pack.
execute @a ~ ~ ~ detect ~ ~-1 ~ gold_block 0 effect @s jump_boost 1 5 true
execute as @a at @s if block ~ ~-1 ~ diamond_block run effect @s jump_boost 1 9 true
scoreboard players test @a coins 10 *
execute as @a[scores={coins=10..}] run titleraw @s title {"rawtext":[{"text":"You are rich!"}]}
