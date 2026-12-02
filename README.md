# This Video Is ALIVE

Makes a YouTube video update its own title, description and thumbnail with live stats.

## Files
| File | What it does |
| --- | --- |
| `config.py` | Your video ID, text templates, colours, timing. **Edit this.** |
| `auth_setup.py` | Run once: sign in to YouTube, saves `token.json`. |
| `update_video.py` | The script that updates the video. |
| `thumbnail.py` | Draws the live-count thumbnail. |
| `.github/workflows/alive.yml` | Runs it every 10 min on GitHub, free. |

## Quick start (Mac Terminal)
```bash
cd "$HOME/COWORK STATION/alive-video"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# put client_secret.json in this folder, set VIDEO_ID in config.py
python auth_setup.py
python update_video.py --dry-run
python update_video.py --thumb
python update_video.py --loop     # or set up GitHub Actions
```

Never share `client_secret.json` or `token.json`. They are in `.gitignore`.
