"""Hand-maintained medians between two mapped one-way carriageways, for make_meshes.

roads.geojson only carries median_width_m / median_representation ('adjacent/shared between mapped carriageways'):
roads_v2 draws the two carriageways as asphalt and no median. Two sources of medians:

1. Listed (Data/medians.json): an entry names the two carriageway part ids and a from/to point; the strip runs
   along their midline (nearest-point pairs), minus observed openings ("gaps"), in the entry's look (Traffic Chowk:
   red-base planted median). Survey: those carry a metal mesh fence, so a fence is added (entry "fence": false
   turns it off).
2. Auto (Data/median_rules.json, playtest 2026-10-15 Street View at Rajmarg Chauraha): every pair of one-way
   trunk/primary/secondary carriageways (parts chained end-to-end) that run parallel and opposite within
   pair_max_centre_dist_m gets a narrow median centred in the gap between the inner carriageway edges
   (carriageway_width_m), width = min(width_max_m, gap): raised kerb faces painted alternating black/yellow,
   grass top, low green fences (posts + rails) along both kerb edges ("|___|", playtest 2026-10-15). Skipped within junction_clear_m of any other
   road crossing the space between the two carriageways, within listed_clear_m of a listed median span, at
   manual_gaps, and where the gap is too small or too wide (pair splitting).

Plants (playtest 2026-10-15: "We need to later have plants as well in those divider"; built 2026-10-16): seeded shrubs
and small ornamental plants along the median centre between the two fences, every 3-6 m with random gaps, kept
end_clear_m back from every run end (median ends and observed gaps), 0.6-1.4 m tall, sized to the island width.
Instanced, not unique geometry: Data/median_plants.ginst (GINS v1) + Data/median_plants.json (mesh order = asset names
in Data/assets_norm, CC0 Quaternius Stylized Nature MegaKit: Bush_Common, Plant_1_Big, Fern_1 via the Godot flora
prep); ue_build_world.place_median_plants spawns them. Rules "plants": {"enabled": false} (or a listed entry
"plants": false) turns them off.
Remove an entry / set rules "auto": false to revert.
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
import zlib

import numpy as np
import shapely
from shapely.geometry import LineString, Point

from make_bridge import Frame, box

OUT = gp("Data")
PATH = os.path.join(OUT, "medians.json")
RULES = os.path.join(OUT, "median_rules.json")
STEP_M = 3.0
SINK_M = 0.2           # kerb faces start this far below the road surface (no light leak on slopes)
ROAD_LIFT_M = 0.06     # roads_v2 surface lift over the smoothed centreline z
NON_JUNCTION = {"footway", "path", "steps", "cycleway", "pedestrian", "bridleway", "corridor"}
LAST_REPORT = {}
PLANTS_OUT = os.environ.get("GALLI_MEDIAN_PLANTS_OUT") or OUT  # scratch dir while a UE build reads Data
# Instanced plant meshes (Data/assets_norm/<name>.glb; native height m, crown radius / height from the GLB bounds).
PLANT_SPECIES = [
    {"name": "MedianBush", "native_h_m": 1.5, "r_per_h": .67, "h_m": [.6, 1.2], "weight": .5},   # Bush_Common
    {"name": "MedianPlant", "native_h_m": 1.6, "r_per_h": .44, "h_m": [.7, 1.4], "weight": .35},  # Plant_1_Big
    {"name": "MedianFern", "native_h_m": .8, "r_per_h": 1.71, "h_m": [.6, .8], "weight": .15},    # Fern_1
]
PLANT_DEFAULTS = {"enabled": True, "spacing_m": [3., 6.], "gap_chance": .15, "end_clear_m": 2.5, "overhang_m": .15,
                  "seed": 16, "cull_cm": 25000.}


def midline(left, right, step=1.0):
    """Midpoints (east, north) of nearest-point pairs, sampled along the left carriageway."""
    ll, rl = LineString(left[:, :2]), LineString(right[:, :2])
    out = []
    for s in np.arange(0., ll.length, step):
        p = ll.interpolate(s)
        q = rl.interpolate(rl.project(p))
        out.append(((p.x + q.x) / 2, (p.y + q.y) / 2))
    return np.asarray(out)


def segments(entry, left, right):
    """[(start, end) arrays of midline points] for one median entry, gaps removed."""
    mid = midline(left, right)
    ml = LineString(mid)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
    s0, s1 = sorted(ml.project(Point(*entry[k])) for k in ("from_en", "to_en"))
    keep = (s >= s0) & (s <= s1)
    for gap in entry.get("gaps", []):
        g0, g1 = sorted(ml.project(Point(*gap[k])) for k in ("from_en", "to_en"))
        keep &= ~((s > g0) & (s < g1))
    return [mid[r] for r in _runs(keep) if len(r) > 1]


def listed_span(entry, left, right):
    """Midline of a listed entry from from_en to to_en (gaps included): the auto medians keep clear of it."""
    mid = midline(left, right)
    ml = LineString(mid)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
    s0, s1 = sorted(ml.project(Point(*entry[k])) for k in ("from_en", "to_en"))
    pts = mid[(s >= s0) & (s <= s1)]
    return LineString(pts) if len(pts) > 1 else Point(*mid[0])


def _runs(keep):
    runs, cur = [], []
    for i, k in enumerate(keep):
        if k:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return runs


def _arc(xy):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def _resample(xy, step):
    s = _arc(xy)
    cuts = np.unique(np.r_[np.arange(0., s[-1], step), s[-1]])
    return cuts, np.c_[np.interp(cuts, s, xy[:, 0]), np.interp(cuts, s, xy[:, 1])]


def _normals(xy):
    t = np.gradient(xy, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return t, np.c_[-t[:, 1], t[:, 0]]


def _quad(mm, pts, nrm, uvs, slot):
    e, n = pts[0][0], pts[0][1]
    mm.tiles[mm.tile_of(e, n)].quad(*[tuple(float(c) for c in p) for p in pts],
                                    tuple(float(c) for c in nrm), uvs, slot)


def emit_strip(mm, xy, w, z, h, side_slots, top_slot, period, s_off=0.):
    """Continuous raised strip along xy (N,2) with per-point width w and road z; side faces cycle side_slots
    every `period` m of arc length (one quad per period). Returns length."""
    s = _arc(xy)
    t, nv = _normals(xy)
    L = xy + nv * (w[:, None] / 2)
    R = xy - nv * (w[:, None] / 2)
    zt, zb = z + h, z - SINK_M
    for i in range(len(xy) - 1):
        j = i + 1
        sm = s_off + (s[i] + s[j]) / 2
        slot = side_slots[int(sm // period) % len(side_slots)]
        d = xy[j] - xy[i]
        dl = np.linalg.norm(d)
        if dl < 1e-4:
            continue
        u = d / dl
        nseg = np.array([-u[1], u[0]])
        u0, u1 = s[i] / 4, s[j] / 4
        # top (grass), counter-clockwise from above
        _quad(mm, [(*R[i], zt[i]), (*R[j], zt[j]), (*L[j], zt[j]), (*L[i], zt[i])], (0, 0, 1),
              [(u0, -w[i] / 8), (u1, -w[j] / 8), (u1, w[j] / 8), (u0, w[i] / 8)], top_slot)
        # left (+n) face
        _quad(mm, [(*L[j], zb[j]), (*L[i], zb[i]), (*L[i], zt[i]), (*L[j], zt[j])], (nseg[0], nseg[1], 0),
              [(u1, 0), (u0, 0), (u0, (h + SINK_M) / 4), (u1, (h + SINK_M) / 4)], slot)
        # right (-n) face
        _quad(mm, [(*R[i], zb[i]), (*R[j], zb[j]), (*R[j], zt[j]), (*R[i], zt[i])], (-nseg[0], -nseg[1], 0),
              [(u0, 0), (u1, 0), (u1, (h + SINK_M) / 4), (u0, (h + SINK_M) / 4)], slot)
    # end caps
    t0, t1 = t[0], t[-1]
    _quad(mm, [(*L[0], zb[0]), (*R[0], zb[0]), (*R[0], zt[0]), (*L[0], zt[0])], (-t0[0], -t0[1], 0),
          [(0, 0), (w[0] / 4, 0), (w[0] / 4, .1), (0, .1)], side_slots[0])
    _quad(mm, [(*R[-1], zb[-1]), (*L[-1], zb[-1]), (*L[-1], zt[-1]), (*R[-1], zt[-1])], (t1[0], t1[1], 0),
          [(0, 0), (w[-1] / 4, 0), (w[-1] / 4, .1), (0, .1)], side_slots[-1])
    return float(s[-1])


def beam(mm, a, b, size, slot):
    """Square-section beam between 3D points a and b (sloped rail); four long faces, no end caps."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    hl = np.linalg.norm(d[:2])
    if hl < 1e-3:
        return
    u = np.array([d[0] / hl, d[1] / hl, 0.])
    v = np.array([-u[1], u[0], 0.]) * size / 2
    up = np.array([0., 0., size / 2])
    ln = float(np.linalg.norm(d)) / 4
    for off, nrm in ((up, (0, 0, 1)), (-up, (0, 0, -1)), (v, (v[0], v[1], 0)), (-v, (-v[0], -v[1], 0))):
        nn = np.asarray(nrm, float)
        nn = nn / np.linalg.norm(nn)
        side = np.cross(nn, u)  # second in-face axis so the quad is counter-clockwise seen from nn
        side = side / max(np.linalg.norm(side), 1e-9) * size / 2
        c0, c1 = a + off, b + off
        pts = [c0 - side, c1 - side, c1 + side, c0 + side]
        # orient: (p1-p0) x (p3-p0) must point along nn
        if np.dot(np.cross(pts[1] - pts[0], pts[3] - pts[0]), nn) < 0:
            pts = [pts[0], pts[3], pts[2], pts[1]]
        _quad(mm, pts, nn, [(0, 0), (ln, 0), (ln, .05), (0, .05)], slot)


def emit_fence(mm, xy, ztop, fence, widths=None):
    """Fences along BOTH edges of the island (playtest 2026-10-15: "|___|", not one fence on the centre line), inset
    edge_inset_m from each kerb edge. widths: island width per vertex (scalar or array); None = legacy centre fence."""
    if widths is None:
        return _fence_line(mm, xy, ztop, fence)
    xy = np.asarray(xy, float)
    w = np.broadcast_to(np.asarray(widths, float), (len(xy),))
    _, nrm = _normals(xy)
    off = np.maximum(w / 2 - float(fence.get("edge_inset_m", .1)), .05)[:, None]
    return _fence_line(mm, xy + nrm * off, ztop, fence) + _fence_line(mm, xy - nrm * off, ztop, fence)


def _fence_line(mm, xy, ztop, fence):
    """Low fence along a polyline: posts every post_spacing_m, rails between posts. Returns post count."""
    s = _arc(xy)
    if s[-1] < 1.0:
        return 0
    sp, ps, H = float(fence["post_spacing_m"]), float(fence["post_size_m"]), float(fence["height_m"])
    slot = fence.get("slot", "GateGreen")
    first = 0.3
    n = max(1, int(round((s[-1] - 2 * first) / sp)))
    stations = np.linspace(first, s[-1] - first, n + 1)
    P = np.c_[np.interp(stations, s, xy[:, 0]), np.interp(stations, s, xy[:, 1])]
    Z = np.interp(stations, s, ztop)
    t, _ = _normals(np.r_[[xy[0]], P, [xy[-1]]] if len(P) > 1 else xy)
    t = t[1:-1] if len(P) > 1 else np.repeat(t[:1], len(P), 0)
    for p, z, tt in zip(P, Z, t):
        fr = Frame(p - tt * ps / 2, p + tt * ps / 2)
        box(mm, fr, 0, fr.length, -ps / 2, ps / 2, z - 0.05, z + H, slot)
    rs = float(fence["rail_size_m"])
    for rh in fence["rail_heights_m"]:
        for i in range(len(P) - 1):
            beam(mm, (*P[i], Z[i] + rh), (*P[i + 1], Z[i + 1] + rh), rs, slot)
    return len(P)


# ---------------------------------------------------------------- auto detection


class Chain:
    """One-way parts joined end-to-end in driving direction."""

    def __init__(self, parts):
        self.parts = parts
        pts = []
        for p in parts:
            cl = np.asarray(p["centreline_local_m"], float)
            pts.append(cl if not pts else cl[1:])
        self.cl = np.vstack(pts)
        self.s = _arc(self.cl[:, :2])
        self.line = LineString(self.cl[:, :2])
        self.ends = np.cumsum([LineString(np.asarray(p["centreline_local_m"])[:, :2]).length for p in parts])
        self.ids = [p["part_id"] for p in parts]

    def part_at(self, d):
        return self.parts[min(int(np.searchsorted(self.ends, d)), len(self.parts) - 1)]

    def z_at(self, d):
        return float(np.interp(d, self.s, self.cl[:, 2]))

    def tangent(self, d):
        a = self.line.interpolate(max(d - 1.0, 0.))
        b = self.line.interpolate(min(d + 1.0, self.line.length))
        v = np.array([b.x - a.x, b.y - a.y])
        return v / max(np.linalg.norm(v), 1e-9)


def build_chains(features, rules):
    cand = []
    for f in features:
        p = f["properties"]
        if p.get("class") not in rules["classes"] or str(p.get("oneway")) != "yes":
            continue
        if p.get("bridge") or float(p.get("layer") or 0) != 0:
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        if len(cl) < 2 or LineString(cl[:, :2]).length < 1.0:
            continue
        cand.append(p)

    def tan(cl, at_end):
        a, b = (cl[-2, :2], cl[-1, :2]) if at_end else (cl[0, :2], cl[1, :2])
        v = b - a
        return v / max(np.linalg.norm(v), 1e-9)

    cls = [np.asarray(p["centreline_local_m"], float) for p in cand]
    succ, pred = {}, {}
    order = []
    for i, ci in enumerate(cls):
        for j, cj in enumerate(cls):
            if i == j or np.linalg.norm(ci[-1, :2] - cj[0, :2]) > 1.0:
                continue
            dot = float(np.dot(tan(ci, True), tan(cj, False)))
            if dot > np.cos(np.radians(35)):
                order.append((-dot, i, j))
    for _, i, j in sorted(order):
        if i not in succ and j not in pred:
            succ[i], pred[j] = j, i
    chains, seen = [], set()
    starts = [i for i in range(len(cand)) if i not in pred] + list(range(len(cand)))
    for i in starts:
        if i in seen:
            continue
        seq = []
        k = i
        while k is not None and k not in seen:
            seen.add(k)
            seq.append(cand[k])
            k = succ.get(k)
        chains.append(Chain(seq))
    return chains


def detect(features, rules, ter, listed_geoms):
    """[(id, info dict)] of auto median runs."""
    chains = build_chains(features, rules)
    maxd, step = float(rules["pair_max_centre_dist_m"]), float(rules["sample_m"])
    wmax, wmin, fmax = float(rules["width_max_m"]), float(rules["width_min_m"]), float(rules["max_free_gap_m"])
    others = []
    for f in features:
        p = f["properties"]
        if p.get("class") in NON_JUNCTION or p.get("bridge") or float(p.get("layer") or 0) != 0:
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        if len(cl) >= 2:
            others.append((p["part_id"], LineString(cl[:, :2])))
    listed = shapely.union_all([g.buffer(float(rules["listed_clear_m"])) for g in listed_geoms]) \
        if listed_geoms else None
    manual = [Point(*g["at_en"]).buffer(float(g.get("radius_m", rules["junction_clear_m"])))
              for g in rules.get("manual_gaps", [])]
    out = []
    for ia, A in enumerate(chains):
        for B in chains[ia + 1:]:
            if A.line.distance(B.line) > maxd:
                continue
            # sample the longer chain against the shorter one's line
            P, Q = (A, B) if A.line.length >= B.line.length else (B, A)
            ds = np.arange(0., P.line.length, step)
            rec = []
            for d in ds:
                p = P.line.interpolate(d)
                dq = Q.line.project(p)
                if dq < 0.5 or dq > Q.line.length - 0.5:
                    rec.append(None)
                    continue
                q = Q.line.interpolate(dq)
                pv, qv = np.array([p.x, p.y]), np.array([q.x, q.y])
                dist = float(np.linalg.norm(qv - pv))
                tp, tq = P.tangent(d), Q.tangent(dq)
                if dist > maxd or dist < 1.0 or float(np.dot(tp, tq)) > float(rules["opposite_dot_max"]):
                    rec.append(None)
                    continue
                pp, qp = P.part_at(d), Q.part_at(dq)
                cwp, cwq = float(pp.get("carriageway_width_m") or 7.), float(qp.get("carriageway_width_m") or 7.)
                gap = dist - cwp / 2 - cwq / 2
                if gap < wmin or gap > fmax:
                    rec.append(None)
                    continue
                un = (qv - pv) / dist
                c = pv + un * (cwp / 2 + gap / 2)
                rec.append(dict(c=c, p=pv, q=qv, d=d, dq=dq, dist=dist, gap=gap, w=min(wmax, gap),
                                pp=pp, qp=qp, cwp=cwp, cwq=cwq, tp=tp,
                                left=float(tp[0] * un[1] - tp[1] * un[0]) > 0))
            keep = np.array([r is not None for r in rec])
            for run in _runs(keep):
                R = [rec[i] for i in run]
                if len(R) * step < float(rules["pair_min_overlap_m"]):
                    continue
                C = np.array([r["c"] for r in R])
                sc = _arc(C)
                ok = np.ones(len(R), bool)
                # run ends are carriageway ends / junctions / the pair splitting: keep junction_clear_m back
                ok &= (sc >= float(rules["junction_clear_m"])) & (sc <= sc[-1] - float(rules["junction_clear_m"]))
                # junctions: other roads entering the space between the two carriageway centrelines
                ribbon = shapely.Polygon(np.r_[[r["p"] for r in R], [r["q"] for r in R][::-1]]).buffer(0)
                ribbon = ribbon.buffer(-0.5)
                ml = LineString(C)
                hits = []
                if not ribbon.is_empty:
                    for pid, ln in others:
                        if pid in A.ids or pid in B.ids:
                            continue
                        if not ln.intersects(ribbon):
                            continue
                        inter = ln.intersection(ribbon)
                        for g in getattr(inter, "geoms", [inter]):
                            for xy in np.asarray(g.coords if hasattr(g, "coords") else g.exterior.coords):
                                hits.append((ml.project(Point(*xy[:2])), pid))
                jc = float(rules["junction_clear_m"])
                for sh, _ in hits:
                    ok &= ~(np.abs(sc - sh) < jc)
                for i, r in enumerate(R):
                    pt = Point(*r["c"])
                    if listed is not None and listed.contains(pt):
                        ok[i] = False
                    if any(m.contains(pt) for m in manual):
                        ok[i] = False
                for sub in _runs(ok):
                    if sc[sub[-1]] - sc[sub[0]] < float(rules["min_run_m"]):
                        continue
                    S = [R[i] for i in sub]
                    rid = f"auto_{S[0]['pp']['part_id']}__{S[0]['qp']['part_id']}_{int(round(S[0]['d']))}"
                    out.append((rid, dict(samples=S, P=P, Q=Q,
                                          junctions=sorted({pid for _, pid in hits}))))
    return out


def _auto_zfun(P, Q, ter):
    def z(r):
        zz = (P.z_at(r["d"]) + Q.z_at(r["dq"])) / 2
        return max(zz, float(ter.z(*r["c"]))) + ROAD_LIFT_M
    return z


def check_run(S, h):
    """Min clearance (m) of the median edge to either carriageway edge (carriageway_width_m) and to the drawn
    asphalt edge (kerb_to_kerb_section_width_m); inner-footpath overlap samples on the P carriageway."""
    cw_clear, k2k_clear, foot = [], [], {}
    for r in S:
        off_p = r["cwp"] / 2 + r["gap"] / 2          # median centre from the P centreline
        off_q = r["dist"] - off_p
        cw_clear.append(min(off_p - r["w"] / 2 - r["cwp"] / 2, off_q - r["w"] / 2 - r["cwq"] / 2))
        for part, off in ((r["pp"], off_p), (r["qp"], off_q)):
            k2k = float(part.get("kerb_to_kerb_section_width_m") or part.get("carriageway_width_m") or 7.)
            k2k_clear.append(off - r["w"] / 2 - k2k / 2)
        part, side = r["pp"], 0 if r["left"] else 1
        k2k = float(part.get("kerb_to_kerb_section_width_m") or part.get("carriageway_width_m") or 7.)
        fw = part.get("footpath_widths_m") or [0, 0]
        w = float(fw[side] or 0) if side < len(fw) else 0.
        if w > 0 and k2k / 2 < off_p + r["w"] / 2 and k2k / 2 + w > off_p - r["w"] / 2:
            foot[part["part_id"]] = foot.get(part["part_id"], 0) + 1
    return min(cw_clear), min(k2k_clear), foot


def _inner_footpath_q(S, Q):
    """Inner-footpath overlap samples on the Q carriageway (inner side = towards P)."""
    foot = {}
    for r in S:
        tq = Q.tangent(r["dq"])
        v = r["p"] - r["q"]
        side = 0 if float(tq[0] * v[1] - tq[1] * v[0]) > 0 else 1
        part = r["qp"]
        off = r["dist"] - (r["cwp"] / 2 + r["gap"] / 2)
        k2k = float(part.get("kerb_to_kerb_section_width_m") or part.get("carriageway_width_m") or 7.)
        fw = part.get("footpath_widths_m") or [0, 0]
        w = float(fw[side] or 0) if side < len(fw) else 0.
        if w > 0 and k2k / 2 < off + r["w"] / 2 and k2k / 2 + w > off - r["w"] / 2:
            foot[part["part_id"]] = foot.get(part["part_id"], 0) + 1
    return foot


# ---------------------------------------------------------------- plants


def scatter_plants(run_id, xy, widths, ztop, cfg, fence_inset):
    """Seeded plant stations along one median run (midline xy (N,2), island width and top z per vertex) ->
    [(east, north, z, yaw_deg, scale, mesh index)]. Stations every spacing_m (random in range) from end_clear_m to
    length - end_clear_m, a gap_chance of each station left empty; species/height chosen so the crown (radius
    r_per_h x height) fits between the fences (+ overhang_m)."""
    xy = np.asarray(xy, float)
    s = _arc(xy)
    if len(xy) < 2 or s[-1] < 2 * float(cfg["end_clear_m"]) + .5:
        return []
    rng = np.random.default_rng([int(cfg["seed"]), zlib.crc32(run_id.encode("utf-8"))])
    w = np.broadcast_to(np.asarray(widths, float), (len(xy),))
    zt = np.broadcast_to(np.asarray(ztop, float), (len(xy),))
    _, nrm = _normals(xy)
    lo_sp, hi_sp = (float(v) for v in cfg["spacing_m"])
    end = float(cfg["end_clear_m"])
    out = []
    st = end + rng.uniform(0., lo_sp)
    while st <= s[-1] - end:
        here = st
        st += rng.uniform(lo_sp, hi_sp)
        if rng.random() < float(cfg["gap_chance"]):
            continue
        wi = float(np.interp(here, s, w))
        room = max(wi / 2 - fence_inset - .04, .05) + float(cfg["overhang_m"])  # crown radius allowed
        fits = []
        for i, sp in enumerate(PLANT_SPECIES):
            h_lo, h_hi = max(sp["h_m"][0], .6), min(sp["h_m"][1], 1.4, room / sp["r_per_h"])
            if h_hi >= h_lo:
                fits.append((i, h_lo, h_hi, sp["weight"]))
        if not fits:
            continue
        pw = np.array([f[3] for f in fits])
        i, h_lo, h_hi, _ = fits[int(rng.choice(len(fits), p=pw / pw.sum()))]
        h = rng.uniform(h_lo, h_hi)
        sp = PLANT_SPECIES[i]
        lat = rng.uniform(-1., 1.) * min(.1, max(room - h * sp["r_per_h"], 0.))
        k = int(np.clip(np.searchsorted(s, here), 1, len(s) - 1))
        n = nrm[k]
        e, nn = float(np.interp(here, s, xy[:, 0])) + n[0] * lat, float(np.interp(here, s, xy[:, 1])) + n[1] * lat
        out.append((e, nn, float(np.interp(here, s, zt)) - .03, float(rng.uniform(0., 360.)),
                    h / sp["native_h_m"], i))
    return out


def write_plants(recs, cfg, out_dir=None):
    """Data/median_plants.ginst (GINS v1: x_cm = north, y_cm = east, z_cm, yaw_deg, scale, mesh index) and
    Data/median_plants.json (mesh order, count, cull distance) for ue_build_world.place_median_plants."""
    out_dir = out_dir or PLANTS_OUT
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "median_plants.ginst")
    arr = np.asarray([(n * 100., e * 100., z * 100., yaw, sc, float(m)) for e, n, z, yaw, sc, m in recs],
                     dtype="<f4").reshape(-1, 6)
    with open(path + ".tmp", "wb") as fh:
        fh.write(b"GINS")
        fh.write(struct.pack("<II", 1, len(arr)))
        fh.write(arr.tobytes())
    os.replace(path + ".tmp", path)
    counts = {sp["name"]: int((arr[:, 5] == i).sum()) for i, sp in enumerate(PLANT_SPECIES)}
    meta = {"ginst": path, "meshes": [sp["name"] for sp in PLANT_SPECIES], "count": int(len(arr)),
            "per_mesh": counts, "cull_cm": float(cfg["cull_cm"]),
            "source": "Tools/make_medians.py (build_medians), Data/median_rules.json 'plants'"}
    json.dump(meta, open(os.path.join(out_dir, "median_plants.json"), "w", encoding="utf-8"), indent=1)
    print(f"median plants: {len(arr)} -> {path} {counts}", flush=True)
    return meta


# ---------------------------------------------------------------- entry point


def build_medians(mm, ter, features=None, path=PATH, rules_path=RULES):
    """Emit listed (Data/medians.json) and auto (Data/median_rules.json) medians into mm.tiles."""
    LAST_REPORT.clear()
    if features is None:
        import road_profile
        features = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(features)
    rules = json.load(open(rules_path, encoding="utf-8")) if os.path.exists(rules_path) else {"auto": False}
    fence_cfg = rules.get("fence", {"slot": "GateGreen", "height_m": 1.0, "post_spacing_m": 2.5,
                                    "post_size_m": 0.05, "rail_heights_m": [0.15, 0.55, 0.95],
                                    "rail_size_m": 0.035})
    by_id = {f["properties"]["part_id"]: np.asarray(f["properties"]["centreline_local_m"], float) for f in features}
    plant_cfg = dict(PLANT_DEFAULTS, **(rules.get("plants") or {}))
    inset = float(fence_cfg.get("edge_inset_m", .1))
    plants = []
    done = {}
    listed_geoms = []
    entries = json.load(open(path, encoding="utf-8")).get("medians", []) if os.path.exists(path) else []
    for entry in entries:
        if entry["left_part"] not in by_id or entry["right_part"] not in by_id:
            print(f"median {entry['id']}: skipped, unknown carriageway part", flush=True)
            continue
        left, right = by_id[entry["left_part"]], by_id[entry["right_part"]]
        lines = [LineString(left[:, :2]), LineString(right[:, :2])]
        listed_geoms.append(listed_span(entry, left, right))

        def road_z(e, n):
            # Mean smoothed carriageway z at the nearest points of both carriageways, never below terrain.
            zs = []
            for cl, ln in zip((left, right), lines):
                d = ln.project(Point(e, n))
                zs.append(np.interp(d, _arc(cl[:, :2]), cl[:, 2]))
            return max(float(np.mean(zs)), float(ter.z(e, n))) + ROAD_LIFT_M

        w, h = float(entry["width_m"]), float(entry["height_m"])
        length, posts = 0., 0
        for run in segments(entry, left, right):
            _, pts = _resample(run, STEP_M / 3)
            if len(pts) < 2:
                continue
            z = np.array([road_z(*p) for p in pts])
            side = entry.get("side_slots") or [entry.get("side_slot", "BandRed")]
            length += emit_strip(mm, pts, np.full(len(pts), w), z, h, side, entry.get("top_slot", "IslandGrass"),
                                 float(rules.get("paint_period_m", 0.5)))
            if entry.get("fence", True):
                posts += emit_fence(mm, pts, z + h, fence_cfg, w)
            if plant_cfg["enabled"] and entry.get("plants", True):
                plants += scatter_plants(f"{entry['id']}_{int(pts[0][0])}_{int(pts[0][1])}", pts, w, z + h, plant_cfg,
                                         inset if entry.get("fence", True) else 0.)
        done[entry["id"]] = round(length, 1)
        LAST_REPORT[entry["id"]] = dict(kind="listed", parts=[entry["left_part"], entry["right_part"]],
                                        length_m=round(length, 1), posts=posts, width_m=w)
        print(f"median {entry['id']}: {length:.0f} m, {posts} fence posts", flush=True)
    if not rules.get("auto", False):
        if plant_cfg["enabled"]:
            LAST_REPORT["_plants"] = write_plants(plants, plant_cfg)
        return done
    h = float(rules["height_m"])
    for rid, info in detect(features, rules, ter, listed_geoms):
        S, P, Q = info["samples"], info["P"], info["Q"]
        C = np.array([r["c"] for r in S])
        W = np.array([r["w"] for r in S])
        zf = _auto_zfun(P, Q, ter)
        Z = np.array([zf(r) for r in S])
        # paint blocks of paint_period_m: resample the run at that step
        period = float(rules["paint_period_m"])
        cuts, pts = _resample(C, period)
        sc = _arc(C)
        w = np.interp(cuts, sc, W)
        z = np.interp(cuts, sc, Z)
        length = emit_strip(mm, pts, w, z, h, rules["paint_slots"], rules["top_slot"], period)
        posts = emit_fence(mm, pts, z + h, fence_cfg, w)
        n_pl = 0
        if plant_cfg["enabled"]:
            got = scatter_plants(rid, pts, w, z + h, plant_cfg, inset)
            plants += got
            n_pl = len(got)
        cw_clear, k2k_clear, foot = check_run(S, h)
        foot.update({k: foot.get(k, 0) + v for k, v in _inner_footpath_q(S, Q).items()})
        step = float(rules["sample_m"])
        parts = sorted({r["pp"]["part_id"] for r in S} | {r["qp"]["part_id"] for r in S})
        done[rid] = round(length, 1)
        LAST_REPORT[rid] = dict(kind="auto", parts=parts, length_m=round(length, 1), posts=posts,
                                width_m=[round(float(W.min()), 2), round(float(W.max()), 2)],
                                gap_m=[round(min(r["gap"] for r in S), 2), round(max(r["gap"] for r in S), 2)],
                                min_clear_to_carriageway_m=round(cw_clear, 2),
                                min_clear_to_drawn_asphalt_m=round(k2k_clear, 2),
                                inner_footpath_overlap_m={k: v * step for k, v in foot.items()},
                                start_en=[round(float(c), 1) for c in C[0]],
                                end_en=[round(float(c), 1) for c in C[-1]],
                                junction_parts=info["junctions"], plants=n_pl,
                                midline_en=C.round(2).tolist())
        print(f"median {rid}: {length:.0f} m, w {W.min():.2f}-{W.max():.2f} m, {posts} posts, {n_pl} plants, "
              f"clear {cw_clear:.2f} m", flush=True)
    if plant_cfg["enabled"]:
        LAST_REPORT["_plants"] = write_plants(plants, plant_cfg)
    return done
