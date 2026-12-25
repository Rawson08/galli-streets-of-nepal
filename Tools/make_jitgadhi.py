"""Jitgadhi Fort complex (survey J1 + T1, 2024 photos / Jun 2024 SV). All positions/sizes are ESTIMATES from relative
descriptions unless noted; local metres (east, north). Excludes the never-built 2020 CGI gate (cannons/turrets massing).

- Main gateway (SV Jun 2024): faces ~south onto the E-W Gadhi Tole spur near the park's SW corner, centre ~(-695, 144).
  Two red-rimmed flat disc canopies on cream columns, brick-pattern flanks, open black double gate, green band
  ("स्वागतम्" front). Facade 9-12 m, opening 3-4 m x 2.5-3.5 m, canopy rim 6-8 m up, discs 3-4.5 m, landing 0.6-1.0 m.
- Rampart court E/NE of the gate toward the river: rounded battered reddish-brick S/E faces + straighter wall west;
  lobe ~20-35 m, outer face 1.5-3 m, ~2.5 m thick (documentary 205 ft E-W envelope). Big tree in its NE.
- Southern memorial garden: flag tower NE of gate (55 ft ~17 m documentary), main standing statue just E of the tower
  (circular red plinth, silver rail), blue-rimmed oval basin W/SW of the tower, row of red bust pedestals.
- Amphitheatre (white semicircular steps) N of the rampart, park NE, S of the highway; GREATER NEPAL panel W/SW of it
  facing the park; black truss footbridge mid-park; corrugated excavation shelter W of the rampart near the panel;
  bronze soldier figures on the grass outside the rampart.
"""
import math

import numpy as np

from make_bridge import Frame, box
from make_junctions import disc, frustum, ring_pts

GATE = (-695.0, 144.0)
RAMPART_C, RAMPART_R = (-655.0, 168.0), 15.0
TOWER = (-680.0, 153.0)
STATUE = (-676.0, 153.0)
BASIN = (-688.0, 150.0)
AMPHI = (-640.0, 205.0)
PANEL = (-655.0, 199.0)
FOOTBRIDGE = ((-672.0, 188.0), (-660.0, 190.0))
SHELTER = (-675.0, 182.0)


def gz(ter, e, n):
    return float(ter.z(e, n))


def place_box(mm, ter, c, yaw_from_north_deg, w, d, h, slot, z0=None, top_slot=None):
    """Box centred at c (east,north), width w across, depth d along the facing direction, height h from ground."""
    a = math.radians(yaw_from_north_deg)
    fwd = np.array([math.sin(a), math.cos(a)])
    fr = Frame(np.asarray(c) - fwd * 0.0, np.asarray(c) + fwd)
    z = gz(ter, *c) if z0 is None else z0
    box(mm, fr, -d / 2, d / 2, -w / 2, w / 2, z, z + h, slot, top_slot=top_slot)
    return z


def build_jitgadhi(mm, ter):
    t_of = lambda e, n: mm.tiles[mm.tile_of(e, n)]

    # --- gateway (faces south: facing direction 180 deg) ---
    gx, gy = GATE
    g0 = gz(ter, gx, gy)
    land = g0 + 0.8
    fr = Frame((gx, gy), (gx + 1.0, gy))  # u = east, v = north
    box(mm, fr, -6.0, 6.0, -2.5, 2.5, g0 - 0.5, land, "ConcretePale")                          # landing / plinth
    for i in range(4):                                                                          # steps at the east end
        box(mm, fr, 6.0 + 0.35 * i, 6.35 + 0.35 * i, -2.0, 2.0, g0 - 0.3, land - 0.2 * (i + 1), "ConcretePale")
    for s in (-1, 1):
        u = s * 2.0
        box(mm, fr, u - 0.4, u + 0.4, -0.4, 0.4, land, land + 6.8, "ConcretePale")             # cream columns
        f0, f1 = sorted((s * 2.4, s * 5.2))
        box(mm, fr, f0, f1, -0.5, 0.5, land, land + 3.2, "Wall_OldBrick")                       # brick flanks
        cx = gx + s * 2.0
        disc(t_of(cx, gy), cx, gy, 2.0, land + 7.0, 24, "ConcretePale")                         # disc canopy top
        frustum(t_of(cx, gy), cx, gy, 2.0, 2.0, land + 6.75, land + 7.0, 24, "BandRed")       # red rim
    box(mm, fr, -2.4, 2.4, -0.35, 0.35, land + 3.2, land + 3.9, "GateGreen")                  # green band (lettering band)
    box(mm, fr, -1.75, -0.1, -1.4, -1.3, land, land + 2.9, "MetalDark")                      # open black gate leaves
    box(mm, fr, 0.1, 1.75, -1.4, -1.3, land, land + 2.9, "MetalDark")

    # --- rampart: battered reddish-brick arc (S through E to NNE) + straighter wall continuing west ---
    rc, rr = RAMPART_C, RAMPART_R
    angs = np.radians(np.arange(-160, 81, 8))  # from SW-ish (W of south) round to NNE
    pts = [(rc[0] + rr * math.cos(a), rc[1] + rr * math.sin(a)) for a in angs]
    west_end = (rc[0] - 34.0, rc[1] - 6.0)
    pts = [west_end] + pts
    for (e0, n0), (e1, n1) in zip(pts[:-1], pts[1:]):
        f = Frame((e0, n0), (e1, n1))
        z = min(gz(ter, e0, n0), gz(ter, e1, n1))
        box(mm, f, 0, f.length, -1.25, 1.25, z - 0.5, z + 2.6, "Wall_OldBrick", top_slot="Wall_OldBrick")
        # notches along the flat top
        for s in np.arange(0.6, f.length - 0.6, 2.4):
            box(mm, f, s, s + 1.2, -1.25, 1.25, z + 2.6, z + 3.1, "Wall_OldBrick")

    # --- memorial garden ---
    tx, ty = TOWER
    t0 = gz(ter, tx, ty)
    ftr = Frame((tx, ty), (tx + 1.0, ty))
    for lv in range(9):                                       # grey lattice flag tower, ~17 m
        z0, z1 = t0 + lv * 1.9, t0 + (lv + 1) * 1.9
        for sx in (-0.6, 0.6):
            for sy in (-0.6, 0.6):
                box(mm, ftr, sx - 0.05, sx + 0.05, sy - 0.05, sy + 0.05, z0, z1, "MetalGrey")
        box(mm, ftr, -0.65, 0.65, -0.65, 0.65, z1 - 0.05, z1, "MetalGrey")
    box(mm, ftr, -0.03, 0.03, -0.03, 0.03, t0 + 17.1, t0 + 21.0, "MetalGrey")                 # flag pole tip
    box(mm, ftr, 0.05, 2.2, -0.02, 0.02, t0 + 19.6, t0 + 21.0, "BandRed")                     # flag (simplified)
    sx_, sy_ = STATUE
    s0 = gz(ter, sx_, sy_)
    frustum(t_of(sx_, sy_), sx_, sy_, 1.4, 1.2, s0, s0 + 1.2, 20, "BandRed")                  # circular red plinth
    disc(t_of(sx_, sy_), sx_, sy_, 1.2, s0 + 1.2, 20, "BandRed")
    fs = Frame((sx_, sy_), (sx_ + 1.0, sy_))
    box(mm, fs, -0.25, 0.25, -0.18, 0.18, s0 + 1.2, s0 + 2.3, "StatueGrey")                  # standing figure (placeholder)
    box(mm, fs, -0.22, 0.22, -0.16, 0.16, s0 + 2.3, s0 + 2.9, "StatueGrey")
    box(mm, fs, -0.12, 0.12, -0.1, 0.1, s0 + 2.9, s0 + 3.25, "StatueGrey")
    for k in range(16):                                                                         # silver tubular rail
        a = 2 * math.pi * k / 16
        x, y = 1.8 * math.cos(a), 1.8 * math.sin(a)
        box(mm, fs, x - 0.03, x + 0.03, y - 0.03, y + 0.03, s0, s0 + 0.9, "MetalGrey")
    bx, by = BASIN
    b0 = gz(ter, bx, by)
    frustum(t_of(bx, by), bx, by, 4.0, 4.0, b0 - 0.2, b0 + 0.45, 32, "BandBlue")              # blue rim (circle ~ oval)
    disc(t_of(bx, by), bx, by, 3.7, b0 + 0.3, 32, "Water")
    for k in range(5):                                                                          # red bust pedestals
        px = TOWER[0] - 6.0 + k * 3.5
        place_box(mm, ter, (px, 146.5), 0, 0.7, 0.7, 1.3, "BandRed")
        place_box(mm, ter, (px, 146.5), 0, 0.35, 0.3, 0.55, "Bronze", z0=gz(ter, px, 146.5) + 1.3)

    # --- amphitheatre: white semicircular steps opening south-west towards the panel ---
    ax, ay = AMPHI
    a0 = gz(ter, ax, ay)
    for i, r in enumerate([4.0, 5.2, 6.4, 7.6, 8.8]):
        seg = 20
        for k in range(seg):
            th0 = math.radians(20 + 160 * k / seg)
            th1 = math.radians(20 + 160 * (k + 1) / seg)
            p0 = (ax + r * math.cos(th0), ay + r * math.sin(th0))
            p1 = (ax + r * math.cos(th1), ay + r * math.sin(th1))
            f = Frame(p0, p1)
            box(mm, f, 0, f.length, -0.6, 0.6, a0 - 0.2, a0 + 0.45 * (i + 1), "ConcretePale")
    # --- GREATER NEPAL panel (pale rectangle on posts, facing SW into the park) ---
    px, py = PANEL
    p0 = gz(ter, px, py)
    place_box(mm, ter, (px, py), 225, 6.0, 0.3, 0.6, "ConcretePale")
    place_box(mm, ter, (px, py), 225, 6.0, 0.25, 3.2, "MapPanel", z0=p0 + 0.6)
    # --- black truss footbridge ---
    (e0, n0), (e1, n1) = FOOTBRIDGE
    f = Frame((e0, n0), (e1, n1))
    zb = max(gz(ter, e0, n0), gz(ter, e1, n1)) + 1.5
    box(mm, f, 0, f.length, -0.9, 0.9, zb - 0.15, zb, "ConcretePale")
    for sv in (-0.9, 0.9):
        box(mm, f, 0, f.length, sv - 0.04, sv + 0.04, zb + 0.95, zb + 1.05, "MetalDark")
        for s in np.arange(0, f.length + 0.01, 1.5):
            box(mm, f, s - 0.04, s + 0.04, sv - 0.04, sv + 0.04, zb, zb + 1.05, "MetalDark")
    # --- excavation shelter: corrugated roof on cross-braced steel ---
    sx2, sy2 = SHELTER
    e0z = gz(ter, sx2, sy2)
    fsh = Frame((sx2, sy2), (sx2 + 1.0, sy2))
    for cx_ in (-4.0, 4.0):
        for cy_ in (-3.0, 3.0):
            box(mm, fsh, cx_ - 0.08, cx_ + 0.08, cy_ - 0.08, cy_ + 0.08, e0z, e0z + 3.6, "MetalGrey")
    box(mm, fsh, -4.6, 4.6, -3.6, 3.6, e0z + 3.6, e0z + 3.75, "RoofTin")
    box(mm, fsh, -3.0, 3.0, -2.0, 2.0, e0z - 1.2, e0z - 0.05, "Wall_OldBrick")               # brick-lined pit edge
    # --- bronze soldier tableau on the grass outside the rampart (south) ---
    for k, (dx, dy) in enumerate([(-6, -18), (-3, -19), (0, -18.5), (3, -19.5), (6, -18)]):
        sxp, syp = rc[0] + dx, rc[1] + dy
        z = gz(ter, sxp, syp)
        place_box(mm, ter, (sxp, syp), 200 + k * 7, 0.45, 0.3, 1.75, "Bronze")
        place_box(mm, ter, (sxp + 0.25, syp), 200, 0.06, 0.06, 1.3, "MetalDark", z0=z + 0.4)   # rifle
    print("jitgadhi: gateway, rampart, memorial garden, amphitheatre, panel, footbridge, shelter, soldiers (EST layout)")
