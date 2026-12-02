"""
config.py - everything you are likely to change lives here.

The only line you MUST change is VIDEO_ID (or set the VIDEO_ID environment
variable / GitHub secret instead).
"""
import os

# The part after "watch?v=" in your video's link.
# Example: https://www.youtube.com/watch?v=dQw4w9WgXcQ  ->  "dQw4w9WgXcQ"
VIDEO_ID = os.environ.get("VIDEO_ID", "TLNnNaCY2O4")

# Timezone used for the "Last updated" line.
TIMEZONE = os.environ.get("TIMEZONE", "America/Toronto")

# How often the script runs (minutes). Used for --loop and the thumbnail timer.
RUN_EVERY_MIN = int(os.environ.get("RUN_EVERY_MIN", "10"))

# Upload a fresh thumbnail roughly this often (minutes). Each upload costs 50 quota units.
THUMB_EVERY_MIN = int(os.environ.get("THUMB_EVERY_MIN", "60"))

# How many recent comments to show in the description.
COMMENTS_TO_SHOW = 5

# ---------------------------------------------------------------------------
# TEXT TEMPLATES
# Available placeholders: {views} {likes} {comments} {updated}
# and {recent_comments} (description only).
# YouTube rules: title max 100 characters; no "<" or ">" anywhere.
# ---------------------------------------------------------------------------

TITLE_TEMPLATE = "This video is ALIVE – it has {views} views right now"

DESCRIPTION_TEMPLATE = """This video updates ITSELF in real time - title, description and thumbnail.
And an AI wrote the code that does it. \U0001F916

\U0001F440 {views} views | \U0001F44D {likes} likes | \U0001F4AC {comments} comments

\U0001F680 RECENT COMMENTS:
-------------------------------
{recent_comments}
-------------------------------

Leave a comment to see your name here!

Last updated: {updated}
"""

# Thumbnail text and colours
THUMB_TOP_TEXT = "THIS VIDEO"
THUMB_MAIN_TEXT = "IS ALIVE."
THUMB_LABEL = "LIVE VIEW COUNTER"
THUMB_BG = (8, 8, 10)
THUMB_WHITE = (240, 240, 240)
THUMB_YELLOW = (255, 212, 0)
THUMB_RED = (255, 51, 85)
