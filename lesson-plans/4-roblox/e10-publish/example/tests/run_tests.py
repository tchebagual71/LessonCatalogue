#!/usr/bin/env python3
"""Run the message-board scripts against a small fake Roblox, on the Luau command-line tool.

    python tests/run_tests.py            (from the example/ folder)

Needs the `luau` program from the official Luau releases (the Roblox language, as a
standalone tool). It is looked for in the LUAU environment variable, then in this
repository's tools/bin/, then on PATH.

This checks the LOGIC of the server checks (type, length, cooldown, what happens when
the filter fails). The fake filter only swaps the word "rudeword" for hashes. What
Roblox's real filter does can only be seen in Studio and in a published game.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS = Path(__file__).resolve().parent
EXAMPLE = TESTS.parent


def find_luau():
    candidates = [os.environ.get("LUAU")]
    for parent in TESTS.parents:
        candidates.append(str(parent / "tools" / "bin" / "luau"))
    candidates.append(shutil.which("luau"))
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    sys.exit("Could not find the luau program. Set LUAU=/path/to/luau.")


def build(scenario: Path) -> str:
    """mock + each script wrapped in a function + the scenario, as one Luau file."""
    text = scenario.read_text()
    parts = [(TESTS / "roblox_mock.luau").read_text()]
    replacements = re.findall(r"^-- REPLACE: (.+?) => (.+)$", text, re.M)
    for relative, name in re.findall(r"^-- SCRIPT: (\S+) as (\w+)$", text, re.M):
        source = (EXAMPLE / relative).read_text()
        for old, new in replacements:
            if old in source:
                source = source.replace(old, new)
        parts.append(f"local function {name}(script)\n{source}\nend\n")
    parts.append(text)
    return "\n".join(parts)


def code_only(path: Path) -> str:
    """The file without its comments."""
    return "\n".join(line.split("--")[0] for line in path.read_text().splitlines())


def reading_checks() -> int:
    """The plan's 'notice it by reading' step: search each script for the filter call."""
    print("== reading checks (search the code, comments ignored)")
    checks = [
        ("reference server calls FilterStringAsync", "FilterStringAsync" in code_only(EXAMPLE / "BoardServer.server.luau")),
        ("reference server calls GetNonChatStringForBroadcastAsync", "GetNonChatStringForBroadcastAsync" in code_only(EXAMPLE / "BoardServer.server.luau")),
        ("reference server wraps it in pcall", "pcall(" in code_only(EXAMPLE / "BoardServer.server.luau")),
        ("reference client does not filter", "Filter" not in code_only(EXAMPLE / "BoardClient.client.luau")),
        ("staged server: searching for TextService finds no code", "TextService" not in code_only(EXAMPLE / "catch" / "BoardServer_staged_unfiltered.server.luau")),
        ("staged server: no pcall, no type check", "pcall" not in code_only(EXAMPLE / "catch" / "BoardServer_staged_unfiltered.server.luau")),
    ]
    for label, ok in checks:
        print(("  ok    " if ok else "  FAIL  ") + label)
    return sum(1 for _, ok in checks if not ok)


def main():
    luau = find_luau()
    wanted = sys.argv[1:]
    failures = reading_checks()
    scenarios = sorted((TESTS / "scenarios").glob("*.luau"))
    for scenario in scenarios:
        if wanted and not any(w in scenario.name for w in wanted):
            continue
        expect_hang = "-- EXPECT: hang" in scenario.read_text()
        with tempfile.TemporaryDirectory() as folder:
            combined = Path(folder) / "combined.luau"
            combined.write_text(build(scenario))
            print(f"== {scenario.name}")
            try:
                result = subprocess.run([luau, str(combined)], capture_output=True, text=True, timeout=5)
            except subprocess.TimeoutExpired:
                if expect_hang:
                    print("  ok    never finished: stopped after 5 seconds (this is the freeze)")
                else:
                    print("  FAIL  did not finish within 5 seconds")
                    failures += 1
                continue
        print(result.stdout.rstrip())
        if expect_hang:
            print("  FAIL  expected this one to hang, but it finished")
            failures += 1
        elif result.returncode != 0:
            print(result.stderr.strip())
            failures += 1
    print("ALL SCENARIOS PASSED" if not failures else f"{failures} SCENARIO(S) FAILED")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
