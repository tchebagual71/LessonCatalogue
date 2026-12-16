"""Check the datapack(s) in ../datapacks before you copy them into a world.

Run from anywhere:

    python check_pack.py            check ../datapacks, then prove ../staged-catch is caught
    python check_pack.py SOME_DIR   check every pack folder inside SOME_DIR

What it does:
  1. Parses every .json file.
  2. Checks pack.mcmeta against the version pin of the Minecraft track.
  3. Runs the repo's shallow .mcfunction lint (pipeline/check_minecraft.py), when this
     file sits inside the LessonCatalogue repo.
  4. Adds a few structure checks of its own: old folder names, old or Bedrock command
     forms, old recipe and loot table fields, functions and scoreboard objectives that
     are used but never made.

This is NOT Minecraft. It cannot tell you that a command's arguments are right for
your game version. Passing here means "no known slip found", nothing more. The real
test is /reload in the game.
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE.parent

# Folder names used before Java 1.21. Named here so the message can say what to use.
OLD_FOLDERS = {"functions": "function", "recipes": "recipe", "loot_tables": "loot_table",
               "advancements": "advancement", "predicates": "predicate",
               "item_modifiers": "item_modifier", "structures": "structure"}
OLD_TAG_FOLDERS = {"functions": "function", "blocks": "block", "items": "item",
                   "entity_types": "entity_type", "fluids": "fluid", "game_events": "game_event"}
EXECUTE_SUBS = {"align", "anchored", "as", "at", "facing", "if", "in", "on", "positioned",
                "rotated", "run", "store", "summon", "unless"}
PLAYERS_SUBS = {"add", "remove", "set", "get", "reset", "list", "enable", "operation", "display"}
OBJECTIVES_SUBS = {"add", "remove", "list", "modify", "setdisplay"}
TITLE_SUBS = {"clear", "reset", "title", "subtitle", "actionbar", "times"}


def find_repo_lint():
    """Return the repo's check_minecraft module, or None when run outside the repo."""
    for parent in HERE.parents:
        if (parent / "pipeline" / "check_minecraft.py").is_file():
            sys.path.insert(0, str(parent))
            try:
                from pipeline import check_minecraft
                return check_minecraft, parent
            except Exception as exc:  # a missing dependency of pipeline.common, for example
                print(f"note: could not import the repo lint ({exc}); using local checks only")
                return None, None
    return None, None


def split_top(text):
    """Split on spaces, but not inside brackets or quotes."""
    out, cur, depth, quote, i = [], "", 0, None, 0
    while i < len(text):
        c = text[i]
        if quote:
            cur += c
            if c == "\\" and i + 1 < len(text):
                i += 1
                cur += text[i]
            elif c == quote:
                quote = None
        elif c in "\"'":
            quote = c
            cur += c
        elif c in "([{":
            depth += 1
            cur += c
        elif c in ")]}":
            depth -= 1
            cur += c
        elif c.isspace() and depth <= 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    if cur:
        out.append(cur)
    return out


class Pack:
    def __init__(self):
        self.errors = []          # (file, message)
        self.functions = set()    # ids that exist, e.g. starter:coin
        self.loot_tables = set()
        self.advancements = set()
        self.objectives = set()   # made with scoreboard objectives add
        self.fn_refs = []         # (file, line, id)
        self.loot_refs = []
        self.adv_refs = []
        self.obj_refs = []        # (file, line, objective)
        self.namespaces = set()

    def err(self, where, msg):
        self.errors.append((str(where), msg))


def scan_command(p, tok, where, n):
    """Local checks for one command given as tokens. Follows execute ... run chains."""
    if not tok:
        return
    at = f"line {n}"
    name = tok[0].removeprefix("minecraft:")
    line = " ".join(tok)
    for scores in re.findall(r"scores=\{([^}]*)\}", line):
        for part in scores.split(","):
            if "=" in part:
                p.obj_refs.append((where, n, part.split("=")[0].strip()))
    for obj in re.findall(r"objective:\s*\"?([\w.+-]+)\"?", line):
        p.obj_refs.append((where, n, obj))

    if name == "execute":
        if len(tok) < 2 or tok[1] not in EXECUTE_SUBS:
            p.err(where, f"{at}: 'execute {tok[1] if len(tok) > 1 else ''}' is the old form (Java 1.12, old Bedrock). "
                         "Java now needs a subcommand right after execute: as, at, if, unless, store, run")
            return
        if "detect" in tok:
            p.err(where, f"{at}: 'detect' is from the old execute; Java uses 'if block'")
        for i, t in enumerate(tok):
            if t in ("if", "unless") and tok[i + 1:i + 2] == ["score"] and len(tok) > i + 3:
                p.obj_refs.append((where, n, tok[i + 3]))
                if len(tok) > i + 6 and tok[i + 4] != "matches":
                    p.obj_refs.append((where, n, tok[i + 6]))
            if t == "store" and tok[i + 2:i + 3] == ["score"] and len(tok) > i + 4:
                p.obj_refs.append((where, n, tok[i + 4]))
            if t == "run":
                scan_command(p, tok[i + 1:], where, n)
                break
    elif name == "scoreboard" and len(tok) > 2:
        kind, sub = tok[1], tok[2]
        if kind == "players":
            if sub not in PLAYERS_SUBS:
                p.err(where, f"{at}: 'scoreboard players {sub}' is not a Java Edition subcommand "
                             "(test was removed in 1.13; random is Bedrock only)")
            elif sub == "operation" and len(tok) > 7:
                p.obj_refs += [(where, n, tok[4]), (where, n, tok[7])]
            elif sub in ("add", "remove", "set", "get", "enable") and len(tok) > 4:
                p.obj_refs.append((where, n, tok[4]))
        elif kind == "objectives":
            if sub not in OBJECTIVES_SUBS:
                p.err(where, f"{at}: 'scoreboard objectives {sub}' is not a Java Edition subcommand")
            elif sub == "add" and len(tok) > 4:
                p.objectives.add(tok[3])
                if tok[4].startswith("stat."):
                    p.err(where, f"{at}: criterion '{tok[4]}' is the Java 1.12 name; "
                                 "current names look like minecraft.used:minecraft.carrot_on_a_stick")
            elif sub == "setdisplay" and len(tok) > 4:
                p.obj_refs.append((where, n, tok[4]))
    elif name == "effect" and len(tok) > 1 and tok[1] not in ("give", "clear"):
        p.err(where, f"{at}: 'effect {tok[1]} ...' is the Bedrock form; Java needs 'effect give' or 'effect clear'")
    elif name == "title" and len(tok) > 2 and tok[2] not in TITLE_SUBS:
        p.err(where, f"{at}: 'title <who> {tok[2]}' is not a Java title action")
    elif name == "function" and len(tok) > 1 and not tok[1].startswith("#"):
        p.fn_refs.append((where, n, tok[1]))
    elif name == "schedule" and tok[1:2] == ["function"] and len(tok) > 2:
        p.fn_refs.append((where, n, tok[2]))
    elif name == "advancement" and "only" in tok and tok.index("only") + 1 < len(tok):
        p.adv_refs.append((where, n, tok[tok.index("only") + 1]))
    elif name == "loot" and "loot" in tok[1:]:
        i = tok.index("loot", 1)
        if i + 1 < len(tok):
            p.loot_refs.append((where, n, tok[i + 1]))


def walk_loot(p, node, where, path="root"):
    """Field names for the pinned version, as recorded in the Minecraft track's notes."""
    if isinstance(node, dict):
        for old, new in (("functions", "modifier"), ("conditions", "condition")):
            if old in node:
                p.err(where, f'{path}: "{old}" is the name from before 26.3; the track pins 26.4, which uses "{new}"')
        if "function" in node and "type" not in node:
            p.err(where, f'{path}: "function" inside a modifier is the name from before 26.3; 26.4 uses "type"')
        count = node.get("count")
        if isinstance(count, dict) and "type" not in count:
            p.err(where, f'{path}: "count" is a range with no "type"; 26.4 needs one, for example "minecraft:uniform"')
        for k, v in node.items():
            walk_loot(p, v, where, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_loot(p, v, where, f"{path}[{i}]")


def check_packs(root, lint=None, pin=None):
    """Check every pack folder directly inside root. Returns a Pack with all findings."""
    p = Pack()
    packs = sorted(d for d in root.iterdir() if d.is_dir())
    if not packs:
        p.err(root, "no pack folders found")
    for pack in packs:
        meta = pack / "pack.mcmeta"
        if not meta.is_file():
            p.err(pack, "no pack.mcmeta directly inside the pack folder")
        for f in sorted(pack.rglob("*")):
            rel = f.relative_to(root)
            if f.is_dir():
                continue
            if f.name != f.name.lower() or " " in f.name:
                p.err(rel, "file names must be lowercase with no spaces")
            if f.name.endswith(".txt"):
                p.err(rel, "ends in .txt; the real extension is hidden or wrong")
            parts = f.relative_to(pack).parts
            obj = None
            if f.suffix in (".json", ".mcmeta"):
                try:
                    obj = json.loads(f.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    p.err(rel, f"JSON does not parse: {exc}")
                    continue
            if f.name == "pack.mcmeta":
                if lint and pin:
                    errs, _ = lint.check_pack_mcmeta(obj, pin)
                    for e in errs:
                        p.err(rel, e)
                elif not (isinstance(obj, dict) and "min_format" in obj.get("pack", {}) and "max_format" in obj["pack"]):
                    p.err(rel, "pack.mcmeta needs min_format and max_format")
                continue
            if len(parts) < 4 or parts[0] != "data":
                continue
            ns, kind = parts[1], parts[2]
            p.namespaces.add(ns)
            if kind in OLD_FOLDERS:
                p.err(rel, f"folder '{kind}' is the name from before Java 1.21; it is '{OLD_FOLDERS[kind]}' now, "
                           "so the game never reads this file")
                if kind != "recipes":
                    continue
                kind = "recipe"  # still read it, to report old fields inside the file too
            if kind == "tags" and parts[3] in OLD_TAG_FOLDERS:
                p.err(rel, f"folder 'tags/{parts[3]}' is the old name; it is 'tags/{OLD_TAG_FOLDERS[parts[3]]}' now")
                continue
            ident = f"{ns}:{'/'.join(parts[3:])}".rsplit(".", 1)[0]
            if kind == "function" and f.suffix == ".mcfunction":
                p.functions.add(ident)
                code = f.read_text(encoding="utf-8")
                if lint:
                    errs, _ = lint.lint_mcfunction(code, where=str(rel))
                    for e in errs:
                        p.err(rel, f"{e}  [repo lint]")
                for n, raw in enumerate(code.splitlines(), 1):
                    line = raw.strip()
                    if not line or line.startswith("#"):
                        continue
                    if line.startswith("/") and not lint:
                        p.err(rel, f"line {n}: starts with '/', but commands inside a function file must not")
                    scan_command(p, split_top(line.lstrip("/")), rel, n)
            elif kind == "tags" and parts[3] == "function":
                for v in obj.get("values", []) if isinstance(obj, dict) else []:
                    if isinstance(v, str) and not v.startswith("#"):
                        p.fn_refs.append((rel, 0, v))
            elif kind == "recipe":
                res = obj.get("result")
                if isinstance(res, dict) and "id" not in res:
                    p.err(rel, 'result has no "id" ("item" is the name from before Java 1.20.5)')
                for letter, v in (obj.get("key") or {}).items():
                    if isinstance(v, dict):
                        p.err(rel, f'key "{letter}" is an object like {{"item": ...}}; current recipes use a plain '
                                   'item ID string')
            elif kind == "loot_table":
                p.loot_tables.add(ident)
                walk_loot(p, obj, rel)
            elif kind == "advancement":
                p.advancements.add(ident)
                if not obj.get("criteria"):
                    p.err(rel, "an advancement needs at least one entry in criteria")
                fn = (obj.get("rewards") or {}).get("function")
                if fn:
                    p.fn_refs.append((rel, 0, fn))

    def ours(ident):
        return ident.split(":")[0] in p.namespaces - {"minecraft"}

    for where, n, ident in p.fn_refs:
        if ident not in p.functions:
            p.err(where, f"{'line ' + str(n) + ': ' if n else ''}function {ident} does not exist in these packs")
    for where, n, ident in p.loot_refs:
        if ours(ident) and ident not in p.loot_tables:
            p.err(where, f"line {n}: loot table {ident} does not exist in these packs")
    for where, n, ident in p.adv_refs:
        if ours(ident) and ident not in p.advancements:
            p.err(where, f"line {n}: advancement {ident} does not exist in these packs")
    for where, n, obj in p.obj_refs:
        if obj not in p.objectives:
            p.err(where, f"line {n}: scoreboard objective '{obj}' is used but never made with 'scoreboard objectives add'")
    return p


def report(p, title):
    print(f"\n== {title} ==")
    print(f"functions: {len(p.functions)}  loot tables: {len(p.loot_tables)}  "
          f"advancements: {len(p.advancements)}  objectives: {sorted(p.objectives)}")
    seen = []
    for where, msg in p.errors:
        if (where, msg) not in seen:
            seen.append((where, msg))
            print(f"  PROBLEM {where}: {msg}")
    if not seen:
        print("  no known slips found (this is a lint, not the game)")
    return seen


def main():
    lint, repo = find_repo_lint()
    pin = lint.version_pin(repo) if lint else None
    print(f"repo lint: {'pipeline/check_minecraft.py' if lint else 'not found, local checks only'}; version pin: {pin}")
    if len(sys.argv) > 1:
        return 1 if report(check_packs(Path(sys.argv[1]).resolve(), lint, pin), sys.argv[1]) else 0

    good = report(check_packs(EXAMPLE / "datapacks", lint, pin), "datapacks (the reference solution)")
    ok = not good
    staged = EXAMPLE / "staged-catch"
    if staged.is_dir():
        with tempfile.TemporaryDirectory() as tmp:
            overlay = Path(tmp) / "datapacks"
            shutil.copytree(EXAMPLE / "datapacks", overlay)
            staged_files = [f for f in staged.rglob("*") if f.is_file() and f.name != "README.txt"]
            for f in staged_files:
                dest = overlay / f.relative_to(staged)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dest)
            found = report(check_packs(overlay, lint, pin), "staged-catch copied over the reference (must show problems)")
            for f in staged_files:
                rel = str(f.relative_to(staged))
                hit = any(where == rel for where, _ in found)
                print(f"  staged file {rel}: {'caught' if hit else 'NOT CAUGHT'}")
                ok = ok and hit
    print("\nRESULT:", "OK - reference is clean and every staged file is caught" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
