"""Junction landmarks emitted into make_meshes tiles.

Rajmarg Chauraha (Mahendra x Siddhartha crossing) — Lakhan Thapa Magar monument (survey R1, May 2024 Street View:
name band "लखन थापामगर / चोक", sign "लखन चोक बुटवल"; Shilapatra 2022). Separate circular island, dusty hardscape inside,
dark spear-tipped rod fence, tall ochre-yellow flared pedestal with dark stone-look strips, black cylindrical name drum,
grey standing figure (cap, long tunic, sword) facing ~east. NO dimensions are sourced: all sizes below are EST.
The figure is a simple placeholder until a proper sculpt exists.
"""
import json
import math
import os

import numpy as np

from make_bridge import Frame, box

ISLAND_R = 5.0     # EST
KERB_H = 0.25      # EST
FENCE_H = 1.1      # EST
PED_H = 3.6        # EST pedestal (visually taller than the figure)
PED_BASE_R = 2.2   # EST
PED_TOP_R = 0.7    # EST
DRUM_H = 0.5       # EST
FIG_H = 2.4        # EST
FIG_YAW_DEG = 90.0  # faces ~east (R1, inferred from panorama headings)


def crossing(mm):
    roads = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    import road_profile  # smoothed z, as drawn by roads_v2
    road_profile.apply_profile(roads)
    pts = {}
    for f in roads:
        p = f["properties"]
        if p["name"] in ("Mahendra Highway", "Siddhartha Highway") and not p.get("bridge"):
            pts.setdefault(p["name"], []).extend(p["centreline_local_m"])
    a = np.asarray(pts["Mahendra Highway"], float)
    b = np.asarray(pts["Siddhartha Highway"], float)
    a = a[np.hypot(a[:, 0] + 78, a[:, 1] + 1794) < 120]
    b = b[np.hypot(b[:, 0] + 78, b[:, 1] + 1794) < 120]
    d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])
    i, j = np.unravel_index(np.argmin(d), d.shape)
    c = (a[i] + b[j]) / 2
    return c[0], c[1], max(a[i, 2], b[j, 2])


def junction_island(mm, near, max_dist=60.0):
    """The map's own central island: the small hole in the union of carriageway polygons nearest to `near`
    (playtest 2026-10-12: monument must sit in the centre of the junction as mapped). Returns (e, n, radius) or None."""
    import shapely
    from shapely.geometry import LineString, Point
    roads = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    c0 = Point(*near)
    polys = []
    for f in roads:
        p = f["properties"]
        if p.get("bridge") or p["class"] in ("track", "path", "footway", "steps"):
            continue
        ls = LineString(np.asarray(p["centreline_local_m"])[:, :2])
        if ls.distance(c0) > 120:
            continue
        polys.append(ls.buffer(float(p.get("kerb_to_kerb_section_width_m") or 3) / 2, cap_style="flat", join_style="round"))
    u = shapely.union_all(polys).intersection(c0.buffer(120))
    best = None
    for g in getattr(u, "geoms", [u]):
        for ring in g.interiors:
            h = shapely.Polygon(ring)
            d = h.centroid.distance(c0)
            if 20.0 <= h.area <= 400.0 and d < max_dist and (best is None or d < best[0]):
                best = (d, h)
    if best is None:
        return None
    h = best[1]
    return h.centroid.x, h.centroid.y, math.sqrt(h.area / math.pi)


def ring_pts(e, n, r, seg):
    return [(e + r * math.cos(2 * math.pi * k / seg), n + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


def disc(t, e, n, r, z, seg, slot):
    c = t.vert((e, n, z), (0, 0, 1), (e / 4, n / 4))
    ids = [t.vert((x, y, z), (0, 0, 1), (x / 4, y / 4)) for x, y in ring_pts(e, n, r, seg)]
    for k in range(seg):
        t.add_tri(c, ids[k], ids[(k + 1) % seg], slot)


def frustum(t, e, n, r0, r1, z0, z1, seg, slot, strip_slot=None):
    """Side of a (possibly flared) cone, outward faces CCW; every other facet uses strip_slot (dark strips)."""
    lo, hi = ring_pts(e, n, r0, seg), ring_pts(e, n, r1, seg)
    for k in range(seg):
        k2 = (k + 1) % seg
        (x0, y0), (x1, y1) = lo[k], lo[k2]
        mx, my = (x0 + x1) / 2 - e, (y0 + y1) / 2 - n
        L = math.hypot(mx, my) or 1.0
        sl = strip_slot if (strip_slot and k % 2 == 1) else slot
        t.quad((x0, y0, z0), (x1, y1, z0), (hi[k2][0], hi[k2][1], z1), (hi[k][0], hi[k][1], z1), (mx / L, my / L, 0.3),
               [(k / 2, z0 / 3), ((k + 1) / 2, z0 / 3), ((k + 1) / 2, z1 / 3), (k / 2, z1 / 3)], sl)


def build_junctions(mm, ter):
    e, n, z = crossing(mm)
    isl = junction_island(mm, (e, n))
    global ISLAND_R
    if isl:
        e, n, r = isl
        ISLAND_R = min(max(r, 3.5), 6.0)
    road_top = max(z, float(ter.z(e, n))) + 0.06
    top = road_top + KERB_H
    t = mm.tiles[mm.tile_of(e, n)]
    seg = 40
    # island: dusty hardscape top + low kerb
    disc(t, e, n, ISLAND_R, top, seg, "Track")
    frustum(t, e, n, ISLAND_R, ISLAND_R, road_top - 0.3, top, seg, "ConcretePale")
    # fence: dark rods every ~0.25 m with heavier posts every 2.5 m, two rails
    fr0 = Frame((e, n), (e + 1.0, n))
    rf = ISLAND_R - 0.15
    circ = 2 * math.pi * rf
    nrod = int(circ / 0.25)
    for k in range(nrod):
        ang = 2 * math.pi * k / nrod
        x, y = math.cos(ang) * rf, math.sin(ang) * rf
        w = 0.06 if k % 10 else 0.12
        box(mm, fr0, x - w / 2, x + w / 2, y - w / 2, y + w / 2, top, top + FENCE_H, "MetalDark")
    for zr in (top + 0.15, top + FENCE_H - 0.1):
        for k in range(seg):
            a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
            x0, y0, x1, y1 = rf * math.cos(a0), rf * math.sin(a0), rf * math.cos(a1), rf * math.sin(a1)
            fr = Frame((e + x0, n + y0), (e + x1, n + y1))
            box(mm, fr, 0, fr.length, -0.025, 0.025, zr - 0.025, zr + 0.025, "MetalDark")
    # pedestal: flared ochre body with dark stone-look strips (concave flare as 3 stacked frusta), black name drum
    ped = 16
    z0 = top
    stages = [(PED_BASE_R, 1.35, 0.25), (1.35, 0.95, 0.35), (0.95, PED_TOP_R, 0.40)]
    for r0, r1, frac in stages:
        z1 = z0 + PED_H * frac
        frustum(t, e, n, r0, r1, z0, z1, ped, "PedestalOchre", strip_slot="StoneDark")
        z0 = z1
    disc(t, e, n, PED_TOP_R, z0, ped, "PedestalOchre")
    frustum(t, e, n, 0.55, 0.55, z0, z0 + DRUM_H, 24, "MetalDark")
    zt = z0 + DRUM_H
    disc(t, e, n, 0.55, zt, 24, "MetalDark")
    # placeholder figure (grey): legs/tunic block, torso, head, cap, sword along the front-left
    fig = Frame((e, n), (e + math.sin(math.radians(FIG_YAW_DEG)), n + math.cos(math.radians(FIG_YAW_DEG))))
    h = FIG_H
    box(mm, fig, -0.18, 0.18, -0.28, 0.28, zt, zt + 0.48 * h, "StatueGrey")            # legs + long tunic
    box(mm, fig, -0.16, 0.16, -0.25, 0.25, zt + 0.48 * h, zt + 0.82 * h, "StatueGrey")  # torso
    box(mm, fig, -0.11, 0.11, -0.10, 0.10, zt + 0.82 * h, zt + 0.93 * h, "StatueGrey")  # head
    box(mm, fig, -0.13, 0.13, -0.12, 0.12, zt + 0.93 * h, zt + 1.00 * h, "StatueGrey")  # cap
    box(mm, fig, 0.20, 0.25, 0.10, 0.15, zt + 0.05 * h, zt + 0.55 * h, "StatueGrey")    # sword/scabbard in front
    box(mm, fig, 0.17, 0.23, -0.25, 0.25, zt + 0.70 * h, zt + 0.76 * h, "Garland")      # removable orange garland
    print(f"junctions: Lakhan Thapa Magar monument at ({e:.1f}, {n:.1f}), road z {road_top:.2f}, top {zt + h:.2f} (EST sizes)")
