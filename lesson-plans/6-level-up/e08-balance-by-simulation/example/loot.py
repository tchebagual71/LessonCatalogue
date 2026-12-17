"""Balance a loot chest by simulating thousands of fake players.

The rule being tested ("Ember Chests"):
  - Every chest has a 5% chance to hold a legendary item.
  - Pity rule: if your last 19 chests had no legendary, the 20th is guaranteed.
  - Any legendary, lucky or pity, resets the count.

Run it:
  python loot.py                         10,000 players, 50 chests each, seed 2026
  python loot.py --pity 30               change one number and run again
  python loot.py --rate 0.03 --seed 7    any mix of settings
  python loot.py --sweep                 compare several pity settings in one table

Standard library only.
"""
import argparse
import random
import statistics

DROP_RATE = 0.05      # chance of a legendary in one normal chest
PITY_AT = 20          # this chest in a dry run is guaranteed (0 = no pity rule)
CHESTS = 50           # chests each fake player opens
PLAYERS = 10_000
SEED = 2026


def open_chest(rng, dry_streak, drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Open one chest. dry_streak = chests since the last legendary.

    Returns True for a legendary.
    """
    if pity_at and dry_streak + 1 >= pity_at:
        return True                      # pity: guaranteed
    return rng.random() < drop_rate      # normal roll


def chests_until_legendary(rng, drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Experiment A: one fake player opens chests until a legendary drops.

    Returns (chests opened, True if it was the pity chest).
    """
    dry_streak = 0
    while True:
        was_pity = bool(pity_at) and dry_streak + 1 >= pity_at
        if open_chest(rng, dry_streak, drop_rate, pity_at):
            return dry_streak + 1, was_pity
        dry_streak += 1


def legendaries_in(rng, chests=CHESTS, drop_rate=DROP_RATE, pity_at=PITY_AT, look_at=10):
    """Experiment B: one fake player opens exactly `chests` chests.

    Returns (legendaries they got, True if one came in the first `look_at` chests).
    """
    dry_streak = 0
    count = 0
    early = False
    for chest_number in range(1, chests + 1):
        if open_chest(rng, dry_streak, drop_rate, pity_at):
            count += 1
            dry_streak = 0
            if chest_number <= look_at:
                early = True
        else:
            dry_streak += 1
    return count, early


def simulate(players=PLAYERS, chests=CHESTS, drop_rate=DROP_RATE, pity_at=PITY_AT,
             seed=SEED, look_at=10):
    """Run both experiments for every fake player and boil the results down.

    Same arguments and seed give the same result, every time.
    """
    if drop_rate <= 0 and not pity_at:
        raise ValueError("with a 0% drop rate and no pity rule, nobody ever gets a legendary")
    rng = random.Random(seed)

    waits = []
    pity_hits = 0
    for _ in range(players):
        wait, was_pity = chests_until_legendary(rng, drop_rate, pity_at)
        waits.append(wait)
        pity_hits += was_pity

    counts = []
    early_players = 0
    for _ in range(players):
        count, early = legendaries_in(rng, chests, drop_rate, pity_at, look_at)
        counts.append(count)
        early_players += early

    return {
        "players": players,
        "waits": waits,                              # experiment A, one number per player
        "mean_wait": statistics.fmean(waits),
        "median_wait": statistics.median(waits),
        "pity_share": pity_hits / players,
        "counts": counts,                            # experiment B, one number per player
        "mean_count": statistics.fmean(counts),
        "min_count": min(counts),
        "max_count": max(counts),
        "none_share": counts.count(0) / players,
        "early_share": early_players / players,
        "look_at": look_at,
    }


def histogram(values, width=50, max_rows=30):
    """A bar chart made of text: one row per value, bar length = share of the total.

    Values past `max_rows` rows are folded into a final "N+" row.
    """
    if not values:
        return "(no data)"
    total = len(values)
    low = min(values)
    cap = low + max_rows - 1                 # last row that gets its own line
    tally = {}
    for v in values:
        key = min(v, cap)
        tally[key] = tally.get(key, 0) + 1
    folded = max(values) > cap
    biggest = max(tally.values())
    lines = []
    for v in range(low, max(tally) + 1):
        n = tally.get(v, 0)
        bar = "#" * round(width * n / biggest)
        label = f"{v}+" if (folded and v == cap) else str(v)
        lines.append(f"{label:>4} | {bar:<{width}} {100 * n / total:5.1f}%")
    return "\n".join(lines)


def report(players, chests, drop_rate, pity_at, seed):
    s = simulate(players, chests, drop_rate, pity_at, seed)
    pity_text = f"pity at chest {pity_at}" if pity_at else "no pity rule"
    out = []
    out.append(f"{players:,} fake players, {chests} chests each, "
               f"{drop_rate:.1%} drop rate, {pity_text}, seed {seed}")
    out.append("")
    out.append("A. Chests opened to get one legendary")
    out.append(f"  average: {s['mean_wait']:.2f}    median: {s['median_wait']:g}"
               f"    needed the pity chest: {s['pity_share']:.1%}")
    out.append(histogram(s["waits"]))
    out.append("")
    out.append(f"B. Legendaries per player after {chests} chests")
    out.append(f"  average: {s['mean_count']:.2f}    fewest: {s['min_count']}"
               f"    most: {s['max_count']}    players with none: {s['none_share']:.1%}")
    out.append(histogram(s["counts"]))
    out.append("")
    out.append(f"   Players with at least one legendary in their first {s['look_at']} chests: "
               f"{s['early_share']:.1%}")
    return "\n".join(out)


def sweep(players, chests, drop_rate, seed, pity_values=(0, 10, 20, 30, 40, 50)):
    """One row per pity setting, so you can see what the number does."""
    lines = [f"{players:,} fake players, {chests} chests each, {drop_rate:.1%} drop rate, seed {seed}",
             "",
             f"pity at | avg chests per legendary | needed pity | avg in {chests} chests | players with none",
             "--------+--------------------------+-------------+------------------+------------------"]
    for pity_at in pity_values:
        s = simulate(players, chests, drop_rate, pity_at, seed)
        label = "none" if pity_at == 0 else str(pity_at)
        lines.append(f"{label:>7} | {s['mean_wait']:>24.2f} | {s['pity_share']:>11.1%} | "
                     f"{s['mean_count']:>16.2f} | {s['none_share']:>17.1%}")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="Simulate a loot chest with a pity rule.")
    p.add_argument("--players", type=int, default=PLAYERS)
    p.add_argument("--chests", type=int, default=CHESTS)
    p.add_argument("--rate", type=float, default=DROP_RATE, help="drop rate, e.g. 0.05")
    p.add_argument("--pity", type=int, default=PITY_AT, help="guaranteed chest number, 0 for none")
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--sweep", action="store_true", help="compare several pity settings")
    a = p.parse_args()
    if a.players < 1 or a.chests < 1 or not (0 <= a.rate <= 1) or a.pity < 0:
        p.error("need players >= 1, chests >= 1, rate between 0 and 1, pity >= 0")
    if a.rate == 0 and a.pity == 0:
        p.error("with a 0% drop rate and no pity rule, nobody ever gets a legendary")
    if a.sweep:
        print(sweep(a.players, a.chests, a.rate, a.seed))
    else:
        print(report(a.players, a.chests, a.rate, a.pity, a.seed))


if __name__ == "__main__":
    main()
