"""Pick a week of dinners from your own recipes file and print one grocery list.

Usage:
    python meal_planner.py                       # 7 dinners from recipes.json
    python meal_planner.py --seed 7              # the same week every time
    python meal_planner.py --days 5 --veg 2      # 5 dinners, at least 2 vegetarian
    python meal_planner.py --recipes check_recipes.json --days 2

Standard library only.
"""

import argparse
import json
import random
import sys

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Units we know how to add together. Each maps to (family, how many base units).
# Amounts are only ever added inside one family: grams never meet millilitres.
UNITS = {
    "g": ("mass", 1),
    "kg": ("mass", 1000),
    "ml": ("volume", 1),
    "l": ("volume", 1000),
    "tsp": ("spoons", 1),
    "tbsp": ("spoons", 3),
}
BASE_UNIT = {"mass": "g", "volume": "ml", "spoons": "tsp"}


class PlanError(Exception):
    """A problem the user can fix: bad file, impossible rules."""


# ---------- loading ----------

def load_recipes(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise PlanError(f"Cannot find the recipes file: {path}")
    except json.JSONDecodeError as e:
        raise PlanError(f"{path} is not valid JSON (line {e.lineno}): {e.msg}")

    recipes = data.get("recipes") if isinstance(data, dict) else None
    if not isinstance(recipes, list) or not recipes:
        raise PlanError(f'{path} needs a "recipes" list with at least one recipe.')

    for r in recipes:
        name = r.get("name", "(no name)")
        if not r.get("name") or not isinstance(r.get("ingredients"), list):
            raise PlanError(f'Recipe {name!r} needs a "name" and an "ingredients" list.')
        for ing in r["ingredients"]:
            qty = ing.get("quantity")
            if not ing.get("item") or isinstance(qty, bool) or not isinstance(qty, (int, float)) or qty <= 0:
                raise PlanError(
                    f"Recipe {name!r}: every ingredient needs an item and a quantity above 0. Problem: {ing}"
                )
    return recipes


# ---------- choosing the week ----------

def rules_broken(week, min_veg):
    """Return a list of the rules this week breaks. An empty list means it is fine."""
    problems = []
    names = [r["name"] for r in week]
    if len(set(names)) != len(names):
        problems.append("a dinner is repeated")
    veg = sum(1 for r in week if r.get("vegetarian"))
    if veg < min_veg:
        problems.append(f"only {veg} vegetarian night(s), wanted {min_veg}")
    for today, tomorrow in zip(week, week[1:]):
        if today.get("main") and today.get("main") == tomorrow.get("main"):
            problems.append(f"{today['main']} two nights running")
    return problems


def pick_week(recipes, days=7, min_veg=1, seed=None, tries=2000):
    """Shuffle, take the first `days` recipes, and keep trying until the rules pass."""
    if days < 1:
        raise PlanError("Ask for at least 1 day.")
    if len(recipes) < days:
        raise PlanError(
            f"You asked for {days} dinners with no repeats but the file has only {len(recipes)} recipes."
        )
    veg_available = sum(1 for r in recipes if r.get("vegetarian"))
    if veg_available < min_veg:
        raise PlanError(
            f"You asked for {min_veg} vegetarian night(s) but the file has only {veg_available} vegetarian recipes."
        )
    rng = random.Random(seed)
    for _ in range(tries):
        week = rng.sample(recipes, days)
        if not rules_broken(week, min_veg):
            return week
    raise PlanError(f"No week fits the rules after {tries} tries. Add recipes or relax a rule.")


# ---------- the grocery list ----------

def clean_name(item):
    """'  Eggs ' and 'eggs' are the same thing on a shopping list."""
    return " ".join(str(item).lower().split())


def merge_ingredients(week):
    """Add up ingredients across recipes.

    Returns {item: {group: amount}} where group is a unit family ("mass",
    "volume", "spoons"), "count" for things with no unit, or the unit's own
    name ("can", "cup", "clove") when we have no safe conversion for it.
    """
    totals = {}
    for recipe in week:
        for ing in recipe["ingredients"]:
            item = clean_name(ing["item"])
            unit = clean_name(ing.get("unit") or "")
            qty = ing["quantity"]
            if unit in UNITS:
                group, factor = UNITS[unit]
                qty = qty * factor
            elif unit in ("", "each"):
                group = "count"
            else:
                group = unit
            by_group = totals.setdefault(item, {})
            by_group[group] = by_group.get(group, 0) + qty
    return totals


def tidy_number(x):
    x = round(x, 2)
    return str(int(x)) if x == int(x) else str(x)


def format_amount(group, qty):
    if group == "count":
        return tidy_number(qty)
    if group == "mass":
        return f"{tidy_number(qty / 1000)} kg" if qty >= 1000 else f"{tidy_number(qty)} g"
    if group == "volume":
        return f"{tidy_number(qty / 1000)} l" if qty >= 1000 else f"{tidy_number(qty)} ml"
    if group == "spoons":
        return f"{tidy_number(qty / 3)} tbsp" if qty >= 3 else f"{tidy_number(qty)} tsp"
    return f"{tidy_number(qty)} {group}"


def grocery_lines(totals):
    """One line per item. Amounts that cannot be added are joined with ' + ' and flagged."""
    lines = []
    for item in sorted(totals):
        parts = [format_amount(group, qty) for group, qty in sorted(totals[item].items())]
        line = f"{item}: {' + '.join(parts)}"
        if len(parts) > 1:
            line += "   <-- different kinds of unit, not added together"
        lines.append(line)
    return lines


def possible_duplicates(totals):
    """Names that differ only by a final s or es: probably one item typed two ways."""
    names = set(totals)
    pairs = []
    for name in sorted(names):
        for plural in (name + "s", name + "es"):
            if plural in names:
                pairs.append((name, plural))
    return pairs


# ---------- printing ----------

def build_report(week, seed):
    out = [f"Dinners (seed {seed}):"]
    for i, recipe in enumerate(week):
        day = DAY_NAMES[i % 7]
        veg = "  (vegetarian)" if recipe.get("vegetarian") else ""
        out.append(f"  {day}  {recipe['name']}{veg}")
    totals = merge_ingredients(week)
    out.append("")
    out.append(f"Grocery list ({len(totals)} items):")
    out.extend(f"  {line}" for line in grocery_lines(totals))
    for a, b in possible_duplicates(totals):
        out.append(f"  Check: '{a}' and '{b}' look like the same item spelled two ways.")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pick a week of dinners and print one grocery list.")
    parser.add_argument("--recipes", default="recipes.json", help="your recipes file (default: recipes.json)")
    parser.add_argument("--days", type=int, default=7, help="how many dinners (default: 7)")
    parser.add_argument("--veg", type=int, default=1, help="minimum vegetarian nights (default: 1)")
    parser.add_argument("--seed", type=int, default=None, help="same seed, same week")
    args = parser.parse_args(argv)

    seed = args.seed if args.seed is not None else random.randrange(1, 10000)
    try:
        recipes = load_recipes(args.recipes)
        week = pick_week(recipes, days=args.days, min_veg=args.veg, seed=seed)
    except PlanError as e:
        print(f"Problem: {e}", file=sys.stderr)
        return 1
    print(build_report(week, seed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
