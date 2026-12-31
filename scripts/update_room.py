"""Refresh the pixel room: the weather outside, my latest public commits, my repos,
and whatever visitors asked for by opening an issue.

    python scripts/update_room.py OUT_DIR

OUT_DIR/state.json, if there, is the previous state. It keeps the pet count and
stands in for any service that is down. Issue numbers that were acted on are
written to OUT_DIR/../handled.txt so the workflow can close them.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pixel_room import SLICES, build

USER = REPO = "Aspect022"
LAT, LON = 12.97, 77.59
# Exact issue titles. Anything else a visitor types is ignored.
ACTIONS = {"pet the cat": "PETTED THE CAT", "flip the lights": "HIT THE LIGHTS"}
WEATHER = [  # highest WMO code covered, scene in the window, words on the sign
    (1, "clear", "CLEAR"), (2, "clouds", "CLOUDY"), (3, "clouds", "OVERCAST"), (48, "fog", "FOGGY"),
    (57, "rain", "DRIZZLE"), (67, "rain", "RAIN"), (77, "snow", "SNOW"), (82, "rain", "SHOWERS"),
    (86, "snow", "SNOW"), (99, "storm", "STORM"),
]


def get(url, tries=3):
    """GET JSON. Actions runners share addresses, so a busy API gets a couple of spaced retries."""
    for attempt in range(1, tries + 1):
        try:
            return fetch(url)
        except OSError as e:  # includes HTTPError and timeouts
            if attempt == tries or getattr(e, "code", 500) not in (429, 500, 502, 503, 504):
                raise
            time.sleep(4 * attempt)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "pixel-room"})
    if url.startswith("https://api.github.com/") and os.getenv("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def weather():
    q = f"latitude={LAT}&longitude={LON}&current=temperature_2m,weather_code"
    now = get(f"https://api.open-meteo.com/v1/forecast?{q}")["current"]
    scene, label = next((s, l) for top, s, l in WEATHER if now["weather_code"] <= top)
    return {"temp": now["temperature_2m"], "scene": scene, "label": label}


def is_day():
    """Fixed hours are close enough this near the equator, and this can't go down."""
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    return 6 * 60 + 20 <= now.hour * 60 + now.minute < 18 * 60 + 20


def commits(limit=8):
    q = urllib.parse.quote(f"author:{USER} is:public")
    found = get(f"https://api.github.com/search/commits?q={q}&sort=author-date&order=desc&per_page=60")["items"]
    seen, out = set(), []
    for c in found:
        msg = c["commit"]["message"].split("\n")[0]
        if c["repository"]["private"] or msg in seen or re.search(r"\b(keys?|credentials?|secrets?|passwords?|tokens?)\b", msg, re.I):
            continue
        seen.add(msg)
        out.append([c["repository"]["name"], msg])
    return {"commits": out[:limit]} if out else {}


def books():
    q = urllib.parse.quote(f"user:{USER} is:public")
    repos = get(f"https://api.github.com/search/repositories?q={q}&per_page=100")["items"]
    langs = Counter(r["language"] or "Other" for r in repos if not r["private"] and not r["fork"])
    return {"books": dict(langs)} if langs else {}


def visitors(state):
    issues = get(f"https://api.github.com/repos/{USER}/{REPO}/issues?state=open&sort=created&direction=asc&per_page=100")
    handled = []
    for i in issues:
        title = i["title"].strip().lower()
        if title not in ACTIONS or "pull_request" in i:
            continue
        if title == "pet the cat":
            state["pets"] += 1
        else:
            state["lights"] = not state["lights"]
        state["visitors"] = [[i["user"]["login"], ACTIONS[title]], *state["visitors"]][:3]
        handled.append(i["number"])
    return handled


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    saved = out / "state.json"
    state = {
        "pets": 0, "lights": True, "visitors": [], "books": {}, "commits": [],
        "temp": None, "day": False, "scene": "clear", "label": "OFFLINE",
    }
    if saved.exists():
        state |= json.loads(saved.read_text())
    for source in (weather, commits, books):
        try:
            state |= source()
        except Exception as e:  # keep the last good value
            print(f"::warning::{source.__name__} failed, keeping the previous value: {e}")
    state["day"] = is_day()
    try:
        handled = visitors(state)
    except Exception as e:
        handled = []
        print(f"::warning::could not read issues: {e}")
    for part in SLICES:
        (out / f"{part}.svg").write_text(build(state, part), encoding="utf-8")
    saved.write_text(json.dumps(state, indent=1, ensure_ascii=False))
    (out.parent / "handled.txt").write_text("".join(f"{n}\n" for n in handled))
    print(f"{state['temp']} {state['label']}, {len(state['commits'])} commits, {state['pets']} pets, handled {handled}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
