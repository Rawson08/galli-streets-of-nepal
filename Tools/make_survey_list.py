"""Building survey work list for the survey (brief 6): frontage buildings along main/named roads, priority-ordered.

Writes <workspace>/dot_work/survey/input/survey_targets.csv (osm_id, lat, lon, priority, road, road_class, footprint m2,
current storeys estimate, frontage length m) and road_checkpoints.csv (points every ~200 m on main roads for width checks).
A private zone is silently excluded (privacy). Prints counts only.
Run: python -I Tools/make_survey_list.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import csv
import json
import os

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape
from shapely.strtree import STRtree

import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
PRIV = gp("Data/private/home_place.json")
OUT = gp("@ws/dot_work/survey/input")
ANCHOR = (743189.9630886554, 3066615.0644775545)
MAIN = {"trunk": 1, "trunk_link": 1, "secondary": 1, "tertiary": 2, "unclassified": 3, "residential": 4, "living_street": 4, "service": 5}


def main():
    os.makedirs(OUT, exist_ok=True)
    to_ll = Transformer.from_crs("EPSG:32644", "EPSG:4326", always_xy=True)

    def ll(e, n):
        lon, lat = to_ll.transform(ANCHOR[0] + e, ANCHOR[1] + n)
        return round(lat, 6), round(lon, 6)

    priv = None
    if os.path.exists(PRIV):
        h = json.load(open(PRIV))
        priv = Point(h["east"], h["north"]).buffer(150.0)

    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    lines, meta = [], []
    for f in roads:
        p = f["properties"]
        if p["class"] not in MAIN or p.get("bridge"):
            continue
        ls = LineString(np.asarray(p["centreline_local_m"])[:, :2])
        pri = MAIN[p["class"]]
        if p.get("name") and pri > 2:
            pri -= 1  # named streets/bazaars a bit earlier
        lines.append(ls)
        meta.append((pri, p.get("name") or "", p["class"], float(p.get("kerb_to_kerb_section_width_m") or 3.0)))
    tree = STRtree(lines)

    rows = []
    B = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    for f in B:
        p = f["properties"]
        g = shape(p["footprint_local_m"])
        c = g.centroid
        if priv is not None and priv.contains(c):
            continue
        idx = tree.query(g.buffer(12.0))
        if len(idx) == 0:
            continue
        best = min(idx, key=lambda i: (meta[i][0], lines[i].distance(g)))
        if lines[best].distance(g) > 12.0:
            continue
        pri, name, cls, w = meta[best]
        front = g.exterior.intersection(lines[best].buffer(w / 2 + 12.0)).length
        lat, lon = ll(c.x, c.y)
        rows.append({"osm_id": p["osm_id"], "lat": lat, "lon": lon, "priority": pri, "road": name, "road_class": cls,
                     "footprint_m2": round(g.area, 1), "est_storeys": p.get("storeys"), "frontage_m": round(front, 1),
                     "use_guess": p.get("use")})
    rows.sort(key=lambda r: (r["priority"], r["road"], r["lat"]))
    with open(os.path.join(OUT, "survey_targets.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    cps = []
    for ls, (pri, name, cls, w) in zip(lines, meta):
        if pri > 2:
            continue
        for s in np.arange(0, ls.length, 200.0):
            pt = ls.interpolate(s)
            if priv is not None and priv.contains(pt):
                continue
            lat, lon = ll(pt.x, pt.y)
            cps.append({"lat": lat, "lon": lon, "road": name, "road_class": cls, "data_width_m": w})
    with open(os.path.join(OUT, "road_checkpoints.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cps[0].keys()))
        w.writeheader()
        w.writerows(cps)
    by = {}
    for r in rows:
        by[r["priority"]] = by.get(r["priority"], 0) + 1
    print(f"survey targets: {len(rows)} buildings by priority {dict(sorted(by.items()))}; road checkpoints: {len(cps)}")


if __name__ == "__main__":
    main()
