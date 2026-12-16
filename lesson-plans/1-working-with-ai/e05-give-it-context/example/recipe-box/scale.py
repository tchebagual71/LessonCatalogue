"""Scale a recipe to a different number of servings.

Usage:  python scale.py RECIPE_FILE SERVINGS
Example: python scale.py recipes/pancakes.json 4
"""
import json
import sys
from fractions import Fraction


def parse_qty(text):
    """Turn "2", "3/4" or "1 1/2" into an exact Fraction."""
    return sum(Fraction(part) for part in text.split())


def format_qty(qty):
    """Turn a Fraction into cookbook form: 2, 3/4, 1 1/2."""
    whole, rest = divmod(qty, 1)
    if rest == 0:
        return str(whole)
    if whole == 0:
        return str(rest)
    return f"{whole} {rest}"


def scale_recipe(recipe, servings):
    """Return a new recipe dict scaled to `servings`. Amounts become Fractions."""
    factor = Fraction(servings, recipe["serves"])
    ingredients = []
    for ing in recipe["ingredients"]:
        qty = ing["qty"]
        scaled = None if qty is None else parse_qty(qty) * factor
        ingredients.append({"qty": scaled, "unit": ing["unit"], "item": ing["item"]})
    return {"name": recipe["name"], "serves": servings, "ingredients": ingredients}


def format_ingredient(ing):
    """One line of the list, for example "1 1/2 cup flour"."""
    if ing["qty"] is None:
        return ing["item"]
    parts = [format_qty(ing["qty"]), ing["unit"], ing["item"]]
    return " ".join(part for part in parts if part)


def fail(message):
    print(message)
    sys.exit(1)


def main():
    if len(sys.argv) != 3:
        fail("Usage: python scale.py RECIPE_FILE SERVINGS")
    path, servings_text = sys.argv[1], sys.argv[2]
    try:
        servings = int(servings_text)
    except ValueError:
        fail(f"Servings must be a whole number, not {servings_text!r}.")
    if servings < 1:
        fail("Servings must be 1 or more.")
    try:
        with open(path, encoding="utf-8") as f:
            recipe = json.load(f)
    except FileNotFoundError:
        fail(f"Cannot find the recipe file: {path}")
    except json.JSONDecodeError as error:
        fail(f"{path} is not valid JSON: {error}")

    scaled = scale_recipe(recipe, servings)
    print(f"{scaled['name']} (serves {servings}, scaled from {recipe['serves']})")
    for ing in scaled["ingredients"]:
        print(f"  {format_ingredient(ing)}")


if __name__ == "__main__":
    main()
