"""
update_video.py - makes your YouTube video "alive".

Every run it:
  1. reads views / likes / comment count       (videos.list        = 1 quota unit)
  2. reads the newest comments                  (commentThreads.list = 1 unit)
  3. rewrites title + description if changed    (videos.update      = 50 units)
  4. about once an hour uploads a new thumbnail (thumbnails.set     = 50 units)
Default daily quota is 10,000 units, so every 10 minutes fits comfortably.

Usage:
    python update_video.py --dry-run     # show what it WOULD write, change nothing
    python update_video.py               # update once
    python update_video.py --thumb       # update once and force a new thumbnail
    python update_video.py --loop        # keep running every RUN_EVERY_MIN minutes (computer must stay on)
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

import config
from thumbnail import make_thumbnail

HERE = Path(__file__).parent
TOKEN = HERE / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


# ---------------------------------------------------------------- helpers
def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def clean(text):
    """YouTube rejects '<' and '>' in titles and descriptions; keep comments to one short line."""
    text = text.replace("<", "").replace(">", "")
    text = " ".join(text.split())
    return text[:80] + ("..." if len(text) > 80 else "")


def without_timestamp(description):
    """Compare descriptions while ignoring the 'Last updated' line."""
    return "\n".join(l for l in description.splitlines() if not l.startswith("Last updated")).strip()


def get_youtube():
    token_json = os.environ.get("YT_TOKEN_JSON")  # used on GitHub Actions
    if token_json:
        info = json.loads(token_json)
    elif TOKEN.exists():
        info = json.loads(TOKEN.read_text())
    else:
        sys.exit("No token found. Run: python auth_setup.py")
    creds = Credentials.from_authorized_user_info(info, SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


# ---------------------------------------------------------------- API calls
def get_video(yt):
    res = yt.videos().list(part="snippet,statistics", id=config.VIDEO_ID).execute()
    if not res.get("items"):
        sys.exit(f"Video '{config.VIDEO_ID}' not found. Check VIDEO_ID and that this account owns it.")
    return res["items"][0]


def get_recent_comments(yt):
    try:
        res = yt.commentThreads().list(
            part="snippet", videoId=config.VIDEO_ID, order="time",
            maxResults=config.COMMENTS_TO_SHOW, textFormat="plainText",
        ).execute()
    except HttpError as e:
        log(f"Could not read comments ({e.status_code}). Are comments turned on?")
        return []
    out = []
    for item in res.get("items", []):
        s = item["snippet"]["topLevelComment"]["snippet"]
        name = s.get("authorDisplayName", "someone")
        if not name.startswith("@"):
            name = "@" + name
        out.append(f"✍️ {clean(name)}: {clean(s.get('textOriginal', ''))}")
    return out


def update_text(yt, video, title, description):
    old = video["snippet"]
    # Send back only writable fields so nothing else (tags, category, language) is lost.
    snippet = {"title": title, "description": description, "categoryId": old["categoryId"]}
    for key in ("tags", "defaultLanguage", "defaultAudioLanguage"):
        if key in old:
            snippet[key] = old[key]
    yt.videos().update(part="snippet", body={"id": config.VIDEO_ID, "snippet": snippet}).execute()


def upload_thumbnail(yt, path):
    yt.thumbnails().set(videoId=config.VIDEO_ID, media_body=MediaFileUpload(str(path), mimetype="image/png")).execute()


def thumbnail_due():
    minute_of_day = int(time.time() // 60) % (24 * 60)
    return minute_of_day % config.THUMB_EVERY_MIN < config.RUN_EVERY_MIN


# ---------------------------------------------------------------- one run
def run_once(dry_run=False, force_thumb=False):
    yt = get_youtube()
    video = get_video(yt)
    stats = video.get("statistics", {})
    views = int(stats.get("viewCount", 0))
    likes = int(stats.get("likeCount", 0))
    comments = int(stats.get("commentCount", 0))

    recent = get_recent_comments(yt) or ["✍️ Be the first to comment!"]
    updated = datetime.now(ZoneInfo(config.TIMEZONE)).strftime("%b %d, %I:%M %p %Z")
    values = dict(views=f"{views:,}", likes=f"{likes:,}", comments=f"{comments:,}", updated=updated)

    title = config.TITLE_TEMPLATE.format(**values).replace("<", "").replace(">", "")[:100]
    description = config.DESCRIPTION_TEMPLATE.format(recent_comments="\n".join(recent), **values)
    description = description.replace("<", "").replace(">", "")[:4900]

    old = video["snippet"]
    text_changed = title != old["title"] or without_timestamp(description) != without_timestamp(old["description"])
    do_thumb = force_thumb or thumbnail_due()

    log(f"views={views:,} likes={likes:,} comments={comments:,}")
    if dry_run:
        print("\n--- TITLE ---\n" + title + "\n\n--- DESCRIPTION ---\n" + description)
        path = make_thumbnail(views, HERE / "thumbnail_preview.png")
        log(f"Dry run: nothing changed on YouTube. Thumbnail preview saved to {path.name}")
        return

    if text_changed:
        update_text(yt, video, title, description)
        log(f"Title/description updated -> {title}")
    else:
        log("Nothing changed since last run; skipped update (saves quota).")

    if do_thumb:
        try:
            upload_thumbnail(yt, make_thumbnail(views, HERE / "thumbnail.png"))
            log("Thumbnail updated.")
        except HttpError as e:
            log(f"Thumbnail failed ({e.status_code}). Is your channel phone-verified? {e.reason}")


def main():
    p = argparse.ArgumentParser(description="Make a YouTube video update itself.")
    p.add_argument("--dry-run", action="store_true", help="show the new text, change nothing")
    p.add_argument("--thumb", action="store_true", help="force a thumbnail upload this run")
    p.add_argument("--loop", action="store_true", help="repeat every RUN_EVERY_MIN minutes")
    a = p.parse_args()

    if config.VIDEO_ID.startswith("PASTE_"):
        sys.exit("Set VIDEO_ID in config.py first.")

    if not a.loop:
        run_once(a.dry_run, a.thumb)
        return
    log(f"Looping every {config.RUN_EVERY_MIN} min. Press Ctrl+C to stop.")
    while True:
        try:
            run_once(a.dry_run, a.thumb)
        except HttpError as e:
            log(f"YouTube API error {e.status_code}: {e.reason}  (will retry next round)")
        except Exception as e:  # keep the loop alive on network blips
            log(f"Error: {e}  (will retry next round)")
        time.sleep(config.RUN_EVERY_MIN * 60)


if __name__ == "__main__":
    main()
