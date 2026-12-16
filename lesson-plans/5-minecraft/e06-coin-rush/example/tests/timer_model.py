"""A paper model of the Coin Rush timer, to get the numbers you should see in game.

This is NOT Minecraft. It replays the arithmetic in start.mcfunction, game_tick.mcfunction
and spawn_coin.mcfunction tick by tick, the way those files read. Run:

    python timer_model.py
"""


def play(ticks_total=1200, spawn_every=20):
    time, spawn, running = ticks_total, 0, 1          # start.mcfunction
    coins, shown, tick = [], [], 0
    while running:
        tick += 1                                     # tick.mcfunction -> game_tick
        time -= 1
        spawn -= 1
        if spawn <= 0:                                # spawn_coin.mcfunction
            spawn = spawn_every
            coins.append(tick)
        shown.append(int(time / 20))                  # /= rounds down for these numbers
        if time <= 0:                                 # stop.mcfunction
            running = 0
    return tick, coins, shown


if __name__ == "__main__":
    ticks, coins, shown = play()
    print("game length in ticks:", ticks, "=", ticks / 20, "seconds")
    print("first number on the action bar:", shown[0])
    print("last number on the action bar:", shown[-1])
    print("ticks that show 0:", shown.count(0))
    print("coins spawned per player:", len(coins), "first at tick", coins[0], "last at tick", coins[-1])
    assert ticks == 1200 and shown[0] == 59 and shown[-1] == 0
    assert len(coins) == 60 and coins[0] == 1 and coins[-1] == 1181
    print("OK")
