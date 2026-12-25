"""Traffic Chowk detail (survey T1 v5 + F2; playtest 2026-10-12: the post is the blue police room). Sizes are EST unless noted.

- Tall open-lattice light mast on a small island at the junction centre; island kerb alternating yellow/dark (Oct 2024 photo,
  Jul 2024 SV). Mast height unsourced (data spec 22-25 m) -> 22 m EST; lamp ring at the top.
- Small open booth at the mast foot: curved waist-high band red/white/dark blue, slim pale posts, flat ad canopy (Jul 2024 SV).
- Community police room "सामुदायिक प्रहरी बिट": free-standing, ~70 m N of the mast, west side of the north arm; blue lower walls,
  dark windows in pale frames, low grey corrugated hip roof, corner door to the highway, bench (May 2024 SV).
- North-arm median: red-based planted strip (2-2.5 m wide per data spec), stopping short of the crossing.
"""
import json
import math
import os

import numpy as np

from make_bridge import Frame, box
from make_junctions import disc, frustum

MAST_H = 22.0       # EST
ISLAND_R = 2.6      # EST
ROOM_W, ROOM_D, ROOM_H = 4.0, 3.5, 2.8   # EST (survey K1: 4.0 along road x 3.5 deep, walls 2.8 m)
MEDIAN_W = 2.2      # data spec 2-2.5 m
MEDIAN_START, MEDIAN_END = 22.0, 190.0   # m north of the mast along the road (EST)


def corridor(mm):
    """Siddhartha Hwy centreline points near Traffic Chowk, ordered south->north."""
    roads = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    import road_profile  # smoothed z, as drawn by roads_v2
    road_profile.apply_profile(roads)
    pts = []
    for f in roads:
        p = f["properties"]
        if "Siddhartha" in (p["name"] or "") and not p.get("bridge"):
            for e, n, z in p["centreline_local_m"]:
                if -60 < e < 80 and -80 < n < 260:
                    pts.append((e, n, z))
    pts = np.asarray(sorted(pts, key=lambda q: q[1]), float)
    return pts


def at_north(pts, n):
    i = int(np.argmin(np.abs(pts[:, 1] - n)))
    j = min(i + 3, len(pts) - 1)
    k = max(i - 3, 0)
    d = pts[j, :2] - pts[k, :2]
    d /= np.linalg.norm(d) or 1.0
    return pts[i], d


def build_traffic_chowk(mm, ter):
    pts = corridor(mm)
    c, d = at_north(pts, 0.0)
    e0, n0 = float(c[0]), float(c[1])
    road = max(float(c[2]), float(ter.z(e0, n0))) + 0.06
    t = mm.tiles[mm.tile_of(e0, n0)]

    # mast island: alternating yellow / dark kerb segments, paved top
    top = road + 0.25
    disc(t, e0, n0, ISLAND_R, top, 24, "ConcretePale")
    seg = 24
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        (x0, y0), (x1, y1) = (e0 + ISLAND_R * math.cos(a0), n0 + ISLAND_R * math.sin(a0)), (e0 + ISLAND_R * math.cos(a1), n0 + ISLAND_R * math.sin(a1))
        nx, ny = (y1 - y0), -(x1 - x0)
        L = math.hypot(nx, ny)
        t.quad((x0, y0, road - 0.3), (x1, y1, road - 0.3), (x1, y1, top), (x0, y0, top), (nx / L, ny / L, 0),
               [(0, 0), (1, 0), (1, 0.25), (0, 0.25)], "KerbYellow" if k % 2 == 0 else "MetalDark")
    # lattice mast: 3 legs tapering, horizontal rings + diagonals, lamp ring on top
    legs = 3
    r_bot, r_top = 0.9, 0.35
    fr0 = Frame((e0, n0), (e0 + 1.0, n0))
    nlev = 11
    for lv in range(nlev):
        z_a = top + MAST_H * lv / nlev
        z_b = top + MAST_H * (lv + 1) / nlev
        ra = r_bot + (r_top - r_bot) * lv / nlev
        rb = r_bot + (r_top - r_bot) * (lv + 1) / nlev
        for g in range(legs):
            ang = 2 * math.pi * g / legs
            xa, ya = ra * math.cos(ang), ra * math.sin(ang)
            xb, yb = rb * math.cos(ang), rb * math.sin(ang)
            box(mm, fr0, min(xa, xb) - 0.06, max(xa, xb) + 0.06, min(ya, yb) - 0.06, max(ya, yb) + 0.06, z_a, z_b, "MetalGrey")
            # ring member to the next leg
            ang2 = 2 * math.pi * (g + 1) / legs
            p1 = (e0 + xb, n0 + yb)
            p2 = (e0 + rb * math.cos(ang2), n0 + rb * math.sin(ang2))
            frm = Frame(p1, p2)
            box(mm, frm, 0, frm.length, -0.03, 0.03, z_b - 0.04, z_b + 0.04, "MetalGrey")
    zt = top + MAST_H
    box(mm, fr0, -1.3, 1.3, -1.3, 1.3, zt, zt + 0.15, "MetalGrey")  # lamp platform
    for k in range(8):
        ang = 2 * math.pi * k / 8
        x, y = 1.1 * math.cos(ang), 1.1 * math.sin(ang)
        box(mm, fr0, x - 0.25, x + 0.25, y - 0.15, y + 0.15, zt + 0.15, zt + 0.55, "LampHead")

    # booth at the mast foot (open, curved waist-high band, posts, flat ad canopy), on the south side of the mast
    bx, by = -0.0, -1.7
    for k, sl in enumerate(["BandRed", "BandWhite", "BandBlue"]):
        box(mm, fr0, bx - 0.8, bx + 0.8, by - 0.45 - 0.05, by - 0.45 + 0.05, top + 0.35 * k, top + 0.35 * (k + 1), sl)
    for sx in (-0.8, 0.8):
        for sy in (-0.45, 0.4):
            box(mm, fr0, bx + sx - 0.04, bx + sx + 0.04, by + sy - 0.04, by + sy + 0.04, top, top + 2.3, "ConcretePale")
    box(mm, fr0, bx - 0.95, bx + 0.95, by - 0.6, by + 0.55, top + 2.3, top + 2.75, "AdBox")

    # blue community police room, west side of the north arm, ~70 m north
    c2, d2 = at_north(pts, n0 + 70.0)
    left = np.array([-d2[1], d2[0]])  # west of a northbound road
    # Place on the OSM footprint of the room itself (w984178175), replaced in make_meshes.SKIP_BUILDING_IDS.
    from shapely.geometry import shape
    B = json.load(open(os.path.join(mm.DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    fp = next(shape(f["properties"]["footprint_local_m"]) for f in B if f["properties"]["osm_id"] == "w984178175")
    base = np.asarray(fp.centroid.coords[0])
    fr = Frame(base, base + d2)  # u along the road (north), v towards west
    # survey K1 (SV May/Jul 2024, EST): floor 0.4 m above the pavement with steps; blue below a window strip (sill 1.3 m,
    # 0.6 m tall) wrapping road face + south + short north return; dark sign band 0.8 m above with the white title; door on
    # the road-side south corner; shallow single hip roof, rise 0.6 m, eaves 0.4 m; bench + barrel-roof shelter south;
    # cones on the road side. v = -ROOM_D/2 is the road (east) face; u+ is north.
    pave = float(ter.z(*base)) + 0.1
    gz = pave + 0.4
    box(mm, fr, -ROOM_W / 2 - 0.3, ROOM_W / 2 + 0.3, -ROOM_D / 2 - 0.3, ROOM_D / 2 + 0.3, pave - 0.4, gz, "ConcretePale")  # plinth
    for i in range(3):  # steps at the SE door corner
        box(mm, fr, -ROOM_W / 2 - 0.3, -ROOM_W / 2 + 0.7, -ROOM_D / 2 - 0.3 - 0.3 * (i + 1), -ROOM_D / 2 - 0.3 - 0.3 * i,
            pave - 0.1, gz - 0.13 * (i + 1) + 0.13, "ConcretePale")
    box(mm, fr, -ROOM_W / 2, ROOM_W / 2, -ROOM_D / 2, ROOM_D / 2, gz, gz + 1.3, "PoliceBlue")                 # blue lower walls
    box(mm, fr, -ROOM_W / 2, ROOM_W / 2, -ROOM_D / 2, ROOM_D / 2, gz + 1.3, gz + 1.9, "ConcretePale")         # window strip frame
    for k in range(6):  # 6 window divisions on the road face
        u0 = -ROOM_W / 2 + 0.85 + k * 0.5
        box(mm, fr, u0, u0 + 0.42, -ROOM_D / 2 - 0.05, -ROOM_D / 2, gz + 1.35, gz + 1.85, "MetalDark")
    for k in range(4):  # south face windows
        v0 = -ROOM_D / 2 + 0.3 + k * 0.75
        box(mm, fr, -ROOM_W / 2 - 0.05, -ROOM_W / 2, v0, v0 + 0.6, gz + 1.35, gz + 1.85, "MetalDark")
    box(mm, fr, -ROOM_W / 2, ROOM_W / 2, -ROOM_D / 2, ROOM_D / 2, gz + 1.9, gz + ROOM_H, "MetalDark")          # dark sign band
    box(mm, fr, -1.2, 1.2, -ROOM_D / 2 - 0.06, -ROOM_D / 2, gz + 2.25, gz + 2.6, "SignWhite")                    # title
    box(mm, fr, -0.15, 0.15, -ROOM_D / 2 - 0.06, -ROOM_D / 2, gz + 1.95, gz + 2.2, "SignWhite")                  # emblem
    box(mm, fr, -ROOM_W / 2 + 0.05, -ROOM_W / 2 + 0.9, -ROOM_D / 2 - 0.07, -ROOM_D / 2, gz, gz + 2.1, "MetalDark")  # door
    # shallow single hip (approximated with 3 slabs: eaves 0.4 m, total rise 0.6 m)
    for i, inset in enumerate([-0.4, 0.5, 1.2]):
        box(mm, fr, -ROOM_W / 2 + inset, ROOM_W / 2 - inset, -ROOM_D / 2 + inset, ROOM_D / 2 - inset,
            gz + ROOM_H + 0.2 * i, gz + ROOM_H + 0.2 * (i + 1), "RoofTin")
    # south: brown bench 1.4 m by the entry, separate pale barrel-roof shelter ~3.5 x 1.7 m with seats
    box(mm, fr, -ROOM_W / 2 - 1.9, -ROOM_W / 2 - 0.5, -ROOM_D / 2 + 0.2, -ROOM_D / 2 + 0.6, pave, pave + 0.45, "BenchBrown")
    su = -ROOM_W / 2 - 5.0
    for su_off in (-1.75, 1.75):
        for sv in (-0.85, 0.85):
            box(mm, fr, su + su_off - 0.05, su + su_off + 0.05, sv - 0.05, sv + 0.05, pave, pave + 2.3, "ConcretePale")
    for i, w in enumerate([0.95, 0.8, 0.5]):  # barrel roof as 3 stepped slabs
        box(mm, fr, su - 1.85, su + 1.85, -w, w, pave + 2.3 + 0.12 * i, pave + 2.42 + 0.12 * i, "ConcretePale")
    box(mm, fr, su - 1.6, su + 1.6, 0.2, 0.6, pave + 0.4, pave + 0.48, "SeatTeal")
    # 3 orange cones on the road side
    for k in range(3):
        cu = -1.0 + k * 1.2
        box(mm, fr, cu - 0.15, cu + 0.15, -ROOM_D / 2 - 3.0, -ROOM_D / 2 - 2.7, pave - 0.05, pave + 0.55, "ConeOrange")
    # North-arm median: now Data/medians.json 'tc_north_siddhartha_planted' (make_medians, on the carriageway
    # midline). The old loop here paired points of both one-way carriageways sorted by north, so its boxes ran
    # diagonally across the asphalt (2026-10-13 QA: grass-topped strips on the road).
    print(f"traffic chowk: mast at ({e0:.1f}, {n0:.1f}) h {MAST_H} EST; police room at ({base[0]:.1f}, {base[1]:.1f})")
