"""Build a request to a pretend service and show it. Nothing is sent.

The point of this file is where the key comes from: the environment, never
the source code. Set it in the terminal first.

  macOS / Linux:        export DEMO_API_KEY="your key here"
  Windows PowerShell:   $env:DEMO_API_KEY = "your key here"
  Windows cmd:          set DEMO_API_KEY=your key here

Usage:  python show_request.py "your question"
"""
import os
import sys

KEY_NAME = "DEMO_API_KEY"
SERVICE = "the pretend Demo Service (no such service; nothing leaves this computer)"


def get_key(environ=None):
    """Return the key from the environment, or stop with a helpful message."""
    environ = os.environ if environ is None else environ
    key = environ.get(KEY_NAME, "").strip()
    if not key:
        sys.exit(
            f"{KEY_NAME} is not set.\n"
            f"Set it in this terminal, then run the command again.\n"
            f'  macOS / Linux:       export {KEY_NAME}="your key here"\n'
            f'  Windows PowerShell:  $env:{KEY_NAME} = "your key here"'
        )
    return key


def mask(secret):
    """Show enough to recognise a secret, never enough to use it."""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-2:]} ({len(secret)} characters)"


def build_request(question, key):
    """Return the request as plain data. A real client would send this."""
    return {
        "to": SERVICE,
        "headers": {"Authorization": f"Bearer {key}"},
        "body": {"question": question},
    }


def describe(request):
    """The request as text that is safe to show: the key is masked."""
    key = request["headers"]["Authorization"].removeprefix("Bearer ")
    return "\n".join([
        f"To:            {request['to']}",
        f"Authorization: Bearer {mask(key)}",
        f"Question:      {request['body']['question']}",
        "Sent:          no (dry run)",
    ])


def main():
    if len(sys.argv) != 2:
        sys.exit('Usage: python show_request.py "your question"')
    key = get_key()
    print(describe(build_request(sys.argv[1], key)))


if __name__ == "__main__":
    main()
