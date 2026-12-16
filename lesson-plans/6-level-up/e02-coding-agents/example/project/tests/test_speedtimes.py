import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from speedtimes import best_time, format_time, parse_time  # noqa: E402


class FormatTime(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(format_time(0), "0:00.000")

    def test_under_a_minute(self):
        self.assertEqual(format_time(7_050), "0:07.050")

    def test_minutes(self):
        self.assertEqual(format_time(65_230), "1:05.230")

    def test_negative_is_an_error(self):
        with self.assertRaises(ValueError):
            format_time(-1)

    def test_an_hour_or_more_shows_hours(self):
        self.assertEqual(format_time(3_600_000), "1:00:00.000")
        self.assertEqual(format_time(3_665_230), "1:01:05.230")


class ParseTime(unittest.TestCase):
    def test_minutes(self):
        self.assertEqual(parse_time("1:05.230"), 65_230)

    def test_rubbish_is_an_error(self):
        for text in ["", "abc", "1:75.000", "1:05", "1:05.2"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_time(text)

    def test_hours(self):
        self.assertEqual(parse_time("1:01:05.230"), 3_665_230)
        with self.assertRaises(ValueError):
            parse_time("1:75:05.230")


class RoundTrip(unittest.TestCase):
    def test_format_then_parse_gives_the_same_number(self):
        for ms in [0, 999, 59_999, 60_000, 3_599_999, 3_600_000, 86_399_999]:
            with self.subTest(ms=ms):
                self.assertEqual(parse_time(format_time(ms)), ms)


class BestTime(unittest.TestCase):
    def test_picks_the_fastest(self):
        self.assertEqual(best_time(["2:10.500", "1:59.999", "2:00.000"]), "1:59.999")

    def test_works_across_the_hour_mark(self):
        self.assertEqual(best_time(["1:00:00.000", "59:59.999"]), "59:59.999")
        self.assertEqual(best_time(["1:10:00.000", "1:02:03.004"]), "1:02:03.004")

    def test_empty_list_is_an_error(self):
        with self.assertRaises(ValueError):
            best_time([])


if __name__ == "__main__":
    unittest.main()
