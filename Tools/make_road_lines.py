"""Road centrelines for runtime use -> Data/road_centrelines.json (read by Source/GalliPoC: AGalliPlayerController C-key
car alignment and the -GalliDriveTest road-following driver).

Every drivable road part of butwal_data/roads.geojson (footways, paths and steps excluded) with the smoothed profile
z (Tools/road_profile.apply_profile, i.e. the z the road meshes are drawn at), simplified to 0.15 m, in local metres:
{"parts": [{"id", "cls", "w" (kerb-to-kerb m), "oneway" (bool), "bridge" (bool), "p": [e, n, z, e, n, z, ...]}]}.
UE cm = (north * 100, east * 100, z * 100).
Run: python -I Tools/make_road_lines.py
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
import sys
import time

import numpy as np
import shapely
from shapely.geometry import LineString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_meshes import DATA, OUT  # noqa: E402

SKIP = {"path", "footway", "steps", "pedestrian", "cycleway", "bridleway"}


def main():
    import road_profile
    feats = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    road_profile.apply_profile(feats)
    parts = []
    npts = 0
    for f in feats:
        p = f["properties"]
        if p["class"] in SKIP:
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        if len(cl) < 2:
            continue
        line = LineString(cl[:, :2]).simplify(0.15)
        xy = np.asarray(line.coords)
        if len(xy) < 2:
            continue
        # z of the simplified vertices from the full profile (arc-length interpolation)
        full = LineString(cl[:, :2])
        cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
        z = np.interp([full.project(shapely.Point(q)) for q in xy], cum, cl[:, 2])
        pts = np.c_[xy, z]
        npts += len(pts)
        parts.append({"id": p.get("part_id"), "cls": p["class"],
                      "w": round(float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.0), 2),
                      "oneway": p.get("oneway") in ("yes", "true", "1", True), "bridge": bool(p.get("bridge")),
                      "p": [round(float(v), 2) for v in pts.ravel()]})
    dst = os.path.join(OUT, "road_centrelines.json")
    if os.path.exists(dst):  # never delete: park the previous file
        park = os.path.join(gp(".trash"), "road_centrelines_" + time.strftime("%Y%m%d_%H%M%S"))
        os.makedirs(park, exist_ok=True)
        shutil.move(dst, os.path.join(park, "road_centrelines.json"))
    json.dump({"_source": "Tools/make_road_lines.py (local m: east, north, profile z)", "parts": parts},
              open(dst, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"road_centrelines: {len(parts)} parts, {npts} points, {os.path.getsize(dst) / 1e6:.1f} MB -> {dst}")


if __name__ == "__main__":
    main()
