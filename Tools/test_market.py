"""Self-check of Tools/make_market.py on synthetic markets (no Data needed): determinism, stalls inside the polygon and
off blocked ground, walking aisles (every stall front reachable from the market edge through >= 1.2 m wide free
space), density response, vehicles in the perimeter band, geometry emitted per stall kind (finite, double-sided
canopies) into a make_meshes.Tile with the make_clutter prop slots.
Run: python -I Tools/test_market.py
"""
import os
import sys
from collections import deque

import numpy as np
import shapely
from shapely.geometry import Point, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_market as mk  # noqa: E402
from make_meshes import Tile  # noqa: E402

PROP_SLOTS = ["SignAtlas", "SignFrame", "AwningTin", "AwningBlue", "AwningGreen", "AwningRed",
              "CrateRed", "CrateBlue", "CrateYellow", "CrateGreen", "Sack"]  # = make_clutter.PROP_SLOTS
fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def reachable(lay, clear=1.2, res=0.25):
    """Every stall front reachable from the perimeter band through cells >= clear/2 from any stall footprint."""
    poly = lay["poly"]
    fps = shapely.union_all([s["footprint"] for s in lay["stalls"]]) if lay["stalls"] else None
    x0, y0, x1, y1 = poly.bounds
    xs, ys = np.arange(x0, x1, res), np.arange(y0, y1, res)
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(poly, X, Y)
    free = inside.copy()
    if fps is not None:
        free &= shapely.distance(fps, shapely.points(X, Y)) >= clear / 2
    edge = free & ~shapely.contains_xy(poly.buffer(-1.0), X, Y)
    seen = edge.copy()
    q = deque(zip(*np.nonzero(edge)))
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < free.shape[0] and 0 <= b < free.shape[1] and free[a, b] and not seen[a, b]:
                seen[a, b] = True
                q.append((a, b))
    bad = 0
    for e, n in lay["aisle_front"]:
        i, j = int(round((n - y0) / res)), int(round((e - x0) / res))
        win = seen[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3]
        bad += 0 if win.any() else 1
    return bad


def main():
    # a rotated 46 x 30 m market with a "building" block in one corner
    base = np.array([[0, 0], [46, 0], [46, 30], [0, 30]], float)
    a = np.radians(23.0)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    poly = (base @ R.T + [-700.0, 250.0]).tolist()
    blockpoly = Polygon((np.array([[30, 18], [46, 18], [46, 30], [30, 30]], float) @ R.T + [-700.0, 250.0]))
    blocked = lambda e, n: bool(shapely.contains_xy(blockpoly, e, n))  # noqa: E731
    m = {"id": "test_market", "polygon_local_m": poly, "density": 0.85}
    l1, l2 = mk.layout(m, blocked), mk.layout(m, blocked)
    sig = lambda L: [(s["kind"], round(s["e"], 4), round(s["n"], 4), s["seed"]) for s in L["stalls"]] + L["vehicles"]  # noqa: E731
    check(sig(l1) == sig(l2), f"deterministic ({len(l1['stalls'])} stalls, {len(l1['vehicles'])} vehicles)")
    P = Polygon(poly)
    check(all(P.buffer(-mk.BAND + 1e-6).contains(s["footprint"]) for s in l1["stalls"]), "stalls inside the polygon, 2.5 m edge band kept")
    check(not any(s["footprint"].intersects(blockpoly) for s in l1["stalls"]), "no stall on blocked ground")
    over = sum(1 for i, s in enumerate(l1["stalls"]) for t in l1["stalls"][i + 1:] if s["footprint"].intersection(t["footprint"]).area > 1e-6)
    check(over == 0, f"stall footprints do not overlap ({over})")
    bad = reachable(l1)
    check(bad == 0, f"every stall front reachable along >= 1.2 m aisles ({bad} unreachable of {len(l1['aisle_front'])})")
    kinds = {s["kind"] for s in l1["stalls"]}
    check(kinds >= {"umbrella", "tarp", "ground", "cart", "rack"}, f"all stall kinds present {sorted(kinds)}")
    lo = mk.layout(dict(m, density=0.3), blocked)
    check(len(lo["stalls"]) < 0.6 * len(l1["stalls"]), f"density responds ({len(lo['stalls'])} at 0.3 vs {len(l1['stalls'])} at 0.85)")
    band_ok = all(P.contains(Point(e, n)) and not P.buffer(-mk.BAND).contains(Point(e, n)) for _, e, n, _ in l1["vehicles"])
    check(band_ok and len(l1["vehicles"]) > 0, f"vehicles parked in the perimeter band ({len(l1['vehicles'])})")
    clear = all(min(s["footprint"].distance(Point(e, n)) for s in l1["stalls"]) >= 1.2 for _, e, n, _ in l1["vehicles"])
    check(clear, "vehicles >= 1.2 m from stalls")
    t = Tile(PROP_SLOTS)
    per = {}
    for s in l1["stalls"]:
        per[s["kind"]] = per.get(s["kind"], 0) + mk.emit_stall(t, s, 180.0)
    pos = np.asarray(t.pos)
    check(len(t.tri) > 0 and np.isfinite(pos).all(), f"geometry {len(t.tri)} tris, per kind {per}")
    check(pos[:, 2].min() >= 180.0 - 1e-6 and pos[:, 2].max() <= 180.0 + 3.0, f"heights {pos[:, 2].min() - 180:.2f}..{pos[:, 2].max() - 180:.2f} m above ground")
    slots = {t.slots[i] for i in t.mat}
    check(slots <= set(PROP_SLOTS), f"only make_clutter prop slots used {sorted(slots)}")
    tu = Tile(PROP_SLOTS)
    mk.umbrella(tu, np.array([0.0, 0.0]), 0.0, np.random.default_rng(1))
    cols = {tu.slots[i] for i in tu.mat} - {"SignFrame"}
    check(len(cols) >= 3, f"umbrella has >= 3 segment colours {sorted(cols)}")
    print("ALL PASS" if not fails else f"{len(fails)} FAILED")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
