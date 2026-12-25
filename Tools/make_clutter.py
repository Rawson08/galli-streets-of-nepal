"""Street clutter pass: overhead wires, shop signboards, tin awnings, goods outside shops, parked two-wheelers.

Reads Data/street_poles.json (make_street.py), Data/facades/*.json (make_facade_specs.py), roads.geojson (smoothed z
via road_profile) and Data/clutter/sign_atlas.json (render_shop_signs.py). Writes, all under Data/clutter/:
- gmesh/W_*.gmesh  wires only (slot "Cable"), 200 m tiles so ue_build_world can give them their own cull distance
- gmesh/P_*.gmesh  signboards (slot "SignAtlas" = Data/clutter/sign_atlas.png, "SignFrame"), awnings ("Awning*"),
                   crates/sacks ("Crate*", "Sack"), 250 m tiles
- bikes.ginst      GINS v1 parked motorbikes/scooters/bicycles; mesh index = Data/street_meshes.json order
- open-air markets of Data/markets.json (Tools/make_market.py): stalls in the P_ prop tiles, parked scooters /
  e-rickshaws in bikes.ginst
- index.json       tile lists (+ cull_cm), bikes file, counts
Rules are illustrative, not surveyed (Butwal bazaar look): 3-6 cables per pole span (sag 2-4 %), a tangled bundle of
6-12 thin cables on bazaar roads, service drops to ~40 % of street-facing buildings within 15 m of a pole, one board
per shop bay 2.80-3.55 m above the floor (buildings with a surveyed 'sign' keep theirs), tin awnings over ~40 % of bays,
goods outside ~20 % of shops, 4-10 two-wheelers per 30 m of shop frontage (fewer at houses), nose out toward the road
(40-50 deg echelon or parallel to the wall, >= 1.2 m of footpath left free; at the road edge only on carriageways >= 6 m),
motorbikes in the paint variants of Tools/make_paint_variants.py (~40 % stock black Pulsar / silver Apache); since the
vehicle pack (2026-10-13) the two-wheeler mix is Tools/vehicle_mix.TWO_WHEELERS (RX100 well represented, Pulsar 150,
FZ16, Vino scooter, Bus Simulator India bikes) plus a handful of rare Perkoz (personal-use, include_personal only).
Deterministic (seeded per road part / building). Skips everything within 30 m of an optional private placement (Data/private, not in the repo).
Run: python -I Tools/make_clutter.py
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
import shutil
import struct
import sys
import zlib
from collections import defaultdict

import numpy as np
import shapely
import shapely.ops
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_meshes import Terrain, Tile, DATA, OUT, ROAD_LIFT  # noqa: E402
from make_paint_variants import BIKE_VARIANTS, pick_bike  # noqa: E402
import vehicle_mix  # noqa: E402
import character_zones as character_zones
from character_zones import FALLBACK, PROFILES, profile_of  # noqa: E402  (survey CHARACTER zone densities; FALLBACK = generic rules)

ATLAS_DIR = os.path.join(OUT, "clutter")  # sign atlas (render_shop_signs.py)
CL = os.environ.get("GALLI_CLUTTER_OUT") or ATLAS_DIR  # env: scratch runs while UE reads Data
GM = os.path.join(CL, "gmesh")
FACADES = os.environ.get("GALLI_FACADES_OUT") or os.path.join(OUT, "facades")
WIRE_TILE_M, PROP_TILE_M = 200.0, 250.0
WIRE_CULL_M, PROP_CULL_M, BIKE_CULL_M = 300.0, 400.0, 200.0
WIRE_SLOTS = ["Cable"]
AWNINGS = ["AwningTin", "AwningBlue", "AwningGreen", "AwningRed"]
CRATES = ["CrateRed", "CrateBlue", "CrateYellow", "CrateGreen", "Sack"]
PROP_SLOTS = ["SignAtlas", "SignFrame", *AWNINGS, *CRATES]
MIN_CLEAR_M = 4.6  # wires keep this much above any carriageway (check: >= 4.5 m)
SOUT = os.environ.get("GALLI_STREET_OUT") or OUT  # make_street.py outputs (env: scratch runs)
_POLES = os.path.join(SOUT, "street_poles.json")  # make_street.py writes it (and imports no_go_zones from here first)
POLE = json.load(open(_POLES)) if os.path.exists(_POLES) else {"arm_z_m": [None, None]}
ARM_LOW, ARM_TOP = POLE["arm_z_m"]
LONG_Y = set(BIKE_VARIANTS["Pulsar135"])  # street meshes long along UE Y (make_street.LONG_Y)
SIGN_Z0, SIGN_Z1, SIGN_OUT = 2.80, 3.55, 0.32
MIN_PARK_ROAD_M = 4.5  # 2026-10-14: 6.0 dropped 83% of street parking (Butwal lanes are narrow and cars do park on them); passages/clipped lanes/stairs stay no-go. No parked vehicle / bike inside a carriageway narrower than this (make_street.py uses it too)
FOOT_CLEAR_M = 1.2     # walkable footpath kept free beside parked two-wheelers
BIKE_DEPTH_M = 2.0     # wall-normal depth of a bike at 40-50 deg (2.0 m long, 0.8 m wide)
BIKE_WIDTH_M = 0.8  # board above the shop floor; face this far out from the wall
JUNCTION_ISLANDS = [(0.0, 0.0, 14.0), (-85.0, -1786.0, 14.0)]  # Traffic Chowk mast island, Rajmarg Chauraha island (e, n, r)


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode())


def rng_of(*parts):
    return np.random.default_rng(seed_of(*parts))


class Roads:
    """Carriageway / footpath polygons per road part with smoothed centreline z (same rules as roads_v2/make_meshes)."""

    def __init__(self, ter):
        import road_profile
        feats = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(feats)
        self.cut = road_profile.cut_corridors(feats)
        self.stairs = [st["polygon"] for st in road_profile.stairs(feats)]  # Data/level_overrides.json 'stairs'
        import make_stairs  # flared island mouths + islands (level_overrides islands[].flare): kept clear
        self.flares = make_stairs.flare_polygons(feats)
        self.flares = self.flares.union(make_stairs.footbridge_polygons())  # + footbridge flights / piers
        self.parts = []
        ends = defaultdict(int)
        for f in feats:
            p = f["properties"]
            cl = np.asarray(p["centreline_local_m"], float)
            if len(cl) < 2:
                continue
            keep = np.r_[True, np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1) > 0.05]
            cl = cl[keep]
            if len(cl) < 2:
                continue
            cls = p["class"]
            width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.0)
            line = LineString(cl[:, :2])
            cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
            fw = p.get("footpath_widths_m") or [0, 0]
            fh = p.get("footpath_heights_m") or [0.15, 0.15]
            foot = []
            for side in range(2):
                w = float(fw[side] or 0) if side < len(fw) else 0.0
                if w > 0:
                    sgn = 1 if side == 0 else -1
                    outer = line.buffer(sgn * (width / 2 + w), single_sided=True, join_style="round")
                    inner = line.buffer(sgn * width / 2, single_sided=True, join_style="round")
                    foot.append((outer.difference(inner), float(fh[side] or 0.15) if side < len(fh) else 0.15))
            self.parts.append(dict(id=p.get("part_id"), cls=cls, line=line, z=cl[:, 2], cum=cum, width=width,
                                   lift=0.02 if p.get("bridge") else ROAD_LIFT.get(cls, 0.04),
                                   poly=line.buffer(width / 2, cap_style="flat", join_style="round"), foot=foot,
                                   bridge=bool(p.get("bridge")), unpaved=cls in ("track", "path", "footway", "steps")))
            if cls not in ("path", "footway", "steps"):
                for c in (cl[0], cl[-1]):
                    ends[(round(c[0] * 2) / 2, round(c[1] * 2) / 2)] += 1
        self.polys = [q["poly"] for q in self.parts]
        self.tree = STRtree(self.polys)
        self.carr = shapely.union_all([q["poly"] for q in self.parts if q["cls"] not in ("path", "footway", "steps")])
        shapely.prepare(self.carr)
        self.carr_edge = self.carr.boundary
        self.lines = STRtree([q["line"] for q in self.parts if q["cls"] not in ("path", "footway", "steps")])
        self.line_list = [q["line"] for q in self.parts if q["cls"] not in ("path", "footway", "steps")]
        fp = [(g, i, h) for i, q in enumerate(self.parts) for g, h in q["foot"] if not g.is_empty]
        self.foot = [g for g, _, _ in fp]
        self.foot_meta = [(i, h) for _, i, h in fp]
        self.foot_tree = STRtree(self.foot)
        self.junctions = [k for k, v in ends.items() if v >= 3]

    def z_on(self, i, e, n):
        q = self.parts[i]
        return float(np.interp(q["line"].project(Point(e, n)), q["cum"], q["z"]))

    def surface_z(self, e, n, tol=0.0):
        """Highest road deck containing (e, n) or within tol m of it (top of surface), or None."""
        best = None
        pt = Point(e, n)
        for i in self.tree.query(pt.buffer(tol) if tol else pt):
            if (self.polys[i].distance(pt) <= tol) if tol else self.polys[i].contains(pt):
                z = self.z_on(i, e, n) + self.parts[i]["lift"]
                best = z if best is None else max(best, z)
        return best

    def ground_z(self, ter, e, n):
        """Walking surface: terrain, raised to a footpath / carriageway top where one is under the point."""
        z = float(ter.z(e, n))
        pt = Point(e, n)
        for k in self.foot_tree.query(pt):
            if self.foot[k].contains(pt):
                i, h = self.foot_meta[k]
                z = max(z, self.z_on(i, e, n) + self.parts[i]["lift"] + h)
        s = self.surface_z(e, n)
        return max(z, s) if s is not None else z

    def carr_width(self, e, n):
        """Kerb-to-kerb width (m) of the widest carriageway containing (e, n); 0 if none."""
        pt = Point(e, n)
        w = 0.0
        for i in self.tree.query(pt):
            q = self.parts[i]
            if q["cls"] not in ("path", "footway", "steps") and self.polys[i].contains(pt):
                w = max(w, q["width"])
        return w

    def centre_dist(self, e, n):
        pt = Point(e, n)
        k = self.lines.nearest(pt)
        return self.line_list[k].distance(pt)


def tube(t, pts, r, sides, slot):
    """Smooth low-poly tube along pts (N,3) e/n/z; outward CCW quads (see make_meshes.Tile.quad)."""
    pts = np.asarray(pts, float)
    tan = np.zeros_like(pts)
    tan[1:-1] = pts[2:] - pts[:-2]
    tan[0] = pts[1] - pts[0]
    tan[-1] = pts[-1] - pts[-2]
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    ring = []
    s = 0.0
    for i, (p, tv) in enumerate(zip(pts, tan)):
        if i:
            s += float(np.linalg.norm(pts[i] - pts[i - 1]))
        u1 = np.cross(tv, (0.0, 0.0, 1.0))
        if np.linalg.norm(u1) < 1e-6:
            u1 = np.array([1.0, 0.0, 0.0])
        u1 /= np.linalg.norm(u1)
        u2 = np.cross(tv, u1)  # (u1, u2, tv) right-handed: increasing angle is CCW about the tangent
        ids = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            nv = u1 * math.cos(a) + u2 * math.sin(a)
            ids.append(t.vert(tuple(p + nv * r), tuple(nv), (j / sides, s)))
        ring.append(ids)
    for i in range(len(pts) - 1):
        for j in range(sides):
            a, b = ring[i][j], ring[i][(j + 1) % sides]
            c, d = ring[i + 1][(j + 1) % sides], ring[i + 1][j]
            t.add_tri(a, b, c, slot)
            t.add_tri(a, c, d, slot)
    return 2 * sides * (len(pts) - 1)


def hang(a, b, sag, segs, wiggle=None):
    """Points of a sagging cable from a to b (parabola, lowest sag m at mid-span); wiggle(t) -> (N,3) offsets."""
    t = np.linspace(0.0, 1.0, segs + 1)
    p = a[None, :] * (1 - t[:, None]) + b[None, :] * t[:, None]
    p[:, 2] -= 4.0 * sag * t * (1 - t)
    if wiggle is not None:
        p += wiggle(t)
    return p


def no_go_zones(roads):
    """-> (prepared union of the no-go zones, private zone or None): junction islands and centres, bus-park yards, the
    underpass cut, medians and the 30 m private zone. Also used by make_street.py for parked vehicles."""
    private = None
    hp = os.path.join(OUT, "private", "home_place.json")
    if os.path.exists(hp):  # PRIVATE: never printed; only used to keep clutter 30 m away
        h = json.load(open(hp))
        private = Point(h["east"], h["north"]).buffer(30.0)
    gp = os.path.join(OUT, "ground_patches.json")
    yards = [Polygon(pt["polygon_local_m"]) for pt in (json.load(open(gp, encoding="utf-8"))["patches"] if os.path.exists(gp) else [])
             if pt["id"].startswith("buspark") and pt.get("polygon_local_m")]
    no_go = [Point(e, n).buffer(r) for e, n, r in JUNCTION_ISLANDS] + [y.buffer(1.0) for y in yards]
    no_go += [Point(e, n).buffer(7.0) for e, n in roads.junctions]
    no_go.append(roads.cut)
    if not roads.flares.is_empty:
        no_go.append(roads.flares.convex_hull.buffer(1.0))  # the flared mouth and the island inside it
    no_go += median_polys(roads)
    no_go += passage_polys(roads)
    if private is not None:
        no_go.append(private)
    no_go = shapely.union_all(no_go)
    shapely.prepare(no_go)
    return no_go, private


def passage_polys(roads):
    """Nothing parks in the underpass straight passage (Data/level_overrides.json straight_passages axis, width + 1.5 m
    each side, run on by its blend length), in the footprint-clip passages (Data/footprint_clips.json) or on / at the
    foot of the stairs (road_profile.stairs polygons + 1.5 m). Road agent 2026-10-14: a parked TVS_Apache_White stood
    1.7 m off the centreline of the 5 m underpass lane and stopped the drive test."""
    out = []
    lo = os.path.join(OUT, "level_overrides.json")
    if os.path.exists(lo):
        for sp in json.load(open(lo, encoding="utf-8")).get("straight_passages", []):
            a, b = np.asarray(sp["axis_from"], float), np.asarray(sp["axis_to"], float)
            u = (b - a) / max(np.linalg.norm(b - a), 1e-6)
            ext = float(sp.get("blend_m") or 0.0) + 10.0
            out.append(LineString([a - u * ext, b + u * ext]).buffer(float(sp.get("width_m") or 5.0) / 2 + 1.5, cap_style="flat"))
    import footprint_clips
    out += [g.buffer(0.5) for _, g in footprint_clips.clips()]
    out += [g.buffer(1.5) for g in getattr(roads, "stairs", [])]
    return out


def median_polys(roads):
    path = os.path.join(OUT, "medians.json")
    if not os.path.exists(path):
        return []
    import make_medians
    by_id = {q["id"]: q for q in roads.parts}
    out = []
    for entry in json.load(open(path, encoding="utf-8")).get("medians", []):
        if entry["left_part"] in by_id and entry["right_part"] in by_id:
            L = np.c_[np.asarray(by_id[entry["left_part"]]["line"].coords), by_id[entry["left_part"]]["z"]]
            R = np.c_[np.asarray(by_id[entry["right_part"]]["line"].coords), by_id[entry["right_part"]]["z"]]
            for seg in make_medians.segments(entry, L, R):
                out.append(LineString(seg).buffer(float(entry.get("width_m") or 2.2) / 2 + 0.5))
    return out


class Clutter:
    def __init__(self):
        self.ter = Terrain()
        self.roads = Roads(self.ter)
        self.wire_tiles = defaultdict(lambda: Tile(WIRE_SLOTS))
        self.prop_tiles = defaultdict(lambda: Tile(PROP_SLOTS))
        self.counts = defaultdict(int)
        self.min_clear = 99.0
        self.bikes = []
        self.placed = defaultdict(set)  # kind -> osm_ids that received generated props / bikes (test_clutter zone checks)
        self.no_go, self.private = no_go_zones(self.roads)
        self.load_buildings()

    def load_buildings(self):
        self.specs = []
        batch = character_zones.find_batch()
        if batch is None:
            raise character_zones.PendingResolutionError("clutter: no pinned character context; keep existing outputs")
        context = character_zones.resolution_context(batch)
        assigned = character_zones.load_assign() or {}
        staged = []
        checks = {}
        prior_decisions = {}
        for it in json.load(open(os.path.join(FACADES, "index.json"))):
            s = json.load(open(it["spec"], encoding="utf-8"))
            cx, cy = s["centroid"]
            ring = [(cx + x, cy + y) for x, y in s["footprint"]]
            if len(ring) < 3:
                continue
            s["ring"] = ring
            s["poly"] = Polygon(ring)
            # Resolve old specs against current pinned evidence, never trust stale flags.
            row = dict(assigned.get(s["osm_id"]) or dict(zone_id=s.get("zone_id"), char_type=s.get("char_type"), flags=s.get("zone_flags", [])))
            if s.get("zone_id") != row.get("zone_id") or s.get("char_type") != row.get("char_type"):
                raise character_zones.PendingResolutionError("clutter: stale spec/assignment profile association; held")
            for source, prior in (("spec", s), ("assignment", row)):
                if prior.get("resolution") is not None:
                    prior_decisions[source + ":" + s["osm_id"]] = prior
            if s.get("frontage_association"):
                row["frontage_association"] = s["frontage_association"]
            decision = context.resolve(row, s["poly"].centroid, precise=bool(s.get("surveyed") or s.get("corrected")))
            checks[s["osm_id"]] = {"resolution": decision}
            s["resolution"] = decision
            staged.append(s)
        if prior_decisions:
            from character_output_guard import require_current_provenance
            require_current_provenance(prior_decisions, "clutter input provenance")
        character_zones.require_resolved(checks, "clutter generation")
        for s in staged:
            s["P"] = profile_of(s)
            self.specs.append(s)
        self.fp_tree = STRtree([s["poly"] for s in self.specs])

    def blocked(self, e, n):
        return bool(shapely.contains_xy(self.no_go, e, n))

    def in_building(self, e, n, pad=0.3):
        pt = Point(e, n)
        return any(self.specs[k]["poly"].distance(pt) < pad for k in self.fp_tree.query(pt.buffer(pad)))

    def clear_of_buildings(self, a2, b2, skip=None, trim=0.6):
        seg = LineString([a2, b2])
        if seg.length > 2 * trim:
            seg = shapely.ops.substring(seg, trim, seg.length - trim)
        for k in self.fp_tree.query(seg):
            if k != skip and self.specs[k]["poly"].intersects(seg):
                return False
        return True

    # ---- wires -------------------------------------------------------------------------------------------------
    def cable(self, pts_fn, r, sides, kind, count_fail=True):
        """pts_fn(sag_scale) -> points; lowers the sag until the cable clears every carriageway by MIN_CLEAR_M."""
        for scale in (1.0, 0.6, 0.35, 0.15):
            pts = pts_fn(scale)
            clear = self.clearance(pts)
            if clear >= MIN_CLEAR_M:
                mid = pts[len(pts) // 2]
                t = self.wire_tiles[(int(math.floor(mid[0] / WIRE_TILE_M)), int(math.floor(mid[1] / WIRE_TILE_M)))]
                self.counts[f"cable_tris_{kind}"] += tube(t, pts, r, sides, "Cable")
                self.counts[f"cables_{kind}"] += 1
                self.min_clear = min(self.min_clear, clear)
                return True
        if count_fail:
            self.counts[f"cables_dropped_low_{kind}"] += 1
        return False

    def clearance(self, pts):
        """Lowest height of the cable above any road surface it passes over (99 if none)."""
        best = 99.0
        dense = np.concatenate([np.linspace(pts[i], pts[i + 1], 4, endpoint=False) for i in range(len(pts) - 1)] + [pts[-1:]])
        dense = dense[shapely.dwithin(self.roads.carr, shapely.points(dense[:, :2]), 0.05)]  # tube radius margin
        for e, n, z in dense:
            s = self.roads.surface_z(e, n, 0.05)
            if s is not None:
                best = min(best, z - s)
        return best

    def bazaar_parts(self):
        """Road parts lined by shops: shop frontage edges within 15 m per 100 m of road."""
        mids = []
        for s in self.specs:
            if not s.get("shutters"):
                continue
            ring = s["ring"]
            for i, f in enumerate(s["frontage"]):
                if f:
                    a, b = ring[i], ring[(i + 1) % len(ring)]
                    mids.append(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        tree = STRtree(mids)
        out = set()
        for q in self.roads.parts:
            if q["unpaved"] or q["line"].length < 10:
                continue
            dens = len(tree.query(q["line"].buffer(q["width"] / 2 + 15.0), predicate="contains")) / q["line"].length * 100.0
            if dens >= 4.0 or (q["cls"] in ("trunk", "trunk_link", "secondary", "tertiary") and dens >= 1.5):
                out.add(q["id"])
        return out

    def part_types(self):
        """Road part -> dominant zone profile key of the street-facing buildings within 15 m (>= 30 % of them), else absent."""
        zoned = [s for s in self.specs if s.get("char_type") and any(s["frontage"]) and not s.get("zone_flags")]
        if not zoned:
            return {}
        tree = STRtree([s["poly"].centroid for s in zoned])
        allc = STRtree([s["poly"].centroid for s in self.specs if any(s["frontage"])])
        out = {}
        for q in self.roads.parts:
            if q["unpaved"] or q["line"].length < 10:
                continue
            area = q["line"].buffer(q["width"] / 2 + 15.0)
            hits = tree.query(area, predicate="contains")
            total = len(allc.query(area, predicate="contains"))
            if len(hits) and total:
                cnt = defaultdict(int)
                for k in hits:
                    cnt[zoned[int(k)]["char_type"]] += 1
                best = max(sorted(cnt), key=lambda t: cnt[t])
                if cnt[best] >= 0.3 * total:
                    out[q["id"]] = best
        return out

    def wires(self):
        poles = POLE["poles"]
        by_part = defaultdict(list)
        for i, p in enumerate(poles):
            if self.private is not None and self.private.contains(Point(p["e"], p["n"])):
                continue
            by_part[p["part"]].append(i)
        bazaar = self.bazaar_parts()
        self.counts["bazaar_parts"] = len(bazaar)
        half = POLE["arm_half_m"] - 0.1
        slots = [(ARM_TOP, -half), (ARM_TOP, half), (ARM_TOP, -0.35), (ARM_TOP, 0.35), (ARM_LOW, -half), (ARM_LOW, half)]

        def attach(p, zoff, off, flip=1.0):
            a = np.asarray(p["arm_en"]) * flip
            return np.array([p["e"] + a[0] * off, p["n"] + a[1] * off, p["z_base"] + zoff + 0.08])

        def span(pa, pb, rng, n_main, bundle, flip=1.0, strands=(6, 13)):
            a2, b2 = (pa["e"], pa["n"]), (pb["e"], pb["n"])
            L = math.dist(a2, b2)
            if L < 3.0 or L > 65.0 or not self.clear_of_buildings(a2, b2):
                self.counts["spans_skipped"] += 1
                return
            self.counts["spans"] += 1
            segs = 6 if L > 15 else 4
            for zoff, off in slots[:n_main]:
                a, b = attach(pa, zoff, off), attach(pb, zoff, off, flip)
                sag = rng.uniform(0.02, 0.04) * L
                b[2] += rng.uniform(-0.06, 0.06)
                self.cable(lambda k, a=a, b=b, sag=sag: hang(a, b, sag * k, segs), rng.uniform(0.010, 0.016), 4, "main")
            if bundle:
                self.counts["bundle_spans"] += 1
                a0, b0 = attach(pa, 6.5 - 0.08, -0.2), attach(pb, 6.5 - 0.08, -0.2, flip)
                d = (b0 - a0)[:2] / max(L, 1e-6)
                side = np.array([-d[1], d[0], 0.0])
                base = rng.uniform(0.025, 0.035) * L
                for _ in range(int(rng.integers(*strands))):
                    ph, amp, dz = rng.uniform(0, 2 * math.pi), rng.uniform(0.04, 0.16), rng.uniform(-0.12, 0.12)
                    oa, ob = rng.uniform(-0.07, 0.07, 2), rng.uniform(-0.07, 0.07, 2)

                    def wig(t, ph=ph, amp=amp, dz=dz, oa=oa, ob=ob):
                        lat = oa[0] * (1 - t) + ob[0] * t + amp * np.sin(math.pi * t) * np.sin(3 * math.pi * t + ph)
                        vz = oa[1] * (1 - t) + ob[1] * t + dz * np.sin(math.pi * t)
                        return side[None, :] * lat[:, None] + np.array([0, 0, 1.0])[None, :] * vz[:, None]
                    s_ = base * rng.uniform(0.85, 1.15)
                    self.cable(lambda k, s_=s_, wig=wig: hang(a0, b0, s_ * k, 8, wig), rng.uniform(0.005, 0.009), 3, "bundle")

        ptype = self.part_types()
        ends = []
        for part, idx in by_part.items():
            idx.sort(key=lambda i: poles[i]["k"])
            rng = rng_of("wires", part)
            n_main = int(rng.integers(3, 7))
            P = PROFILES.get(ptype.get(part), FALLBACK)
            bz = part in bazaar or P["bundle"]  # zone roads (A1/A3) carry bundles too; A3 heavier
            if part not in bazaar and P["bundle"]:
                self.counts["bundle_parts_by_zone"] += 1
            for i, j in zip(idx[:-1], idx[1:]):
                if poles[j]["k"] == poles[i]["k"] + 1:
                    span(poles[i], poles[j], rng, n_main, bz, strands=P["strands"])
            ends += [(idx[0], part), (idx[-1], part)]
        # junction links: each end pole of a part to the nearest pole of another part within 35 m (top-arm cables only)
        pts = [Point(poles[i]["e"], poles[i]["n"]) for i, _ in ends]
        tree = STRtree(pts)
        done = set()
        for k, (i, part) in enumerate(ends):
            best = None
            for m in tree.query(pts[k].buffer(35.0)):
                j, pj = ends[m]
                if pj != part and i != j:
                    d = pts[k].distance(pts[m])
                    if d > 4.0 and (best is None or d < best[0]):
                        best = (d, j)
            if best and (min(i, best[1]), max(i, best[1])) not in done:
                j = best[1]
                done.add((min(i, j), max(i, j)))
                pa, pb = poles[i], poles[j]
                flip = 1.0 if np.dot(pa["arm_en"], pb["arm_en"]) >= 0 else -1.0
                self.counts["junction_links"] += 1
                span(pa, pb, rng_of("link", i, j), 3, False, flip)
        self.service_drops(poles, by_part)

    def service_drops(self, poles, by_part):
        """Single cable from a pole to ~40 % of street-facing buildings within 15 m, at ~2nd-floor height."""
        live = [i for idx in by_part.values() for i in idx]
        tree = STRtree([Point(poles[i]["e"], poles[i]["n"]) for i in live])
        for k, s in enumerate(self.specs):
            if s.get("canopy") or not any(s["frontage"]) or s["seed"] % 5 >= s["P"]["drop_fifths"]:  # generic: 2/5
                continue
            ring = s["ring"]
            edges = [LineString([ring[i], ring[(i + 1) % len(ring)]]) for i, f in enumerate(s["frontage"]) if f]
            fr = shapely.union_all(edges)
            m = tree.nearest(fr)
            p = poles[live[m]]
            pp = Point(p["e"], p["n"])
            if fr.distance(pp) > 15.0:
                continue
            q = shapely.ops.nearest_points(fr, pp)[0]
            c = np.asarray(s["poly"].centroid.coords[0])
            qa = np.array([q.x, q.y])
            out = qa - c
            qa = qa + out / max(np.linalg.norm(out), 1e-6) * 0.05
            if self.private is not None and self.private.contains(Point(*qa)):
                continue
            if not self.clear_of_buildings((p["e"], p["n"]), tuple(qa), skip=k, trim=0.3):
                continue
            top = s["floor_z"] + s["ground_h"] + (s["storeys"] - 1) * s["storey_h"]
            z2 = s["floor_z"] + s["ground_h"] + (0.8 if s["storeys"] > 1 else -0.35)  # ~2nd-floor height
            a = np.array([p["e"], p["n"], p["z_base"] + 7.0])
            L = float(np.linalg.norm(qa - a[:2]))
            if L < 1.5:
                continue
            sag = rng_of("drop", s["osm_id"]).uniform(0.01, 0.02) * L
            # a drop across the street is lifted toward the parapet until it clears the carriageway (else none)
            for zb in sorted({z2, min(max(z2, top - 2.2), top - 0.3), top - 0.3}):
                if zb < z2:
                    continue
                b = np.array([qa[0], qa[1], zb])
                if self.cable(lambda k_, a=a, b=b, sag=sag: hang(a, b, sag * k_, 4), 0.007, 4, "drop", count_fail=False):
                    self.counts["service_drops"] += 1
                    break
            else:
                self.counts["drops_skipped_low"] += 1

    # ---- shop fronts -----------------------------------------------------------------------------------------------
    @staticmethod
    def frame(a, u):
        o = np.array([u[1], -u[0]])  # outward normal of a CCW ring edge
        return lambda x, y, z: (a[0] + u[0] * x + o[0] * y, a[1] + u[1] * x + o[1] * y, z), o

    def box(self, t, W, x0, x1, y0, y1, z0, z1, slot, back=False, uv=None):
        """Axis box in a wall frame W(x along, y out, z); faces CCW from outside (u, o is left-handed in plan)."""
        u3 = np.subtract(W(1, 0, 0), W(0, 0, 0))
        o3 = np.subtract(W(0, 1, 0), W(0, 0, 0))
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        uvs = lambda w, h: [(0, h), (w, h), (w, 0), (0, 0)]
        front_uv = uv or uvs(dx, dz)
        t.quad(W(x0, y1, z0), W(x1, y1, z0), W(x1, y1, z1), W(x0, y1, z1), tuple(o3), front_uv, "SignAtlas" if uv else slot)
        if back:
            t.quad(W(x1, y0, z0), W(x0, y0, z0), W(x0, y0, z1), W(x1, y0, z1), tuple(-o3), uvs(dx, dz), slot)
        t.quad(W(x0, y0, z1), W(x0, y1, z1), W(x1, y1, z1), W(x1, y0, z1), (0, 0, 1), uvs(dx, dy), slot)
        t.quad(W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0), (0, 0, -1), uvs(dx, dy), slot)
        t.quad(W(x1, y1, z0), W(x1, y0, z0), W(x1, y0, z1), W(x1, y1, z1), tuple(u3), uvs(dy, dz), slot)
        t.quad(W(x0, y0, z0), W(x0, y1, z0), W(x0, y1, z1), W(x0, y0, z1), tuple(-u3), uvs(dy, dz), slot)
        return 10 + (2 if back else 0)

    def ptile(self, e, n):
        return self.prop_tiles[(int(math.floor(e / PROP_TILE_M)), int(math.floor(n / PROP_TILE_M)))]

    def outside_road(self, W, xs, ys, z=0.0):
        """True if every (x, y) footprint corner is off every carriageway and out of the no-go zones."""
        for x in xs:
            for y in ys:
                e, n, _ = W(x, y, z)
                if shapely.contains_xy(self.roads.carr, e, n) or self.blocked(e, n):
                    return False
        return True

    def shops(self, atlas):
        cols, rows = atlas["cols"], atlas["rows"]
        ncell = len(atlas["cells"])
        pad_u, pad_v = 3.0 / (cols * atlas["cell_px"][0]), 3.0 / (rows * atlas["cell_px"][1])

        def cell_uv(cell):
            return ((cell % cols) / cols + pad_u, (cell // cols) / rows + pad_v,
                    (cell % cols + 1) / cols - pad_u, (cell // cols + 1) / rows - pad_v)

        for k, s in enumerate(self.specs):
            if not s.get("shutters") or s.get("canopy"):
                continue
            P = s["P"]
            if P["sign_bay"] <= 0 and P["awning"] <= 0 and P["goods"] <= 0:
                self.counts["shops_suppressed_by_zone_flag"] += 1  # surface exception / institution extent
                continue
            ring = s["ring"]
            c = s["poly"].centroid
            if self.private is not None and self.private.contains(c):
                continue
            own_sign = bool(s.get("sign"))  # surveyed sign (render_signs.py) stays; no generic boards on that building
            floor = s["floor_z"]
            rs = s["seed"]
            upper = not own_sign and P["upper_sign"] > 0 and s["storeys"] >= 2 and (rs >> 5) % 100 < P["upper_sign"] * 100
            vertical = not own_sign and P["vertical_sign"] > 0 and s["storeys"] >= 2 and (rs >> 9) % 100 < P["vertical_sign"] * 100
            n = len(ring)
            for i in range(n):
                if not s["frontage"][i]:
                    continue
                a, b = np.asarray(ring[i]), np.asarray(ring[(i + 1) % n])
                L = float(np.linalg.norm(b - a))
                if L < 2.8:
                    continue
                u = (b - a) / L
                W, o = self.frame(a, u)
                # bays exactly as make_parts.py lays out the shutters
                nb = int(L // 3.05)
                w = 3.0 if nb >= 1 else 2.7
                nb = max(nb, 1)
                off = (L - nb * (w + 0.05)) / 2
                for j in range(nb):
                    x0 = off + j * (w + 0.05)
                    h = seed_of(rs, i, j)
                    mid = W(x0 + w / 2, 0, 0)
                    t = self.ptile(mid[0], mid[1])
                    bay_sign = P["sign_bay"] >= 1.0 or (h >> 20) % 100 < P["sign_bay"] * 100
                    if not own_sign and bay_sign and self.outside_road(W, (x0 + 0.05, x0 + w - 0.05), (SIGN_OUT + 0.02,)):
                        u0, v0, u1, v1 = cell_uv((rs + 7 * i + 13 * j) % ncell)
                        z0, z1 = floor + SIGN_Z0, floor + SIGN_Z1
                        xa, xb = x0 + 0.05, x0 + w - 0.05
                        self.counts["sign_tris"] += self.box(t, W, xa, xb, SIGN_OUT - 0.05, SIGN_OUT, z0, z1, "SignFrame", back=True,
                                                             uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
                        for xs in (xa + 0.25, xb - 0.29):  # two wall brackets
                            self.counts["sign_tris"] += self.box(t, W, xs, xs + 0.04, 0.0, SIGN_OUT - 0.05, z0 + 0.3, z0 + 0.36, "SignFrame")
                        self.counts["signs"] += 1
                        self.placed["props"].add(s["osm_id"])
                        if upper:  # stacked first-floor board below the window sills (A1 / A3 zones)
                            zu = floor + s["ground_h"] + 0.15
                            u0, v0, u1, v1 = cell_uv((rs + 7 * i + 13 * j + 29) % ncell)
                            self.counts["sign_tris"] += self.box(t, W, xa, xb, SIGN_OUT - 0.05, SIGN_OUT, zu, zu + 0.65, "SignFrame", back=True,
                                                                 uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
                            self.counts["upper_signs"] += 1
                    if h % 100 < P["awning"] * 100:  # tin / painted awning, sloping 1.1 m out over the shutter
                        y1 = 1.1
                        if self.outside_road(W, (x0, x0 + w), (y1,)):
                            slots = P["awning_slots"] or AWNINGS
                            slot = slots[(h >> 8) % len(slots)]
                            zw, zf = floor + 2.76, floor + 2.76 - 0.32
                            p = [W(x0, 0.02, zw), W(x0 + w, 0.02, zw), W(x0 + w, y1, zf), W(x0, y1, zf)]
                            nz = np.array([o[0] * 0.28, o[1] * 0.28, 1.0])
                            nz /= np.linalg.norm(nz)
                            # top: CCW from above -> wall-left, front-left, front-right, wall-right
                            t.quad(p[0], p[3], p[2], p[1], tuple(nz), [(0, 0), (0, y1), (w, y1), (w, 0)], slot)
                            t.quad(p[0], p[1], p[2], p[3], tuple(-nz), [(0, 0), (w, 0), (w, y1), (0, y1)], slot)
                            self.counts["awning_tris"] += 4 + self.box(t, W, x0, x0 + w, y1 - 0.02, y1, zf - 0.08, zf, slot)
                            self.counts["awnings"] += 1
                            self.placed["props"].add(s["osm_id"])
                    if (h >> 12) % 100 < P["goods"] * 100:  # goods outside the shop
                        rng = rng_of("goods", s["osm_id"], i, j)
                        if P["carts"] > 0 and (h >> 24) % 100 < P["carts"] * 100 and w >= 2.9:
                            if self.outside_road(W, (x0 + 0.1, x0 + 2.2), (0.4, 1.4)):  # hand cart with produce (A3 markets)
                                g = W(x0 + 1.4, 0.9, 0)
                                zg = self.roads.ground_z(self.ter, g[0], g[1])
                                self.counts["goods_tris"] += self.cart(t, W, x0 + 0.6, 0.45, zg, rng)
                                self.counts["carts"] += 1
                                self.counts["goods_shops"] += 1
                                self.placed["props"].add(s["osm_id"])
                                continue
                        if not self.outside_road(W, (x0, x0 + w), (0.3, 1.0)):
                            continue
                        x = x0 + 0.15
                        while x < x0 + w - 0.4:
                            bw, bd = rng.uniform(0.35, 0.6), rng.uniform(0.3, 0.5)
                            y = rng.uniform(0.35, 0.5)
                            g = W(x + bw / 2, y + bd / 2, 0)
                            zg = self.roads.ground_z(self.ter, g[0], g[1])
                            slot = CRATES[int(rng.integers(len(CRATES)))]
                            hgt = rng.uniform(0.25, 0.45)
                            for lvl in range(int(rng.integers(1, 4)) if slot != "Sack" else 1):
                                self.counts["goods_tris"] += self.box(t, W, x, x + bw, y, y + bd, zg + lvl * hgt, zg + (lvl + 1) * hgt - 0.01, slot)
                                self.counts["goods_boxes"] += 1
                            x += bw + rng.uniform(0.05, 0.4)
                        self.counts["goods_shops"] += 1
                        self.placed["props"].add(s["osm_id"])
                if vertical and i == next(q for q in range(n) if s["frontage"][q]) and L >= 3.0:
                    self.vertical_sign(W, floor + s["ground_h"], rs, cell_uv(rs % ncell), s["osm_id"])

    def vertical_sign(self, W, z_first, rs, uv, oid):
        """Projecting vertical board at the start of the first frontage edge, text rotated to read upward (A3 zones)."""
        x0, x1, y0, y1, z0, z1 = 0.32, 0.38, 0.15, 0.75, z_first + 0.25, z_first + 1.85
        if not self.outside_road(W, (x0, x1), (y0, y1)):
            return
        e, n, _ = W(x0, y1, 0)
        t = self.ptile(e, n)
        u0, v0, u1, v1 = uv
        self.counts["sign_tris"] += self.box(t, W, x0, x1, y0, y1, z0, z1, "SignFrame")
        u3 = np.subtract(W(1, 0, 0), W(0, 0, 0))
        fz = lambda z: u0 + (z - z0) / (z1 - z0) * (u1 - u0)  # text runs bottom -> top
        # +u face (viewer's left = +y): text top toward y1; -u face (viewer's left = -y): text top toward y0
        xf = x1 + 0.003
        t.quad(W(xf, y1, z0), W(xf, y0, z0), W(xf, y0, z1), W(xf, y1, z1), tuple(u3),
               [(fz(z0), v0), (fz(z0), v1), (fz(z1), v1), (fz(z1), v0)], "SignAtlas")
        xb = x0 - 0.003
        t.quad(W(xb, y0, z0), W(xb, y1, z0), W(xb, y1, z1), W(xb, y0, z1), tuple(-u3),
               [(fz(z0), v0), (fz(z0), v1), (fz(z1), v1), (fz(z1), v0)], "SignAtlas")
        self.counts["sign_tris"] += 4
        self.counts["vertical_signs"] += 1
        self.placed["props"].add(oid)

    def cart(self, t, W, x0, y0, zg, rng):
        """Simple hand cart (1.6 x 0.9 m bed at 0.75 m, two wheels, handles) heaped with crates/sacks."""
        n = 0
        bed = 0.75
        n += self.box(t, W, x0, x0 + 1.6, y0, y0 + 0.9, zg + bed - 0.06, zg + bed, "Sack")
        for yw in (y0 - 0.02, y0 + 0.86):
            n += self.box(t, W, x0 + 0.5, x0 + 1.1, yw, yw + 0.06, zg, zg + 0.6, "SignFrame")
        n += self.box(t, W, x0 + 1.55, x0 + 1.6, y0 + 0.4, y0 + 0.5, zg, zg + bed, "SignFrame")  # leg
        for yh in (y0 + 0.05, y0 + 0.79):
            n += self.box(t, W, x0 - 0.5, x0, yh, yh + 0.06, zg + bed - 0.05, zg + bed, "SignFrame")  # handles
        x = x0 + 0.05
        while x < x0 + 1.45:
            bw = rng.uniform(0.3, 0.5)
            slot = CRATES[int(rng.integers(len(CRATES)))]
            n += self.box(t, W, x, x + bw, y0 + 0.08, y0 + 0.82, zg + bed, zg + bed + rng.uniform(0.15, 0.35), slot)
            x += bw + 0.03
        return n

    # ---- parked two-wheelers ---------------------------------------------------------------------------------------
    def two_wheelers(self, order):
        M = {nm: i for i, nm in enumerate(order)}
        # one rng.choice draw per bike whatever the list: the vehicle pack changes models, never placements
        kinds = [(k, w) for k, w in vehicle_mix.TWO_WHEELERS if vehicle_mix.allowed(k) and k in M]
        names = [k for k, _ in kinds]
        pw = np.array([w for _, w in kinds])
        pw = pw / pw.sum()
        start = len(self.bikes)
        for k, s in enumerate(self.specs):
            if s.get("canopy") or not any(s["frontage"]):
                continue
            P = s["P"]
            if P["bikes_shop"][1] <= 0 and P["bikes_house"] <= 0:
                self.counts["bike_buildings_suppressed_by_zone_flag"] += 1  # surface exception extents
                continue
            shop = bool(s.get("shutters"))
            ring = s["ring"]
            n = len(ring)
            rng = rng_of("bikes", s["osm_id"])
            paint = rng_of("bike_paint", s["osm_id"])  # own stream: paints never shift the placements
            for i in range(n):
                if not s["frontage"][i]:
                    continue
                a, b = np.asarray(ring[i]), np.asarray(ring[(i + 1) % n])
                L = float(np.linalg.norm(b - a))
                if L < 3.0:
                    continue
                if shop:
                    want = max(2, int(round(L / 30.0 * rng.uniform(*P["bikes_shop"]))))  # generic 4-10 per 30 m
                elif rng.random() < P["bikes_house"]:  # generic 0.15
                    want = int(rng.integers(1, 3))
                else:
                    continue
                u = (b - a) / L
                W, o = self.frame(a, u)
                # distance from the wall to the carriageway straight out from the edge middle
                gap = None
                for d in np.arange(0.4, 12.0, 0.25):
                    e, nn, _ = W(L / 2, d, 0)
                    if shapely.contains_xy(self.roads.carr, e, nn):
                        gap = float(d)
                        break
                if gap is None:
                    gap = 2.6  # deep forecourt: park just in front of the shop
                # Road agent 2026-10-14: bikes stood on the footpath centre line and nosed into shops. Now they park at the
                # building side leaving >= FOOT_CLEAR_M of walkable footpath, nose OUT toward the road so a player can ride
                # off: 40-50 deg echelon on wide footpaths, parallel to the wall on narrower ones, otherwise at the road
                # edge (rear to the kerb) but only on carriageways >= MIN_PARK_ROAD_M wide.
                if gap >= BIKE_DEPTH_M + 0.15 + FOOT_CLEAR_M:
                    mode, y, pitch = "echelon", 0.15 + BIKE_DEPTH_M / 2, 1.2
                elif gap >= 0.75 + BIKE_WIDTH_M / 2 + FOOT_CLEAR_M:
                    mode, y, pitch = "parallel", 0.75, 2.2  # centre 0.75 m off the wall (in_building keeps 0.6 m)
                else:
                    mode, y, pitch = "kerbside", gap + 0.85, 1.2
                kerbside = mode == "kerbside"
                slots = np.arange(0.7, L - 0.6, pitch)
                if len(slots) == 0:
                    continue
                pick = np.sort(rng.choice(slots, size=min(want, len(slots)), replace=False))
                side = 1.0 if rng.random() < 0.5 else -1.0  # whole row leans the same way
                for x in pick:
                    e, nn, _ = W(float(x), y, 0)
                    if self.blocked(e, nn) or self.in_building(e, nn, 0.6):
                        self.counts["bikes_rejected"] += 1
                        continue
                    on_road = bool(shapely.contains_xy(self.roads.carr, e, nn))  # edges are not always parallel to the kerb
                    if on_road and (self.roads.centre_dist(e, nn) < 2.6 or self.roads.carr_edge.distance(Point(e, nn)) > 1.4):
                        self.counts["bikes_rejected"] += 1
                        continue
                    if on_road and self.roads.carr_width(e, nn) < MIN_PARK_ROAD_M:
                        self.counts["bikes_rejected_narrow_road"] += 1  # a bike in a narrow lane blocks it
                        continue
                    if kerbside and not on_road:
                        self.counts["bikes_rejected_no_room"] += 1  # footpath too narrow and no carriageway here
                        continue
                    phi_deg = rng.uniform(40, 50) if mode != "parallel" else rng.uniform(0, 8)
                    phi = math.radians(phi_deg)
                    head = u * side * math.cos(phi) + o * math.sin(phi)  # nose out toward the road
                    yaw = math.degrees(math.atan2(head[0], head[1])) + rng.uniform(-6, 6)
                    nm = pick_bike(names[rng.choice(len(names), p=pw)], paint)  # ~40 % stock black / silver
                    if nm in LONG_Y:
                        yaw -= 90.0
                    z = self.roads.ground_z(self.ter, e, nn)
                    self.bikes.append((nn * 100.0, e * 100.0, z * 100.0, yaw, 1.0, float(M[nm])))
                    self.counts["bikes_kerbside" if on_road else "bikes_footpath_" + mode] += 1
                    self.counts["bikes_at_shops" if shop else "bikes_at_houses"] += 1
                    self.placed["bikes"].add(s["osm_id"])
        # rare extras (Perkoz): swap a handful of the motorbikes city-wide, deterministic
        rr = rng_of("rare_bikes")
        moto = [i for i in range(start, len(self.bikes)) if order[int(self.bikes[i][5])] != "Bicycle"]
        for nm, k in vehicle_mix.rare_bikes().items():
            if nm not in M:
                continue
            for i in rr.permutation(moto)[:k]:
                b = self.bikes[i]
                yaw = b[3] + (90.0 if order[int(b[5])] in LONG_Y else 0.0)  # new meshes face +X
                self.bikes[i] = (b[0], b[1], b[2], yaw, b[4], float(M[nm]))
                moto.remove(i)
                self.counts["bikes_rare_" + nm] += 1


def write_tiles(tiles, prefix, tile_m, cull_m):
    out = []
    for (tx, ty), t in sorted(tiles.items()):
        if not t.tri:
            continue
        name = f"{prefix}_{tx + 100:03d}_{ty + 100:03d}"
        path = os.path.join(GM, name + ".gmesh")
        t.write(path)
        out.append({"name": name, "path": path, "tris": len(t.tri), "verts": len(t.pos), "tile_m": tile_m,
                    "cull_cm": cull_m * 100.0})
    return out


def main():
    # Whole-operation preflight BEFORE parking/removing any existing output.
    c = Clutter()
    os.makedirs(GM, exist_ok=True)
    stale = [os.path.join(GM, f) for f in os.listdir(GM) if f.endswith(".gmesh")]
    stale += [os.path.join(CL, f) for f in ("bikes.ginst", "index.json") if os.path.exists(os.path.join(CL, f))]
    if stale:  # never delete: park the previous run's outputs
        import time
        dst = os.path.join(gp(".trash"), "clutter_" + time.strftime("%Y%m%d_%H%M%S"))
        os.makedirs(dst, exist_ok=True)
        for f in stale:
            shutil.move(f, os.path.join(dst, os.path.basename(f)))
    atlas = json.load(open(os.path.join(ATLAS_DIR, "sign_atlas.json"), encoding="utf-8"))
    order = json.load(open(os.path.join(SOUT, "street_meshes.json")))
    c.wires()
    c.shops(atlas)
    c.two_wheelers(order)
    import make_market  # open-air markets of Data/markets.json (stalls into the prop tiles, parked scooters / e-rickshaws)
    make_market.populate(c, order)
    wires = write_tiles(c.wire_tiles, "W", WIRE_TILE_M, WIRE_CULL_M)
    props = write_tiles(c.prop_tiles, "P", PROP_TILE_M, PROP_CULL_M)
    arr = np.asarray(c.bikes, dtype="<f4").reshape(-1, 6)
    bpath = os.path.join(CL, "bikes.ginst")
    with open(bpath, "wb") as fh:
        fh.write(b"GINS")
        fh.write(struct.pack("<II", 1, len(arr)))
        fh.write(arr.tobytes())
    counts = dict(sorted(c.counts.items()))
    counts["wire_tris"] = sum(t["tris"] for t in wires)
    counts["prop_tris"] = sum(t["tris"] for t in props)
    counts["bikes"] = len(arr)
    counts["min_wire_clearance_over_road_m"] = round(c.min_clear, 2)
    json.dump({"_source": "Tools/make_clutter.py (street clutter pass); checks: Tools/test_clutter.py",
               "wire_tiles": wires, "prop_tiles": props, "sign_atlas": os.path.join(ATLAS_DIR, "sign_atlas.png"),
               "bikes": {"ginst": bpath, "meshes": order, "count": len(arr), "cull_cm": BIKE_CULL_M * 100.0},
               "counts": counts, "placed_by_building": {k: sorted(v) for k, v in sorted(c.placed.items())}}, open(os.path.join(CL, "index.json"), "w"), indent=1)
    print(f"clutter: {len(wires)} wire tiles, {len(props)} prop tiles")
    print("clutter counts:", json.dumps(counts))


if __name__ == "__main__":
    main()
