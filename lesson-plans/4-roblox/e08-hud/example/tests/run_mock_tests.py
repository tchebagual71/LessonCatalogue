"""Run the example scripts against a mock of Roblox, outside Studio.

Usage (from the repository root):
    python lesson-plans/4-roblox/<episode>/example/tests/run_mock_tests.py

Needs the `luau` command-line program. It looks for tools/bin/luau in this
repository first, then for `luau` on your PATH. This checks the scripts' logic
only. It does not replace testing in Roblox Studio.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
EXAMPLE = HERE.parent
SWITCH_OFF = "local SIMULATE_LOAD_FAILURE = false"
SWITCH_ON = "local SIMULATE_LOAD_FAILURE = true"
PARAMS = "game, script, task, os, warn, print, Instance, Enum, TweenInfo"


def find_luau() -> str:
    for parent in HERE.parents:
        candidate = parent / "tools" / "bin" / "luau"
        if candidate.exists():
            return str(candidate)
    found = shutil.which("luau")
    if not found:
        sys.exit("luau not found: install the Luau command-line tools or use the repo's tools/bin")
    return found


def main() -> int:
    scenario = (HERE / "scenarios.luau").read_text()
    parts = [(HERE / "mock_roblox.luau").read_text(), "local SCRIPTS = {}"]
    # Every .luau script in example/ (outside tests/) is wrapped in a function whose
    # parameters stand in for Roblox's globals; scenarios pick them by relative path.
    for path in sorted(EXAMPLE.rglob("*.luau")):
        if HERE in path.parents:
            continue
        rel = path.relative_to(EXAMPLE).as_posix()
        source = path.read_text()
        parts.append(f'SCRIPTS["{rel}"] = function({PARAMS})\n{source}\nend')
        # A second copy with the test switch turned on, as you do by hand on camera.
        if SWITCH_OFF in source:
            flipped = source.replace(SWITCH_OFF, SWITCH_ON)
            parts.append(f'SCRIPTS["{rel} (switch on)"] = function({PARAMS})\n{flipped}\nend')
    parts.append(scenario)
    with tempfile.TemporaryDirectory() as tmp:
        combined = pathlib.Path(tmp) / "combined.luau"
        combined.write_text("\n".join(parts))
        return subprocess.run([find_luau(), str(combined)]).returncode


if __name__ == "__main__":
    sys.exit(main())
