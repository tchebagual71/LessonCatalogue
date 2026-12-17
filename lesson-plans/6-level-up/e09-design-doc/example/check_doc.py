"""Check that a one-page design doc is still one page and still a plan.

  python check_doc.py design-doc.md
  python check_doc.py design-doc.md tasks.md      also check the task list
  python check_doc.py staged-inflated-doc.md      the staged, inflated doc: fails

It checks shape, not quality: it cannot tell whether the game is fun. It can tell
that the core loop grew to a paragraph or that nothing was cut. Standard library only.
Exit code 0 when everything passes, 1 otherwise.
"""
import re
import sys
from pathlib import Path

SECTIONS = ["Pitch", "Core loop", "Player verbs", "Win and lose", "Smallest playable version",
            "Not in this version", "Risks", "Build first", "Done means"]
MAX_WORDS = 450
MAX_LOOP_WORDS = 40
MAX_VERBS = 4
MIN_SMALLEST, MAX_SMALLEST = 3, 6
MIN_CUTS = 3
MAX_RISKS = 3
MAX_TASKS = 8
SETUP_WORDS = ("architecture", "pipeline", "save system", "settings menu", "framework", "engine")
PLACEHOLDER = re.compile(r"^\((.*)\)$|^ONE sentence|^One sentence|GAME TITLE|\bOPEN\b")


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def split_sections(text):
    """Return (list of '## ' headings in order, {heading: body text})."""
    order, bodies, current = [], {}, None
    for line in strip_comments(text).splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            order.append(current)
            bodies[current] = []
        elif current is not None:
            bodies[current].append(line)
    return order, {k: "\n".join(v).strip() for k, v in bodies.items()}


def bullets(body):
    """Top-level '- ' items; wrapped lines belong to the item above."""
    items = []
    for line in body.splitlines():
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif items and line.strip():
            items[-1] += " " + line.strip()
    return items


def sentences(body):
    text = " ".join(body.split())
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def check_doc(text):
    """Return a list of problems; an empty list means the doc passes."""
    problems = []
    text = strip_comments(text)
    order, body = split_sections(text)

    missing = [s for s in SECTIONS if s not in order]
    if missing:
        problems.append("missing section(s): " + ", ".join(missing))
    elif [s for s in order if s in SECTIONS] != SECTIONS:
        problems.append("sections are out of order")

    words = len(text.split())
    if words > MAX_WORDS:
        problems.append(f"{words} words: over the one-page limit of {MAX_WORDS}")

    for name in SECTIONS:
        content = body.get(name, "")
        if name in order and not content:
            problems.append(f"'{name}' is empty")
        for item in bullets(content) or [content]:
            if content and PLACEHOLDER.search(item.strip()):
                problems.append(f"'{name}' still has template text or an OPEN question")
                break

    loop = body.get("Core loop", "")
    if loop:
        n = len(sentences(loop))
        if n != 1:
            problems.append(f"core loop is {n} sentences: it must be one")
        elif len(loop.split()) > MAX_LOOP_WORDS:
            problems.append(f"core loop is {len(loop.split())} words: keep it to {MAX_LOOP_WORDS}")

    for item in bullets(body.get("Win and lose", "")):
        label, _, rest = item.partition(":")
        if label in ("Win", "Lose") and not rest.strip():
            problems.append(f"'{label}' condition is empty")
    labels = [i.partition(":")[0] for i in bullets(body.get("Win and lose", ""))]
    if "Win and lose" in body and not ("Win" in labels and "Lose" in labels):
        problems.append("win and lose needs one 'Win:' line and one 'Lose:' line")

    verbs = bullets(body.get("Player verbs", ""))
    if "Player verbs" in body and not 1 <= len(verbs) <= MAX_VERBS:
        problems.append(f"{len(verbs)} player verbs: need 1 to {MAX_VERBS}")

    smallest = bullets(body.get("Smallest playable version", ""))
    if "Smallest playable version" in body and not MIN_SMALLEST <= len(smallest) <= MAX_SMALLEST:
        problems.append(f"smallest playable version has {len(smallest)} items: "
                        f"need {MIN_SMALLEST} to {MAX_SMALLEST}")

    cuts = bullets(body.get("Not in this version", ""))
    if "Not in this version" in body and len(cuts) < MIN_CUTS:
        problems.append(f"only {len(cuts)} thing(s) cut: name at least {MIN_CUTS}")

    risks = bullets(body.get("Risks", ""))
    if "Risks" in body:
        if not 1 <= len(risks) <= MAX_RISKS:
            problems.append(f"{len(risks)} risks: need 1 to {MAX_RISKS}")
        for r in risks:
            if "test" not in r.lower():
                problems.append("a risk has no test: " + r[:50] + "...")

    first = body.get("Build first", "").lower()
    setup = [w for w in SETUP_WORDS if w in first]
    if setup:
        problems.append("build first is setup, not something you can play (" + ", ".join(setup) + ")")

    return problems


def check_tasks(text):
    """Each '### ' task needs a 'Prompt goal:' and a 'Test:'; at most MAX_TASKS tasks."""
    problems = []
    tasks, current = [], None
    for line in strip_comments(text).splitlines():
        if line.startswith("### "):
            current = {"name": line[4:].strip(), "body": ""}
            tasks.append(current)
        elif line.startswith("## "):
            current = None
        elif current is not None:
            current["body"] += line + "\n"
    if not tasks:
        problems.append("no tasks found (a task is a '### ' heading)")
    if len(tasks) > MAX_TASKS:
        problems.append(f"{len(tasks)} tasks: more than {MAX_TASKS} will not fit a weekend")
    for t in tasks:
        if "- Prompt goal:" not in t["body"]:
            problems.append(f"task '{t['name']}' has no 'Prompt goal:'")
        if "- Test:" not in t["body"]:
            problems.append(f"task '{t['name']}' has no 'Test:'")
    return problems


def main(argv):
    if not 2 <= len(argv) <= 3:
        print(__doc__)
        return 2
    all_problems = []
    for i, name in enumerate(argv[1:]):
        path = Path(name)
        if not path.is_file():
            print(f"{name}: file not found")
            return 2
        text = path.read_text(encoding="utf-8")
        problems = check_tasks(text) if i == 1 else check_doc(text)
        label = "task list" if i == 1 else f"design doc, {len(strip_comments(text).split())} words"
        print(f"{name} ({label}): " + ("OK" if not problems else f"{len(problems)} problem(s)"))
        for p in problems:
            print("  - " + p)
        all_problems += problems
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
