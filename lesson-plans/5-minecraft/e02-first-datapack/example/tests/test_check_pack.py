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
        self.assertEqual(files, ["data/starter/function/hello.mcfunction",
                                 "data/starter/function/party.mcfunction", "pack.mcmeta"])


class StagedOldAnswer(unittest.TestCase):
    def setUp(self):
        self.problems, _ = check_pack.check_pack(HERE / "catch/starter_pack_from_old_answer")
        self.text = "\n".join(self.problems)

    def test_old_pack_format(self):
        self.assertIn('only "pack_format": 48', self.text)

    def test_plural_functions_folder(self):
        self.assertIn("data/starter/functions is the folder name from before 1.21", self.text)

    def test_leading_slashes(self):
        self.assertEqual(self.text.count("starts with '/'"), 3)

    def test_nothing_else_is_reported(self):
        self.assertEqual(len(self.problems), 5)


class StagedFolderMistakes(unittest.TestCase):
    def test_folder_inside_folder(self):
        problems, _ = check_pack.check_pack(HERE / "catch/folder_mistakes/starter_pack")
        self.assertEqual(len(problems), 1)
        self.assertIn("one folder too deep", problems[0])

    def test_hidden_txt_ending(self):
        problems, _ = check_pack.check_pack(HERE / "catch/folder_mistakes/starter_pack/starter_pack")
        self.assertEqual(len(problems), 1)
        self.assertIn("hello.mcfunction.txt: hidden .txt ending", problems[0])


class Variations(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.pack = self.tmp / "starter_pack"
        shutil.copytree(GOOD, self.pack)
        self.addCleanup(shutil.rmtree, self.tmp)

    def problems(self):
        return "\n".join(check_pack.check_pack(self.pack)[0])

    def set_pack(self, **fields):
        (self.pack / "pack.mcmeta").write_text(json.dumps({"pack": {"description": "x", **fields}}), encoding="utf-8")

    def test_old_answer_with_only_the_folder_name_fixed_still_fails(self):
        old = self.tmp / "old"
        shutil.copytree(HERE / "catch/starter_pack_from_old_answer", old)
        (old / "data/starter/functions").rename(old / "data/starter/function")
        self.assertEqual(len(check_pack.check_pack(old)[0]), 4)  # pack_format + 3 slashes

    def test_major_minor_pair_is_accepted(self):
        self.set_pack(min_format=[129, 0], max_format=[129, 0])
        self.assertEqual(self.problems(), "")

    def test_a_range_that_includes_129_is_accepted(self):
        self.set_pack(min_format=120, max_format=130)
        self.assertEqual(self.problems(), "")

    def test_a_range_that_misses_129_is_a_problem(self):
        self.set_pack(min_format=88, max_format=94)
        self.assertIn("does not include 129", self.problems())

    def test_broken_json(self):
        (self.pack / "pack.mcmeta").write_text('{"pack": {"description": "x",}}', encoding="utf-8")
        self.assertIn("not valid JSON", self.problems())

    def test_mcmeta_txt(self):
        (self.pack / "pack.mcmeta").rename(self.pack / "pack.mcmeta.txt")
        self.assertIn("hidden .txt ending", self.problems())

    def test_capital_letters_in_a_function_name(self):
        (self.pack / "data/starter/function/Hello2.mcfunction").write_text("say hi\n", encoding="utf-8")
        self.assertIn("only lowercase", self.problems())

    def test_not_a_folder(self):
        self.assertIn("is not a folder", check_pack.check_pack(self.tmp / "nope")[0][0])


if __name__ == "__main__":
    unittest.main()
