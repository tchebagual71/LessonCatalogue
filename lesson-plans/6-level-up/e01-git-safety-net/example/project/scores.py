"""High scores for a game, kept in scores.json next to this file.

Use it from a terminal:
    python scores.py top
    python scores.py add Mina 120
"""

import json
import sys
from pathlib import Path

SCORES_FILE = Path(__file__).with_name("scores.json")


def load_scores(path=SCORES_FILE):
    """Read the list of scores. A missing file means no scores yet."""
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_scores(scores, path=SCORES_FILE):
    path.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")


def add_score(scores, name, points):
    """Add one score to the list and return the list."""
    name = name.strip()
    if not name:
        raise ValueError("name cannot be empty")
    if points < 0:
        raise ValueError("points cannot be negative")
    scores.append({"name": name, "points": points})
    return scores


def top_scores(scores):
    """Every score, highest first."""
    return sorted(scores, key=lambda s: s["points"], reverse=True)


def format_table(scores):
    if not scores:
        return "No scores yet."
    lines = []
    for place, entry in enumerate(scores, start=1):
        lines.append(f"{place:>2}. {entry['name']:<10} {entry['points']:>6}")
    return "\n".join(lines)


def main(argv):
    if len(argv) >= 1 and argv[0] == "top":
        print(format_table(top_scores(load_scores())))
        return 0
    if len(argv) == 3 and argv[0] == "add":
        try:
            scores = add_score(load_scores(), argv[1], int(argv[2]))
        except ValueError as error:
            print(f"Not added: {error}")
            return 1
        save_scores(scores)
        print(f"Added {argv[1].strip()} with {int(argv[2])} points.")
        return 0
    print("Usage: python scores.py top")
    print("       python scores.py add NAME POINTS")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
