"""Run from the example folder:  python -m pytest tests -q"""

import json
import sys
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))

import first_draft_planner  # noqa: E402
import meal_planner as mp  # noqa: E402


def recipe(name, ingredients, vegetarian=False, main=None):
    return {"name": name, "vegetarian": vegetarian, "main": main or name, "ingredients": ingredients}


def ing(item, quantity, unit=None):
    d = {"item": item, "quantity": quantity}
    if unit:
        d["unit"] = unit
    return d


# ----- the grocery list -----

def test_same_unit_is_added():
    week = [recipe("a", [ing("rice", 300, "g")]), recipe("b", [ing("rice", 200, "g")])]
    assert mp.grocery_lines(mp.merge_ingredients(week)) == ["rice: 500 g"]


def test_grams_and_kilograms_are_converted_then_added():
    week = [recipe("a", [ing("rice", 300, "g")]), recipe("b", [ing("rice", 0.4, "kg")])]
    assert mp.grocery_lines(mp.merge_ingredients(week)) == ["rice: 700 g"]


def test_large_amounts_are_shown_in_the_bigger_unit():
    week = [recipe("a", [ing("milk", 500, "ml")]), recipe("b", [ing("milk", 1, "l")])]
    assert mp.grocery_lines(mp.merge_ingredients(week)) == ["milk: 1.5 l"]


def test_teaspoons_and_tablespoons():
    week = [recipe("a", [ing("olive oil", 1, "tbsp")]), recipe("b", [ing("olive oil", 2, "tsp")])]
    assert mp.grocery_lines(mp.merge_ingredients(week)) == ["olive oil: 1.67 tbsp"]


def test_grams_are_never_added_to_cups():
    week = [recipe("a", [ing("flour", 200, "g")]), recipe("b", [ing("flour", 1, "cup")])]
    lines = mp.grocery_lines(mp.merge_ingredients(week))
    assert len(lines) == 1
    assert "200 g" in lines[0] and "1 cup" in lines[0]
    assert "201" not in lines[0]
    assert "not added together" in lines[0]


def test_eggs_with_different_capitals_are_one_line():
    week = [recipe("a", [ing("eggs", 2)]), recipe("b", [ing(" Eggs ", 3)])]
    assert mp.grocery_lines(mp.merge_ingredients(week)) == ["eggs: 5"]


def test_singular_and_plural_are_reported_not_guessed():
    week = [recipe("a", [ing("tomato", 2)]), recipe("b", [ing("tomatoes", 2)])]
    totals = mp.merge_ingredients(week)
    assert mp.possible_duplicates(totals) == [("tomato", "tomatoes")]


def test_check_file_matches_the_sum_done_by_hand():
    recipes = mp.load_recipes(EXAMPLE / "check_recipes.json")
    lines = mp.grocery_lines(mp.merge_ingredients(recipes))
    assert lines == [
        "eggs: 5",
        "flour: 1 cup + 200 g   <-- different kinds of unit, not added together",
        "milk: 1.5 l",
        "rice: 700 g",
    ]


def test_the_staged_first_draft_really_has_both_bugs():
    recipes = json.loads((EXAMPLE / "check_recipes.json").read_text(encoding="utf-8"))["recipes"]
    totals = first_draft_planner.merge_ingredients(recipes)
    assert totals["flour"] == {"quantity": 201, "unit": "g"}      # grams + cups
    assert totals["rice"]["quantity"] == pytest.approx(300.4)     # g + kg, not converted
    assert "eggs" in totals and "Eggs" in totals                  # listed twice


# ----- choosing the week -----

@pytest.fixture(scope="module")
def recipes():
    return mp.load_recipes(EXAMPLE / "recipes.json")


@pytest.mark.parametrize("seed", range(1, 201))
def test_every_week_follows_the_rules(recipes, seed):
    week = mp.pick_week(recipes, days=7, min_veg=1, seed=seed)
    assert len(week) == 7
    assert mp.rules_broken(week, 1) == []


def test_same_seed_same_week(recipes):
    a = [r["name"] for r in mp.pick_week(recipes, seed=7)]
    b = [r["name"] for r in mp.pick_week(recipes, seed=7)]
    assert a == b


def test_more_vegetarian_nights_can_be_asked_for(recipes):
    week = mp.pick_week(recipes, days=7, min_veg=4, seed=3)
    assert sum(1 for r in week if r["vegetarian"]) >= 4


def test_rules_broken_spots_each_rule():
    a = recipe("a", [], main="chicken")
    b = recipe("b", [], main="chicken")
    problems = mp.rules_broken([a, b, a], 1)
    assert any("repeated" in p for p in problems)
    assert any("vegetarian" in p for p in problems)
    assert any("two nights running" in p for p in problems)


def test_too_few_recipes_is_a_clear_error():
    with pytest.raises(mp.PlanError, match="only 2 recipes"):
        mp.pick_week(mp.load_recipes(EXAMPLE / "check_recipes.json"), days=7)


def test_too_few_vegetarian_recipes_is_a_clear_error():
    rs = [recipe("a", []), recipe("b", [])]
    with pytest.raises(mp.PlanError, match="vegetarian"):
        mp.pick_week(rs, days=2, min_veg=1)


# ----- bad files -----

def test_missing_file(tmp_path):
    with pytest.raises(mp.PlanError, match="Cannot find"):
        mp.load_recipes(tmp_path / "nope.json")


def test_broken_json(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text('{"recipes": [', encoding="utf-8")
    with pytest.raises(mp.PlanError, match="not valid JSON"):
        mp.load_recipes(p)


def test_quantity_must_be_a_positive_number(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"recipes": [recipe("a", [ing("eggs", "two")])]}), encoding="utf-8")
    with pytest.raises(mp.PlanError, match="quantity"):
        mp.load_recipes(p)


def test_command_line_runs_and_reports_problems(capsys):
    assert mp.main(["--recipes", str(EXAMPLE / "recipes.json"), "--seed", "7"]) == 0
    out = capsys.readouterr().out
    assert "Dinners (seed 7):" in out and "Grocery list" in out
    assert mp.main(["--recipes", str(EXAMPLE / "check_recipes.json")]) == 1
    assert "Problem:" in capsys.readouterr().err
