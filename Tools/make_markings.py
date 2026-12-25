"""Road markings layer -> Data/markings/ (GMSH tiles + index.json), placed by ue_build_world.place_markings.

Playtest 2026-10-15: "make road markings, lane markings, turn marking and all other signs". Paint is thin geometry
lift_m above the road ribbon exactly as make_meshes.build_roads draws it (same profile z, terrain edge z and class
lift), so it follows camber and slopes. Rules (colours, patterns, dash lengths, approaches, zebras, kerb paint) live in
Data/markings_rules.json; they are PROVISIONAL until the survey-derived conventions are folded in.

- centre line (two-way parts), edge lines, lane lines (oneway parts and 4-lane parts), cleared around junctions;
- at major-major junctions: stop line across the incoming (left-hand traffic: left) half, turn arrows per incoming
  lane from the actual arm directions, zebra crossings at chowks (>= 3 major arms) and listed sites;
- kerb paint (alternating colours) on listed parts' footpath kerbs.
Run: python -I Tools/make_markings.py
"""
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_meshes as mm  # noqa: E402
from make_meshes import DATA, OUT, Tile, offset_line  # noqa: E402

SLOTS = ["MarkWhite", "MarkYellow", "MarkBlack", "SignBlue", "SignWhite", "SignRed", "Pole", "SignLakshmi", "RoadDust", "RoadPatch"]
OUTDIR = os.path.join(OUT, "markings")
TILE_M = 250.0
CULL_M = 700.0
SKIP_CLS = {"path", "footway", "steps", "track", "pedestrian", "cycleway", "bridleway"}
RULES = os.path.join(OUT, "markings_rules.json")
# Bridge kits whose deck is painted (survey corridor 002 EA03, Jul 2024: Tinau Mahendra bridge worn asphalt deck with
# yellow edge lines and faint white centre marks). Paint is snapped onto the kit's deck triangles.
PAINTED_KITS = {"27032646_0"}


class Part:
    """One drawable road part with the exact surface make_meshes draws: z(s, t) over arc s and left offset t."""

    def __init__(self, p, cl, ter):
        self.p, self.cls, self.id = p, p["class"], p["part_id"]
        self.bridge = bool(p.get("bridge"))
        self.width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.0)
        self.xy = cl[:, :2]
        self.s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(self.xy, axis=0), axis=1))]
        self.len = float(self.s[-1])
        _, self.nrm = offset_line(self.xy, 0.)
        L, _ = offset_line(self.xy, self.width / 2)
        R, _ = offset_line(self.xy, -self.width / 2)
        if self.bridge:
            self.zl = self.zr = cl[:, 2] + 0.02
        else:
            lift = mm.ROAD_LIFT.get(self.cls, 0.04)
            self.zl = np.maximum(cl[:, 2], ter.z(L[:, 0], L[:, 1])) + lift
            self.zr = np.maximum(cl[:, 2], ter.z(R[:, 0], R[:, 1])) + lift
        self.oneway = p.get("oneway") in (True, "yes", "1", 1)
        # paint width: a mapped carriageway of a paired dual road is drawn at the whole section width (both
        # carriageways + median) but carries its own carriageway_width_m around its own centreline
        self.cw = self.width
        if "adjacent" in str(p.get("median_representation") or "") and p.get("carriageway_width_m"):
            self.cw = min(self.width, float(p["carriageway_width_m"]))
        self.lanes = int(p.get("lanes") or 2)
        self.line = shapely.LineString(self.xy)

    def at(self, s, t):
        """World (e, n, z) of arc s / left offset t on the drawn surface."""
        s = float(np.clip(s, 0., self.len))
        e = np.interp(s, self.s, self.xy[:, 0])
        n = np.interp(s, self.s, self.xy[:, 1])
        ne = np.interp(s, self.s, self.nrm[:, 0])
        nn = np.interp(s, self.s, self.nrm[:, 1])
        k = math.hypot(ne, nn) or 1.
        zl, zr = np.interp(s, self.s, self.zl), np.interp(s, self.s, self.zr)
        z = zr + (t + self.width / 2) / self.width * (zl - zr)
        return (float(e + ne / k * t), float(n + nn / k * t), float(z))

    def local(self, x, y):
        """(s, t) of a world point: arc of its projection and signed left offset."""
        s = float(self.line.project(shapely.Point(x, y)))
        e, n, _ = self.at(s, 0.)
        h = self.heading(s)
        return s, float((x - e) * -h[1] + (y - n) * h[0])

    def heading(self, s):
        s = float(np.clip(s, 0., self.len))
        i = int(np.clip(np.searchsorted(self.s, s) - 1, 0, len(self.s) - 2))
        d = self.xy[i + 1] - self.xy[i]
        return d / (np.linalg.norm(d) or 1.)


class Painter:
    def __init__(self, lift):
        self.tiles = defaultdict(lambda: Tile(SLOTS))
        self.lift = lift
        self.n = defaultdict(int)

    def top(self, part, x, y, z):
        """Paint sits on the highest drawn surface: where another ribbon overlaps this part (paired carriageways of a
        divided road are each drawn at the whole section width), take that ribbon's z too."""
        for q in getattr(part, "overlaps", ()):
            if q.poly.contains(shapely.Point(x, y)):
                s, t = q.local(x, y)
                if abs(t) <= q.width / 2:
                    z = max(z, q.at(s, t)[2])
        return z

    def tile(self, e, n):
        return self.tiles[(int(math.floor(e / TILE_M)), int(math.floor(n / TILE_M)))]

    def flat_mark(self, t, i0):
        """Remember tile vertices [i0, len) as flat road paint (snapped to the generated road mesh later)."""
        if not hasattr(t, "flat"):
            t.flat = []
        t.flat.extend((i, self.lift) for i in range(i0, len(t.pos)))  # (vertex, lift above the road mesh)

    def strip(self, part, s0, s1, t0, t1, slot, kind):
        """Painted strip over arc [s0, s1] between left offsets t0 < t1, following the polyline vertices."""
        if s1 - s0 < 0.05:
            return
        ss = np.r_[s0, part.s[(part.s > s0) & (part.s < s1)], s1]
        lift = self.lift
        for a, b in zip(ss[:-1], ss[1:]):
            p0, p1 = part.at(a, t0), part.at(b, t0)
            p2, p3 = part.at(b, t1), part.at(a, t1)
            q = [(x, y, self.top(part, x, y, z) + lift) for x, y, z in (p0, p1, p2, p3)]
            tt = self.tile(q[0][0], q[0][1])
            i0 = len(tt.pos)
            tt.quad(q[0], q[1], q[2], q[3], (0., 0., 1.), [(a / 4, t0), (b / 4, t0), (b / 4, t1), (a / 4, t1)], slot)
            self.flat_mark(tt, i0)
        self.n[kind] += 1

    def poly(self, part, geom, s_base, t_base, sign, slot, kind):
        """Shapely polygon in (x along travel, y left of travel) metres, placed at arc s_base / offset t_base;
        sign = +1 travelling with increasing s, -1 against."""
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(geom)):
            c = np.asarray(tri.exterior.coords)[:3]
            w = [part.at(s_base + sign * x, t_base + sign * y) for x, y in c]
            w = [(x, y, self.top(part, x, y, z) + self.lift) for x, y, z in w]
            # counter-clockwise seen from above
            if (w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[1][1] - w[0][1]) * (w[2][0] - w[0][0]) < 0:
                w = [w[0], w[2], w[1]]
            t = self.tile(w[0][0], w[0][1])
            i0 = len(t.pos)
            ids = [t.vert(p, (0., 0., 1.), (p[0] / 4, p[1] / 4)) for p in w]
            t.add_tri(*ids, slot)
            self.flat_mark(t, i0)
        self.n[kind] += 1


def dashed(painter, part, s0, s1, t, w, spec, dash, kind):
    slot = "Mark" + spec["colour"]
    if spec["pattern"] == "solid":
        painter.strip(part, s0, s1, t - w / 2, t + w / 2, slot, kind)
    elif spec["pattern"] == "double":
        for o in (-w, w):
            painter.strip(part, s0, s1, t + o - w / 2, t + o + w / 2, slot, kind)
    else:  # dashed
        on, off = dash
        a = s0
        while a < s1:
            painter.strip(part, a, min(a + on, s1), t - w / 2, t + w / 2, slot, kind)
            a += on + off


def arrow_shape(kinds):
    """Union of arrow parts in (x along travel, y left) metres, ~5 m long."""
    from shapely.geometry import LineString, Polygon

    def head(tip, d, L=1.3, W=1.0):
        d = np.asarray(d, float) / np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]])
        base = np.asarray(tip) - d * L
        return Polygon([tuple(tip), tuple(base + nrm * W / 2), tuple(base - nrm * W / 2)])

    parts = [LineString([(0., 0.), (2.6, 0.)]).buffer(.15, cap_style="flat")]
    if "straight" in kinds:
        parts += [LineString([(2.5, 0.), (3.9, 0.)]).buffer(.15, cap_style="flat"), head((5.0, 0.), (1., 0.))]
    for k, sg in (("left", 1.), ("right", -1.)):
        if k in kinds:
            parts += [LineString([(2.45, 0.), (3.5, sg * .9)]).buffer(.15, cap_style="flat"),
                      head((4.35, sg * 1.6), (0.75, sg * 0.66))]
    return shapely.union_all(parts).buffer(0)


def junctions(parts):
    """Junction nodes: {key: {"xy", "arms": [(part, at_end: bool | None for through, direction away (unit))]}}.
    A node is a point where >= 3 drivable arms meet: shared part ends (0.5 m grid), or a part end on another part."""
    ends = defaultdict(list)
    for pt in parts:
        for at_end, c in ((False, pt.xy[0]), (True, pt.xy[-1])):
            ends[(round(c[0] * 2) / 2, round(c[1] * 2) / 2)].append((pt, at_end))
    lines = shapely.STRtree([pt.line for pt in parts])
    nodes = {}
    for k, lst in ends.items():
        xy = np.array(k)
        arms = []
        for pt, at_end in lst:
            d = (pt.xy[-2] - pt.xy[-1]) if at_end else (pt.xy[1] - pt.xy[0])
            arms.append((pt, at_end, d / (np.linalg.norm(d) or 1.)))
        seen = {id(a[0]) for a in arms}
        for j in lines.query(shapely.Point(xy).buffer(1.0)):
            pt = parts[j]
            if id(pt) in seen:
                continue
            s = pt.line.project(shapely.Point(xy))
            if pt.line.distance(shapely.Point(xy)) > 1.0 or s < 2. or s > pt.len - 2.:
                continue
            h = pt.heading(s)
            arms += [(pt, None, h), (pt, None, -h)]
            seen.add(id(pt))
        if len(arms) >= 3:
            nodes[k] = {"xy": xy, "arms": arms}
    return nodes


def load_observations(rules):
    """{part_id: [records]} from the survey synthesis (read-only survey, Data/survey_derived)."""
    o = rules.get("observations") or {}
    path = os.path.join(OUT, o.get("path", ""))
    if not o or not os.path.exists(path):
        return {}
    out = defaultdict(list)
    for r in json.load(open(path, encoding="utf-8"))["records"]:
        if r.get("part_id") and float(r.get("snap_distance_m") or 0.) <= float(o.get("snap_m", 12.)):
            out[r["part_id"]].append(r)
    return out


def part_spec(pt, rules, recs):
    """Class default, overridden by survey records on this part: parts surveyed only as unmarked get nothing; marked
    records set the centre / edge colour and pattern they state (minor lanes are marked only from records)."""
    base = rules["classes"].get(pt.cls)
    if not recs:
        return base
    marked = [r for r in recs if r.get("road_marked") == "yes"]
    if not marked:
        return None if any(r.get("road_marked") == "no" for r in recs) else base
    spec = dict(base or {"centre": None, "edge": None, "lane": None})
    for r in marked:
        c = r.get("centre_line") or {}
        if str(c.get("colour", "unknown")) not in ("unknown", "none") or c.get("pattern") in ("dashed", "double"):
            pat = c.get("pattern") if c.get("pattern") in ("dashed", "double", "solid") else "dashed"
            spec["centre"] = {"colour": "Yellow" if "yellow" in str(c.get("colour")) else "White", "pattern": pat}
        e = r.get("edge_lines") or {}
        if str(e.get("colour", "unknown")) not in ("unknown", "none"):
            pat = "dashed" if ("segment" in str(e.get("pattern")) or e.get("pattern") == "dashed") else "solid"
            spec["edge"] = {"colour": "White" if "white" in str(e.get("colour")) else "Yellow", "pattern": pat}
        ln = r.get("lane_lines") or {}
        if ln.get("present") is True and pt.oneway:
            spec["lane"] = {"colour": "White", "pattern": "dashed"}
    return spec


def kerb_face(pnt, pt, s0, s1, side, h, colours, period):
    """Alternating paint on the footpath kerb face (make_meshes side_wall at the carriageway edge), both windings."""
    t = (pt.width / 2 - .01) * (1 if side == 0 else -1)
    a, k = s0, 0
    while a < s1:
        b = min(a + period, s1)
        for x0, x1 in ((a, b),):
            p0, p1 = pt.at(x0, t), pt.at(x1, t)
            z0b, z1b = p0[2] - .03, p1[2] - .03
            q = [(p0[0], p0[1], z0b), (p1[0], p1[1], z1b), (p1[0], p1[1], p1[2] + h), (p0[0], p0[1], p0[2] + h)]
            slot = "Mark" + colours[k % len(colours)]
            tile = pnt.tile(q[0][0], q[0][1])
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            tile.quad(q[0], q[1], q[2], q[3], (0., 0., 1.), uv, slot)
            tile.quad(q[3], q[2], q[1], q[0], (0., 0., 1.), uv, slot)
        a, k = b, k + 1
    pnt.n["kerb_paint"] += 1


def _box(pnt, c, u, w, d, h, z0, slot, top=None):
    """Axis box centred at c (e, n), u = unit along width, w x d footprint, from z0 up h."""
    u = np.asarray(u, float) / np.linalg.norm(u)
    v = np.array([-u[1], u[0]])
    P = [np.asarray(c) + u * a * w / 2 + v * b * d / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = pnt.tile(c[0], c[1])
    lo = [(float(q[0]), float(q[1]), z0) for q in P]
    hi = [(float(q[0]), float(q[1]), z0 + h) for q in P]
    t.quad(*hi, (0., 0., 1.), [(0, 0), (1, 0), (1, 1), (0, 1)], top or slot)
    for i in range(4):
        j = (i + 1) % 4
        nx, ny = (P[j] - P[i])[1], -(P[j] - P[i])[0]
        k = math.hypot(nx, ny) or 1.
        t.quad(lo[i], lo[j], hi[j], hi[i], (nx / k, ny / k, 0.), [(0, 0), (1, 0), (1, 1), (0, 1)], slot)


def textured_board(pnt, c, hd, z, h, bw, bh, slot="SignLakshmi"):
    """Post + thin board across the road axis whose two faces carry the whole texture (U along the viewer's right,
    V down), so neither side reads mirrored. Texture: Data/markings/sign_lakshmi_path.png (survey label artwork,
    Environment_Roads_v001/Label_Lakshmi_Path_v001, verified text; board/arrow/colours reconstructed)."""
    _box(pnt, c, hd, .07, .07, h + bh, z, "Pole")
    hd = np.asarray(hd, float) / np.linalg.norm(hd)
    side = np.array([-hd[1], hd[0]])  # board plane spans 'side' (across the road); faces look along +-hd
    cc = np.asarray(c, float) + side * .06
    t = pnt.tile(cc[0], cc[1])
    z0, z1 = z + h, z + h + bh
    for nrm in (hd, -hd):
        right = np.array([-nrm[1], nrm[0]])  # viewer looks along -n: screen right = (-n) x up = (-n_y, n_x)
        base = cc + nrm * .02
        p0 = base - right * bw / 2
        p1 = base + right * bw / 2
        q = [(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)]
        ids = [t.vert(tuple(map(float, v)), (float(nrm[0]), float(nrm[1]), 0.), uv)
               for v, uv in zip(q, [(0., 1.), (1., 1.), (1., 0.), (0., 0.)])]
        t.add_tri(ids[0], ids[1], ids[2], slot)
        t.add_tri(ids[0], ids[2], ids[3], slot)
    _box(pnt, cc, side, bw, .03, bh, z0, "MarkBlack")  # board body between the faces


def place_signs(pnt, parts, ter):
    """Survey-seen signs (Data/survey_derived/sign_observations.json): generic boards at the camera site, set off the
    carriageway; content is unread in the survey, so boards carry no text (plain face colours by type)."""
    path = os.path.join(OUT, "survey_derived", "sign_observations.json")
    if not os.path.exists(path):
        return
    recs = json.load(open(path, encoding="utf-8"))
    recs = recs["records"] if isinstance(recs, dict) else recs
    by_id = {pt.id: pt for pt in parts}
    lines = shapely.STRtree([pt.line for pt in parts])
    done = set()
    for r in recs:
        e, n = r.get("local_e"), r.get("local_n")
        if e is None or float(r.get("snap_distance_m") or 0.) > 50.:
            continue
        typ = str(r.get("type", "")).lower()
        key = (round(e), round(n), typ[:12])
        if key in done:
            continue
        done.add(key)
        pt = by_id.get(r.get("part_id")) or parts[int(lines.nearest(shapely.Point(e, n)))]
        sc = pt.line.project(shapely.Point(e, n))
        hd = pt.heading(sc)
        on_island = "island" in str(r.get("side")) or "median" in str(r.get("side"))
        if on_island:
            c = np.array([e, n], float)
        else:  # left-hand traffic: roadside signs on the left verge, beyond the kerb/footpath
            fw = pt.p.get("footpath_widths_m") or [0, 0]
            off = pt.width / 2 + float(fw[0] or 0) + .6
            x, y, _ = pt.at(sc, off)
            c = np.array([x, y])
        z = float(ter.z(np.array([c[0]]), np.array([c[1]]))[0]) if ter.inside(c[0], c[1]) else pt.at(sc, 0)[2]
        z = max(z, pt.at(sc, 0)[2])
        if "direction" in typ:
            face, h, bw, bh = "SignBlue", 2.2, 1.2, .35
        elif "round" in typ or "78" in typ:
            face, h, bw, bh = "SignWhite", 1.6, .6, .6
        elif "red" in typ:
            face, h, bw, bh = "SignRed", 1.8, .6, .8
        elif "large" in typ:
            face, h, bw, bh = "SignWhite", 2.6, 1.6, 1.0
        else:
            face, h, bw, bh = "SignWhite", 2.0, .6, .45
        if "लक्ष्मी" in str(r.get("text")):  # Laxmi Path board (survey label, S03)
            textured_board(pnt, c, hd, z, 2.1, 1.2, .45)
            pnt.n["sign"] += 1
            continue
        _box(pnt, c, hd, .07, .07, h + bh, z, "Pole")
        _box(pnt, c + np.array([-hd[1], hd[0]]) * .06, hd, bw, .04, bh, z + h, face)  # board across the road axis
        pnt.n["sign"] += 1



ROAD_MESH_SLOTS = {"Road", "RoadMinor", "Track", "BridgeDeck", "RoadPavers", "RoadConcrete"}


def _load_road_tris(path):
    """Road-surface triangles (N, 3, 3: e, n, z) of one generated gmesh tile (make_meshes / roads_v2 output)."""
    import struct
    b = open(path, "rb").read()
    o = 4
    _, nv, nt, ns = struct.unpack_from("<IIII", b, o)
    o += 16
    pn, pe, pz = struct.unpack_from("<ddd", b, o)  # pivot written as (north, east, z) cm
    o += 24
    slots = []
    for _ in range(ns):
        ln, = struct.unpack_from("<H", b, o)
        o += 2
        slots.append(b[o:o + ln].decode())
        o += ln
    dt = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("c", "u1", 4)])
    v = np.frombuffer(b, dt, nv, o)
    o += nv * dt.itemsize
    tri = np.frombuffer(b, "<u4", nt * 3, o).reshape(nt, 3)
    o += nt * 12
    mat = np.frombuffer(b, "<u2", nt, o)
    keep = np.isin(mat, [i for i, sl in enumerate(slots) if sl in ROAD_MESH_SLOTS])
    P = v["p"].astype(np.float64)
    xyz = np.c_[(P[:, 1] + pe) / 100., (P[:, 0] + pn) / 100., (P[:, 2] + pz) / 100.]
    return xyz[tri[keep]]


def snap_to_road_mesh(pnt, lift):
    """Put every flat paint vertex on the road surface actually generated (roads_v2 field + terrain + lift, kits),
    i.e. barycentric z of the highest road triangle under it, + lift. Vertices with no road triangle keep their z."""
    idx = json.load(open(os.path.join(OUT, "gmesh_index.json")))
    by_key = {}
    for t in idx:
        nm = t["name"]  # T_<tx+100>_<ty+100>, mesh tiles of mm.TILE_M
        tx, ty = int(nm.split("_")[1]) - 100, int(nm.split("_")[2]) - 100
        by_key[(tx, ty)] = t["path"]
    # Include the reviewed local connector when snapping paint/wear to paving.
    extra = None
    join_meta = os.path.join(OUT, "mainabagar_join.json")
    if os.path.exists(join_meta):
        import hashlib
        info = json.load(open(join_meta))
        actual = hashlib.sha256(open(os.path.join(OUT, "road_centrelines.json"), "rb").read()).hexdigest()
        tile_hash = hashlib.sha256(open(os.path.join(OUT, "gmesh/T_098_100.gmesh"), "rb").read()).hexdigest()
        if actual != info["roads_sha256"] or tile_hash != info.get("seated_tile_sha256"):
            raise RuntimeError("Local join changed: regenerate/review connector before snapping markings")
        extra = _load_road_tris(info["path"])
        extra_low = np.floor(extra[:, :, :2].reshape(-1, 2).min(axis=0) / mm.TILE_M).astype(int) - 1
        extra_high = np.floor(extra[:, :, :2].reshape(-1, 2).max(axis=0) / mm.TILE_M).astype(int) + 1
    groups = defaultdict(list)  # mesh tile -> [(painter tile, vertex index)]
    for t in pnt.tiles.values():
        for i, lf in getattr(t, "flat", []):
            e, n, _ = t.pos[i]
            groups[(int(math.floor(e / mm.TILE_M)), int(math.floor(n / mm.TILE_M)))].append((t, i, lf))
    snapped = missed = 0
    for key, items in groups.items():
        tris = [_load_road_tris(by_key[k]) for k in
                [(key[0] + dx, key[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)] if k in by_key]
        if extra is not None and np.all(np.asarray(key) >= extra_low) and np.all(np.asarray(key) <= extra_high):
            tris.append(extra)
        tris = np.concatenate(tris) if tris else np.zeros((0, 3, 3))
        if not len(tris):
            missed += len(items)
            continue
        polys = shapely.polygons(tris[:, :, :2])
        tree = shapely.STRtree(polys)
        pts = np.array([[t.pos[i][0], t.pos[i][1]] for t, i, _ in items])
        pi, ti = tree.query(shapely.points(pts), predicate="intersects")
        best = np.full(len(pts), np.nan)
        if len(pi):
            A, B, C = tris[ti, 0], tris[ti, 1], tris[ti, 2]
            P = pts[pi]
            v0, v1, v2 = B[:, :2] - A[:, :2], C[:, :2] - A[:, :2], P - A[:, :2]
            den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            wb = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
            wc = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
            z = A[:, 2] + wb * (B[:, 2] - A[:, 2]) + wc * (C[:, 2] - A[:, 2])
            np.fmax.at(best, pi, z)
        for (t, i, lf), zb in zip(items, best):
            if np.isnan(zb):
                missed += 1
                continue
            e, n, _ = t.pos[i]
            t.pos[i] = (e, n, float(zb) + lf)
            snapped += 1
    print(f"markings: {snapped} paint vertices snapped to the road mesh, {missed} kept (no road triangle)", flush=True)


def road_wear(pnt, parts, open_ranges, rules):
    """Survey MEDIAN-ROAD-EDGES-20261016-001 / conventions: grey asphalt with darker repair patches, and tan
    dusty/granular margins where there is no kerbed footpath (kept as separate surfaces, never whole-road gravel).
    Seeded per part; widths/densities are ESTIMATES (Data/markings_rules.json "wear")."""
    import hashlib
    W = rules.get("wear") or {}
    if not W.get("enabled", True):
        return
    dust_cls = set(W.get("dust_classes", ["trunk", "secondary", "tertiary", "unclassified", "residential"]))
    patch_per_100m = W.get("patch_per_100m", {"trunk": 1.6, "secondary": 1.2, "tertiary": 1.0, "unclassified": .8,
                                               "residential": .6})
    for pt in parts:
        if pt.bridge or pt.cls not in patch_per_100m:
            continue
        rng = np.random.default_rng(int(hashlib.md5(pt.id.encode()).hexdigest()[:8], 16))
        w2 = pt.cw / 2
        fw = pt.p.get("footpath_widths_m") or [0, 0]
        for s0, s1 in open_ranges(pt):
            # dusty margins: only on sides without a kerbed footpath; ragged inner edge in 3 m pieces
            for side, sg in ((0, 1.), (1, -1.)):
                if pt.cls not in dust_cls or float(fw[side] or 0) > 0:
                    continue
                a = s0
                while a < s1:
                    b = min(a + float(W.get("dust_piece_m", 6.)), s1)
                    wd = float(rng.uniform(*W.get("dust_width_m", [.25, .8])))
                    if rng.random() < W.get("dust_coverage", .75):
                        t_out, t_in = sg * (w2 - .05), sg * (w2 - .05 - wd)  # inside the drawn surface
                        pnt.strip(pt, a, b, min(t_out, t_in), max(t_out, t_in), "RoadDust", "dust")
                    a = b
            # repair patches inside the carriageway
            n = rng.poisson(max(0., (s1 - s0) / 100. * float(patch_per_100m.get(pt.cls, .6))))
            for _ in range(int(n)):
                ln, wd = float(rng.uniform(1.2, 4.5)), float(rng.uniform(.8, min(2.6, pt.cw * .6)))
                c = float(rng.uniform(s0 + ln / 2, max(s0 + ln / 2, s1 - ln / 2)))
                t = float(rng.uniform(-w2 + wd / 2 + .3, w2 - wd / 2 - .3)) if pt.cw > wd + .6 else 0.
                pnt.strip(pt, c - ln / 2, c + ln / 2, t - wd / 2, t + wd / 2, "RoadPatch", "patch")


def main():
    rules = json.load(open(RULES, encoding="utf-8"))
    import road_profile
    feats = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    road_profile.apply_profile(feats)
    ter = mm.Terrain()
    parts = []
    for f in feats:
        p = f["properties"]
        if p["class"] in SKIP_CLS or (p.get("part_id") in mm.SKIP_PART_IDS and p.get("part_id") not in PAINTED_KITS):
            continue
        if p["class"] in mm.UNPAVED and (p.get("surface") or "") not in mm.PAVED_SURFACES:
            continue
        cl = np.asarray(p["centreline_local_m"], np.float64)
        if len(cl) < 2:
            continue
        cl = cl[np.r_[True, np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1) > 0.05]]
        cl = cl[np.array([ter.inside(e, n) for e, n in cl[:, :2]])]
        if len(cl) < 2:
            continue
        parts.append(Part(p, cl, ter))
    for pt in parts:
        pt.poly = pt.line.buffer(pt.width / 2, cap_style="flat")
    ptree = shapely.STRtree([pt.poly for pt in parts])
    for pt in parts:  # large overlaps only (paired / parallel ribbons); junction overlaps are cleared of paint anyway
        pt.overlaps = [parts[j] for j in ptree.query(pt.poly)
                       if parts[j] is not pt and pt.poly.intersection(parts[j].poly).area > 30.]
    nodes = junctions(parts)
    major = set(rules["approach"]["classes"])
    pnt = Painter(float(rules["lift_m"]))
    lw, inset, dash = float(rules["line_width_m"]), float(rules["edge_inset_m"]), rules["dash_m"]
    clear = float(rules["junction_clear_m"])

    # per part: arc ranges kept clear of junction boxes
    node_on = defaultdict(list)  # part id -> [(s, radius, node key)]
    for k, nd in nodes.items():
        half = max(a[0].width for a in nd["arms"]) / 2
        for pt, at_end, _ in nd["arms"]:
            s = pt.len if at_end else (0. if at_end is False else pt.line.project(shapely.Point(nd["xy"])))
            node_on[id(pt)].append((s, half + clear, k))

    def open_ranges(pt):
        cut = sorted((s - r, s + r) for s, r, _ in node_on[id(pt)])
        out, a = [], 0.
        for c0, c1 in cut:
            if c0 > a:
                out.append((a, c0))
            a = max(a, c1)
        if a < pt.len:
            out.append((a, pt.len))
        return [(a, b) for a, b in out if b - a > 2.]

    obs = load_observations(rules)
    for pt in parts:
        spec = part_spec(pt, rules, obs.get(pt.id))
        if not spec:
            continue
        w2 = pt.cw / 2
        for s0, s1 in open_ranges(pt):
            if spec.get("edge"):
                for t in (w2 - inset, -(w2 - inset)):
                    dashed(pnt, pt, s0, s1, t, lw, spec["edge"], dash, "edge")
            if pt.oneway:
                if spec.get("lane") and pt.cw >= 6.0:
                    nl = max(2, int(pt.cw // 3.2))
                    for k in range(1, nl):
                        dashed(pnt, pt, s0, s1, -w2 + k * pt.cw / nl, lw, spec["lane"], dash, "lane")
            else:
                if spec.get("centre") and pt.cw >= float(rules["min_width_for_centre_m"]):
                    dashed(pnt, pt, s0, s1, 0., lw, spec["centre"], dash, "centre")
                if spec.get("lane") and pt.lanes >= 4:
                    for t in (w2 / 2, -w2 / 2):
                        dashed(pnt, pt, s0, s1, t, lw, spec["lane"], dash, "lane")

    paint_lift = pnt.lift
    pnt.lift = float((rules.get("wear") or {}).get("lift_m", .006))  # wear sits under the paint (no z-fighting)
    road_wear(pnt, parts, open_ranges, rules)  # dusty margins + repair patches
    pnt.lift = paint_lift

    # approaches at major-major junctions: stop line, arrows, zebras
    ap, zb = rules["approach"], rules["zebra"]
    sites = [np.asarray(z["near_local_m"], float) for z in zb.get("sites", [])]
    for k, nd in nodes.items():
        arms = nd["arms"]
        majors = [a for a in arms if a[0].cls in major]
        if len(majors) < 2:
            continue
        chowk = len(majors) >= 3
        listed = any(np.linalg.norm(nd["xy"] - z) < 25. for z in sites)
        r_box = max(a[0].width for a in arms) / 2 + clear
        for pt, at_end, d_away in majors:
            if at_end is None:
                continue  # through road: no approach end here
            sign = 1. if at_end else -1.  # travel toward the node
            if pt.oneway and not at_end:
                continue  # oneway parts only carry traffic toward their end
            if pt.len < float(ap["min_arm_length_m"]):
                continue
            s_node = pt.len if at_end else 0.
            w2 = pt.cw / 2
            # incoming half (left-hand traffic: left of travel), whole width if oneway
            lo, hi = (-w2, w2) if pt.oneway else ((0., w2) if sign > 0 else (-w2, 0.))
            s_edge = s_node - sign * r_box
            s_cur = s_edge
            if zb.get("auto_at_major_junctions") and (chowk or listed):
                depth, bw, gap = float(zb["depth_m"]), float(zb["bar_width_m"]), float(zb["gap_m"])
                za, zz = sorted((s_edge, s_edge - sign * depth))
                zw = pt.width / 2 if not pt.oneway else w2  # zebra spans the whole two-way road
                t = -zw + .3
                while t + bw <= zw - .3:
                    pnt.strip(pt, za, zz, t, t + bw, "MarkWhite", "zebra_bar")
                    t += bw + gap
                pnt.n["zebra"] += 1
                s_cur = s_edge - sign * (depth + float(zb["setback_from_stop_m"]))
            sw = float(ap["stop_line_width_m"])
            s_stop = s_cur - sign * float(ap["stop_line_setback_m"])
            a0, a1 = sorted((s_stop, s_stop - sign * sw))
            if 0. < a0 and a1 < pt.len:
                pnt.strip(pt, a0, a1, lo + inset, hi - inset, "MarkWhite", "stop_line")
            # turn options from the other arms' directions relative to travel
            head = -d_away
            opts = set()
            for o in arms:
                if o[0] is pt:
                    continue
                v = o[2]
                ang = math.degrees(math.atan2(head[0] * v[1] - head[1] * v[0], head[0] * v[0] + head[1] * v[1]))
                if abs(ang) < 35.:
                    opts.add("straight")
                elif 35. <= ang <= 150.:
                    opts.add("left")
                elif -150. <= ang <= -35.:
                    opts.add("right")
            if not opts:
                continue
            nlanes = (max(2, int(pt.cw // 3.2)) if pt.oneway else (2 if pt.lanes >= 4 else 1))
            lane_w = (hi - lo) / nlanes
            for j in range(nlanes):  # lane 0 = leftmost (kerb side) in travel
                if nlanes == 1:
                    kinds = opts
                elif j == 0:
                    kinds = ({"left", "straight"} & opts) or opts
                elif j == nlanes - 1:
                    kinds = ({"right", "straight"} & opts) or opts
                else:
                    kinds = {"straight"} & opts or opts
                shape = arrow_shape(kinds)
                # lane centre as left-of-travel offset: travel +s -> t = hi - (j + .5) lane_w; travel -s mirrored
                t_c = (hi - (j + .5) * lane_w) if sign > 0 else (lo + (j + .5) * lane_w)
                for back in (ap["arrow_setback_m"] if ap.get("arrows_enabled", True) else []):
                    s_tail = s_stop - sign * (float(back) + float(ap["arrow_length_m"]))
                    if not (0. < s_tail < pt.len and 0. < s_tail + sign * 5. < pt.len):
                        continue
                    pnt.poly(pt, shape, s_tail, t_c, sign, "MarkWhite", "arrow")

    # surveyed zebra crossings (mid-block or at a mouth): across the whole road at the nearest painted part
    by_line = shapely.STRtree([pt.line for pt in parts])
    rank = {c: i for i, c in enumerate(["trunk", "trunk_link", "secondary", "tertiary", "unclassified", "residential",
                                         "living_street", "service"])}
    for site in zb.get("sites", []):
        q = shapely.Point(site["near_local_m"])
        near = [(pt, pt.line.distance(q)) for pt in parts if pt.line.distance(q) < 12.]
        if not near:
            continue
        dmin = min(d for _, d in near)
        best = min((rank.get(pt.cls, 99) for pt, d in near if d < dmin + 8.))
        depth, bw, gap = float(zb["depth_m"]), float(zb["bar_width_m"]), float(zb["gap_m"])
        for pt, d in near:  # every carriageway of the crossed road (divided roads are mapped as paired parts)
            if rank.get(pt.cls, 99) != best:
                continue
            sc = pt.line.project(q)
            a0, a1 = max(0., sc - depth / 2), min(pt.len, sc + depth / 2)
            zw = pt.cw / 2
            t = -zw + .3
            while t + bw <= zw - .3:
                pnt.strip(pt, a0, a1, t, t + bw, "MarkWhite", "zebra_bar")
                t += bw + gap
        pnt.n["zebra"] += 1
    # kerb paint seen by the survey: runs on this part's footpath kerbs around the camera station
    kp = rules["kerb_paint"]
    half_run = float((rules.get("observations") or {}).get("kerb_paint_half_run_m", 40.))
    for pt in parts:
        fw = pt.p.get("footpath_widths_m") or [0, 0]
        fh = pt.p.get("footpath_heights_m") or [.15, .15]
        for r in obs.get(pt.id, []):
            for k in (r.get("kerb_paint") if isinstance(r.get("kerb_paint"), list) else []):
                if k.get("applies_to") != "kerb":
                    continue
                pat = str(k.get("pattern"))
                cols = ["Yellow", "Black"] if "yellow" in pat else (["White", "Black"] if "white" in pat else None)
                if cols is None:
                    continue
                sc = pt.line.project(shapely.Point(r["local_e"], r["local_n"]))
                for side in (0, 1):
                    if float(fw[side] or 0) > 0:
                        kerb_face(pnt, pt, max(0., sc - half_run), min(pt.len, sc + half_run), side,
                                  float(fh[side] or .15), cols, float(kp["pattern_m"]))
    snap_to_road_mesh(pnt, float(rules["lift_m"]))
    place_signs(pnt, parts, ter)
    os.makedirs(os.path.join(OUTDIR, "tiles"), exist_ok=True)
    out = []
    for (tx, ty), t in sorted(pnt.tiles.items()):
        if not t.tri:
            continue
        name = f"M_{tx + 100:03d}_{ty + 100:03d}"
        path = os.path.join(OUTDIR, "tiles", name + ".gmesh")
        t.write(path)
        out.append({"name": name, "path": path, "tris": len(t.tri), "verts": len(t.pos), "tile_m": TILE_M,
                    "cull_cm": CULL_M * 100.})
    counts = dict(pnt.n)
    json.dump({"tiles": out, "slots": SLOTS, "counts": counts, "junction_nodes": len(nodes),
               "rules": RULES}, open(os.path.join(OUTDIR, "index.json"), "w"), indent=1)
    print(f"markings: {len(out)} tiles, {sum(len(t.tri) for t in pnt.tiles.values())} triangles, "
          f"{len(nodes)} junction nodes, {counts}", flush=True)


if __name__ == "__main__":
    main()
