"""The exact answers, worked out by counting instead of by rolling dice.

No randomness in this file. It walks every possible state of the pity counter
and keeps track of how likely each one is, using exact fractions. The simulation
in loot.py should land close to these numbers; the tests check that it does.

  python exact.py
"""
from fractions import Fraction

from loot import CHESTS, DROP_RATE, PITY_AT


def _p(drop_rate):
    return Fraction(str(drop_rate))


def wait_distribution(drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Chance that a legendary takes exactly k chests, for k = 1..pity_at.

    Needs a pity rule (without one the wait has no upper limit).
    """
    p = _p(drop_rate)
    dist = {}
    still_dry = Fraction(1)              # chance of no legendary so far
    for k in range(1, pity_at):
        dist[k] = still_dry * p
        still_dry *= 1 - p
    dist[pity_at] = still_dry            # everyone left gets the pity chest
    return dist


def mean_wait(drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Average chests per legendary."""
    return sum(k * chance for k, chance in wait_distribution(drop_rate, pity_at).items())


def pity_share(drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Share of legendaries that come from the pity chest."""
    return wait_distribution(drop_rate, pity_at)[pity_at]


def count_distribution(chests=CHESTS, drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Chance of ending with exactly n legendaries after `chests` chests.

    state[(dry_streak, count)] = chance of being there. Open one chest at a time
    and move the chances along.
    """
    p = _p(drop_rate)
    state = {(0, 0): Fraction(1)}
    for _ in range(chests):
        nxt = {}
        for (dry, count), chance in state.items():
            hit = Fraction(1) if (pity_at and dry + 1 >= pity_at) else p
            if hit:
                key = (0, count + 1)
                nxt[key] = nxt.get(key, 0) + chance * hit
            if hit != 1:
                key = (dry + 1, count)
                nxt[key] = nxt.get(key, 0) + chance * (1 - hit)
        state = nxt
    dist = {}
    for (_, count), chance in state.items():
        dist[count] = dist.get(count, 0) + chance
    return dict(sorted(dist.items()))


def mean_count(chests=CHESTS, drop_rate=DROP_RATE, pity_at=PITY_AT):
    return sum(n * chance for n, chance in count_distribution(chests, drop_rate, pity_at).items())


def at_least_one(chests, drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Chance of one or more legendaries in the first `chests` chests."""
    return 1 - count_distribution(chests, drop_rate, pity_at).get(0, Fraction(0))


def main():
    print(f"Exact answers for a {DROP_RATE:.0%} drop rate with pity at chest {PITY_AT}")
    print(f"  average chests per legendary:        {float(mean_wait()):.4f}")
    print(f"  legendaries that come from pity:     {float(pity_share()):.4%}")
    print(f"  at least one in the first 10 chests: {float(at_least_one(10)):.4%}")
    print(f"  average legendaries in {CHESTS} chests:    {float(mean_count()):.4f}")
    print(f"  chance of none in {CHESTS} chests:         {float(1 - at_least_one(CHESTS)):.4%}")


if __name__ == "__main__":
    main()
