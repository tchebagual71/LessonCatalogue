"""Run this episode's example scripts against the small Roblox stand-in.

    python example/tests/run_tests.py

Needs the standalone `luau` program (the open-source Luau command-line tool). It is
looked for in the LUAU environment variable, then in this repository's tools/bin, then
on PATH. This is a writer's check of the scripts' logic. It is NOT a Roblox Studio test:
see mock_roblox.luau for what the stand-in does and does not model.

How it works: every .luau file in example/ is wrapped as a function that receives
`script`, then mock_roblox.luau, the wrapped scripts and tests.luau are joined into one
file and run. The example files themselves are used unchanged.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS = Path(__file__).resolve().parent
EXAMPLE = TESTS.parent


def find_luau() -> str:
    candidates = [os.environ.get("LUAU")]
    for parent in TESTS.parents:
        candidates.append(str(parent / "tools" / "bin" / "luau"))
    candidates.append(shutil.which("luau"))
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    sys.exit("luau not found. Set LUAU=/path/to/luau or put luau on PATH.")


def main() -> int:
    luau = find_luau()
    pieces = [(TESTS / "mock_roblox.luau").read_text(encoding="utf-8")]
    pieces.append("local SCRIPTS = {}")
    for path in sorted(EXAMPLE.glob("*.luau")):
        source = path.read_text(encoding="utf-8")
        pieces.append(f'SCRIPTS["{path.stem}"] = function(script)\n{source}\nend')
    pieces.append((TESTS / "tests.luau").read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as folder:
        combined = Path(folder) / "combined.luau"
        combined.write_text("\n".join(pieces), encoding="utf-8")
        result = subprocess.run([luau, str(combined)], capture_output=True, text=True)

    sys.stdout.write(result.stdout)
    if result.returncode != 0:
        sys.stdout.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
