"""Run from the example folder:  python -m pytest tests -q

The key-shaped strings used here are built from pieces while the test runs,
so this file itself contains nothing a scanner would flag. All are fake.
"""
import ast
import subprocess
import sys
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))

import scan_secrets  # noqa: E402
import show_request  # noqa: E402

FAKE_TAIL = "FAKE" + "0123456789abcdef" * 2


def run_scanner(path):
    return subprocess.run([sys.executable, str(EXAMPLE / "scan_secrets.py"), str(path)],
                          capture_output=True, text=True, timeout=30)


def rules_hit(text):
    return [name for _, name, _ in scan_secrets.scan_text(text)]


def test_finds_a_key_assigned_in_code():
    line = 'API_KEY = "' + "sk-" + FAKE_TAIL + '"'
    assert rules_hit(line) == ["secret assigned in code"]


def test_finds_a_password_in_a_dictionary():
    line = '"password": "' + "FAKE-not-a-password" + '",'
    assert rules_hit(line) == ["secret assigned in code"]


def test_finds_bare_key_shapes_anywhere_in_a_line():
    for key in ("sk-" + FAKE_TAIL, "gh" + "p_" + FAKE_TAIL, "AKIA" + "FAKE" * 4):
        assert rules_hit(f"note to self: the key is {key} ok") == ["key-shaped string"], key


def test_finds_a_private_key_header():
    line = "-----BEGIN " + "RSA PRIVATE KEY-----"
    assert rules_hit(line) == ["private key block"]


def test_ignores_keys_read_from_the_environment():
    clean = [
        'api_key = os.environ["DEMO_API_KEY"]',
        'api_key = os.environ.get("DEMO_API_KEY", "")',
        "token_count = 0",
        'password = input("Password: ")',
        'API_KEY = ""',
        "DEMO_API_KEY=",
    ]
    for line in clean:
        assert rules_hit(line) == [], line


def test_the_secret_is_never_printed_in_full():
    secret = "sk-" + FAKE_TAIL
    (number, name, shown), = scan_secrets.scan_text('token = "' + secret + '"')
    assert number == 1
    assert secret not in shown
    assert shown.startswith(secret[:4]) and str(len(secret)) in shown


def test_reports_the_right_line_number():
    text = "one\ntwo\n" + 'secret = "' + FAKE_TAIL + '"\nfour\n'
    assert [n for n, _, _ in scan_secrets.scan_text(text)] == [3]


def test_sample_folder_has_exactly_the_four_planted_fakes():
    result = run_scanner(EXAMPLE / "leaky_project")
    assert result.returncode == 1
    found = [line for line in result.stdout.splitlines() if "leaky_project" in line]
    assert len(found) == 4
    assert sum("config.py" in line for line in found) == 2
    assert sum("notes.txt" in line for line in found) == 1
    assert sum("error_log.txt" in line for line in found) == 1
    assert not any("app.py" in line for line in found)
    assert "FAKE-hunter2-not-real" not in result.stdout


def test_the_staged_hard_coded_key_is_caught():
    result = run_scanner(EXAMPLE / "catch_hardcoded_key.py")
    assert result.returncode == 1
    assert "catch_hardcoded_key.py:11: secret assigned in code" in result.stdout


def test_the_reference_scripts_are_clean():
    for name in ("show_request.py", "scan_secrets.py", ".env.example", ".gitignore"):
        result = run_scanner(EXAMPLE / name)
        assert result.returncode == 0, (name, result.stdout)


def test_clean_folder_exits_zero(tmp_path):
    (tmp_path / "hello.py").write_text('print("hello")\n', encoding="utf-8")
    result = run_scanner(tmp_path)
    assert result.returncode == 0
    assert "No key-shaped strings found" in result.stdout


def test_env_file_must_be_in_gitignore(tmp_path):
    (tmp_path / ".env").write_text("DEMO_API_KEY=" + FAKE_TAIL + "\n", encoding="utf-8")
    result = run_scanner(tmp_path)
    assert result.returncode == 1
    assert ".env exists but .gitignore does not list it" in result.stdout
    assert FAKE_TAIL not in result.stdout

    (tmp_path / ".gitignore").write_text("__pycache__/\n.env\n", encoding="utf-8")
    result = run_scanner(tmp_path)
    assert result.returncode == 0, result.stdout


def test_skips_binary_files_and_git_folder(tmp_path):
    (tmp_path / "photo.bin").write_bytes(b"\xff\xfe\x00\x01" * 50)
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text('token = "' + FAKE_TAIL + '"\n', encoding="utf-8")
    assert run_scanner(tmp_path).returncode == 0


def test_missing_path_is_an_error():
    result = run_scanner(EXAMPLE / "no_such_folder")
    assert result.returncode == 1
    assert "Cannot find" in result.stderr


# --- show_request.py ---------------------------------------------------------

def run_show(env_value, *args):
    import os
    env = {k: v for k, v in os.environ.items() if k != "DEMO_API_KEY"}
    if env_value is not None:
        env["DEMO_API_KEY"] = env_value
    return subprocess.run([sys.executable, str(EXAMPLE / "show_request.py"), *args],
                          capture_output=True, text=True, timeout=30, env=env)


def test_without_the_key_it_explains_and_fails():
    result = run_show(None, "hello")
    assert result.returncode == 1
    assert "DEMO_API_KEY is not set" in result.stderr
    assert "Traceback" not in result.stderr


def test_with_the_key_it_shows_a_masked_request_and_sends_nothing():
    key = "demo-" + FAKE_TAIL
    result = run_show(key, "Is it going to rain?")
    assert result.returncode == 0, result.stderr
    assert key not in result.stdout
    assert "Is it going to rain?" in result.stdout
    assert "Sent:          no (dry run)" in result.stdout


def test_the_real_request_does_carry_the_key():
    request = show_request.build_request("hi", "demo-" + FAKE_TAIL)
    assert request["headers"]["Authorization"] == "Bearer demo-" + FAKE_TAIL


def test_short_secrets_are_fully_hidden():
    assert show_request.mask("abc12345") == "********"


def test_neither_script_can_reach_the_network():
    """No import of anything that opens a connection or runs another program."""
    banned = {"socket", "ssl", "urllib", "http", "requests", "httpx", "ftplib",
              "smtplib", "asyncio", "subprocess", "webbrowser"}
    for name in ("show_request.py", "scan_secrets.py"):
        tree = ast.parse((EXAMPLE / name).read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add((node.module or "").split(".")[0])
        assert not imported & banned, (name, imported & banned)
        assert imported <= {"os", "re", "sys"}, (name, imported)
