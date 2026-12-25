"""Rooftop water tanks from butwal_data (buildings.rooftop_tank) -> Data/props_tanks.ginst.

Mesh: "Plastic Water Tank 500 Lts" by Maggadog, CC BY 4.0 (already licensed in an earlier prototype, see its
assets/vehicles/CREDITS.md). 1.17 m wide, 1.3 m tall, base at origin. One tank per flagged roof, set back 1.5-3 m
from a random footprint corner towards the centroid, on the roof slab (finished floor + height), random yaw.
Run: python -I Tools/make_props.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import struct
import sys

import numpy as np

_FI = gp("Data/facades/index.json")
FACADE_IDS = {it["osm_id"] for it in json.load(open(_FI))} if os.path.exists(_FI) else set()  # buildings with their own model
import shapely
from shapely.geometry import shape, Point

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontage  # noqa: E402
import footprint_clips  # noqa: E402

import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
OUT = gp("Data")


def main():
    rng = np.random.default_rng(23)
    recs = []
    B = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    for f in B:
        p = f["properties"]
        if not p.get("rooftop_tank") or p.get("straddles_road_centreline") or p["osm_id"] in FACADE_IDS:
            continue
        g, _ = footprint_clips.clip_feature_geom(p)  # Data/footprint_clips.json
        poly = max(getattr(g, "geoms", [g]), key=lambda x: x.area) if g is not None and not g.is_empty else None
        if poly is None or poly.geom_type != "Polygon" or poly.area < 12:
            continue
        ring = np.asarray(poly.exterior.coords)[:-1]
        c = np.asarray(poly.centroid.coords[0])
        corner = ring[rng.integers(len(ring))]
        d = c - corner
        L = np.linalg.norm(d)
        if L < 2.0:
            continue
        pt = corner + d / L * min(rng.uniform(1.5, 3.0), L * 0.6)
        if not poly.contains(Point(pt)):
            pt = c
        h = max(float(p.get("height_estimate_m") or 3.0), 2.5)
        top = frontage.building_z(p)[1] + h  # Data/frontage_z.json when present
        e, n = pt
        recs.append((n * 100.0, e * 100.0, top * 100.0, rng.uniform(0, 360), 1.0, 0.0))
    a = np.asarray(recs, dtype="<f4")
    path = os.path.join(OUT, "props_tanks.ginst")
    with open(path, "wb") as fh:
        fh.write(b"GINS")
        fh.write(struct.pack("<II", 1, len(a)))
        fh.write(a.tobytes())
    print(f"rooftop tanks: {len(a):,} -> {path}")


if __name__ == "__main__":
    main()
