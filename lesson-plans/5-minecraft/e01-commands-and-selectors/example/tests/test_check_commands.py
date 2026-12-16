"""Run from the example folder:  python -m unittest discover -s tests -v"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_commands  # noqa: E402


def kinds(path):
    return check_commands.check_text((HERE / path).read_text(encoding="utf-8"))


class ReferenceCommands(unittest.TestCase):
    def test_no_problems(self):
        self.assertEqual([f for f in kinds("commands.txt") if f[1] == "PROBLEM"], [])

    def test_only_the_deliberate_bare_at_e_lines_warn(self):
        text = (HERE / "commands.txt").read_text(encoding="utf-8").splitlines()
        warned = [text[n - 1] for n, kind, _ in kinds("commands.txt") if kind == "warning"]
        self.assertEqual(warned, ["/execute if entity @e", "/effect give @e minecraft:glowing 5"])


class StagedSlips(unittest.TestCase):
    def setUp(self):
        self.text = (HERE / "catch/ai-slips.txt").read_text(encoding="utf-8").splitlines()
        self.found = kinds("catch/ai-slips.txt")

    def messages_for(self, start):
        return " | ".join(m for n, _, m in self.found if self.text[n - 1].startswith(start))

    def test_old_item_nbt(self):
        self.assertIn("before 1.20.5", self.messages_for("/give @p diamond_sword{"))

    def test_quoted_json_text(self):
        msg = self.messages_for("/give @p minecraft:diamond_sword[")
        self.assertIn("before 1.21.5", msg)
        self.assertNotIn("1.20.5.", msg)  # square brackets are right; only the quoting is old

    def test_bedrock_selector_and_effect(self):
        msg = self.messages_for("/effect @e[type=cow,r=15,c=3]")
        self.assertIn("'r='", msg)
        self.assertIn("'c='", msg)
        self.assertIn("effect give", msg)

    def test_exact_distance_is_a_warning_not_a_problem(self):
        hits = [(k, m) for n, k, m in self.found if "distance=10," in self.text[n - 1]]
        self.assertEqual([k for k, _ in hits], ["warning"])
        self.assertIn("distance=..10", hits[0][1])

    def test_every_staged_command_is_flagged(self):
        commands = {n for n, line in enumerate(self.text, 1) if line.startswith("/")}
        self.assertEqual(commands, {n for n, _, _ in self.found})


class SingleLines(unittest.TestCase):
    def test_say_with_an_apostrophe_is_fine(self):
        self.assertEqual(check_commands.check_line("/say It's \"fine\""), ([], []))

    def test_more_than_five_blocks_away_is_fine(self):
        self.assertEqual(check_commands.check_line(
            "/effect give @e[type=minecraft:pig,distance=5..] minecraft:glowing 10"), ([], []))

    def test_components_are_not_mistaken_for_nbt(self):
        self.assertEqual(check_commands.check_line(
            '/give @s minecraft:stick[minecraft:custom_name={text:"Magic Wand"}]'), ([], []))


if __name__ == "__main__":
    unittest.main()
