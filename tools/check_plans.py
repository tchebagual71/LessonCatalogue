#!/usr/bin/env python3
"""Check every lesson plan under lesson-plans/: format, syllabus coverage, and that example code parses.

  python tools/check_plans.py          # all plans
  python tools/check_plans.py -v       # also list what each example contains

This checks shape and syntax. It does not prove an example works: each plan's
"Verification status" says what was actually run.
"""
import json
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / "lesson-plans"
HEADINGS = [l[3:].strip() for l in (PLANS / "TEMPLATE.md").read_text().splitlines() if l.startswith("## ")]
BANNED = [(r"https?://|www\.", "contains a web address"),
          (r"\b(grown-?ups?|kiddos?)\b", "kid-directed wording"),
          (r"(?<![.\w])(wait|spawn|delay)\s*\(", None)]  # Luau only, handled below
SKIP_DIRS = {"node_modules", "__pycache__", ".git", ".godot"}


def syllabus():
    """(series folder, episode folder, id) for every row in the README tables."""
    rows, series = [], None
    for line in (PLANS / "README.md").read_text().splitlines():
        m = re.match(r"### Series \d+: .*\(`([^`]+)/`\)", line)
        if m:
            series = m.group(1)
        m = re.match(r"\| (S\dE\d\d) \| (\S+) \|", line)
        if m and series:
            rows.append((series, m.group(2), m.group(1)))
    return rows


def luau_compile():
    exe = ROOT / "tools" / "bin" / "luau-compile"
    return str(exe) if exe.is_file() else shutil.which("luau-compile")


def check_plan(folder, ep_id, verbose):
    problems, plan = [], folder / "plan.md"
    if not plan.is_file():
        return ["plan.md is missing"]
    text = plan.read_text()
    found, fenced = [], False
    for l in text.splitlines():
        if l.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and l.startswith("## "):
            found.append(l[3:].strip())
    if found != HEADINGS:
        missing = [h for h in HEADINGS if h not in found]
        problems.append("headings differ from TEMPLATE.md" + (f" (missing: {', '.join(missing)})" if missing else " (order or extras)"))
    if not text.lstrip().startswith(f"# {ep_id}"):
        problems.append(f"title line should start with '# {ep_id}'")
    for pattern, why in BANNED[:2]:
        if re.search(pattern, text, re.I):
            problems.append(why)
    if "| # | Time |" not in text:
        problems.append("no segments table")
    if not re.search(r"^> ", text, re.M):
        problems.append("no prompts in block quotes")
    for label in ("Run here", "Not run"):
        if not re.search(r"\*\*" + label, text):
            problems.append(f"Verification status lacks **{label}**")

    example = folder / "example"
    files = [p for p in example.rglob("*") if p.is_file() and not SKIP_DIRS & set(p.parts)] if example.is_dir() else []
    if not files:
        problems.append("example/ is missing or empty")
    luau = luau_compile()
    for p in files:
        rel = p.relative_to(folder)
        staged = re.search(r"bug|broken|bad|wrong|unsafe|staged|slip|before", str(rel), re.I)
        try:
            if p.suffix == ".py":
                py_compile.compile(str(p), doraise=True, cfile=str(Path("/tmp") / "check_plans.pyc"))
            elif p.suffix == ".json":
                json.loads(p.read_text())
            elif p.suffix in (".js", ".mjs", ".cjs") and shutil.which("node"):
                r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
                if r.returncode:
                    raise ValueError(r.stderr.strip().splitlines()[-1])
            elif p.suffix in (".luau", ".lua"):
                code = p.read_text()
                if re.search(BANNED[2][0], code) and not staged:
                    raise ValueError("uses wait()/spawn()/delay(); use the task library")
                if luau:
                    r = subprocess.run([luau, "--null", str(p)], capture_output=True, text=True)
                    if r.returncode:
                        raise ValueError((r.stderr or r.stdout).strip().splitlines()[0])
        except Exception as e:  # a staged "wrong" file is allowed to be wrong
            if not staged:
                problems.append(f"{rel}: {str(e).splitlines()[0][:160]}")
    if verbose:
        print(f"    {len(files)} example files, {len(text.split())} words")
    return problems


def main():
    verbose = "-v" in sys.argv
    rows, bad, done = syllabus(), 0, 0
    for series, name, ep_id in rows:
        folder = PLANS / series / name
        if not folder.is_dir():
            print(f"{ep_id}  not written yet   {series}/{name}")
            bad += 1
            continue
        problems = check_plan(folder, ep_id, verbose)
        print(f"{ep_id}  {'ok' if not problems else 'PROBLEMS':8}  {series}/{name}")
        for p in problems:
            print(f"        - {p}")
        bad += bool(problems)
        done += not problems
    listed = {(s, n) for s, n, _ in rows}
    for d in sorted(PLANS.glob("*/e*-*")):
        if d.is_dir() and (d.parent.name, d.name) not in listed:
            print(f"??     not in the syllabus: {d.relative_to(PLANS)}")
            bad += 1
    print(f"{done} of {len(rows)} plans pass. Shape and syntax only; see each plan's Verification status.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
