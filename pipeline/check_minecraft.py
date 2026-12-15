"""Cheap, certain checks for Minecraft Java code: an .mcfunction lint and pack.mcmeta.

This is a lint, not a parser. It catches slips that always break (a leading slash
in a function file, an unclosed bracket, a Bedrock-only command). It cannot tell
whether a command's arguments are right for the pinned game version.
"""
import re

from .common import ROOT

TRACK_FILE = "catalogue/03-minecraft-datapacks.md"

# Java Edition root commands. Unknown names only warn: a new version may add one.
COMMANDS = set("""advancement attribute ban ban-ip banlist bossbar clear clone damage data datapack debug
defaultgamemode deop dialog difficulty effect enchant execute experience fetchprofile fill fillbiome forceload
function gamemode gamerule give help item jfr kick kill list locate loot me msg op pardon pardon-ip particle perf
place playsound publish random recipe reload return ride rotate save-all save-off save-on say schedule scoreboard
seed setblock setidletimeout setworldspawn spawnpoint spectate spreadplayers stop stopsound stopwatch summon swing
tag team teammsg teleport tell tellraw test tick time title tm tp transfer trigger version w waypoint weather
whitelist worldborder xp""".split())
# Bedrock Edition only, or removed from Java long ago. These never work on the pinned version.
NOT_JAVA = set("""ability achievement alwaysday blockdata camera camerashake clearspawnpoint daylock dialogue
entitydata event fog gametest hud immutableworld inputpermission locatebiome mobevent music placefeature
playanimation replaceitem scriptevent setmaxplayers stats structure testfor testforblock testforblocks tickingarea
titleraw toggledownfall wsserver""".split())
FREE_TEXT = {"say", "me", "msg", "tell", "w", "teammsg", "tm"}  # the rest of the line is plain words
_PAIRS = {")": "(", "]": "[", "}": "{"}


def version_pin(root=None):
    """Read the pin from the top of the Minecraft track: {'version': '26.4', 'pack_format': 129}, or None."""
    path = (root or ROOT) / TRACK_FILE
    if not path.is_file():
        return None
    m = re.search(r"Version pin:\s*Minecraft Java Edition\s+([\w.]+?)\.?\s+Datapack pack format\s+(\d+)",
                  path.read_text()[:2000], re.I)
    return {"version": m.group(1), "pack_format": int(m.group(2))} if m else None


def _balance(text):
    """Return a problem string, or None. Also returns the text with quoted strings blanked out."""
    stack, quote, out, i = [], None, [], 0
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                out.append("  ")
                i += 2
                continue
            if c == quote:
                quote = None
            out.append(" ")
        elif c in "\"'":
            quote = c
            out.append(" ")
        else:
            out.append(c)
            if c in "([{":
                stack.append(c)
            elif c in _PAIRS:
                if not stack or stack.pop() != _PAIRS[c]:
                    return f"unexpected '{c}'", ""
        i += 1
    if quote:
        return f"a {quote} quote is never closed", ""
    if stack:
        return f"'{stack[-1]}' is never closed", ""
    return None, "".join(out)


def _lint_command(cmd, errors, warnings, at):
    """Check one command (no leading slash). Follows 'execute ... run <command>' chains."""
    words = cmd.split(None, 1)
    root, rest = words[0], (words[1] if len(words) > 1 else "")
    name = root.lower().removeprefix("minecraft:")
    if name in NOT_JAVA:
        errors.append(f"{at}: '{root}' is not a Java Edition command")
    elif name not in COMMANDS:
        warnings.append(f"{at}: '{root}' is not a command this checker knows; check the spelling")
    if name in FREE_TEXT:
        return
    problem, blanked = _balance(rest)
    if problem:
        errors.append(f"{at}: {problem}")
    elif name in ("execute", "return"):
        m = re.search(r"(?:^|\s)run(?:\s+|$)", blanked)
        if m and not rest[m.end():].strip():
            errors.append(f"{at}: '{name} ... run' has no command after run")
        elif m and (name == "execute" or m.start() == 0):
            _lint_command(rest[m.end():].strip().lstrip("/"), errors, warnings, at)


def lint_mcfunction(code, where=""):
    """Return (errors, warnings) for commands shown on screen. `where` says whether it is a file or chat."""
    errors, warnings = [], []
    is_file = bool(re.search(r"\.mcfunction|function/|function file", where, re.I))
    is_chat = not is_file and bool(re.search(r"\bchat\b", where, re.I))
    lines = re.sub(r"\\\n\s*", "", code).splitlines()  # a trailing backslash continues the command
    for n, raw in enumerate(lines, 1):
        line, at = raw.strip(), f"line {n}"
        if not line or line.startswith("#"):
            continue
        if line.startswith("/"):
            if is_file:
                errors.append(f"{at}: starts with '/', but commands inside a function file must not")
            line = line[1:].strip()
        elif is_chat:
            warnings.append(f"{at}: typed in chat but has no leading '/'")
        line = line.removeprefix("$")  # macro line
        if line:
            _lint_command(line, errors, warnings, at)
        else:
            errors.append(f"{at}: no command")
    return errors, warnings


def _major(value):
    """A format value may be 129 or [129, 0]."""
    value = value[0] if isinstance(value, list) and value else value
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def is_pack_mcmeta(obj, where=""):
    return "pack.mcmeta" in where or (isinstance(obj, dict) and isinstance(obj.get("pack"), dict)
                                      and any(k in obj["pack"] for k in ("pack_format", "min_format", "max_format")))


def check_pack_mcmeta(obj, pin):
    """Return (errors, warnings): the pack must declare the pinned pack format."""
    errors, warnings = [], []
    pack = obj.get("pack") if isinstance(obj, dict) else None
    if not isinstance(pack, dict):
        return ['pack.mcmeta needs a "pack" object'], warnings
    want, name = pin["pack_format"], f"Minecraft {pin['version']}"
    if "description" not in pack:
        errors.append('pack.mcmeta "pack" needs a "description"')
    lo, hi, old = _major(pack.get("min_format")), _major(pack.get("max_format")), _major(pack.get("pack_format"))
    if lo is not None and hi is not None:
        if not lo <= want <= hi:
            errors.append(f"pack.mcmeta min_format/max_format {lo}-{hi} does not include {want}, the format for {name}")
        if old is not None and old != want:
            errors.append(f"pack.mcmeta pack_format is {old}, but {name} is format {want}")
    elif "min_format" in pack or "max_format" in pack:
        errors.append("pack.mcmeta needs both min_format and max_format, each a whole number or [major, minor]")
    elif old is None:
        errors.append(f"pack.mcmeta has no pack format; {name} needs min_format and max_format {want}")
    elif old != want:
        errors.append(f"pack.mcmeta pack_format is {old}, but {name} is format {want}")
    else:
        warnings.append(f"pack.mcmeta uses pack_format alone; the Minecraft track uses min_format and max_format for {name}")
    return errors, warnings
