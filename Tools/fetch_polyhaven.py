"""Download Poly Haven CC0 texture sets (2k JPG: Diffuse, nor_gl, arm) + info.json into Data/pbr_src/<id>/.

Files are data only (images + JSON metadata); nothing downloaded is executed. Licence: CC0 1.0 (polyhaven.com/license).
Run: python -I Tools/fetch_polyhaven.py id1 id2 ...
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import sys
import urllib.request

OUT = gp("Data/pbr_src")
UA = {"User-Agent": "galli-butwal-build/1.0 (asset fetch for a private game project)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def main(ids):
    for aid in ids:
        dst = os.path.join(OUT, aid)
        os.makedirs(dst, exist_ok=True)
        info = json.loads(get(f"https://api.polyhaven.com/info/{aid}"))
        files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
        json.dump({"info": info, "licence": "CC0 1.0", "source": f"https://polyhaven.com/a/{aid}"},
                  open(os.path.join(dst, "info.json"), "w"), indent=1)
        for key, name in (("Diffuse", "alb.jpg"), ("nor_gl", "nrm.jpg"), ("arm", "arm.jpg")):
            url = files[key]["2k"]["jpg"]["url"]
            open(os.path.join(dst, name), "wb").write(get(url))
        dims = info.get("dimensions")
        print(f"{aid}: authors {list(info.get('authors', {}).keys())}, dimensions_mm {dims}")


if __name__ == "__main__":
    main(sys.argv[1:])
