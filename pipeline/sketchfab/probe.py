# cx-sketchfab
"""Probe public Sketchfab metadata and authenticated download eligibility safely."""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    token = Path(sys.argv[1]).read_text(encoding="utf-8-sig").strip()
    base = "https://api.sketchfab.com/v3/"
    url = base + ("models/" + sys.argv[2] + "/download" if len(sys.argv) > 2 else "search?type=models&downloadable=true&q=Boudhanath&count=24")
    assert urllib.parse.urlsplit(url).hostname == "api.sketchfab.com"
    req = urllib.request.Request(url, headers={"Authorization": "Token " + token, "User-Agent": "NepalAssetStager/1.0"})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=45) as response:
            data = json.load(response)
        if "results" in data:
            for model in data["results"]:
                print(json.dumps(model, ensure_ascii=False))
        else:
            print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "url"} for k, v in data.items()}, ensure_ascii=False))
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code)
    except Exception as exc:
        print(type(exc).__name__)


if __name__ == "__main__":
    main()
