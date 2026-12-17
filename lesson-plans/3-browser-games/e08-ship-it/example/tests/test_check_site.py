"""Run from the example folder:  python -m pytest tests -q"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLE = os.path.dirname(HERE)
sys.path.insert(0, EXAMPLE)

import check_site  # noqa: E402


def write(root, name, text=""):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def run(folder):
    return subprocess.run([sys.executable, os.path.join(EXAMPLE, "check_site.py"), str(folder)],
                          capture_output=True, text=True)


def test_the_real_site_passes():
    result = run(os.path.join(EXAMPLE, "moss-hopper-site"))
    assert result.returncode == 0, result.stdout
    assert "No problems found" in result.stdout


def test_the_staged_site_fails_with_both_problems():
    result = run(os.path.join(EXAMPLE, "catch-broken-paths"))
    assert result.returncode == 1
    assert "/js/game.js" in result.stdout and "starts with a slash" in result.stdout
    assert "img/Icon.svg" in result.stdout and "the real name is img/icon.svg" in result.stdout
    assert "2 problem(s)" in result.stdout


def test_leading_slash(tmp_path):
    write(tmp_path, "index.html", '<script src="/js/game.js"></script>')
    write(tmp_path, "js/game.js")
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert len(problems) == 1 and "starts with a slash" in problems[0]


def test_wrong_case_in_file_and_in_folder(tmp_path):
    write(tmp_path, "index.html", '<img src="img/Hero.PNG"><img src="IMG/hero.png">')
    write(tmp_path, "img/hero.png")
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert len(problems) == 2
    assert all("the real name is img/hero.png" in p for p in problems)


def test_missing_file_and_line_number(tmp_path):
    write(tmp_path, "index.html", '<p>hi</p>\n<img src="img/gone.png">')
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert problems == ["index.html, line 2: img/gone.png\n    file not found"]


def test_css_urls_are_relative_to_the_css_file(tmp_path):
    write(tmp_path, "index.html", '<link rel="stylesheet" href="css/style.css">')
    write(tmp_path, "css/style.css", "body { background: url('../img/bg.png'); }\n.x { background: url(img/bg.png); }")
    write(tmp_path, "img/bg.png")
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert len(problems) == 1 and problems[0].startswith("css/style.css, line 2: img/bg.png")


def test_backslash_drive_letter_and_file_scheme(tmp_path):
    write(tmp_path, "index.html",
          '<img src="img\\a.png">\n<img src="C:/Users/me/game/img/a.png">\n<img src="file:///home/me/a.png">')
    write(tmp_path, "img/a.png")
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert len(problems) == 3
    assert "backslash" in problems[0] and "one computer" in problems[1] and "one computer" in problems[2]


def test_missing_or_misnamed_index(tmp_path):
    write(tmp_path, "Index.html", "<p>hi</p>")
    problems, _, _, _ = check_site.check_site(str(tmp_path))
    assert problems == ["Index.html: the start page must be named index.html, all lower case"]
    empty = tmp_path / "empty"
    empty.mkdir()
    problems, _, _, _ = check_site.check_site(str(empty))
    assert len(problems) == 1 and "index.html: not found" in problems[0]


def test_things_that_are_fine(tmp_path):
    write(tmp_path, "index.html",
          '<a href="#top">top</a> <a href="mailto:someone">mail</a> <img src="data:image/png;base64,AAAA">\n'
          '<a href="about/">about</a> <img src="img/a%20b.png?v=2#x"> <a href="./img/../index.html">home</a>\n'
          '<script src="//cdn.invalid/lib.js"></script>')
    write(tmp_path, "about/index.html", '<a href="../index.html">back</a>')
    write(tmp_path, "img/a b.png")
    problems, notes, files, refs = check_site.check_site(str(tmp_path))
    assert problems == []
    assert len(notes) == 1 and "outside link" in notes[0]
    assert files == 2


def test_climbing_out_of_the_folder(tmp_path):
    site = tmp_path / "site"
    write(site, "index.html", '<img src="../secret.png">')
    write(tmp_path, "secret.png")
    problems, _, _, _ = check_site.check_site(str(site))
    assert len(problems) == 1 and "climbs out" in problems[0]


def test_usage_errors():
    assert subprocess.run([sys.executable, os.path.join(EXAMPLE, "check_site.py")],
                          capture_output=True, text=True).returncode == 2
    assert run("no-such-folder").returncode == 2
