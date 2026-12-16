# Runs when a player eats a cookie. @s is that player.
# Take the advancement away again, so it can fire next time too.
advancement revoke @s only starter:eat_cookie
effect give @s minecraft:speed 10 2
tellraw @s {text:"Cookie power!",color:"gold"}
