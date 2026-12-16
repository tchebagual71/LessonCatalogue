"""Run from the recipe-box folder:  python -m pytest tests -q"""
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

import scale  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, "scale.py", *args], cwd=PROJECT,
                          capture_output=True, text=True, timeout=30)


def load(name):
    return json.loads((PROJECT / "recipes" / name).read_text(encoding="utf-8"))


def test_parse_qty():
    assert scale.parse_qty("2") == 2
    assert scale.parse_qty("3/4") == Fraction(3, 4)
    assert scale.parse_qty("1 1/2") == Fraction(3, 2)


def test_format_qty():
    assert scale.format_qty(Fraction(2)) == "2"
    assert scale.format_qty(Fraction(3, 4)) == "3/4"
    assert scale.format_qty(Fraction(3, 2)) == "1 1/2"
    assert scale.format_qty(Fraction(1, 3)) == "1/3"


def test_scaling_is_exact_not_float():
    scaled = scale.scale_recipe(load("pancakes.json"), 4)
    sugar = scaled["ingredients"][1]
    assert isinstance(sugar["qty"], Fraction)
    assert sugar["qty"] == Fraction(4, 3)
    assert scale.format_ingredient(sugar) == "1 1/3 tbsp sugar"


def test_same_servings_changes_nothing():
    recipe = load("pancakes.json")
    scaled = scale.scale_recipe(recipe, recipe["serves"])
    for before, after in zip(recipe["ingredients"], scaled["ingredients"]):
        if before["qty"] is None:
            assert after["qty"] is None
        else:
            assert after["qty"] == scale.parse_qty(before["qty"])


def test_no_amount_is_left_alone():
    scaled = scale.scale_recipe(load("pancakes.json"), 40)
    assert scale.format_ingredient(scaled["ingredients"][-1]) == "butter, for the pan"


def test_scale_does_not_change_the_original():
    recipe = load("pancakes.json")
    scale.scale_recipe(recipe, 8)
    assert recipe == load("pancakes.json")


def test_command_line_output_for_four():
    result = run("recipes/pancakes.json", "4")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "Pancakes (serves 4, scaled from 3)",
        "  2 cup flour",
        "  1 1/3 tbsp sugar",
        "  2 2/3 tsp baking powder",
        "  1/3 tsp salt",
        "  1 2/3 cup milk",
        "  2 2/3 eggs",
        "  butter, for the pan",
    ]


def test_every_recipe_file_scales():
    for path in sorted((PROJECT / "recipes").glob("*.json")):
        result = run(f"recipes/{path.name}", "5")
        assert result.returncode == 0, (path.name, result.stderr)
        assert "." not in "".join(result.stdout.splitlines()[1:]), "decimal in output"


def test_bad_input_gives_one_sentence_and_exit_1():
    for args in (["recipes/pancakes.json", "0"],
                 ["recipes/pancakes.json", "lots"],
                 ["recipes/nope.json", "4"],
                 ["recipes/pancakes.json"]):
        result = run(*args)
        assert result.returncode == 1, args
        assert "Traceback" not in result.stderr, args
        assert len(result.stdout.strip().splitlines()) == 1, args


def test_only_standard_library_and_project_files():
    """The brief's rule, checked by a machine: every import must be either
    part of Python itself or a file that really exists in this project."""
    import ast
    tree = ast.parse((PROJECT / "scale.py").read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add((node.module or "").split(".")[0])
    for name in names:
        in_python = name in sys.stdlib_module_names
        in_project = (PROJECT / f"{name}.py").exists() or (PROJECT / name).is_dir()
        assert in_python or in_project, f"scale.py imports {name!r}, which does not exist here"
