"""STAGED for the episode: the kind of "fix" to watch out for. Do not use this.

Asked only to fix the crash on an empty file, the answer came back as a whole new
program. Two things went wrong:

1. Everything is wrapped in a bare `try/except: pass`, so the error is hidden,
   not fixed. An empty file prints "0 words, 0 different" and stops without a
   word about why. A file name with a typo prints nothing at all.
2. The rewrite lost the earlier fix for capitals and punctuation, so "The",
   "the" and "the." are separate words again.

Usage:  python catch_rewrite_hides_error.py FILE [HOW_MANY]
"""
import sys
from collections import Counter


def get_word_frequencies(file_path):
    with open(file_path, encoding="utf-8") as file:
        return Counter(file.read().split())


def display_results(frequencies, limit):
    total_words = sum(frequencies.values())
    most_common = frequencies.most_common(limit)
    print(f"{total_words} words, {len(frequencies)} different")
    top_word, top_count = most_common[0]
    print(f"Most common: {top_word} ({top_count / total_words:.0%} of all words)")
    for word, count in most_common:
        print(f"{count:4}  {word}")


def main():
    try:
        file_path = sys.argv[1]
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        display_results(get_word_frequencies(file_path), limit)
    except:
        pass


if __name__ == "__main__":
    main()
