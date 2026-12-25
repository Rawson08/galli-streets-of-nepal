"""Tinau bridge (Mahendra Hwy, butwal_data part 27032646_0) detail kit + downstream weir, emitted into make_meshes tiles.

Project decision 2026-10-12: 231.15 m, 6 spans (2014 inspection: 38.3 + 37.8 + 38.2 + 40.45 + 40.30 + 36.1 m).
Section (2014 inspection, documentary): 7.1 m carriageway, 1.52 m cantilevered footways, ~10.5 m overall, 3 T-beams.
Photo-based (survey T1 v4, 2014/2024/2026 photos): pale concrete outer balustrade with rectangular openings, thin dark
inner rail, slender single-arm lamps with a sloping rectangular (solar-style) panel. Pier shafts are single narrow
walls under broader caps. Dimensions not in a source are design estimates (marked EST).
Geometry: local frame u along the deck (start -> end), v = left of u, z up (right-handed), mapped to (east, north, up).
"""
import json
import math
import os

import numpy as np

SPANS_M = [38.3, 37.8, 38.2, 40.45, 40.30, 36.1]
CARRIAGEWAY = 7.1 * 1.1  # playtest 2026-10-12: widen 10% (7.81 m) so two cars pass comfortably; 2014 inspection says 7.1 m
FOOTWAY = 1.52
SLAB = 0.25            # EST deck slab thickness
BEAM_DEPTH = 1.8       # EST T-beam depth below slab
BEAM_WIDTH = 0.40      # EST
CAP_DEPTH = 1.0        # EST pier cap
LAMP_SPACING = 30.0    # EST
PART_ID = "27032646_0"


class Frame:
    def __init__(self, p0, p1):
        self.p0 = np.asarray(p0, float)
        d = np.asarray(p1, float) - self.p0
        self.length = float(np.linalg.norm(d))
        self.u = d / self.length
        self.v = np.array([-self.u[1], self.u[0]])

    def world(self, s, t, z):
        e, n = self.p0 + self.u * s + self.v * t
        return (float(e), float(n), float(z))

    def normal(self, ds, dt, dz):
        e, n = self.u * ds + self.v * dt
        return (float(e), float(n), float(dz))


def box(mm, fr, s0, s1, t0, t1, z0, z1, slot, top_slot=None):
    """Axis-aligned box in the bridge frame; every face counter-clockwise seen from outside."""
    W = fr.world
    faces = [
        (top_slot or slot, (0, 0, 1), [(s0, t0, z1), (s1, t0, z1), (s1, t1, z1), (s0, t1, z1)]),
        (slot, (0, 0, -1), [(s0, t1, z0), (s1, t1, z0), (s1, t0, z0), (s0, t0, z0)]),
        (slot, (1, 0, 0), [(s1, t0, z0), (s1, t1, z0), (s1, t1, z1), (s1, t0, z1)]),
        (slot, (-1, 0, 0), [(s0, t1, z0), (s0, t0, z0), (s0, t0, z1), (s0, t1, z1)]),
        (slot, (0, 1, 0), [(s1, t1, z0), (s0, t1, z0), (s0, t1, z1), (s1, t1, z1)]),
        (slot, (0, -1, 0), [(s0, t0, z0), (s1, t0, z0), (s1, t0, z1), (s0, t0, z1)]),
    ]
    for sl, (a, b, c), pts in faces:
        wp = [W(*p) for p in pts]
        if c != 0:
            uvs = [(p[0] / 4, p[1] / 4) for p in pts]
        elif a != 0:
            uvs = [(p[1] / 4, p[2] / 4) for p in pts]
        else:
            uvs = [(p[0] / 4, p[2] / 4) for p in pts]
        e, n = wp[0][0], wp[0][1]
        mm.tiles[mm.tile_of(e, n)].quad(*wp, fr.normal(a, b, c), uvs, sl)


def build_bridge(mm, ter):
    roads = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    part = next(f["properties"] for f in roads if f["properties"]["part_id"] == PART_ID)
    cl = np.asarray(part["centreline_local_m"], float)
    import road_profile  # deck height pin (level_overrides "z_pins"; FABDEM pass 2026-10-15): the approaches are
    for zp in road_profile.load_level_overrides().get("z_pins", []):  # stationed to it, so the kit must match
        if zp["part"] == PART_ID:
            cl[:, 2] = float(zp["z_m"])
    fr = Frame(cl[0, :2], cl[-1, :2])
    # Carriageway top: the deck z plus the 6 cm lift roads_v2 gives every road surface, so the approach roads
    # (pinned to the deck z) meet the deck flush instead of with a 6 cm step at both abutments (QA 2026-10-13).
    zd = float(cl[:, 2].max()) + 0.06
    L = fr.length
    total = sum(SPANS_M)
    s_start = (L - total) / 2.0  # abutment faces; OSM part includes short approach slabs at both ends
    hc, hw = CARRIAGEWAY / 2, CARRIAGEWAY / 2 + FOOTWAY
    edge = hw + 0.20

    # deck: carriageway slab, raised footways, edge beams
    box(mm, fr, 0, L, -hc, hc, zd - SLAB, zd, "BridgeSide", top_slot="BridgeDeck")
    for sgn in (1, -1):
        t0, t1 = sorted((sgn * hc, sgn * edge))
        box(mm, fr, 0, L, t0, t1, zd - SLAB, zd + 0.25, "BridgeSide", top_slot="ConcretePale")
        te0, te1 = sorted((sgn * (hw - 0.1), sgn * edge))
        box(mm, fr, 0, L, te0, te1, zd - SLAB - 0.6, zd - SLAB, "BridgeSide")  # EST edge beam
    # T-beams
    for t in (-2.6, 0.0, 2.6):
        box(mm, fr, s_start, s_start + total, t - BEAM_WIDTH / 2, t + BEAM_WIDTH / 2, zd - SLAB - BEAM_DEPTH, zd - SLAB, "BridgeSide")
    # supports: abutments at both ends, piers between spans
    supports = [s_start] + list(s_start + np.cumsum(SPANS_M))
    z_cap_top = zd - SLAB - BEAM_DEPTH
    for k, s in enumerate(supports):
        bed = float(min(ter.z(*fr.world(s, t, 0)[:2]) for t in (-4, 0, 4)))
        if k in (0, len(supports) - 1):
            ds = -2.0 if k == 0 else 2.0
            a, b = sorted((s, s + ds))
            box(mm, fr, a, b, -edge, edge, bed - 1.5, zd - SLAB, "BridgeSide")  # abutment wall
        else:
            box(mm, fr, s - 0.9, s + 0.9, -edge + 0.2, edge - 0.2, z_cap_top - CAP_DEPTH, z_cap_top, "BridgeSide")  # cap
            box(mm, fr, s - 0.8, s + 0.8, -2.0, 2.0, bed - 1.0, z_cap_top - CAP_DEPTH, "BridgeSide")  # shaft

    # outer balustrade: plinth, posts with rectangular openings, top rail (pale concrete)
    for sgn in (1, -1):
        t0, t1 = sorted((sgn * hw, sgn * edge))
        box(mm, fr, 0, L, t0, t1, zd + 0.25, zd + 0.45, "ConcretePale")
        s = 0.0
        while s < L - 0.2:
            box(mm, fr, s, s + 0.2, t0, t1, zd + 0.45, zd + 1.15, "ConcretePale")
            s += 0.6
        box(mm, fr, 0, L, t0 - 0.03, t1 + 0.03, zd + 1.15, zd + 1.30, "ConcretePale")
        # inner rail on the footway kerb (dark metal): posts every 2 m, two bars
        ti = sgn * (hc + 0.10)
        s = 0.5
        while s < L - 0.5:
            box(mm, fr, s - 0.04, s + 0.04, ti - 0.04, ti + 0.04, zd + 0.25, zd + 1.10, "MetalDark")
            s += 2.0
        for zb in (zd + 0.65, zd + 1.05):
            box(mm, fr, 0.5, L - 0.5, ti - 0.03, ti + 0.03, zb - 0.03, zb + 0.03, "MetalDark")

    # solar-style single-arm lamps, alternating sides
    s, side = 6.0, 1
    while s < L - 6.0:
        tp = side * (hw - 0.25)
        zb = zd + 0.25
        box(mm, fr, s - 0.07, s + 0.07, tp - 0.07, tp + 0.07, zb, zb + 8.0, "MetalGrey")  # pole
        a0, a1 = sorted((tp, tp - side * 1.6))
        box(mm, fr, s - 0.04, s + 0.04, a0, a1, zb + 7.7, zb + 7.8, "MetalGrey")  # arm over the road
        h0, h1 = sorted((tp - side * 1.6, tp - side * 1.25))
        box(mm, fr, s - 0.12, s + 0.12, h0, h1, zb + 7.55, zb + 7.7, "MetalGrey")  # luminaire
        box(mm, fr, s - 0.45, s + 0.45, tp - 0.3, tp + 0.3, zb + 8.05, zb + 8.1, "SolarPanel")  # panel (flat, EST)
        s += LAMP_SPACING
        side = -side

    # downstream weir: 3 m wide concrete sill along the data polygon's long axis, crest ~0.8 m above the bed (EST)
    water = json.load(open(os.path.join(mm.DATA, "water.geojson"), encoding="utf-8"))["features"]
    weir = next((f["properties"] for f in water if f["properties"].get("kind") == "weir"), None)
    if weir:
        ring = np.asarray(weir["geometry_local_m"]["coordinates"][0], float)[:, :2]
        edges = [(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
        a, b = max(edges, key=lambda e: np.linalg.norm(e[1] - e[0]))
        c = ring[:-1].mean(axis=0)
        wf = Frame(a + (c - (a + b) / 2), b + (c - (a + b) / 2))
        step = 5.0
        s = 0.0
        while s < wf.length:
            s1 = min(s + step, wf.length)
            bed = float(min(ter.z(*wf.world(x, t, 0)[:2]) for x in (s, s1) for t in (-1.5, 1.5)))
            box(mm, wf, s, s1, -1.5, 1.5, bed - 0.5, bed + 0.8, "BridgeSide")
            s = s1
    print(f"bridge: {PART_ID} length {L:.1f} m, spans {total:.2f} m on {len(supports) - 2} piers; deck z {zd:.2f}; weir {'yes' if weir else 'no'}")


# Danav River Bridge (OSM 1457963589_0 "Danabkhola bridge", secondary road south of the highway; landmark
# majuwa_bridge). Playtest 2026-10-14 (Street View bridge sign + photos): "DANAV RIVER BRIDGE", 112.20 m, 3 spans; flat
# RCC deck like the Tinau kit, but the footways sit directly beside the carriageway behind only a low black-and-white
# striped kerb (no barrier), and the outer edge has black-white striped concrete posts with 3 horizontal steel pipes.
DANAV_PART_ID = "1457963589_0"
DANAV_SPANS_M = [112.20 / 3] * 3  # sign: 112.20 m, 3 spans; equal spans EST
DANAV_FOOTWAY = 1.2    # EST
DANAV_KERB_H = 0.18    # EST low kerb
DANAV_POST_SPACING = 2.0  # EST
DANAV_SEGMENT = 5.0    # deck drawn in 5 m steps following the mapped end levels


DANAV_BOLLARDS = (("346402214_0", 20.0), ("346402212_0", 30.0))  # approach parts, m from the deck (EST)


def _bollards(mm, part, length, bridge_frame=None, bridge_half_width=None):
    """Black-white striped bollards along both edges of an approach, from its deck end over `length` m."""
    cl = np.asarray(part["centreline_local_m"], float)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
    hc = float(part.get("kerb_to_kerb_section_width_m") or 7.) / 2
    count = 0
    for x in np.arange(1.0, min(length, s[-1]), 2.5):
        i = min(np.searchsorted(s, x), len(cl) - 1)
        a, b = cl[max(i - 1, 0), :2], cl[i, :2]
        if np.linalg.norm(b - a) < 1e-6:
            continue
        p = np.r_[np.interp(x, s, cl[:, 0]), np.interp(x, s, cl[:, 1])]
        fr = Frame(p, p + (b - a) / np.linalg.norm(b - a))
        z = float(np.interp(x, s, cl[:, 2])) + 0.06
        for sgn in (1, -1):
            t0, t1 = sorted((sgn * (hc + 0.3), sgn * (hc + 0.45)))
            # Estimated approach markers must not intrude into the bridge carriageway.
            if bridge_frame is not None and bridge_half_width is not None:
                corners = np.array([fr.world(sx, tx, z)[:2] for sx in (-0.075, 0.075) for tx in (t0, t1)])
                relative = corners - bridge_frame.p0
                stations, offsets = relative @ bridge_frame.u, relative @ bridge_frame.v
                if np.all(stations >= 0.) and np.all(stations <= bridge_frame.length) and np.all(np.abs(offsets) <= bridge_half_width):
                    continue
            for j, (h0, h1) in enumerate(((0., .2), (.2, .4), (.4, .6), (.6, .8))):
                box(mm, fr, -0.075, 0.075, t0, t1, z - 0.3 + (h0 if j else 0.), z + h1,
                    "BandWhite" if j % 2 == 0 else "MetalDark")
            count += 1
    return count


def build_danav_bridge(mm, ter):
    import road_profile  # deck and approach levels from the raised-highway override (level_overrides.json)
    roads = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    road_profile.apply_level_overrides(roads)
    part = next((f["properties"] for f in roads if f["properties"]["part_id"] == DANAV_PART_ID), None)
    if part is None:
        return 0
    cl = np.asarray(part["centreline_local_m"], float)
    fr = Frame(cl[0, :2], cl[-1, :2])
    L = fr.length
    z0, z1 = float(cl[0, 2]) + 0.06, float(cl[-1, 2]) + 0.06  # flush with the approach roads (roads_v2 lift)
    zd = lambda s: z0 + (z1 - z0) * np.clip(s / L, 0., 1.)
    total = sum(DANAV_SPANS_M)
    s_start = (L - total) / 2.0  # the OSM bridge way is longer (135.5 m): approach slabs at both ends
    hc = float(part.get("kerb_to_kerb_section_width_m") or part.get("carriageway_width_m") or 7.) / 2
    hw = hc + DANAV_FOOTWAY
    edge = hw + 0.25
    s = 0.0
    while s < L - 1e-6:
        s1 = min(s + DANAV_SEGMENT, L)
        z = float(zd((s + s1) / 2))
        box(mm, fr, s, s1, -hc, hc, z - SLAB, z, "BridgeSide", top_slot="BridgeDeck")
        for sgn in (1, -1):
            a, b = sorted((sgn * hc, sgn * edge))
            box(mm, fr, s, s1, a, b, z - SLAB, z + DANAV_KERB_H, "BridgeSide", top_slot="ConcretePale")  # footway
            te0, te1 = sorted((sgn * (hw - 0.1), sgn * edge))
            box(mm, fr, s, s1, te0, te1, z - SLAB - 0.6, z - SLAB, "BridgeSide")  # EST edge beam
        s = s1
    # low black-and-white striped kerb at the carriageway edge (1 m stripes), no rail between road and footway
    k, s = 0, 0.0
    while s < L - 1e-6:
        s1 = min(s + 1.0, L)
        z = float(zd((s + s1) / 2))
        for sgn in (1, -1):
            a, b = sorted((sgn * hc, sgn * (hc + 0.2)))
            box(mm, fr, s, s1, a, b, z - 0.05, z + DANAV_KERB_H + 0.01, "BandWhite" if k % 2 == 0 else "MetalDark")
        s, k = s1, k + 1
    # beams, abutments, piers (equal spans, EST sections as the Tinau kit)
    zb = min(z0, z1)
    for t in (-2.3, 0.0, 2.3):
        box(mm, fr, s_start, s_start + total, t - BEAM_WIDTH / 2, t + BEAM_WIDTH / 2, zb - SLAB - 1.2, zb - SLAB, "BridgeSide")
    supports = [s_start] + list(s_start + np.cumsum(DANAV_SPANS_M))
    for k, s in enumerate(supports):
        bed = float(min(ter.z(*fr.world(s, t, 0)[:2]) for t in (-3, 0, 3)))
        top = float(zd(s)) - SLAB - 1.2
        if k in (0, len(supports) - 1):
            ds = -2.0 if k == 0 else 2.0
            a, b = sorted((s, s + ds))
            box(mm, fr, a, b, -edge, edge, bed - 1.5, float(zd(s)) - SLAB, "BridgeSide")  # abutment wall
        elif top - 0.8 > bed - 1.0:
            box(mm, fr, s - 0.8, s + 0.8, -edge + 0.3, edge - 0.3, top - 0.8, top, "BridgeSide")  # cap
            box(mm, fr, s - 0.6, s + 0.6, -2.0, 2.0, bed - 1.0, top - 0.8, "BridgeSide")  # pier wall
    # outer rail: black-white striped concrete posts + 3 horizontal steel pipes
    for sgn in (1, -1):
        t0, t1 = sorted((sgn * (edge - 0.22), sgn * (edge - 0.02)))
        s = 0.3
        while s < L - 0.3:
            z = float(zd(s)) + DANAV_KERB_H
            for j, (h0, h1) in enumerate(((0., .25), (.25, .5), (.5, .75), (.75, 1.0))):
                box(mm, fr, s - 0.1, s + 0.1, t0, t1, z + h0, z + h1, "BandWhite" if j % 2 == 0 else "MetalDark")
            s += DANAV_POST_SPACING
        tm = (t0 + t1) / 2
        s = 0.0
        while s < L - 1e-6:
            s1 = min(s + DANAV_SEGMENT, L)
            z = float(zd((s + s1) / 2)) + DANAV_KERB_H
            for hp in (0.3, 0.6, 0.9):
                box(mm, fr, s, s1, tm - 0.03, tm + 0.03, z + hp - 0.03, z + hp + 0.03, "MetalGrey")
            s = s1
    by = {f["properties"]["part_id"]: f["properties"] for f in roads}
    nb = 0
    for pid, length in DANAV_BOLLARDS:
        q = by.get(pid)
        if q is not None:
            cq = np.asarray(q["centreline_local_m"], float)
            if np.linalg.norm(cq[-1, :2] - cl[0, :2]) < 1. or np.linalg.norm(cq[-1, :2] - cl[-1, :2]) < 1.:
                q = dict(q, centreline_local_m=cq[::-1].tolist())  # run from the deck end outward
            nb += _bollards(mm, q, length, bridge_frame=fr, bridge_half_width=hc)
    print(f"bridge: {DANAV_PART_ID} Danav River Bridge kit ({nb} approach bollards), OSM length {L:.1f} m, deck spans {total:.2f} m "
          f"(3 x {DANAV_SPANS_M[0]:.2f} m EST), deck z {z0:.2f}..{z1:.2f}")
    return 1
