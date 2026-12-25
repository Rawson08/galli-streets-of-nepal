"""Open-air markets (haat bazaar on open ground) -> stall meshes in the clutter prop tiles + parked two-/three-wheelers.

Data-driven by the hand-maintained Data/markets.json:
  {"markets": [{"id", "name", "polygon_local_m": [[e, n], ...], "density": 0..1, "seed"?: int, "basis": "..."}]}
Called by Tools/make_clutter.py (Clutter.markets): stalls go into the same 250 m prop tiles (slots of make_clutter
PROP_SLOTS, so ue_build_world.place_clutter needs no new materials), vehicles into Data/clutter/bikes.ginst.

Layout (illustrative, reference photos Jun 2024 of the Danav River Bridge east-end market; NOT surveyed):
- the polygon's long axis = stall-row direction; a 2.5 m perimeter band is kept for walking / parked vehicles;
- blocks of two back-to-back stall rows (3.0 m deep each), separated by 2.6 m walking aisles; cross aisles of 2.6 m
  every 5 stalls (3.0 m wide) along a row, so every stall front opens onto an aisle;
- each stall cell is occupied with probability `density`, and skipped where `blocked(e, n)` (roads, no-go zones,
  buildings) touches its footprint;
- stall kinds (weights): umbrella stall 38 (multi-colour beach umbrella, 6 segments red / yellow / green / blue, goods on
  a tarp or a folding cot, a green stool), blue tarp canopy on 4 poles over ground goods 24, ground goods on a tarp /
  sacks 14, hand cart with spoked wheels (food / juice; 1 in 3 a green sugar-cane juice tricycle) 14, clothes rack 10;
- the perimeter band gets parked scooters, motorbikes and e-rickshaw-type three-wheelers facing along the edge.
Deterministic: everything comes from numpy default_rng(seed) (seed = crc32 of the market id unless given).
Simple generated geometry; canopies are double-sided.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import math
import os
import zlib

import numpy as np
import shapely
from shapely.geometry import Point, Polygon

import vehicle_mix

DATA = gp("Data")
MARKETS = os.environ.get("GALLI_MARKETS") or os.path.join(DATA, "markets.json")  # env: scratch tests
UMBRELLA_COLS = ["CrateRed", "CrateYellow", "CrateGreen", "CrateBlue"]
GOODS = ["CrateRed", "CrateBlue", "CrateYellow", "CrateGreen", "Sack"]
STALL_D, STALL_W, AISLE, BAND, CROSS_EVERY = 3.0, 3.0, 2.6, 2.5, 5
KINDS = [("umbrella", 38), ("tarp", 24), ("ground", 14), ("cart", 14), ("rack", 10)]
VEHICLES = [("Vino", 3), ("BSI_Motorbike_02", 2), ("RX100", 2), ("Pulsar150", 1), ("BSI_Rickshaw_01", 2),
            ("BSI_Rickshaw_02", 2), ("TukTuk", 1)]  # three-wheelers stand in for the e-rickshaws in the photos


def load(path=MARKETS):
    return json.load(open(path, encoding="utf-8")).get("markets", []) if os.path.exists(path) else []


def _frame(poly):
    """Origin + unit vectors (u along the long side of the minimum rotated rectangle, v across)."""
    rect = np.asarray(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    edges = [rect[(i + 1) % 4] - rect[i] for i in range(4)]
    k = int(np.argmax([np.linalg.norm(e) for e in edges]))
    u = edges[k] / np.linalg.norm(edges[k])
    v = np.array([-u[1], u[0]])
    loc = (rect - rect[0]) @ np.c_[u, v]
    return rect[0] + u * loc[:, 0].min() + v * loc[:, 1].min(), u, v, loc[:, 0].max() - loc[:, 0].min(), loc[:, 1].max() - loc[:, 1].min()


def layout(m, blocked=None):
    """-> dict(stalls=[{kind, e, n, yaw_deg, w, d, front (unit e/n), footprint (Polygon), seed}], vehicles=[(mesh, e, n,
    yaw_deg)], aisle_front=[(e, n)], area_m2). Pure function of the market entry (and blocked)."""
    poly = shapely.make_valid(Polygon(m["polygon_local_m"]))
    seed = int(m.get("seed", zlib.crc32(m["id"].encode())))
    rng = np.random.default_rng(seed)
    dens = float(m.get("density", 0.8))
    inner = poly.buffer(-BAND)
    o, u, v, L, H = _frame(poly)
    names = [k for k, _ in KINDS]
    kw = np.array([w for _, w in KINDS], float)
    kw /= kw.sum()
    stalls, fronts = [], []
    # rows across v: [aisle][row facing -v][row facing +v][aisle]...
    y = BAND + AISLE * 0.5
    block = 0
    while y + 2 * STALL_D <= H:
        for side, y0 in ((-1, y), (1, y + STALL_D)):  # first row opens to the aisle below, second to the aisle above
            x = BAND
            k = 0
            while x + STALL_W <= L:
                if k and k % CROSS_EVERY == 0:
                    x += AISLE  # cross aisle
                    if x + STALL_W > L:
                        break
                cx, cy = x + STALL_W / 2, y0 + STALL_D / 2
                c = o + u * cx + v * cy
                fp = Polygon([o + u * (x + a) + v * (y0 + b) for a, b in ((0, 0), (STALL_W, 0), (STALL_W, STALL_D), (0, STALL_D))])
                take = rng.random() < dens
                kind = names[int(rng.choice(len(names), p=kw))]
                sub = int(rng.integers(1 << 30))
                k += 1
                x += STALL_W
                if not take or not inner.contains(fp):
                    continue
                if blocked is not None and any(blocked(*q) for q in list(fp.exterior.coords)[:4] + [tuple(c)]):
                    continue
                front = v * side
                stalls.append({"kind": kind, "e": float(c[0]), "n": float(c[1]), "w": STALL_W, "d": STALL_D,
                               "u": [float(u[0]), float(u[1])], "front": [float(front[0]), float(front[1])],
                               "footprint": fp, "seed": sub})
                fronts.append(tuple(c + front * (STALL_D / 2 + AISLE / 2)))
        y += 2 * STALL_D + AISLE
        block += 1
    # parked vehicles in the perimeter band, along the edge
    vehicles = []
    ring = poly.exterior
    vw = np.array([w for _, w in VEHICLES], float)
    vw /= vw.sum()
    s = 2.0
    while s < ring.length - 2.0:
        p0, p1 = np.asarray(ring.interpolate(s).coords[0]), np.asarray(ring.interpolate(s + 0.5).coords[0])
        t = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-6)
        nrm = np.array([-t[1], t[0]])
        if not poly.contains(Point(p0 + nrm * 1.2)):
            nrm = -nrm
        pos = p0 + nrm * 1.25
        nm = VEHICLES[int(rng.choice(len(VEHICLES), p=vw))][0]
        gap = rng.uniform(2.5, 6.0)
        if rng.random() < 0.55 * dens and poly.contains(Point(pos)) and not any(st["footprint"].distance(Point(pos)) < 1.2 for st in stalls) \
                and (blocked is None or not blocked(*pos)):
            head = t if rng.random() < 0.5 else -t
            vehicles.append((nm, float(pos[0]), float(pos[1]), math.degrees(math.atan2(head[0], head[1]))))
            gap += 3.2 if nm.startswith(("BSI_Rickshaw", "TukTuk")) else 1.0
        s += gap
    return {"stalls": stalls, "vehicles": vehicles, "aisle_front": fronts, "area_m2": float(poly.area), "poly": poly}


# ---- geometry ----------------------------------------------------------------------------------------------------------
def _box(t, c, u, half_u, half_v, z0, z1, slot):
    """Box centred at c (e, n) with axes u / v=(-u1,u0), half sizes, from z0 to z1. 12 triangles."""
    u = np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    c = np.asarray(c, float)
    P = [c + u * a * half_u + v * b * half_v for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = [(p[0], p[1], z0) for p in P] + [(p[0], p[1], z1) for p in P]
    uvs = [(0, 1), (1, 1), (1, 0), (0, 0)]
    t.quad(q[4], q[5], q[6], q[7], (0, 0, 1), uvs, slot)
    t.quad(q[3], q[2], q[1], q[0], (0, 0, -1), uvs, slot)
    for i in range(4):
        j = (i + 1) % 4
        nr = np.cross(np.subtract(q[j], q[i]), (0, 0, 1))
        nr = tuple(nr / max(np.linalg.norm(nr), 1e-9))
        t.quad(q[i], q[j], q[j + 4], q[i + 4], nr, uvs, slot)
    return 12


def _tri2(t, a, b, c, slot):
    """Double-sided triangle."""
    nr = np.cross(np.subtract(b, a), np.subtract(c, a))
    nr = nr / max(np.linalg.norm(nr), 1e-9)
    for p, n in (((a, b, c), nr), ((a, c, b), -nr)):
        i = [t.vert(tuple(q), tuple(n), uv) for q, uv in zip(p, ((0.5, 0), (0, 1), (1, 1)))]
        t.add_tri(i[0], i[1], i[2], slot)
    return 2


def umbrella(t, c, zg, rng, radius=None):
    """Beach umbrella: pole + cone canopy, 6 segments of 4 colours (3 sub-triangles each)."""
    r = radius or rng.uniform(1.15, 1.5)
    top, rim = zg + rng.uniform(2.55, 2.75), zg + 2.15
    n = _box(t, c, (1, 0), 0.03, 0.03, zg, top, "SignFrame")
    off = rng.uniform(0, 2 * math.pi)
    cols = [UMBRELLA_COLS[(k + int(rng.integers(4))) % 4] for k in range(6)]
    for k in range(6):
        for s in range(3):
            a0 = off + (k * 3 + s) * (2 * math.pi / 18)
            a1 = a0 + 2 * math.pi / 18
            p0 = (c[0] + r * math.cos(a0), c[1] + r * math.sin(a0), rim)
            p1 = (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1), rim)
            n += _tri2(t, (c[0], c[1], top), p1, p0, cols[k])
    return n


def tarp_canopy(t, c, u, w, d, zg, rng):
    """Blue tarp on 4 poles, sloping from 2.45 m (front) to 2.0 m (back); front = +v of (u)."""
    u = np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    n = 0
    corners = []
    for a, b, h in ((-1, 1, 2.45), (1, 1, 2.45), (1, -1, 2.0), (-1, -1, 2.0)):
        p = np.asarray(c) + u * a * (w / 2 - 0.1) + v * b * (d / 2 - 0.1)
        n += _box(t, p, u, 0.03, 0.03, zg, zg + h, "SignFrame")
        corners.append((p[0], p[1], zg + h + 0.02))
    slot = "CrateBlue" if rng.random() < 0.8 else "AwningBlue"
    n += _tri2(t, corners[0], corners[1], corners[2], slot)
    n += _tri2(t, corners[0], corners[2], corners[3], slot)
    return n


def ground_goods(t, c, u, zg, rng, w=2.2, d=1.5):
    """Flat tarp / sack cloth on the ground with heaps of low boxes and sacks (vegetables, clothes)."""
    n = _box(t, c, u, w / 2, d / 2, zg + 0.005, zg + 0.025, "CrateBlue" if rng.random() < 0.5 else "Sack")
    u = np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    for _ in range(int(rng.integers(4, 9))):
        p = np.asarray(c) + u * rng.uniform(-w / 2 + 0.25, w / 2 - 0.25) + v * rng.uniform(-d / 2 + 0.2, d / 2 - 0.2)
        h = rng.uniform(0.08, 0.3)
        n += _box(t, p, u, rng.uniform(0.12, 0.28), rng.uniform(0.1, 0.22), zg + 0.025, zg + 0.025 + h,
                  GOODS[int(rng.integers(len(GOODS)))])
    return n


def cot(t, c, u, zg, rng):
    """Folding metal cot (display table) 1.9 x 0.9 m, top at 0.6 m, with goods."""
    u = np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    n = _box(t, c, u, 0.95, 0.45, zg + 0.56, zg + 0.6, "SignFrame")
    for a in (-1, 1):
        for b in (-1, 1):
            n += _box(t, np.asarray(c) + u * a * 0.88 + v * b * 0.38, u, 0.02, 0.02, zg, zg + 0.56, "SignFrame")
    for _ in range(int(rng.integers(3, 7))):
        p = np.asarray(c) + u * rng.uniform(-0.75, 0.75) + v * rng.uniform(-0.3, 0.3)
        n += _box(t, p, u, rng.uniform(0.1, 0.22), rng.uniform(0.08, 0.15), zg + 0.6, zg + 0.6 + rng.uniform(0.06, 0.22),
                  GOODS[int(rng.integers(len(GOODS)))])
    return n


def stool(t, c, zg):
    return _box(t, c, (1, 0), 0.16, 0.16, zg, zg + 0.45, "CrateGreen")


def rack(t, c, u, zg, rng):
    """Clothes rack: two posts and a rail at 1.6 m with hanging garments."""
    u = np.asarray(u, float)
    n = 0
    for a in (-1, 1):
        n += _box(t, np.asarray(c) + u * a * 0.8, u, 0.025, 0.025, zg, zg + 1.65, "SignFrame")
    n += _box(t, c, u, 0.82, 0.02, zg + 1.6, zg + 1.64, "SignFrame")
    x = -0.7
    while x < 0.7:
        gw = rng.uniform(0.18, 0.32)
        n += _box(t, np.asarray(c) + u * (x + gw / 2), u, gw / 2 - 0.02, 0.04, zg + rng.uniform(0.75, 1.0), zg + 1.58,
                  GOODS[int(rng.integers(4))])
        x += gw
    return n


def cart(t, c, u, zg, rng, juice=False):
    """Hand cart with spoked-wheel discs (two 0.6 m wheels), bed at 0.75 m, crates; juice=True: green tricycle cart with a
    juicer box and an umbrella."""
    u = np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    bed = 0.75
    n = _box(t, c, u, 0.8, 0.45, zg + bed - 0.06, zg + bed, "CrateGreen" if juice else "Sack")
    for b in (-1, 1):  # wheels as thin discs (octagon prisms) with a hub
        wc = np.asarray(c) + v * b * 0.5
        for k in range(8):
            a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
            p0 = (wc[0] + u[0] * 0.3 * math.cos(a0), wc[1] + u[1] * 0.3 * math.cos(a0), zg + 0.3 + 0.3 * math.sin(a0))
            p1 = (wc[0] + u[0] * 0.3 * math.cos(a1), wc[1] + u[1] * 0.3 * math.cos(a1), zg + 0.3 + 0.3 * math.sin(a1))
            n += _tri2(t, (wc[0], wc[1], zg + 0.3), p0, p1, "SignFrame")
    for b in (-1, 1):  # handles
        n += _box(t, np.asarray(c) - u * 1.05 + v * b * 0.35, u, 0.25, 0.025, zg + bed - 0.05, zg + bed, "SignFrame")
    n += _box(t, np.asarray(c) + u * 0.75, u, 0.025, 0.05, zg, zg + bed, "SignFrame")  # leg
    if juice:
        n += _box(t, np.asarray(c) + u * 0.35, u, 0.3, 0.3, zg + bed, zg + bed + 0.55, "CrateGreen")  # cane crusher
        n += _box(t, np.asarray(c) - u * 1.25, u, 0.04, 0.04, zg, zg + 0.9, "SignFrame")  # tricycle front fork
        n += umbrella(t, np.asarray(c) - u * 0.2, zg, rng, radius=1.0)
    else:
        x = -0.7
        while x < 0.65:
            bw = rng.uniform(0.25, 0.4)
            n += _box(t, np.asarray(c) + u * (x + bw / 2), u, bw / 2 - 0.015, 0.36, zg + bed, zg + bed + rng.uniform(0.15, 0.35),
                      GOODS[int(rng.integers(len(GOODS)))])
            x += bw
    return n


def emit_stall(t, st, zg):
    """Geometry of one stall. Returns triangle count."""
    rng = np.random.default_rng(st["seed"])
    c = np.array([st["e"], st["n"]])
    u = np.asarray(st["u"], float)
    f = np.asarray(st["front"], float)
    k = st["kind"]
    n = 0
    if k == "umbrella":
        n += umbrella(t, c, zg, rng)
        if rng.random() < 0.5:
            n += cot(t, c + f * 0.4, u, zg, rng)
        else:
            n += ground_goods(t, c + f * 0.35, u, zg, rng, 2.0, 1.4)
        n += stool(t, c - f * 0.9 + u * rng.uniform(-0.8, 0.8), zg)
    elif k == "tarp":
        n += tarp_canopy(t, c, u if f @ np.array([-u[1], u[0]]) > 0 else -u, st["w"] - 0.2, st["d"] - 0.2, zg, rng)
        n += ground_goods(t, c + f * 0.3, u, zg, rng, 2.4, 1.6)
        if rng.random() < 0.5:
            n += stool(t, c - f * 1.0, zg)
    elif k == "ground":
        n += ground_goods(t, c + f * 0.2, u, zg, rng, 2.4, 1.8)
    elif k == "cart":
        n += cart(t, c + f * 0.2, u, zg, rng, juice=rng.random() < 0.34)
    else:
        n += rack(t, c, u, zg, rng)
        if rng.random() < 0.6:
            n += umbrella(t, c - f * 0.6, zg, rng)
    return n


def populate(clutter, order):
    """make_clutter hook: every Data/markets.json market -> prop tiles (clutter.ptile) + clutter.bikes."""
    M = {nm: i for i, nm in enumerate(order)}
    for m in load():
        def blocked(e, n):
            return clutter.blocked(e, n) or clutter.in_building(e, n, 0.3) or bool(shapely.contains_xy(clutter.roads.carr, e, n))
        lay = layout(m, blocked)
        tris = 0
        for st in lay["stalls"]:
            zg = clutter.roads.ground_z(clutter.ter, st["e"], st["n"])
            tris += emit_stall(clutter.ptile(st["e"], st["n"]), st, zg)
            clutter.counts[f"market_{m['id']}_{st['kind']}"] += 1
        nv = 0
        for nm, e, n, yaw in lay["vehicles"]:
            if nm not in M or not vehicle_mix.allowed(nm):
                continue
            z = clutter.roads.ground_z(clutter.ter, e, n)
            clutter.bikes.append((n * 100.0, e * 100.0, z * 100.0, yaw, 1.0, float(M[nm])))
            nv += 1
        clutter.counts[f"market_{m['id']}_stalls"] = len(lay["stalls"])
        clutter.counts[f"market_{m['id']}_vehicles"] = nv
        clutter.counts[f"market_{m['id']}_tris"] = tris
