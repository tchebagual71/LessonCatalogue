"""Tests for check_doc.py.  Run from the example folder:

    python -m unittest discover -s tests -v
"""
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import check_doc  # noqa: E402


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


class FilledInDoc(unittest.TestCase):
    def test_design_doc_passes(self):
        self.assertEqual(check_doc.check_doc(read("design-doc.md")), [])

    def test_task_list_passes(self):
        self.assertEqual(check_doc.check_tasks(read("tasks.md")), [])

    def test_every_smallest_item_is_covered_by_a_task_and_cuts_stay_parked(self):
        tasks = read("tasks.md").lower()
        for word in ("beam", "boats", "lit time", "wreck", "timer", "list"):
            self.assertIn(word, tasks)
        parked = tasks.split("## parked")[1]
        for word in ("narrow-beam", "weather", "boat types", "upgrades", "phone"):
            self.assertIn(word, parked)


class StagedInflatedDoc(unittest.TestCase):
    def setUp(self):
        self.problems = check_doc.check_doc(read("staged-inflated-doc.md"))

    def test_it_fails_for_the_reasons_the_plan_names(self):
        text = "\n".join(self.problems)
        self.assertIn("core loop is 4 sentences", text)
        self.assertIn("8 player verbs", text)
        self.assertIn("smallest playable version has 11 items", text)
        self.assertIn("only 1 thing(s) cut", text)
        self.assertIn("a risk has no test", text)
        self.assertIn("build first is setup", text)

    def test_word_count_alone_would_not_catch_it(self):
        self.assertFalse(any("one-page limit" in p for p in self.problems))


class BlankTemplate(unittest.TestCase):
    def test_unfilled_template_is_not_accepted(self):
        problems = check_doc.check_doc(read("template.md"))
        self.assertTrue(any("template text" in p for p in problems))
        self.assertTrue(any("'Win' condition is empty" in p for p in problems))


class Rules(unittest.TestCase):
    def good(self):
        return read("design-doc.md")

    def test_missing_section(self):
        text = self.good().replace("## Risks", "## Worries")
        self.assertTrue(any("missing section(s): Risks" in p for p in check_doc.check_doc(text)))

    def test_too_long(self):
        text = self.good() + "\n" + "padding " * 200
        self.assertTrue(any("one-page limit" in p for p in check_doc.check_doc(text)))

    def test_fifth_verb_is_refused(self):
        text = self.good().replace("- Turn the beam right (Right arrow or D)",
                                   "- Turn right (D)\n- Focus (Space)\n- Horn (H)\n- Flare (F)")
        self.assertTrue(any("5 player verbs" in p for p in check_doc.check_doc(text)))

    def test_open_question_is_refused(self):
        text = self.good().replace("- Lose: the third boat hits the reef.", "- Lose: OPEN how do you lose?")
        self.assertTrue(any("OPEN question" in p for p in check_doc.check_doc(text)))

    def test_task_without_test(self):
        text = "### 1. Thing\n- Prompt goal: make a thing\n"
        self.assertEqual(check_doc.check_tasks(text), ["task '1. Thing' has no 'Test:'"])

    def test_too_many_tasks(self):
        text = "".join(f"### {i}. T\n- Prompt goal: x\n- Test: y\n" for i in range(9))
        self.assertTrue(any("9 tasks" in p for p in check_doc.check_tasks(text)))


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "check_doc.py", *args], cwd=HERE,
                              capture_output=True, text=True)

    def test_exit_codes(self):
        self.assertEqual(self.run_cli("design-doc.md", "tasks.md").returncode, 0)
        self.assertEqual(self.run_cli("staged-inflated-doc.md").returncode, 1)
        self.assertEqual(self.run_cli("no-such-file.md").returncode, 2)


if __name__ == "__main__":
    unittest.main()
