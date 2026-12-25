"""Minimap image for the in-game HUD, drawn from butwal_data on the landscape extent (north up, 2 m per pixel).

Writes Data/minimap.png + Data/minimap.json (east_min, north_max, m_per_px, width, height) for AGalliHUD.
Run: python -I Tools/make_minimap.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape

import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
OUT = gp("Data")
MPP = 2.0
BG = (226, 216, 190)
FOREST = (150, 178, 120)
PARK = (170, 200, 140)
WATER = (110, 160, 210)
BED = (205, 200, 185)
BUILDING = (178, 168, 150)
ROAD_MAJOR = (255, 214, 120)
ROAD = (255, 255, 255)
TRACK = (215, 200, 170)


def main():
    meta = json.load(open(os.path.join(OUT, "butwal_height.meta.json")))
    e0, e1 = meta["local_bounds_m"]["east"]
    n0, n1 = meta["local_bounds_m"]["north"]
    W, H = int((e1 - e0) / MPP), int((n1 - n0) / MPP)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    def px(e, n):
        return ((e - e0) / MPP, (n1 - n) / MPP)

    def poly(geom, fill):
        for g in getattr(geom, "geoms", [geom]):
            if g.geom_type != "Polygon" or g.is_empty:
                continue
            d.polygon([px(x, y) for x, y in g.exterior.coords], fill=fill)
            for r in g.interiors:
                d.polygon([px(x, y) for x, y in r.coords], fill=BG)

    veg = json.load(open(os.path.join(DATA, "vegetation.geojson"), encoding="utf-8"))["features"]
    for f in veg:
        p = f["properties"]
        if p["kind"] in ("forest", "park") and p.get("geometry_local_m"):
            poly(shape(p["geometry_local_m"]), FOREST if p["kind"] == "forest" else PARK)
    water = json.load(open(os.path.join(DATA, "water.geojson"), encoding="utf-8"))["features"]
    for f in water:
        p = f["properties"]
        if p.get("geometry_local_m") and p.get("kind") in ("riverbed_extent", "dry_gravel_bars"):
            poly(shape(p["geometry_local_m"]), BED)
    for f in water:
        p = f["properties"]
        if p.get("geometry_local_m") and p.get("wet"):
            poly(shape(p["geometry_local_m"]), WATER)
    for f in json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]:
        poly(shape(f["properties"]["footprint_local_m"]), BUILDING)
    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    order = sorted(roads, key=lambda f: f["properties"]["class"] in ("trunk", "trunk_link", "secondary", "tertiary"))
    for f in order:
        p = f["properties"]
        cls = p["class"]
        pts = [px(e, n) for e, n, *_ in p["centreline_local_m"]]
        if len(pts) < 2:
            continue
        w = float(p.get("kerb_to_kerb_section_width_m") or 3.0)
        col = ROAD_MAJOR if cls in ("trunk", "trunk_link", "secondary") else (TRACK if cls in ("track", "path", "footway", "steps") else ROAD)
        d.line(pts, fill=col, width=max(2, int(round(w / MPP))))
    path = os.path.join(OUT, "minimap.png")
    img.save(path)
    json.dump({"east_min": e0, "north_max": n1, "m_per_px": MPP, "width": W, "height": H},
              open(os.path.join(OUT, "minimap.json"), "w"), indent=1)
    print(f"minimap {W}x{H} px at {MPP} m/px -> {path}")


if __name__ == "__main__":
    main()
