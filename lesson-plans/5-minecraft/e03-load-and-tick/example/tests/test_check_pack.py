"""Run from the example folder:  python -m unittest discover -s tests -v"""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_pack  # noqa: E402

GOOD = HERE / "starter_pack"


class ReferencePack(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(check_pack.check_pack(GOOD), ([], []))

    def test_every_json_file_parses(self):
        for f in HERE.rglob("*"):
            if f.is_file() and (f.suffix == ".json" or f.name == "pack.mcmeta"):
                json.loads(f.read_text(encoding="utf-8"))

    def test_tree_is_exactly_what_the_plan_shows(self):
        files = sorted(p.relative_to(GOOD).as_posix() for p in GOOD.rglob("*") if p.is_file())
        self.assertEqual(files, [
            "data/minecraft/tags/function/load.json",
            "data/minecraft/tags/function/tick.json",
            "data/starter/function/hello.mcfunction",
            "data/starter/function/load.mcfunction",
            "data/starter/function/party.mcfunction",
            "data/starter/function/tick.mcfunction",
            "pack.mcmeta",
        ])

    def test_tags_point_at_the_two_functions(self):
        for name in ("load", "tick"):
            tag = json.loads((GOOD / f"data/minecraft/tags/function/{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(tag, {"values": [f"starter:{name}"]})


class StagedOldTagFolder(unittest.TestCase):
    def test_caught(self):
        problems, warnings = check_pack.check_pack(HERE / "catch/starter_pack_old_tag_folder")
        self.assertEqual(len(problems), 1)
        self.assertIn("data/minecraft/tags/functions is the folder name from before 1.21", problems[0])
        # and it says what the effect is: nothing runs load or tick
        self.assertEqual(len(warnings), 2)
        self.assertTrue(all("nothing runs it by itself" in w for w in warnings))


class StagedWrongNamespace(unittest.TestCase):
    def test_caught(self):
        problems, warnings = check_pack.check_pack(HERE / "catch/starter_pack_wrong_namespace")
        self.assertEqual(len(problems), 1)
        self.assertIn("makes the tag #starter:tick", problems[0])
        self.assertIn("data/minecraft/tags/function/tick.json", problems[0])
        self.assertEqual(len(warnings), 1)
        self.assertIn("tick.mcfunction is named tick", warnings[0])


class Variations(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.pack = self.tmp / "starter_pack"
        shutil.copytree(GOOD, self.pack)
        self.addCleanup(shutil.rmtree, self.tmp)
        self.tick = self.pack / "data/starter/function/tick.mcfunction"

    def test_staged_at_s_tick_is_warned_about(self):
        shutil.copy(HERE / "catch/tick_with_at_s.mcfunction", self.tick)
        problems, warnings = check_pack.check_pack(self.pack)
        self.assertEqual(problems, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("@s is nobody", warnings[0])

    def test_execute_as_makes_at_s_fine(self):
        self.tick.write_text("execute as @a run xp add @s 1 points\n", encoding="utf-8")
        self.assertEqual(check_pack.check_pack(self.pack), ([], []))

    def test_too_loud_tick_is_valid_layout(self):
        # The checker cannot know a tick function does too much. That is a judgement call.
        shutil.copy(HERE / "catch/tick_too_loud.mcfunction", self.tick)
        self.assertEqual(check_pack.check_pack(self.pack), ([], []))

    def test_tag_that_lists_a_missing_function(self):
        (self.pack / "data/minecraft/tags/function/tick.json").write_text(
            '{"values": ["starter:tik"]}', encoding="utf-8")
        problems, _ = check_pack.check_pack(self.pack)
        self.assertIn("lists starter:tik, but there is no such function file", problems[0])

    def test_broken_tag_json(self):
        (self.pack / "data/minecraft/tags/function/load.json").write_text('{"values": ["starter:load",]}', encoding="utf-8")
        self.assertIn("not valid JSON", check_pack.check_pack(self.pack)[0][0])

    def test_slash_in_tick(self):
        self.tick.write_text("/xp add @a 1 points\n", encoding="utf-8")
        self.assertIn("starts with '/'", check_pack.check_pack(self.pack)[0][0])


if __name__ == "__main__":
    unittest.main()
