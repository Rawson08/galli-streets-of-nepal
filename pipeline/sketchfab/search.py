# cx-sketchfab
"""Search Data API v3, preserving public evidence without download credentials."""
import argparse
import concurrent.futures
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class API:
    def __init__(self, token_path):
        self.token = Path(token_path).read_text(encoding="utf-8-sig").strip()
        if not self.token or any(c.isspace() for c in self.token):
            raise ValueError("Invalid token file format")

    def get(self, path):
        url = path if path.startswith("https://") else "https://api.sketchfab.com/v3/" + path
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname != "api.sketchfab.com" or parsed.port not in (None, 443):
            raise ValueError("API host rejected")
        req = urllib.request.Request(url, headers={"Authorization": "Token " + self.token, "User-Agent": "NepalAssetStager/1.0"})
        for attempt in range(4):
            try:
                with urllib.request.build_opener(NoRedirect()).open(req, timeout=50) as response:
                    return json.load(response)
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(min(30, 3 * (attempt + 1)))
                    continue
                raise RuntimeError("HTTP " + str(exc.code)) from None
            except (OSError, ValueError):
                if attempt < 3:
                    time.sleep(2)
                    continue
                raise RuntimeError("API transport/JSON failure") from None


def public_model(m):
    return {"uid": m["uid"], "name": m["name"], "user": {k: m.get("user", {}).get(k) for k in ("username", "displayName", "profileUrl")},
            "license": m.get("license"), "source_url": m.get("viewerUrl"), "isDownloadable": m.get("isDownloadable"),
            "faceCount": m.get("faceCount"), "vertexCount": m.get("vertexCount"), "archives": m.get("archives", {}),
            "description": m.get("description", ""), "tags": [x.get("name") for x in m.get("tags", [])],
            "thumbnail": next((x["url"] for x in m.get("thumbnails", {}).get("images", []) if x.get("width") == 720), None),
            "likes": m.get("likeCount", 0), "staffpicked": bool(m.get("staffpickedAt"))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--token", required=True)
    p.add_argument("--catalog", required=True)
    p.add_argument("--air-search", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    api = API(args.token)
    queries = {
        "heritage": ["Boudhanath", "Bouddhanath", "Swayambhunath", "Swayambhu", "Pashupatinath", "Kathmandu Durbar Square", "Patan Durbar Square", "Bhaktapur Durbar Square", "Nyatapola", "Changu Narayan", "Kasthamandap", "Lumbini Maya Devi temple", "Maya Devi", "Nepali pagoda", "Nepal temple", "Nepal chaitya", "Nepal stupa", "Nepal prayer wheel", "prayer wheel", "Kathmandu", "Patan", "Bhaktapur", "Lumbini"],
        "prop": ["Tata bus", "Ashok Leyland bus", "Mahindra jeep", "Mahindra", "tempo", "Safa tempo", "rickshaw", "auto rickshaw", "Bajaj motorcycle", "Hero motorcycle", "Honda motorcycle", "Bajaj", "Hero motorbike", "Honda motorbike", "gas cylinder", "LPG cylinder", "pani tanki", "water tank", "Sintex"],
        "aircraft swap": ["AS350", "H125", "Mi-17", "Mi-8", "ATR 72", "DHC-6 Twin Otter", "Twin Otter", "Cessna 172", "autogyro", "gyrocopter", "paraglider"]}
    models = {}
    searches = []
    errors = []

    def search(task):
        use, query = task
        path = "search?" + urllib.parse.urlencode({"type": "models", "downloadable": "true", "q": query, "count": 100})
        found = []
        pages = 0
        try:
            while path and pages < 2:
                data = api.get(path)
                found.extend(data.get("results", []))
                path = data.get("next")
                pages += 1
            return use, query, found, pages, bool(path), None
        except RuntimeError as exc:
            return use, query, found, pages, bool(path), str(exc)

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for use, query, found, pages, truncated, error in pool.map(search, [(u, q) for u, qs in queries.items() for q in qs]):
            searches.append({"use": use, "query": query, "results": len(found), "pages": pages, "truncated": truncated, "error": error})
            for m in found:
                uid = m["uid"]
                if uid not in models:
                    models[uid] = public_model(m) | {"matches": []}
                models[uid]["matches"].append({"use": use, "query": query})
            print(query, len(found), error or "OK", flush=True)
    seed_text = Path(args.catalog).read_text(encoding="utf-8-sig") + "\n" + Path(args.air_search).read_text(encoding="utf-8-sig")
    uids = set(re.findall(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])", seed_text))
    uids.discard("eb29f1c132f140f9a548a2fd8d69b6ec")
    for uid in sorted(uids):
        if uid in models:
            models[uid]["catalog_candidate"] = True
            continue
        try:
            models[uid] = public_model(api.get("models/" + uid)) | {"matches": [], "catalog_candidate": True}
        except RuntimeError as exc:
            errors.append({"uid": uid, "error": str(exc)})
    try:
        data = api.get("collections/eb29f1c132f140f9a548a2fd8d69b6ec/models?count=100")
        for m in data.get("results", []):
            if m["uid"] not in models:
                models[m["uid"]] = public_model(m) | {"matches": []}
            models[m["uid"]]["matches"].append({"use": "heritage", "query": "Brad Erickson Nepal collection"})
    except RuntimeError as exc:
        errors.append({"collection": "Brad Erickson Nepal", "error": str(exc)})
    licences = api.get("licenses?count=100")
    output = {"marker": "# cx-sketchfab", "searches": searches, "models": list(models.values()), "errors": errors, "licenses": licences}
    Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved", len(models), "unique models; seed errors", len(errors))


if __name__ == "__main__":
    main()
