"""Check a static website folder before you publish it.

    python check_site.py moss-hopper-site

It reads every .html and .css file in the folder and looks at each file they point to
(src="...", href="...", url(...)). It reports:

  - paths that start with a slash, a drive letter or file: (they only work on one computer
    or only at the very top of a web address)
  - paths with backslashes
  - files that do not exist
  - files that exist but with different capital letters (works on Windows and macOS,
    fails on the web)
  - a missing index.html at the top of the folder

It cannot see paths that JavaScript builds while the page runs.
Exit code 0 means no problems, 1 means problems were found, 2 means bad usage.
Standard library only.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote

LINK_ATTRS = {"src", "href", "poster"}
SKIP_PREFIXES = ("#", "data:", "mailto:", "tel:", "javascript:", "about:")
CSS_URL = re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)|@import\s+['"]([^'"]+)['"]""")


class LinkFinder(HTMLParser):
    """Collects (line number, path) for every src/href/poster and inline style url()."""

    def __init__(self):
        super().__init__()
        self.found = []
        self._in_style = False

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        if tag == "style":
            self._in_style = True
        for name, value in attrs:
            if not value:
                continue
            if name in LINK_ATTRS:
                self.found.append((line, value.strip()))
            elif name == "srcset":
                for part in value.split(","):
                    if part.strip():
                        self.found.append((line, part.strip().split()[0]))
            elif name == "style":
                self.found.extend((line, ref) for ref in css_refs(value))

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_style:
            line = self.getpos()[0]
            self.found.extend((line, ref) for ref in css_refs(data))


def css_refs(text):
    return [(a or b).strip() for a, b in CSS_URL.findall(text)]


def css_refs_with_lines(text):
    out = []
    for number, line in enumerate(text.splitlines(), start=1):
        out.extend((number, ref) for ref in css_refs(line))
    return out


def real_name(folder, name):
    """How `name` is really spelled inside `folder`: (exact match?, real spelling or None)."""
    try:
        names = os.listdir(folder)
    except OSError:
        return False, None
    if name in names:
        return True, name
    for other in names:
        if other.lower() == name.lower():
            return False, other
    return False, None


def check_reference(root, source_file, ref):
    """Returns (kind, message) for a problem, ("note", message) for an outside link, or None."""
    if not ref or ref.startswith(SKIP_PREFIXES):
        return None
    if re.match(r"^(https?:)?//", ref):
        return ("note", "outside link (needs the internet, cannot be checked here)")
    if "\\" in ref:
        return ("problem", "uses a backslash; web paths use forward slashes: " + ref.replace("\\", "/"))
    if re.match(r"^[A-Za-z]:", ref) or ref.lower().startswith("file:"):
        return ("problem", "points at a place on one computer; use a path relative to this file")
    if ref.startswith("/"):
        return ("problem", "starts with a slash, so it is looked up from the top of the web "
                           "address, not from your folder; remove the leading slash and make "
                           "it relative to this file")
    path = unquote(re.split(r"[?#]", ref, maxsplit=1)[0])
    if not path:
        return None
    folder = os.path.dirname(source_file)
    real_parts = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            folder = os.path.dirname(folder)
            real_parts.append("..")
            if os.path.commonpath([os.path.abspath(root), os.path.abspath(folder)]) != os.path.abspath(root):
                return ("problem", "climbs out of the site folder with ..; that file will not be published")
            continue
        exact, real = real_name(folder, part)
        if real is None:
            return ("problem", "file not found")
        if not exact:
            real_parts.append(real)
            rest = path.split("/")[len(real_parts):]
            return ("problem", "capital letters do not match: the real name is "
                               + "/".join(real_parts + rest)
                               + " (this works on Windows and macOS but fails on the web)")
        real_parts.append(real)
        folder = os.path.join(folder, real)
    if os.path.isdir(folder) and not real_name(folder, "index.html")[0]:
        return ("problem", "points at a folder that has no index.html")
    return None


def check_site(root):
    """Returns (problems, notes, files_checked, references_checked). Each item is a text line."""
    problems, notes = [], []
    files = refs = 0

    exact, real = real_name(root, "index.html")
    if not exact:
        if real:
            problems.append(f"{real}: the start page must be named index.html, all lower case")
        else:
            problems.append("index.html: not found at the top of the folder; "
                            "the web address would show a 'not found' page")

    for folder, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for filename in sorted(filenames):
            lower = filename.lower()
            if not lower.endswith((".html", ".htm", ".css")):
                continue
            full = os.path.join(folder, filename)
            shown = os.path.relpath(full, root).replace(os.sep, "/")
            with open(full, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            if lower.endswith(".css"):
                found = css_refs_with_lines(text)
            else:
                finder = LinkFinder()
                finder.feed(text)
                found = finder.found
            files += 1
            for line, ref in found:
                refs += 1
                result = check_reference(root, full, ref)
                if result is None:
                    continue
                kind, message = result
                (problems if kind == "problem" else notes).append(f"{shown}, line {line}: {ref}\n    {message}")
    return problems, notes, files, refs


def main(argv):
    if len(argv) != 2:
        print("Usage: python check_site.py <site folder>")
        return 2
    root = argv[1]
    if not os.path.isdir(root):
        print(f"Not a folder: {root}")
        return 2
    problems, notes, files, refs = check_site(root)
    print(f"Checked {files} file(s) and {refs} path(s) in {root}")
    for note in notes:
        print("note: " + note)
    for problem in problems:
        print("PROBLEM: " + problem)
    if problems:
        print(f"\n{len(problems)} problem(s). Fix them before you publish.")
        return 1
    print("No problems found. Every path is relative and every file exists.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
