#!/usr/bin/env python3
"""Run the example scripts' logic outside Roblox.

Roblox Studio cannot run on a command line, so this glues three things into one
Luau file and runs it with the plain Luau interpreter:

  1. tests/roblox_mock.luau  - a small stand-in for the Roblox API
  2. every .luau script in example/ (and example/staged/), each wrapped in a function
  3. if example/command_bar_lines.luau exists, each of its command lines as
     COMMANDS[n], so the tests run the exact lines the plan tells you to paste
  4. tests/test_*.luau       - the checks

Usage:  python3 tests/run_tests.py [path-to-luau-binary]
The binary defaults to $LUAU, then tools/bin/luau in this repository, then
"luau" on your PATH (the Luau project publishes builds on its releases page).
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
EXAMPLE = HERE.parent


def find_luau() -> str:
    if len(sys.argv) > 1:
        return sys.argv[1]
    if os.environ.get("LUAU"):
        return os.environ["LUAU"]
    for parent in HERE.parents:
        candidate = parent / "tools" / "bin" / "luau"
        if candidate.exists():
            return str(candidate)
    found = shutil.which("luau")
    if found:
        return found
    sys.exit("No luau binary found. Pass its path as the first argument.")


def script_key(path: pathlib.Path) -> str:
    rel = path.relative_to(EXAMPLE).as_posix()
    return rel.replace(".server.luau", "").replace(".client.luau", "")


def command_lines() -> str:
    path = EXAMPLE / "command_bar_lines.luau"
    out = ["local COMMANDS = {}"]
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("--"):
                out.append(f"table.insert(COMMANDS, function() {line} end)")
    return "\n".join(out) + "\n"


def main() -> int:
    luau = find_luau()
    scripts = sorted(
        p
        for p in EXAMPLE.rglob("*.luau")
        if HERE not in p.parents and p.name != "command_bar_lines.luau"
    )
    tests = sorted(HERE.glob("test_*.luau"))
    if not tests:
        sys.exit("no tests/test_*.luau files")

    failures = 0
    for test in tests:
        parts = [(HERE / "roblox_mock.luau").read_text()]
        for path in scripts:
            parts.append(
                f'SCRIPTS["{script_key(path)}"] = function(script)\n'
                "local print = scriptPrint\n"
                f"{path.read_text()}\nend\n"
            )
        parts.append(command_lines())
        parts.append(test.read_text())
        parts.append("finish()\n")
        with tempfile.TemporaryDirectory() as tmp:
            bundle = pathlib.Path(tmp) / "bundle.luau"
            bundle.write_text("\n".join(parts))
            print(f"== {test.name}")
            result = subprocess.run([luau, str(bundle)], capture_output=True, text=True)
            sys.stdout.write(result.stdout)
            if result.returncode != 0:
                failures += 1
                sys.stdout.write(result.stderr[-2000:])
    print("ALL TESTS PASSED" if failures == 0 else f"{failures} TEST FILE(S) FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
