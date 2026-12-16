"""Count how often each word appears in a text file.

Usage:  python wordcount_broken.py FILE [HOW_MANY]

This is the starting point for the episode. It has three bugs on purpose:
one crash, one wrong answer with no error, and one edge case.
"""
import sys


def count_words(text):
    counts = {}
    for word in text.split():
        counts[word] += 1
    return counts


def main():
    path = sys.argv[1]
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    with open(path, encoding="utf-8") as f:
        text = f.read()
    counts = count_words(text)
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    total = sum(counts.values())
    print(f"{total} words, {len(counts)} different")
    best_word, best_count = ranked[0]
    print(f"Most common: {best_word} ({best_count / total:.0%} of all words)")
    for word, count in ranked[:top]:
        print(f"{count:4}  {word}")


if __name__ == "__main__":
    main()
