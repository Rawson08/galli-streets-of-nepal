"""Patch glb files whose texture references carry "texCoord": -1 (invalid glTF; Blender's exporter writes it when a source
image node's UV map is unresolved, e.g. the Sketchfab TVS_Apache, IndianBus, BigWaterTank). Every primitive of those
assets has TEXCOORD_0 only, so -1 becomes 0; otherwise the importer may drop or mis-bind the base-colour texture.
Stdlib only (also imported by blender_normalize.py inside Blender). In-place rewrite; the caller parks originals.
Run: python -I Tools/fix_glb_texcoord.py <a.glb> ...
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import shutil
import struct
import sys
import time


def _walk(o):
    n = 0
    if isinstance(o, dict):
        if isinstance(o.get("texCoord"), int) and o["texCoord"] < 0:
            o["texCoord"] = 0
            n += 1
        for v in o.values():
            n += _walk(v)
    elif isinstance(o, list):
        for v in o:
            n += _walk(v)
    return n


def fix_texcoords(path):
    """-> number of texCoord fields fixed (0 = file untouched)."""
    b = open(path, "rb").read()
    magic, ver, _ = struct.unpack_from("<4sII", b, 0)
    jlen, jtype = struct.unpack_from("<I4s", b, 12)
    assert magic == b"glTF" and ver == 2 and jtype == b"JSON", path
    j = json.loads(b[20:20 + jlen])
    n = _walk(j)
    if not n:
        return 0
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    rest = b[20 + jlen:]  # BIN chunk unchanged
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest
    with open(path, "wb") as fh:
        fh.write(out)
    return n


def main():
    park = os.path.join(gp(".trash"), "glb_texcoord_" + time.strftime("%Y%m%d_%H%M%S"))
    for p in sys.argv[1:]:
        b = open(p, "rb").read()
        jlen = struct.unpack_from("<I", b, 12)[0]
        if _walk(json.loads(b[20:20 + jlen])) == 0:
            continue
        os.makedirs(park, exist_ok=True)
        shutil.copy2(p, os.path.join(park, os.path.basename(p)))  # never delete: keep the original
        print(f"{os.path.basename(p)}: fixed {fix_texcoords(p)} texCoord(s); original in {park}")


if __name__ == "__main__":
    main()
