"""Each test is one of the smallest failing inputs from the episode, kept forever.

Run from the example folder:  python -m pytest tests -q
"""
import subprocess
import sys


def test_bug1_one_word_does_not_crash(run):
    result = run("hi")
    assert result.returncode == 0, result.stderr
    assert "   1  hi" in result.stdout


def test_bug2_capitals_and_punctuation_are_the_same_word(run):
    result = run("The the the.")
    assert result.returncode == 0, result.stderr
    assert "3 words, 1 different" in result.stdout
    assert "   3  the" in result.stdout


def test_bug3_empty_file_gives_a_message_not_a_crash(run):
    result = run("")
    assert result.returncode == 0, result.stderr
    assert "No words found" in result.stdout


def test_only_punctuation_counts_as_no_words(run):
    result = run("... --- !!!")
    assert result.returncode == 0, result.stderr
    assert "No words found" in result.stdout


def test_apostrophes_stay_inside_words(run):
    result = run("Don't stop. 'Don't' stop!")
    assert "   2  don't" in result.stdout
    assert "   2  stop" in result.stdout


def test_how_many_limits_the_list(run):
    result = run("a a a b b c", "2")
    lines = result.stdout.splitlines()
    assert lines[0] == "6 words, 3 different"
    assert lines[1] == "Most common: a (50% of all words)"
    assert lines[2:] == ["   3  a", "   2  b"]


def test_missing_file_says_so_and_fails(run):
    result = subprocess.run(
        [sys.executable, str(run.script), "no_such_file.txt"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 1
    assert "Cannot find the file" in result.stdout
    assert "Traceback" not in result.stderr
