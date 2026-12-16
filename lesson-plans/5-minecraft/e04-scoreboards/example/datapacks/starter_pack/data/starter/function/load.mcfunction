# Runs one time, when datapacks load (so also after every /reload).
# coins: one number per player. "dummy" means only commands change it.
scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
scoreboard objectives setdisplay sidebar coins
# vars: numbers that belong to the pack, not to any player.
scoreboard objectives add vars dummy
# A fake player: a made-up name that holds a number. This one is a setting.
scoreboard players set #rich_at vars 10
tellraw @a {text:"Starter pack loaded!",color:"green"}
