"""STAGED EXAMPLE OF THE CATCH. Do not use this one for real shopping.

This is the kind of first draft an AI often writes for "merge the grocery
list". It runs without errors and the output looks tidy, but it has two bugs:

  1. It adds quantities by item name and ignores the unit, so 200 g of flour
     plus 1 cup of flour becomes "201 g", and 300 g of rice plus 0.4 kg of
     rice becomes "300.4 g".
  2. It uses the item name exactly as typed, so "eggs" and "Eggs" are listed
     as two separate items.

Compare with meal_planner.py:
    python first_draft_planner.py --recipes check_recipes.json --days 2 --seed 1
    python meal_planner.py        --recipes check_recipes.json --days 2 --seed 1
"""

import argparse
import json
import random

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def merge_ingredients(week):
    totals = {}
    for recipe in week:
        for ing in recipe["ingredients"]:
            item = ing["item"]                      # BUG 2: "Eggs" != "eggs"
            if item not in totals:
                totals[item] = {"quantity": 0, "unit": ing.get("unit", "")}
            totals[item]["quantity"] += ing["quantity"]   # BUG 1: unit never checked
    return totals


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipes", default="recipes.json")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    with open(args.recipes, encoding="utf-8") as f:
        recipes = json.load(f)["recipes"]

    rng = random.Random(args.seed)
    while True:
        week = rng.sample(recipes, args.days)
        if any(r.get("vegetarian") for r in week):
            break

    print("Dinners:")
    for i, recipe in enumerate(week):
        print(f"  {DAY_NAMES[i % 7]}  {recipe['name']}")
    print()
    print("Grocery list:")
    for item, total in sorted(merge_ingredients(week).items()):
        print(f"  {item}: {total['quantity']:g} {total['unit']}".rstrip())


if __name__ == "__main__":
    main()
