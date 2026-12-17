"""Put three answers side by side: the staged AI formulas, the simulation, the exact value.

  python compare_claims.py
  python compare_claims.py --seed 7      a different set of fake players
"""
import argparse

import ai_claims_wrong as ai
import exact
from loot import CHESTS, DROP_RATE, PITY_AT, PLAYERS, SEED, simulate


def rows(seed=SEED, players=PLAYERS):
    s = simulate(players=players, seed=seed)
    return [
        ("average chests per legendary", ai.claimed_mean_wait(), s["mean_wait"],
         float(exact.mean_wait()), "{:.2f}"),
        ("share that needed the pity chest", ai.claimed_pity_share(), s["pity_share"],
         float(exact.pity_share()), "{:.1%}"),
        ("at least one in first 10 chests", ai.claimed_at_least_one(10), s["early_share"],
         float(exact.at_least_one(10)), "{:.1%}"),
        (f"average legendaries in {CHESTS} chests", ai.claimed_mean_count(), s["mean_count"],
         float(exact.mean_count()), "{:.2f}"),
        (f"no legendary at all in {CHESTS} chests", ai.claimed_none(), s["none_share"],
         float(1 - exact.at_least_one(CHESTS)), "{:.1%}"),
    ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--players", type=int, default=PLAYERS)
    a = p.parse_args()
    print(f"{DROP_RATE:.0%} drop rate, pity at chest {PITY_AT}, "
          f"{a.players:,} fake players, seed {a.seed}")
    print()
    print(f"{'question':<36} | {'AI formula':>10} | {'simulation':>10} | {'exact':>8}")
    print("-" * 36 + "-+-" + "-" * 10 + "-+-" + "-" * 10 + "-+-" + "-" * 8)
    for name, claimed, simulated, true, fmt in rows(a.seed, a.players):
        print(f"{name:<36} | {fmt.format(claimed):>10} | {fmt.format(simulated):>10} | "
              f"{fmt.format(true):>8}")


if __name__ == "__main__":
    main()
