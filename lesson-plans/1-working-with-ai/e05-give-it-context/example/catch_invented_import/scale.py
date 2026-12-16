"""STAGED for the episode: an answer that leans on things that do not exist.

It reads well and follows most of the brief. But it imports `recipe_utils`, a
helper file that was never in the project, and `fracfmt`, a made-up package.
Run it and it stops on the first line that needs them.

Run from the recipe-box folder so it can find the recipes:
    python ../catch_invented_import/scale.py recipes/pancakes.json 4
"""
import sys
from fractions import Fraction

from fracfmt import mixed_number
from recipe_utils import load_recipe, parse_quantity


def scale_recipe(recipe, servings):
    factor = Fraction(servings, recipe["serves"])
    ingredients = []
    for ing in recipe["ingredients"]:
        qty = ing["qty"]
        scaled = None if qty is None else parse_quantity(qty) * factor
        ingredients.append({"qty": scaled, "unit": ing["unit"], "item": ing["item"]})
    return {"name": recipe["name"], "serves": servings, "ingredients": ingredients}


def main():
    recipe = load_recipe(sys.argv[1])
    servings = int(sys.argv[2])
    scaled = scale_recipe(recipe, servings)
    print(f"{scaled['name']} (serves {servings}, scaled from {recipe['serves']})")
    for ing in scaled["ingredients"]:
        if ing["qty"] is None:
            print(f"  {ing['item']}")
        else:
            print(f"  {mixed_number(ing['qty'])} {ing['unit']} {ing['item']}".replace("  ", " "))


if __name__ == "__main__":
    main()
