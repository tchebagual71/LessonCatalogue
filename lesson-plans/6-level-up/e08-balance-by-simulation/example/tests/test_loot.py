"""Tests for the loot simulation.  Run from the example folder:

    python -m unittest discover -s tests -v

Three kinds of check: the rule itself, the simulation against exact arithmetic,
and the staged AI formulas (which must be shown to be wrong).
"""
import random
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ai_claims_wrong as ai   # noqa: E402
import exact                   # noqa: E402
import loot                    # noqa: E402


class TheRule(unittest.TestCase):
    def test_twentieth_dry_chest_is_guaranteed(self):
        never = random.Random(1)
        never.random = lambda: 0.999          # the dice always miss
        self.assertFalse(loot.open_chest(never, dry_streak=18))
        self.assertTrue(loot.open_chest(never, dry_streak=19))

    def test_nobody_waits_longer_than_the_pity_chest(self):
        s = loot.simulate(players=5000, seed=3)
        self.assertEqual(max(s["waits"]), 20)
        self.assertEqual(min(s["waits"]), 1)

    def test_fifty_chests_always_give_at_least_two(self):
        s = loot.simulate(players=5000, seed=4)
        self.assertGreaterEqual(s["min_count"], 2)

    def test_no_pity_means_long_waits_exist(self):
        s = loot.simulate(players=5000, pity_at=0, seed=5)
        self.assertGreater(max(s["waits"]), 20)
        self.assertEqual(s["pity_share"], 0)

    def test_same_seed_same_result(self):
        self.assertEqual(loot.simulate(players=500, seed=11), loot.simulate(players=500, seed=11))
        self.assertNotEqual(loot.simulate(players=500, seed=11)["waits"],
                            loot.simulate(players=500, seed=12)["waits"])

    def test_impossible_settings_are_refused(self):
        with self.assertRaises(ValueError):
            loot.simulate(players=10, drop_rate=0, pity_at=0)


class ExactAnswers(unittest.TestCase):
    """The exact module, checked against arithmetic done a second way."""

    def test_wait_chances_add_up_to_one(self):
        self.assertEqual(sum(exact.wait_distribution().values()), 1)
        self.assertEqual(sum(exact.count_distribution().values()), 1)

    def test_mean_wait_closed_form(self):
        # (1 - (1-p)^N) / p, for p = 1/20 and N = 20
        p = Fraction(1, 20)
        self.assertEqual(exact.mean_wait(), (1 - (1 - p) ** 20) / p)
        self.assertAlmostEqual(float(exact.mean_wait()), 12.8303, places=4)

    def test_pity_share_is_nineteen_misses(self):
        self.assertEqual(exact.pity_share(), Fraction(19, 20) ** 19)
        self.assertAlmostEqual(float(exact.pity_share()), 0.377354, places=6)

    def test_at_least_one_in_ten(self):
        # Pity cannot trigger inside 10 chests, so this is the plain formula.
        self.assertEqual(exact.at_least_one(10), 1 - Fraction(19, 20) ** 10)
        self.assertAlmostEqual(float(exact.at_least_one(10)), 0.401263, places=6)

    def test_fifty_chests_never_give_zero_or_one(self):
        dist = exact.count_distribution(50)
        self.assertEqual(min(dist), 2)
        self.assertAlmostEqual(float(exact.mean_count(50)), 3.5890, places=4)

    def test_without_pity_it_is_the_textbook_binomial(self):
        dist = exact.count_distribution(50, pity_at=0)
        self.assertEqual(dist[0], Fraction(19, 20) ** 50)
        self.assertEqual(exact.mean_count(50, pity_at=0), Fraction(5, 2))


class SimulationMatchesExact(unittest.TestCase):
    """200,000 fake players should land close to the exact values."""

    @classmethod
    def setUpClass(cls):
        cls.s = loot.simulate(players=200_000, seed=99)

    def test_mean_wait(self):
        self.assertAlmostEqual(self.s["mean_wait"], float(exact.mean_wait()), delta=0.1)

    def test_pity_share(self):
        self.assertAlmostEqual(self.s["pity_share"], float(exact.pity_share()), delta=0.01)

    def test_at_least_one_in_ten(self):
        self.assertAlmostEqual(self.s["early_share"], float(exact.at_least_one(10)), delta=0.01)

    def test_mean_count(self):
        self.assertAlmostEqual(self.s["mean_count"], float(exact.mean_count()), delta=0.03)

    def test_whole_wait_distribution(self):
        dist = exact.wait_distribution()
        n = len(self.s["waits"])
        for k, chance in dist.items():
            seen = self.s["waits"].count(k) / n
            self.assertAlmostEqual(seen, float(chance), delta=0.005, msg=f"wait of {k}")


class StagedAiClaimsAreWrong(unittest.TestCase):
    """If one of these ever fails, a staged claim has stopped being wrong."""

    def test_mean_wait_claim(self):
        self.assertEqual(ai.claimed_mean_wait(), 20)
        self.assertGreater(ai.claimed_mean_wait() - float(exact.mean_wait()), 7)

    def test_pity_share_claim(self):
        self.assertLess(ai.claimed_pity_share(), 1e-20)
        self.assertGreater(float(exact.pity_share()), 0.37)

    def test_at_least_one_claim(self):
        self.assertAlmostEqual(ai.claimed_at_least_one(10), 0.5)
        self.assertLess(float(exact.at_least_one(10)), 0.41)

    def test_count_claims(self):
        self.assertAlmostEqual(ai.claimed_mean_count(), 2.5)
        self.assertGreater(float(exact.mean_count()), 3.5)
        self.assertAlmostEqual(ai.claimed_none(), 0.0769, places=4)
        self.assertEqual(exact.at_least_one(50), 1)


class Histogram(unittest.TestCase):
    def test_bars_and_percentages(self):
        text = loot.histogram([1, 1, 1, 2, 4], width=6)
        lines = text.splitlines()
        self.assertEqual(len(lines), 4)                 # 1, 2, 3 (empty), 4
        self.assertIn("######", lines[0])
        self.assertIn("60.0%", lines[0])
        self.assertIn("0.0%", lines[2])

    def test_long_tail_is_folded(self):
        text = loot.histogram(list(range(1, 101)), max_rows=10)
        self.assertEqual(len(text.splitlines()), 10)
        self.assertIn("10+", text.splitlines()[-1])
        self.assertIn("91.0%", text.splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
