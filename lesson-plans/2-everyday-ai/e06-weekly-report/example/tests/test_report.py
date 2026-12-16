"""Run from the example folder:  python -m pytest tests -q"""

import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import report  # noqa: E402
import report_staged_bug  # noqa: E402

TINY = HERE / "data" / "tiny.csv"
FULL = HERE / "data" / "signups.csv"


def write(tmp_path, text):
    p = tmp_path / "in.csv"
    p.write_text(text, encoding="utf-8")
    return p


def test_tiny_file_matches_the_sum_done_by_hand():
    rows, skipped = report.read_rows(TINY)
    s = report.build_summary(rows)
    assert s["this_week"] == date(2026, 11, 30)
    assert s["this_total"] == 5 + 6 + 4
    assert s["last_total"] == 4 + 6
    assert s["change"] == "up 50.0% (+5)"
    assert len(rows) == 5 and len(skipped) == 1


def test_total_row_is_left_out_and_listed():
    _rows, skipped = report.read_rows(TINY)
    line, reason, raw = skipped[0]
    assert line == 8 and "total" in reason and raw == "2026-12-06,Week total,15"


def test_blank_and_repeated_header_and_bad_rows(tmp_path):
    p = write(tmp_path, "date,session,signups\n2026-11-30,A,3\n\n,,\n"
                        "date,session,signups\n30/11/2026,A,2\n2026-12-01,A,lots\n"
                        "2026-12-01,A,-4\n2026-12-01,,4\n2026-12-01,B\n2026-12-02,B,5\n")
    rows, skipped = report.read_rows(p)
    assert [(str(d), s, n) for d, s, n in rows] == [("2026-11-30", "A", 3), ("2026-12-02", "B", 5)]
    reasons = [r for _l, r, _raw in skipped]
    assert len(skipped) == 6
    assert reasons[0] == "repeated header row"
    assert "not YYYY-MM-DD" in reasons[1] and "not a whole number" in reasons[2]


def test_missing_column_is_an_error(tmp_path):
    p = write(tmp_path, "date,session\n2026-11-30,A\n")
    try:
        report.read_rows(p)
    except ValueError as err:
        assert "signups" in str(err)
    else:
        raise AssertionError("expected ValueError")


def test_change_wording():
    assert report.describe_change(15, 10) == "up 50.0% (+5)"
    assert report.describe_change(5, 10) == "down 50.0% (-5)"
    assert report.describe_change(10, 10) == "no change"
    assert report.describe_change(0, 10) == "down 100.0% (-10)"
    assert report.describe_change(7, 0).startswith("up from 0")
    assert report.describe_change(0, 0) == "no change (0 both weeks)"


def test_week_after_a_missing_week_compares_with_zero():
    rows, _ = report.read_rows(FULL)
    s = report.build_summary(rows, date(2026, 11, 18))  # any day in the week works
    assert s["this_week"] == date(2026, 11, 16)
    assert s["last_week"] == date(2026, 11, 9)
    assert (s["this_total"], s["last_total"]) == (33, 0)
    assert s["change"].startswith("up from 0")


def test_chart_has_eight_weeks_including_the_empty_one():
    rows, _ = report.read_rows(FULL)
    s = report.build_summary(rows)
    assert len(s["chart"]) == 8
    assert dict(s["chart"])[date(2026, 11, 9)] == 0
    assert s["chart"][-1] == (date(2026, 11, 30), 44)


def test_full_file_numbers_and_new_session():
    rows, skipped = report.read_rows(FULL)
    s = report.build_summary(rows)
    assert (s["this_total"], s["last_total"], s["change"]) == (44, 28, "up 57.1% (+16)")
    new = [x for x in s["sessions"] if x["name"] == "Open Table Wednesday"][0]
    assert new["last"] == 0 and new["change"].startswith("up from 0")
    assert sum(x["this"] for x in s["sessions"]) == s["this_total"]
    assert len(skipped) == 1


def test_command_writes_a_self_contained_page(tmp_path, capsys):
    out = tmp_path / "r.html"
    assert report.main([str(FULL), "--out", str(out)]) == 0
    page = out.read_text(encoding="utf-8")
    assert "<svg" in page and 'id="total">44<' in page and "Rows left out" in page
    assert "http://" not in page and "https://" not in page and "<script" not in page
    assert "Wrote" in capsys.readouterr().out
    again = tmp_path / "r2.html"
    report.main([str(FULL), "--out", str(again)])
    assert again.read_text(encoding="utf-8") == page  # same input, same output


def test_html_escapes_session_names(tmp_path):
    p = write(tmp_path, "date,session,signups\n2026-11-30,<b>Bold & Co</b>,3\n")
    out = tmp_path / "r.html"
    report.main([str(p), "--out", str(out)])
    page = out.read_text(encoding="utf-8")
    assert "<b>Bold" not in page and "&lt;b&gt;Bold &amp; Co" in page


def test_bad_inputs_give_a_message_not_a_traceback(tmp_path, capsys):
    assert report.main([str(tmp_path / "nope.csv")]) == 1
    assert report.main([str(FULL), "--week", "tuesday"]) == 2
    assert "Could not make the report" in capsys.readouterr().err


# The staged version really has the three bugs the episode shows.

def test_staged_bug_doubles_the_total():
    rows, skipped = report_staged_bug.read_rows(TINY)
    s = report_staged_bug.build_summary(rows)
    assert s["this_total"] == 30 and skipped == []


def test_staged_bug_compares_with_the_wrong_week_and_says_zero_percent():
    rows, _ = report_staged_bug.read_rows(FULL)
    s = report_staged_bug.build_summary(rows, date(2026, 11, 16))
    assert s["last_week"] == date(2026, 11, 2) and s["change"] == "up 13.8% (+4)"
    assert report_staged_bug.describe_change(7, 0) == "up 0.0% (+0)"
