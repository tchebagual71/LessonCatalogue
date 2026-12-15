#!/usr/bin/env python3
"""One-time YouTube sign-in. Run this yourself, on your own computer, in a terminal.

  python tools/youtube_auth.py           open a browser, sign in, write secrets/token.json
  python tools/youtube_auth.py --check   no browser: confirm the saved sign-in still works
  python tools/youtube_auth.py --show    print token.json so you can paste it into a CI secret

Needs secrets/client_secret.json (an OAuth client of type "Desktop app" from the
Google Cloud console). The token it writes lets the pipeline upload to your channel,
so treat it like a password: it stays in secrets/, which git ignores.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.upload import (SCOPES, SECRETS, UploadSetupError, _build_service, can_manage,  # noqa: E402
                             is_interactive, load_credentials)


def check():
    creds, scopes = load_credentials()
    me = _build_service(creds).channels().list(part="snippet", mine=True).execute()
    names = [c["snippet"]["title"] for c in me.get("items", [])]
    print("Sign-in works. Channel:", ", ".join(names) or "(this account has no channel yet)")
    if not can_manage(scopes):
        print("This is an older sign-in that can upload videos and thumbnails but not captions or "
              "playlists. Run `python tools/youtube_auth.py` again to grant those.")


def sign_in():
    if not is_interactive():
        sys.exit("This step needs a person and a browser, so it will not run in CI, cron or a pipe. "
                 "Run it in a terminal on your own computer, then give CI the result "
                 "(see --show).")
    client = SECRETS / "client_secret.json"
    if not client.is_file():
        sys.exit(f"Missing {client}. Create an OAuth client of type 'Desktop app' in the Google Cloud "
                 "console and save its JSON there.")
    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES)
    # offline + consent: always get a refresh token, even if this account signed in before
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not creds.refresh_token:
        sys.exit("Google did not return a refresh token. Remove this app under your Google Account's "
                 "third-party access page and run this again.")
    token = SECRETS / "token.json"
    token.write_text(creds.to_json())
    os.chmod(token, 0o600)
    print(f"Saved {token}. Upload can now run with nobody at the keyboard.")
    missing = [s for s in SCOPES if s not in (creds.scopes or [])]
    if missing:
        print("Warning: not every permission was ticked on the consent screen, so captions and "
              "playlists will be skipped. Run this again and allow all of them.")


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if arg == "--check":
            check()
        elif arg == "--show":
            token = SECRETS / "token.json"
            if not token.is_file():
                sys.exit(f"No {token} yet. Run this without --show first.")
            print(json.dumps(json.loads(token.read_text())))
        elif arg in ("", "--login"):
            sign_in()
        else:
            sys.exit(__doc__)
    except UploadSetupError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
