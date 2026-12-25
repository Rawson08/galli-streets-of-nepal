# cx-sketchfab
"""Fetch public previews into memory and compose review sheets; no asset execution."""
import argparse
import concurrent.futures
import io
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--search", required=True)
p.add_argument("--sets", required=True)
p.add_argument("--output", required=True)
args = p.parse_args()
models = {m["uid"]: m for m in json.loads(Path(args.search).read_text(encoding="utf-8"))["models"]}
text = Path(args.sets).read_text(encoding="utf-8")
sets = {cat: re.findall("[0-9a-f]{32}", text.split(cat + " = @(")[1].split(")")[0]) for cat in ("heritage", "aircraft", "props")}
for cat in sets:
    extra = re.search(r"\$sets\['" + cat + r"'\] \+= @\(([^)]+)\)", text)
    if extra:
        sets[cat] += re.findall("[0-9a-f]{32}", extra.group(1))
out = Path(args.output)
out.mkdir(exist_ok=True, parents=True)

def fetch(uid):
    model = models.get(uid, {})
    url = model.get("thumbnail")
    if not url or urllib.parse.urlsplit(url).hostname != "media.sketchfab.com":
        return uid, None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "NepalAssetStager/1.0"}), timeout=30) as response:
            data = response.read(5_000_001)
        if len(data) > 5_000_000:
            return uid, None
        dest = out / uid
        dest.mkdir(exist_ok=True)
        (dest / "thumbnail.jpg").write_bytes(data)
        return uid, True
    except Exception:
        return uid, None

for category, uids in sets.items():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        previews = dict(pool.map(fetch, uids))
    for i, uid in enumerate(uids):
        if not previews[uid]:
            print("Preview unavailable", uid)
    print("Fetched", category, flush=True)
