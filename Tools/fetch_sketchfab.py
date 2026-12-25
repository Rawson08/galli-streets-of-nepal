"""Download Sketchfab models (glb) after checking their licence via the official API.

Token: secrets/sketchfab_token.txt (never printed). Only models that are isDownloadable and licensed CC0 or CC BY
(not NC/ND/SA-only/editorial) are fetched. Each lands in Data/sketchfab/<uid>/ with info.json (name, author, licence,
url, triangles, fetched_utc). Archives are data: they are unpacked with zipfile only, nothing in them is executed.
Run: python -I Tools/fetch_sketchfab.py uid1 uid2 ...
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import datetime
import io
import json
import os
import sys
import urllib.request
import zipfile

OUT = gp("Data/sketchfab")
from galli_paths import secret  # noqa: E402
# Your own Sketchfab API token: env SKETCHFAB_TOKEN, or secrets/sketchfab_token.txt (see secrets/README.md)
TOKEN = (os.environ.get("SKETCHFAB_TOKEN") or open(secret("sketchfab_token.txt"), encoding="utf-8").read()).strip()
OK_LICENCES = {"cc0", "by"}  # Sketchfab licence slugs: CC0 1.0, CC BY 4.0
# Project decision 2026-10-13: NonCommercial models are allowed as PERSONAL-USE extras (the game is not sold). With --personal
# they go to a separate folder so they can be stripped from any public/commercial build. ND (no-derivatives) stays excluded.
PERSONAL = "--personal" in sys.argv
OUT_PERSONAL = gp("Data/sketchfab_personal")
PERSONAL_LICENCES = {"by-nc", "by-nc-sa", "by-sa"}


def api(path):
    req = urllib.request.Request(f"https://api.sketchfab.com/v3/{path}", headers={"Authorization": f"Token {TOKEN}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def get(url):
    with urllib.request.urlopen(url, timeout=600) as r:
        return r.read()


def fetch(uid):
    m = api(f"models/{uid}")
    lic = (m.get("license") or {}).get("slug", "")
    name = m.get("name")
    allowed = OK_LICENCES | (PERSONAL_LICENCES if PERSONAL else set())
    if not m.get("isDownloadable") or lic not in allowed:
        print(f"SKIP {uid} {name!r}: downloadable={m.get('isDownloadable')} licence={lic!r}")
        return
    dst = os.path.join(OUT_PERSONAL if lic not in OK_LICENCES else OUT, uid)
    os.makedirs(dst, exist_ok=True)
    d = api(f"models/{uid}/download")
    if "glb" in d:
        data, kind = get(d["glb"]["url"]), "glb"
        open(os.path.join(dst, "model.glb"), "wb").write(data)
    else:
        data, kind = get(d["gltf"]["url"]), "gltf.zip"
        zipfile.ZipFile(io.BytesIO(data)).extractall(os.path.join(dst, "gltf"))
    user = m.get("user") or {}
    info = {"uid": uid, "name": name, "author": user.get("displayName") or user.get("username"),
            "author_url": user.get("profileUrl"), "url": m.get("viewerUrl"),
            "licence": (m.get("license") or {}).get("label"), "licence_slug": lic,
            "personal_use_only": lic not in OK_LICENCES, "triangles": m.get("faceCount"), "format": kind, "bytes": len(data),
            "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    json.dump(info, open(os.path.join(dst, "info.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"OK   {uid} {name!r} by {info['author']} [{info['licence']}] {kind} {len(data) / 1e6:.1f} MB, {info['triangles']} tris")


def main(uids):
    for uid in uids:
        try:
            fetch(uid)
        except Exception as e:  # keep going; report per model
            print(f"FAIL {uid}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")])
