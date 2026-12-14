import json, os, time
from pathlib import Path
import requests

FEED = Path("feed.json")
SEEN = Path("seen.json")
MAX_POSTS = 10
webhook = os.environ["DISCORD_WEBHOOK"]

def key(i):
    return i.get("id") or i.get("url")

def save(s):
    SEEN.write_text(json.dumps(sorted(s), ensure_ascii=False), encoding="utf-8")

def post(text):
    while True:
        r = requests.post(webhook, json={"content": text, "flags": 4096}, timeout=15)
        if r.status_code == 429:
            time.sleep(float(r.json().get("retry_after", 2)))
            continue
        r.raise_for_status()
        return

items = json.loads(FEED.read_text(encoding="utf-8")).get("items", [])
first = not SEEN.exists()
seen = set() if first else set(json.loads(SEEN.read_text(encoding="utf-8")))
new = [i for i in items if key(i) and key(i) not in seen]
new.sort(key=lambda i: i.get("date_published", ""))

if first:
    seen.update(key(i) for i in new)
    save(seen)
    raise SystemExit

for i in new[:MAX_POSTS]:
    post(f"📢 {i.get('title', '(無題)')}\n{i.get('url', '')}")
    seen.add(key(i))
    save(seen)
    time.sleep(1)

seen.update(key(i) for i in new[MAX_POSTS:])
save(seen)
