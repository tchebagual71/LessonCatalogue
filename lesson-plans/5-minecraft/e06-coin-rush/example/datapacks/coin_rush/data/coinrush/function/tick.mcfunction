# Only run the game loop while a game is on.
execute if score #running cr_game matches 1 run function coinrush:game_tick
