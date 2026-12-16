Staged version of the catch for S5E06. Not part of the pack.

coin_rush/data/coinrush/function/spawn_coin.mcfunction is the reference file with one
line changed: the random roll uses "scoreboard players random", which exists only in
Bedrock Edition.

To show it on camera: copy that one file over spawn_coin.mcfunction in your world's
coin_rush pack, /reload, start a game and show what happens. Then put the good file
back from ../datapacks and /reload. Say on camera that it is staged.

python ../tests/check_pack.py copies this file over the reference and confirms the
line is reported. The repo's own lint does NOT report it (it only knows command names).
