"""The "before" version: a typical answer to "write me a recipe scaler in Python"
with no other information. It runs, and it is not wrong. It is just not the
program this project wanted: the recipe lives in the code, it asks questions
with input(), and amounts are floats.

Run:  python recipe_scaler.py     (then type a number of servings)
"""


def scale_recipe(ingredients, original_servings, new_servings):
    scale_factor = new_servings / original_servings
    scaled_ingredients = {}
    for name, (amount, unit) in ingredients.items():
        scaled_ingredients[name] = (amount * scale_factor, unit)
    return scaled_ingredients


def main():
    recipe_name = "Pancakes"
    original_servings = 3
    ingredients = {
        "flour": (1.5, "cups"),
        "sugar": (1, "tbsp"),
        "baking powder": (2, "tsp"),
        "salt": (0.25, "tsp"),
        "milk": (1.25, "cups"),
        "eggs": (2, ""),
    }

    new_servings = int(input("How many servings do you want? "))
    scaled = scale_recipe(ingredients, original_servings, new_servings)

    print(f"\n{recipe_name} for {new_servings} servings:")
    for name, (amount, unit) in scaled.items():
        print(f"- {amount} {unit} {name}")


if __name__ == "__main__":
    main()
