"""Upload approved episodes to YouTube with the official Data API.

One-time setup (README, 'YouTube'): put your OAuth client file at
secrets/client_secret.json. The first upload opens a browser so YOU sign in;
the token is then kept in secrets/token.json. Nothing here sees your password.
"""
import json
import shutil
import sys

from .common import REVIEW, ROOT

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
SECRETS = ROOT / "secrets"


def _service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token = SECRETS / "token.json"
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.is_file() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            client = SECRETS / "client_secret.json"
            if not client.is_file():
                sys.exit(f"Missing {client}. See README, 'YouTube'.")
            creds = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES).run_local_server(port=0)
        token.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def upload_approved(cfg):
    from googleapiclient.http import MediaFileUpload

    if cfg.get("made_for_kids") not in (True, False):
        sys.exit("Set made_for_kids to true or false in config.yaml before uploading. "
                 "YouTube requires this declaration and it is your legal call, not the pipeline's.")
    folders = sorted(p for p in (REVIEW / "approved").iterdir() if p.is_dir())
    if not folders:
        print("Nothing in review/approved.")
        return
    yt = _service()
    for folder in folders:
        ep = json.loads((folder / "episode.json").read_text())
        body = {
            "snippet": {"title": ep["title"][:100], "description": ep["description"],
                        "tags": ep.get("tags", []), "categoryId": cfg["youtube_category_id"]},
            "status": {"privacyStatus": cfg["upload_privacy"],
                       "selfDeclaredMadeForKids": cfg["made_for_kids"]},
        }
        media = MediaFileUpload(str(folder / "video.mp4"), chunksize=-1, resumable=True)
        resp = yt.videos().insert(part="snippet,status", body=body, media_body=media).execute()
        (folder / "youtube.json").write_text(json.dumps({"video_id": resp["id"]}, indent=2))
        shutil.move(str(folder), str(REVIEW / "uploaded" / folder.name))
        print(f"Uploaded {ep['id']} as {cfg['upload_privacy']}: https://youtu.be/{resp['id']}")
