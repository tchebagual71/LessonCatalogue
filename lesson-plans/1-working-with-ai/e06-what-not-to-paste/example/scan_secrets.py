"""Look for key-shaped strings in a file or folder before you share it.

Usage:  python scan_secrets.py PATH        (PATH is a folder or a single file)

Prints one line per finding with the value masked, and exits with code 1 if
anything was found, 0 if not. It only reads files. It changes nothing and
sends nothing anywhere.

A clean result means "nothing matched these patterns", not "there are no
secrets here". A scanner knows shapes, not meanings.
"""
import os
import re
import sys

SKIP_FOLDERS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}
MAX_BYTES = 1_000_000

# Each rule: (name, pattern). Group 1, when there is one, is the secret itself.
RULES = [
    # api_key = "...", "password": "...", TOKEN='...'  with a quoted value of 8+ characters
    ("secret assigned in code", re.compile(
        r"""(?ix) [\w-]* (?:api[_-]?key|secret|token|passw(?:or)?d) [\w-]* ["']?
            \s* [:=] \s* ["']([^"'\s]{8,})["']""")),
    # Common key formats: a short prefix, a dash or underscore, a long random tail.
    ("key-shaped string", re.compile(r"\b((?:sk|pk|rk)-[A-Za-z0-9_-]{16,})")),
    ("key-shaped string", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{20,})")),
    ("key-shaped string", re.compile(r"\b(AKIA[0-9A-Z]{16})\b")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]

GITIGNORE_LINES_THAT_COVER_ENV = {".env", "/.env", ".env*", "*.env"}


def mask(secret):
    """Show enough to recognise a secret, never enough to use it."""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-2:]} ({len(secret)} characters)"


def scan_text(text):
    """Return a list of (line_number, rule_name, masked_value) for one text."""
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        seen = set()
        for name, pattern in RULES:
            for match in pattern.finditer(line):
                secret = match.group(1) if pattern.groups else match.group(0)
                if secret in seen:
                    continue
                seen.add(secret)
                findings.append((number, name, mask(secret)))
    return findings


def files_in(path):
    """Yield every file under path, skipping folders that are not yours to check."""
    if os.path.isfile(path):
        yield path
        return
    for folder, subfolders, names in os.walk(path):
        subfolders[:] = sorted(d for d in subfolders if d not in SKIP_FOLDERS)
        for name in sorted(names):
            yield os.path.join(folder, name)


def read_text(path):
    """Return the file's text, or None for files that are too big or not text."""
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, OSError):
        return None


def env_file_problem(folder):
    """A .env file is where keys belong, but only if git is told to ignore it."""
    if not os.path.isfile(os.path.join(folder, ".env")):
        return None
    ignore = read_text(os.path.join(folder, ".gitignore")) or ""
    lines = {line.strip() for line in ignore.splitlines()}
    if lines & GITIGNORE_LINES_THAT_COVER_ENV:
        return None
    return ".env exists but .gitignore does not list it"


def scan(path):
    """Return a list of printable finding lines for a file or folder."""
    lines = []
    if os.path.isdir(path):
        problem = env_file_problem(path)
        if problem:
            lines.append(f"{os.path.join(path, '.env')}: {problem}")
    for file_path in files_in(path):
        if os.path.basename(file_path) == ".env":
            continue  # keys are meant to be here; the check above covers it
        text = read_text(file_path)
        if text is None:
            continue
        for number, name, masked in scan_text(text):
            lines.append(f"{file_path}:{number}: {name}: {masked}")
    return lines


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python scan_secrets.py PATH")
    path = sys.argv[1]
    if not os.path.exists(path):
        sys.exit(f"Cannot find: {path}")
    findings = scan(path)
    for line in findings:
        print(line)
    if findings:
        print(f"\n{len(findings)} possible secret(s). Do not paste, share or commit until each one is dealt with.")
        sys.exit(1)
    print("No key-shaped strings found. (That is not proof there are no secrets.)")


if __name__ == "__main__":
    main()
