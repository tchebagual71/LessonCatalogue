"""Look for the usual signs that a Minecraft command is not Java Edition 26.4 syntax.

Usage:  python check_commands.py commands.txt

This reads the text. It does not run the game and it does not know the full command
grammar, so "no problems" only means "none of the known signs". The real test is
typing the command in chat in Minecraft Java Edition 26.4.
Exit code: 0 = no problems (there may be warnings), 1 = problems, 2 = bad usage.
"""
import re
import sys

# Selector words from Bedrock Edition. Java uses distance, limit, gamemode, level, x_rotation, y_rotation.
BEDROCK_SELECTOR_WORDS = {
    "r": "distance=..N", "rm": "distance=N..", "c": "limit=N (with sort=nearest)",
    "m": "gamemode=", "l": "level=..N", "lm": "level=N..",
    "rx": "x_rotation=", "rxm": "x_rotation=", "ry": "y_rotation=", "rym": "y_rotation=",
}
SELECTOR = re.compile(r"@([a-z])(\[[^\]]*\])?")


def check_line(line):
    """Return (problems, warnings) for one command. A leading slash is optional."""
    problems, warnings = [], []
    cmd = line.strip().lstrip("/")
    if not cmd or cmd.startswith("#"):
        return problems, warnings
    name = cmd.split()[0]

    # 1. Old item NBT: give <who> item{...}
    if name in ("give", "clear") and re.match(r"\w+\s+@?[^\s\[]*(\[[^\]]*\])?\s+[\w:.]+\{", cmd):
        problems.append("curly brackets straight after the item name: that is item NBT from before 1.20.5. "
                        "Use components in square brackets, like minecraft:stick[minecraft:custom_name={text:\"...\"}]")

    # 2. Text written as a JSON string inside single quotes (used before 1.21.5)
    if name not in ("say", "me", "msg", "tell", "w") and re.search(r"'\s*[\[{\"]", cmd):
        problems.append("text written as a JSON string in single quotes: that is the style from before 1.21.5. "
                        "Write it without the quotes around it, like {text:\"...\",color:\"gold\"}")

    # 3. Bedrock form of /effect
    if re.match(r"effect\s+@", cmd):
        problems.append("'effect @...' is the Bedrock Edition form. Java needs 'effect give' or 'effect clear'")

    # 4. Selector arguments
    for m in SELECTOR.finditer(cmd):
        letter, args = m.group(1), m.group(2)
        if letter == "e" and not args:
            warnings.append("@e with no filters means every entity. Add type=, distance= or limit= unless you mean it")
        for part in (args or "")[1:-1].split(","):
            key, _, value = part.strip().partition("=")
            if key in BEDROCK_SELECTOR_WORDS:
                problems.append(f"selector word '{key}=' is Bedrock Edition. In Java use {BEDROCK_SELECTOR_WORDS[key]}")
            if key == "distance" and re.fullmatch(r"\d+(\.\d+)?", value.strip()):
                warnings.append(f"distance={value} means exactly {value} blocks away. "
                                f"You probably want distance=..{value} (that far or closer)")
    return problems, warnings


def check_text(text):
    """Return a list of (line number, kind, message) for the whole file."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        problems, warnings = check_line(line)
        found += [(n, "PROBLEM", p) for p in problems] + [(n, "warning", w) for w in warnings]
    return found


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        text = f.read()
    found = check_text(text)
    lines = text.splitlines()
    for n, kind, message in found:
        print(f"line {n}: {kind}: {message}\n    {lines[n - 1].strip()}")
    problems = sum(1 for _, kind, _ in found if kind == "PROBLEM")
    print(f"{problems} problem(s), {len(found) - problems} warning(s). This check only reads the text; test in the game.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
