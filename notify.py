"""Send today's Monologue puzzle to the phone through ntfy. Run by .github/workflows/notify.yml.

The topic comes from the NTFY_TOPIC secret. Scheduled runs only send at SEND_HOUR New York time
(the workflow fires twice so it's right in both standard and daylight time); a manual run sends now.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://gottfriedluke1-lang.github.io/monologue/"
EPOCH = dt.date(2026, 12, 2)      # Day #1, as in index.html
SEND_HOUR = 7
TZ = ZoneInfo("America/New_York")


def main():
    now = dt.datetime.now(TZ)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and now.hour != SEND_HOUR:
        print(f"{now:%H:%M} in New York, not {SEND_HOUR}:00 yet; skipping this run.")
        return
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        sys.exit("NTFY_TOPIC secret is missing.")

    day = (now.date() - EPOCH).days + 1
    sched = json.loads((Path(__file__).parent / "docs" / "schedule.json").read_text(encoding="utf-8"))
    entry = sched.get(str(day)) or {}
    text = entry.get("text") or "Today's monologue is ready."
    body = {
        "topic": topic,
        "title": f"Monologue · Day #{day}",
        "message": text + "\n\nName the film or show in 6 guesses.",
        "tags": ["clapper"],
        "click": SITE,
        "actions": [{"action": "view", "label": "Play", "url": SITE, "clear": True}],
    }
    req = urllib.request.Request("https://ntfy.sh/", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"Sent Day #{day}: HTTP {r.status}")


if __name__ == "__main__":
    main()
