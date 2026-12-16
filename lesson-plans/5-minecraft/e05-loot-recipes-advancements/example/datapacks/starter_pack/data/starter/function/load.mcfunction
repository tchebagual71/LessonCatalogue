# Runs one time, when datapacks load (so also after every /reload).
# coins: one number per player. "dummy" means only commands change it.
scoreboard objectives add coins dummy {text:"Coins",color:"gold"}
scoreboard objectives setdisplay sidebar coins
# vars: numbers that belong to the pack, not to any player.
scoreboard objectives add vars dummy
# A fake player: a made-up name that holds a number. This one is a setting.
scoreboard players set #rich_at vars 10
# wand_use: the game adds 1 by itself each time a player right-clicks with a carrot on a stick.
scoreboard objectives add wand_use minecraft.used:minecraft.carrot_on_a_stick
# cooldown: ticks left until the wand works again.
scoreboard objectives add cooldown dummy
tellraw @a {text:"Starter pack loaded!",color:"green"}
