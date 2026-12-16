"""Count how often each word appears in a text file.

Usage:  python wordcount.py FILE [HOW_MANY]
"""
import re
import sys

# A word is letters or digits, with apostrophes allowed inside it (don't, it's).
WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")


def count_words(text):
    counts = {}
    for word in WORD.findall(text.lower()):
        counts[word] = counts.get(word, 0) + 1
    return counts


def main():
    if len(sys.argv) < 2:
        print("Usage: python wordcount.py FILE [HOW_MANY]")
        sys.exit(1)
    path = sys.argv[1]
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Cannot find the file: {path}")
        sys.exit(1)
    counts = count_words(text)
    if not counts:
        print(f"No words found in {path}")
        return
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    total = sum(counts.values())
    print(f"{total} words, {len(counts)} different")
    best_word, best_count = ranked[0]
    print(f"Most common: {best_word} ({best_count / total:.0%} of all words)")
    for word, count in ranked[:top]:
        print(f"{count:4}  {word}")


if __name__ == "__main__":
    main()
