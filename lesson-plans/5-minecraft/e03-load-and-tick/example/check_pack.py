"""Check a datapack folder for the mistakes that make Minecraft ignore it without telling you.

Usage:  python check_pack.py path/to/starter_pack

Written for Minecraft Java Edition 26.4, datapack pack format 129. On another version,
change PACK_FORMAT below (and check that the folder names are still the same).

This reads files. It does not run the game and it does not check that each command is
right for the game version. "No problems" means the layout is right; the real test is
/reload in the game. Exit code: 0 = no problems, 1 = problems, 2 = bad usage.
"""
import json
import pathlib
import re
import sys

GAME = "Minecraft Java Edition 26.4"
PACK_FORMAT = 129

# Folder names from before 1.21 (plural) and the names used now (singular).
OLD_FOLDERS = {
    "functions": "function", "tags/functions": "tags/function", "recipes": "recipe",
    "loot_tables": "loot_table", "advancements": "advancement",
}
OK_NAME = re.compile(r"[a-z0-9_.\-]+")
SELF_RUN_TAGS = ("load", "tick")  # #minecraft:load and #minecraft:tick are run by the game itself


def _major(value):
    """A format may be written 129 or [129, 0]."""
    if isinstance(value, list) and value:
        value = value[0]
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def check_mcmeta(pack, problems):
    meta = pack / "pack.mcmeta"
    if not meta.is_file():
        if (pack / "pack.mcmeta.txt").is_file():
            problems.append("pack.mcmeta.txt found: the file has a hidden .txt ending. Rename it to pack.mcmeta")
        elif list(pack.glob("*/pack.mcmeta")):
            inner = list(pack.glob("*/pack.mcmeta"))[0].parent.name
            problems.append(f"pack.mcmeta is one folder too deep (inside {pack.name}/{inner}). "
                            f"It must sit directly inside the folder that is in datapacks")
        else:
            problems.append(f"no pack.mcmeta directly inside {pack.name}: the game will not see this folder as a pack")
        return
    try:
        data = json.loads(meta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        problems.append(f"pack.mcmeta is not valid JSON (line {e.lineno}: {e.msg})")
        return
    body = data.get("pack") if isinstance(data, dict) else None
    if not isinstance(body, dict):
        problems.append('pack.mcmeta needs a "pack" object')
        return
    if "description" not in body:
        problems.append('pack.mcmeta "pack" needs a "description"')
    lo, hi, old = _major(body.get("min_format")), _major(body.get("max_format")), _major(body.get("pack_format"))
    if lo is None or hi is None:
        if old is not None:
            problems.append(f'pack.mcmeta has only "pack_format": {old}. That is the old style. {GAME} wants '
                            f'"min_format" and "max_format", both {PACK_FORMAT}')
        else:
            problems.append(f'pack.mcmeta needs "min_format" and "max_format" (both {PACK_FORMAT} for {GAME})')
    elif not lo <= PACK_FORMAT <= hi:
        problems.append(f"pack.mcmeta says formats {lo} to {hi}, which does not include {PACK_FORMAT}, the format for {GAME}")


def function_id(namespace, file, function_dir):
    return f"{namespace}:{file.relative_to(function_dir).with_suffix('').as_posix()}"


def check_slashes(file, rel, problems):
    for n, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip().startswith("/"):
            problems.append(f"{rel} line {n}: starts with '/'. Commands in a function file have no slash")


def check_data(pack, problems, warnings):
    data = pack / "data"
    if not data.is_dir():
        warnings.append("no data folder yet: the pack can load, but it has nothing in it")
        return
    functions = {}  # id -> path
    for ns in sorted(p for p in data.iterdir() if p.is_dir()):
        if not OK_NAME.fullmatch(ns.name):
            problems.append(f"namespace folder data/{ns.name}: use only lowercase letters, digits, _ - and .")
        for old, new in OLD_FOLDERS.items():
            if (ns / old).is_dir():
                problems.append(f"data/{ns.name}/{old} is the folder name from before 1.21. "
                                f"{GAME} reads data/{ns.name}/{new}, so everything in here is ignored")
        fdir = ns / "function"
        for f in sorted(fdir.rglob("*")) if fdir.is_dir() else []:
            if not f.is_file():
                continue
            rel = f.relative_to(pack).as_posix()
            if f.name.endswith(".mcfunction.txt"):
                problems.append(f"{rel}: hidden .txt ending. The game only reads files that end in .mcfunction")
                continue
            if f.suffix != ".mcfunction":
                warnings.append(f"{rel}: not a .mcfunction file, the game ignores it")
                continue
            if not all(OK_NAME.fullmatch(part) for part in f.relative_to(fdir).parts):
                problems.append(f"{rel}: use only lowercase letters, digits, _ - and . in function names")
            functions[function_id(ns.name, f, fdir)] = f
            check_slashes(f, rel, problems)
        # Files in an old `functions` folder are ignored by the game, but report their slashes in the same pass.
        for f in sorted((ns / "functions").rglob("*.mcfunction")) if (ns / "functions").is_dir() else []:
            check_slashes(f, f.relative_to(pack).as_posix(), problems)
    listed = set()
    for ns in sorted(p for p in data.iterdir() if p.is_dir()):
        tdir = ns / "tags" / "function"
        for t in sorted(tdir.rglob("*.json")) if tdir.is_dir() else []:
            rel = t.relative_to(pack).as_posix()
            try:
                values = json.loads(t.read_text(encoding="utf-8")).get("values")
            except (json.JSONDecodeError, AttributeError):
                problems.append(f"{rel} is not valid JSON")
                continue
            if not isinstance(values, list):
                problems.append(f'{rel} needs a "values" list')
                continue
            if ns.name != "minecraft" and t.stem in SELF_RUN_TAGS \
                    and not (data / "minecraft" / "tags" / "function" / t.name).is_file():
                problems.append(f"{rel} makes the tag #{ns.name}:{t.stem}. The game only runs #minecraft:{t.stem} "
                                f"by itself. Move the file to data/minecraft/tags/function/{t.name}")
            for v in values:
                fid = v.get("id") if isinstance(v, dict) else v
                if not isinstance(fid, str) or fid.startswith("#"):
                    continue
                fid = fid if ":" in fid else "minecraft:" + fid
                if ns.name == "minecraft":
                    listed.add(fid)
                if fid not in functions:
                    problems.append(f"{rel} lists {fid}, but there is no such function file in this pack")
                elif ns.name == "minecraft" and t.stem in SELF_RUN_TAGS:
                    text = functions[fid].read_text(encoding="utf-8")
                    for n, line in enumerate(text.splitlines(), 1):
                        line = line.strip()
                        if "@s" in line and not line.startswith("#") and not re.search(r"\bas\s+@", line):
                            warnings.append(f"{functions[fid].relative_to(pack).as_posix()} line {n}: uses @s, but the "
                                            f"game runs {t.stem} functions itself, so @s is nobody. Use @a, or "
                                            f"'execute as @a run ...'")
    for fid, f in functions.items():
        if f.stem in SELF_RUN_TAGS and fid not in listed:
            warnings.append(f"{f.relative_to(pack).as_posix()} is named {f.stem}, but no tag in data/minecraft/tags/function "
                            f"lists {fid}, so nothing runs it by itself")


def check_pack(path):
    """Return (problems, warnings) for the datapack folder at `path`."""
    pack = pathlib.Path(path)
    problems, warnings = [], []
    if not pack.is_dir():
        return [f"{path} is not a folder"], warnings
    check_mcmeta(pack, problems)
    root = pack if (pack / "data").is_dir() or (pack / "pack.mcmeta").is_file() else None
    if root:
        check_data(pack, problems, warnings)
    return problems, warnings


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    problems, warnings = check_pack(argv[1])
    for p in problems:
        print("PROBLEM:", p)
    for w in warnings:
        print("warning:", w)
    print(f"{len(problems)} problem(s), {len(warnings)} warning(s) for {GAME}, pack format {PACK_FORMAT}. "
          f"This check only reads files; test with /reload in the game.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
