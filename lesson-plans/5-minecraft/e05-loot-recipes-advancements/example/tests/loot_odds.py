"""Work out the odds of the treasure loot table from its weights, and roll it 100,000 times.

This is NOT Minecraft. It reads ../datapacks/starter_pack/data/starter/loot_table/treasure.json
and applies the documented rule: each roll picks one entry, with chance weight / total weight.
Use the numbers to know what to expect on camera. Run:

    python loot_odds.py
"""
import json
import random
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "datapacks/starter_pack/data/starter/loot_table/treasure.json"


def main():
    pool = json.loads(TABLE.read_text(encoding="utf-8"))["pools"][0]
    rolls, entries = pool["rolls"], pool["entries"]
    total = sum(e.get("weight", 1) for e in entries)
    print(f"rolls per use: {rolls}   total weight: {total}")
    chance = {}
    for e in entries:
        name = e["name"].split(":")[1]
        chance[name] = e.get("weight", 1) / total
        at_least_one = 1 - (1 - chance[name]) ** rolls
        print(f"  {name:11s} {chance[name]:5.0%} per roll   {at_least_one:5.1%} chance of at least one per use")
    d = chance["diamond"]
    for uses in (5, 10, 20):
        print(f"chance of NO diamond in {uses} uses: {(1 - d) ** (rolls * uses):.1%}")

    rng = random.Random(1)
    names, weights = list(chance), [chance[n] for n in chance]
    picks = rng.choices(names, weights, k=100_000)
    for n in names:
        share = picks.count(n) / len(picks)
        print(f"  simulated share of {n}: {share:.1%}")
        assert abs(share - chance[n]) < 0.01
    print("OK")


if __name__ == "__main__":
    main()
