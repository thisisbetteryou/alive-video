"""
auth_setup.py - run this ONCE on your computer.

It opens your browser, you sign in with the Google account that owns the
YouTube channel, click "Allow", and it saves token.json next to this file.
update_video.py then uses token.json forever (as long as your Google Cloud
app is set to "In production" - see the guide).

    python auth_setup.py
"""
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

HERE = Path(__file__).parent
CLIENT_SECRET = HERE / "client_secret.json"
TOKEN = HERE / "token.json"

# One scope covers reading stats, reading comments, editing the video and setting thumbnails.
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


def main():
    if not CLIENT_SECRET.exists():
        raise SystemExit(
            "client_secret.json not found.\n"
            "Download it from Google Cloud Console > APIs & Services > Credentials "
            "(OAuth client, type 'Desktop app') and put it in this folder."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    TOKEN.write_text(creds.to_json())
    print(f"Saved {TOKEN.name}. Keep it private - it controls your channel.")
    print("Next: python update_video.py --dry-run")


if __name__ == "__main__":
    main()
