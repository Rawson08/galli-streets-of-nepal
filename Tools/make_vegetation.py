"""Butwal vegetation -> Data/vegetation.ginst for UGalliEditorLibrary::SpawnInstancesFromFile.

Forest and park polygons from butwal_data/vegetation.geojson are filled with a jittered grid; mapped single trees are
placed exactly. Points on buildings, roads or water are dropped using a 2 m exclusion raster. Mesh index 0/1 = the
engine's PCGBiomeSample PCG_Tree_01 / PCG_Tree_02 (UE assets first). Ground z from the landscape lattice.
Run: python -I Tools/make_vegetation.py
"""
import json
import os
import struct
import sys

import numpy as np
import shapely
from PIL import Image, ImageDraw
from shapely.geometry import shape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_meshes import Terrain, DATA, OUT  # noqa: E402
import terrain_source  # noqa: E402

CELL = 2.0  # exclusion raster resolution (m)
SPACING = {"forest": 12.0, "park": 14.0}  # forest 9 m cost ~60 fps near the hills (537k trees); 12 m ~ 300k
SCALE = {"forest": (0.8, 1.4), "park": (0.7, 1.1)}


def main():
    ter = Terrain()
    b = ter.m["local_bounds_m"]
    e0, e1 = b["east"]
    n0, n1 = b["north"]
    W, H = int((e1 - e0) / CELL) + 1, int((n1 - n0) / CELL) + 1
    mask = Image.new("1", (W, H), 0)
    draw = ImageDraw.Draw(mask)

    def px(e, n):
        return ((e - e0) / CELL, (n1 - n) / CELL)

    blds = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    for f in blds:
        g = shape(f["properties"]["footprint_local_m"]).buffer(1.5)
        for poly in getattr(g, "geoms", [g]):
            draw.polygon([px(x, y) for x, y in poly.exterior.coords], fill=1)
    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    for f in roads:
        p = f["properties"]
        w = float(p.get("kerb_to_kerb_section_width_m") or 3.0) + sum(p.get("footpath_widths_m") or [0, 0]) + 3.0
        pts = [px(e, n) for e, n, *_ in p["centreline_local_m"]]
        if len(pts) > 1:
            draw.line(pts, fill=1, width=max(1, int(round(w / CELL))))
    import ground_patches  # Hand-maintained paved/granular patches (Data/ground_patches.json) stay clear of trees
    import road_profile  # and no trees in an overpass retaining-wall cut
    cut_roads = json.loads(json.dumps(roads))
    road_profile.apply_level_overrides(cut_roads)
    stair_polys = [st["polygon"].buffer(1.0) for st in road_profile.stairs(cut_roads)]  # embankment stairs
    clear = shapely.union_all([ground_patches.vegetation_mask(), road_profile.cut_corridors(cut_roads).buffer(1.0)]
                              + stair_polys)
    for g in getattr(clear, "geoms", [clear]):
        if g.geom_type == "Polygon" and not g.is_empty:
            draw.polygon([px(x, y) for x, y in g.exterior.coords], fill=1)
    m = np.array(mask, dtype=bool)

    # Water from the terrain water masks (core 1 m wins, outer 4 m elsewhere).
    def add_water(name):
        meta = json.load(open(os.path.join(terrain_source.terrain_dir(DATA), f"{name}.meta.json")))["metadata"]["grid"]
        wm = np.array(Image.open(os.path.join(terrain_source.terrain_dir(DATA), f"{name}_water_mask.png"))) > 0
        ww, wn = meta["local_northwest_vertex_m"]
        sp = meta["grid_spacing_m"]
        rr, cc = np.nonzero(wm)
        e = ww + cc * sp
        n = wn - rr * sp
        ix = ((e - e0) / CELL).astype(int)
        iy = ((n1 - n) / CELL).astype(int)
        ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
        rad = max(1, int(np.ceil(sp / CELL)))
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                m[np.clip(iy[ok] + dy, 0, H - 1), np.clip(ix[ok] + dx, 0, W - 1)] = True

    add_water("outer")
    add_water("core")

    rng = np.random.default_rng(11)
    out = []
    counts = {"forest": 0, "park": 0, "tree": 0}
    veg = json.load(open(os.path.join(DATA, "vegetation.geojson"), encoding="utf-8"))["features"]
    for f in veg:
        p = f["properties"]
        kind = p["kind"]
        if kind == "tree" and p.get("position_local_m"):
            e, n = p["position_local_m"][:2]
            pts = np.array([[e, n]])
            lo, hi = 0.9, 1.2
        elif kind in SPACING and p.get("geometry_local_m"):
            g = shapely.make_valid(shape(p["geometry_local_m"]))
            s = SPACING[kind]
            minx, miny, maxx, maxy = g.bounds
            xs, ys = np.meshgrid(np.arange(minx, maxx, s), np.arange(miny, maxy, s))
            pts = np.stack([xs.ravel(), ys.ravel()], 1) + rng.uniform(-0.4 * s, 0.4 * s, (xs.size, 2))
            pts = pts[shapely.contains_xy(g, pts[:, 0], pts[:, 1])]
            lo, hi = SCALE[kind]
        else:
            continue
        if len(pts) == 0:
            continue
        inb = (pts[:, 0] > e0) & (pts[:, 0] < e1) & (pts[:, 1] > n0) & (pts[:, 1] < n1)
        pts = pts[inb]
        ix = ((pts[:, 0] - e0) / CELL).astype(int)
        iy = ((n1 - pts[:, 1]) / CELL).astype(int)
        pts = pts[~m[iy, ix]]
        if len(pts) == 0:
            continue
        z = ter.z(pts[:, 0], pts[:, 1]) - 0.15
        k = len(pts)
        # Mesh 0/1 = engine PCG trees; 2 = Mango Tree (stealth86, CC BY), 3 = Bodhi Tree (Ashim Shakya, CC BY).
        if kind == "park":
            mesh = rng.choice([0, 1, 2, 3], size=k, p=[0.15, 0.15, 0.6, 0.1]).astype(float)
        elif kind == "tree":
            mesh = np.full(k, 3.0)
        else:
            mesh = rng.integers(0, 2, k).astype(float)
        scale = rng.uniform(lo, hi, k)
        scale = np.where(mesh >= 2, scale * 0.43, scale)  # meshes 2/3 = SM_HP_Tree, 28 m native -> ~10-13 m park trees
        rec = np.stack([pts[:, 1] * 100.0, pts[:, 0] * 100.0, z * 100.0, rng.uniform(0, 360, k), scale, mesh], 1)
        out.append(rec)
        counts[kind] += k

    allrec = np.concatenate(out).astype("<f4")
    path = os.path.join(OUT, "vegetation.ginst")
    with open(path, "wb") as fh:
        fh.write(b"GINS")
        fh.write(struct.pack("<II", 1, len(allrec)))
        fh.write(allrec.tobytes())
    print(f"vegetation: {counts}, total {len(allrec):,} -> {path}")


if __name__ == "__main__":
    main()
