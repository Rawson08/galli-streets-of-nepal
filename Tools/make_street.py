"""Street dressing from butwal_data -> Data/street.ginst (+ Data/street_meshes.json naming the mesh index order).

Uses the normalised CC-BY assets in Data/assets_norm (see CREDITS.md):
- parked vehicles on the left kerb side of paved roads (Nepal drives on the left), aligned with the road, front along
  the traffic direction; not in make_clutter's no-go zones (junctions, medians, underpass cut, bus-park yard, private
  zone). Hatchbacks / motorbikes in the paint variants of Tools/make_paint_variants.py (run it first)
- electric poles every ~40 m beside paved roads, 0.3-0.6 m beyond the kerb / footpath edge, clear of every
  carriageway, footpath, building footprint and no-go zone (PoleSites; skipped when no site within 4 m along the road)
- rolling shutters on street-facing ground floors of commercial / bazaar buildings
- a row of buses at the Butwal Bus Park landmark (second row: Viking / Bus Simulator India buses)
- vehicle pack (Tools/make_vehicles.py, mix in Tools/vehicle_mix.py): small hatchbacks, SUVs, sedans, autos (x3 near the
  bus park / markets), trucks and buses (mostly on trunk roads), a few emergency vehicles; rare extras (Cuda, MX-5s,
  kit roadster) a handful each city-wide; personal-use (NonCommercial) models only when Data/vehicles_config.json
  include_personal is true. Same kerb / no-go rules as before (half-length per category for the end checks).
Static, instanced, no traffic logic. Ground z from the landscape lattice / road centreline.
Run: python -I Tools/make_street.py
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
import struct
import sys

import numpy as np

_FI = gp("Data/facades/index.json")
FACADE_IDS = {it["osm_id"] for it in json.load(open(_FI))} if os.path.exists(_FI) else set()  # buildings with their own model
import shapely
from shapely.geometry import LineString, shape
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontage  # noqa: E402
import footprint_clips  # noqa: E402
from make_meshes import Terrain, DATA, OUT, ROAD_LIFT, UNPAVED, offset_line  # noqa: E402
SOUT = os.environ.get("GALLI_STREET_OUT") or OUT  # env: scratch runs while UE reads Data
from make_paint_variants import BIKE_VARIANTS, VARIANT_NAMES, pick_bike, pick_hatchback  # noqa: E402
import vehicle_mix  # noqa: E402
from make_vehicles import NAMES as VEHICLE_NAMES  # noqa: E402  (append-only list)

# Variants are appended so the indices of the original twelve meshes (street.ginst / bikes.ginst) never move.
MESHES = ["Pulsar135", "TVS_Apache", "Bolero", "HiAce", "BoleroCamper", "AutoRickshaw", "Bicycle", "TataTruck",
          "Tractor", "ElectricPole", "RollingShutter", "IndianBus"] + VARIANT_NAMES + VEHICLE_NAMES
M = {n: i for i, n in enumerate(MESHES)}
# Parked mix (weights) and the half-width (m) used to keep each vehicle inside the carriageway edge.
# Hatchback (the kit's Alto K10-class, 1.79 m over mirrors): the commonest private car, ~1 in 4 parked four-wheelers.
# Vehicle pack 2026-10-13: "cat:<category>" kinds draw a model from vehicle_mix.POOLS (trunk roads: trucks / buses x3,
# near AUTO_SPOTS: autos x3; buses only on trunk roads).
PARK = [("bikes", 40, 0.5), ("Bolero", 6, 1.0), ("HiAce", 4, 1.3), ("BoleroCamper", 4, 1.25), ("AutoRickshaw", 3, 0.75),
        ("Bicycle", 6, 0.3), ("TataTruck", 2, 1.25), ("Tractor", 2, 1.1), ("Hatchback", 8, 0.9)] + [
    ("cat:" + c, w, vehicle_mix.HALF_W[c]) for c, w in (("small", 22), ("sedan", 3), ("suv", 10), ("van", 2), ("auto", 5),
                                                         ("goods3w", 2), ("truck", 2), ("bus", 1), ("emergency", 0.6))]
# Long axis of each imported mesh in UE (from the import log sizes): "Y" meshes need -90 deg so their long axis
# follows the requested yaw (UE yaw 0 = +X = north).
# Hatchback_* (front +X) and TVS_Apache_* are long along UE X.
LONG_Y = {"Bolero", "BoleroCamper", "IndianBus", "AutoRickshaw", "HiAce", "Tractor", "ElectricPole"} | set(BIKE_VARIANTS["Pulsar135"])
PAVED_PARK = {"residential", "tertiary", "secondary", "unclassified", "service", "living_street", "trunk", "trunk_link"}


def along(xy, step, margin):
    """Points every `step` m along a polyline, skipping `margin` m at both ends; yields (point, unit direction)."""
    seg = np.diff(xy, axis=0)
    L = np.linalg.norm(seg, axis=1)
    cum = np.r_[0, np.cumsum(L)]
    for s in np.arange(margin, cum[-1] - margin, step):
        i = min(np.searchsorted(cum, s, side="right") - 1, len(L) - 1)
        if L[i] < 1e-6:
            continue
        t = (s - cum[i]) / L[i]
        yield xy[i] + seg[i] * t, seg[i] / L[i], i


POLE_EDGE_M = (0.45, 0.3, 0.6)  # pole axis this far beyond the kerb / footpath outer edge (verge / frontage side)
POLE_SLIDE_M = (0.0, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 4.0, -4.0)  # search along the road before giving up on a pole
POLE_CARR_CLEAR_M, POLE_FOOT_CLEAR_M, POLE_BLDG_CLEAR_M = 0.3, 0.25, 0.25


def prime_footprints():
    """Playtest 2026-10-15 (poles): with a stale Data/footpaths_auto.json, road_profile.footprints() ->
    footprint_clips.carriageways -> apply_level_overrides -> footpaths.assign -> footprints() recursed without end.
    Build the footprint union once with the footpath table stubbed (carriageway polygons do not depend on it), so the
    following apply_profile computes and caches the real table. No-op when the cache is fresh."""
    import footpaths
    import road_profile
    key = footpaths._stamp(road_profile.DATA)
    try:
        fresh = json.load(open(footpaths.CACHE, encoding="utf-8")).get("stamp") == key
    except (OSError, ValueError):
        fresh = False
    if fresh or key in footpaths._MEMO:
        return
    footpaths._MEMO[key] = {}
    try:
        road_profile.footprints()
    finally:
        footpaths._MEMO.pop(key, None)


def road_width(p):
    """Kerb-to-kerb width as roads_v2 draws it."""
    return float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.0)


class PoleSites:
    """Where an electric pole may stand: clear of EVERY drawn carriageway (all classes, bridges, the straight-passage
    polygon; same widths as roads_v2), of all footpaths, of building footprints (road_profile.footprints), of the
    clutter no-go zones (junctions, islands, medians, flares / footbridges, passages, stairs, bus park) and of the
    overpass cut. Playtest 2026-10-15: "those electric poles are out of place, sitting on lanes"."""

    def __init__(self, feats, no_go, cut, ter):
        import road_profile
        carr, foot = [], []
        for f in feats:
            p = f["properties"]
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            cl = cl[np.r_[True, np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1) > 0.05]]
            if len(cl) < 2:
                continue
            width = road_width(p)
            line = LineString(cl[:, :2])
            carr.append(line.buffer(width / 2, cap_style="flat", join_style="round"))
            if p.get("_passage_polygon_local_m"):
                carr.append(shapely.Polygon(p["_passage_polygon_local_m"]))
            fw = p.get("footpath_widths_m") or [0, 0]
            for side in range(2):
                w = float(fw[side] or 0) if side < len(fw) else 0.0
                if w > 0:
                    sg = 1 if side == 0 else -1
                    outer = line.buffer(sg * (width / 2 + w), single_sided=True, join_style="round")
                    inner = line.buffer(sg * width / 2, single_sided=True, join_style="round")
                    foot.append(outer.difference(inner))
        fp = road_profile.footprints()
        self.trees = [(STRtree(carr), POLE_CARR_CLEAR_M),
                      (STRtree([g for g in foot if not g.is_empty]), POLE_FOOT_CLEAR_M),
                      (STRtree(list(shapely.get_parts(fp)) if not fp.is_empty else []), POLE_BLDG_CLEAR_M)]
        self.no_go, self.cut, self.ter = no_go, cut, ter

    def ok(self, e, n):
        if not self.ter.inside(e, n) or shapely.contains_xy(self.no_go, e, n) or \
                (self.cut is not None and shapely.contains_xy(self.cut, e, n)):
            return False
        pt = shapely.Point(e, n)
        return all(len(t.query(pt, predicate="dwithin", distance=d)) == 0 for t, d in self.trees)


def at(xy, cum, s):
    """(point, unit direction) at arc length s along a polyline (clamped)."""
    s = min(max(s, 0.0), cum[-1])
    i = min(max(int(np.searchsorted(cum, s, side="right")) - 1, 0), len(xy) - 2)
    seg = xy[i + 1] - xy[i]
    L = float(np.linalg.norm(seg))
    if L < 1e-6:
        return None, None
    return xy[i] + seg * ((s - cum[i]) / L), seg / L


def main():
    ter = Terrain()
    rng = np.random.default_rng(31)
    paint = np.random.default_rng(37)  # own stream for paint variants
    recs = []
    cut = None  # set once roads are loaded
    counts = {}

    def put(name, e, n, z, yaw_deg, scale=1.0):
        """yaw_deg = desired direction of the mesh's LONG axis. Returns False when the prop was not placed."""
        if not ter.inside(e, n):
            return False
        if cut is not None and shapely.contains_xy(cut, e, n):
            return False  # nothing stands in an overpass retaining-wall cut (road_profile.cut_corridors)
        if name in LONG_Y:
            yaw_deg -= 90.0
        recs.append((n * 100.0, e * 100.0, z * 100.0, yaw_deg, scale, float(M[name])))
        counts[name] = counts.get(name, 0) + 1
        return True

    def yaw_of(d):
        # UE yaw: 0 = +X (north), 90 = +Y (east). d is (east, north).
        return math.degrees(math.atan2(d[0], d[1]))

    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    import road_profile  # smoothed z, as drawn by roads_v2 / carved by make_terrain
    prime_footprints()
    road_profile.apply_profile(roads)
    cut = road_profile.cut_corridors(roads)
    from make_clutter import MIN_PARK_ROAD_M, Roads, no_go_zones  # same no-go zones as the clutter pass (PRIVATE zone never printed)
    no_go = no_go_zones(Roads(ter))[0]
    sites = PoleSites(roads, no_go, cut, ter)
    pole_stats = {"placed": 0, "moved": 0, "other_side": 0, "skipped_no_site": 0}
    skipped = 0
    names = [p[0] for p in PARK]
    w0 = np.array([p[1] for p in PARK], float)
    L_ = json.load(open(os.path.join(DATA, "landmarks.json"), encoding="utf-8"))["confirmed_landmarks"]
    spots = np.array([it["position_local_m"][:2] for it in L_ if it["id"] in vehicle_mix.AUTO_SPOTS], float).reshape(-1, 2)
    car_slots = []  # (rec index, category) of parked small cars / sedans: rare extras replace a few of them

    def weights(trunk, pt):
        """Category weights for one parking slot: heavy vehicles on trunk roads, autos near markets / the bus park."""
        w = w0.copy()
        for i, nm in enumerate(names):
            if nm in ("cat:truck", "TataTruck") and trunk:
                w[i] *= 3.0
            if nm == "cat:bus":
                w[i] *= 3.0 if trunk else 0.0
            if nm in ("cat:auto", "AutoRickshaw", "cat:goods3w") and len(spots) and \
                    np.min(np.hypot(*(spots - pt).T)) < vehicle_mix.AUTO_SPOT_M:
                w[i] *= 3.0
        return w / w.sum()
    road_lines = []
    poles = []  # Data/street_poles.json: per road part, poles in order along it (make_clutter.py strings wires between them)
    for f in roads:
        p = f["properties"]
        cl = np.asarray(p["centreline_local_m"], float)
        if len(cl) < 2 or p.get("bridge"):
            continue
        cls = p["class"]
        width = float(p.get("kerb_to_kerb_section_width_m") or 3.0)
        road_lines.append(LineString(cl[:, :2]))
        if cls in UNPAVED:
            continue
        lift = ROAD_LIFT.get(cls, 0.04)
        xy = cl[:, :2]
        # parked vehicles
        if cls in PAVED_PARK and width >= MIN_PARK_ROAD_M:  # was 4.5 m: parked cars blocked narrow lanes (2026-10-14)
            density = 0.25 if cls.startswith("trunk") else 0.4
            for pt, d, i in along(xy, 22.0, 15.0):
                if rng.random() > density:
                    continue
                kind = names[rng.choice(len(names), p=weights(cls.startswith("trunk"), pt))]
                half = dict((p_[0], p_[2]) for p_ in PARK)[kind]
                left = np.array([-d[1], d[0]])
                side = 1 if (p.get("oneway") in ("yes", "true", "1") or rng.random() < 0.5) else -1
                off = width / 2 - half - 0.25
                if off <= 0.3:
                    continue
                pos = pt + left * side * off
                z = max(cl[i, 2], float(ter.z(pos[0], pos[1]))) + lift
                yaw = yaw_of(d if side > 0 else -d)
                if kind == "bikes":
                    for k in range(int(rng.integers(1, 4))):
                        bp = pos - d * (k * 1.1) * (1 if side > 0 else -1)
                        nm = pick_bike(["Pulsar135", "TVS_Apache"][int(rng.integers(2))], paint)
                        ya = yaw + 70 * side + rng.uniform(-10, 10)
                        if shapely.contains_xy(no_go, bp[0], bp[1]):
                            skipped += 1
                            continue
                        put(nm, bp[0], bp[1], z, ya)
                else:
                    ya = yaw + rng.uniform(-3, 3)
                    hl = 2.2
                    cat = None
                    if kind == "Hatchback":
                        kind = pick_hatchback(paint)
                    elif kind.startswith("cat:"):
                        cat = kind[4:]
                        kind = vehicle_mix.pick(cat, paint)  # own stream: the model choice never shifts placements
                        hl = max(hl, vehicle_mix.HALF_L[cat])
                    ends = [pos + d * s_ for s_ in (-hl, 0.0, hl)]  # rear, middle, front of a vehicle-length
                    if shapely.contains_xy(no_go, [q[0] for q in ends], [q[1] for q in ends]).any():
                        skipped += 1
                        continue
                    if put(kind, pos[0], pos[1], z, ya) and cat in ("small", "sedan"):
                        car_slots.append((len(recs) - 1, cat))
        # electric poles every 40 m on the left side, POLE_EDGE_M beyond the kerb / footpath outer edge, never on any
        # carriageway / footpath / footprint / no-go zone: slide up to 4 m along the road, then try the right side,
        # else skip. arm_en stays the road's left normal on both sides (cross-arms across the road; wires unchanged).
        fws = p.get("footpath_widths_m") or [0, 0]
        wk = road_width(p)
        cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        for k, s0 in enumerate(np.arange(8.0, cum[-1] - 8.0, 40.0)):
            site = None
            for side in (0, 1):
                fw = float(fws[side] or 0) if side < len(fws) else 0.0
                for ds in POLE_SLIDE_M:
                    pt, d = at(xy, cum, s0 + ds)
                    if pt is None:
                        continue
                    left = np.array([-d[1], d[0]])
                    for ex in POLE_EDGE_M:
                        pos = pt + left * (1 if side == 0 else -1) * (wk / 2 + fw + ex)
                        if sites.ok(pos[0], pos[1]):
                            site = (pos, left, side, ds)
                            break
                    if site:
                        break
                if site:
                    break
            if site is None:
                pole_stats["skipped_no_site"] += 1
                continue
            pos, left, side, ds = site
            zb = float(ter.z(pos[0], pos[1])) - 0.3
            if put("ElectricPole", pos[0], pos[1], zb, yaw_of(left)):
                pole_stats["placed"] += 1
                pole_stats["moved"] += int(ds != 0.0)
                pole_stats["other_side"] += side
                poles.append({"part": p.get("part_id"), "class": cls, "k": k, "e": round(float(pos[0]), 3),
                              "n": round(float(pos[1]), 3), "z_base": round(zb, 3),
                              "arm_en": [round(float(left[0]), 5), round(float(left[1]), 5)]})

    # rolling shutters on street-facing ground floors of commercial / bazaar buildings
    tree = STRtree(road_lines)
    B = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    for f in B:
        p = f["properties"]
        if p.get("straddles_road_centreline") or p.get("osm_id") in ("w984178175",) or p.get("osm_id") in FACADE_IDS:  # kits / facades
            continue
        if p.get("use") != "commercial_residential" and p.get("style") != "glass_ACP_bazaar_RCC":
            continue
        g, _ = footprint_clips.clip_feature_geom(p)  # Data/footprint_clips.json (underpass passage etc.)
        poly = max(getattr(g, "geoms", [g]), key=lambda x: x.area) if g is not None and not g.is_empty else None
        if poly is None or poly.geom_type != "Polygon":
            continue
        ring = np.asarray(poly.exterior.coords)
        if shapely.is_ccw(poly.exterior) is False:
            ring = ring[::-1]
        floor = frontage.building_z(p)[1]  # Data/frontage_z.json when present
        for a, b in zip(ring[:-1], ring[1:]):
            L = float(np.hypot(*(b - a)))
            if L < 3.2:
                continue
            mid = (a + b) / 2
            out = np.array([(b - a)[1], -(b - a)[0]]) / L  # outward normal of a CCW ring
            probe = shapely.Point(mid + out * 6.0)
            near = tree.query(probe.buffer(6.0))
            if len(near) == 0:
                continue
            n_sh = int(L // 3.2)
            start = (L - n_sh * 3.0) / 2
            u = (b - a) / L
            for k in range(n_sh):
                c = a + u * (start + 1.5 + k * 3.0) + out * 0.17
                put("RollingShutter", c[0], c[1], floor, yaw_of(u))

    # rare extras: a handful each city-wide, swapped in for parked small cars / sedans (deterministic)
    rare_rng = np.random.default_rng(41)
    free = list(range(len(car_slots)))
    for nm, k in vehicle_mix.rare_cars().items():
        for j in rare_rng.permutation(free)[:k]:
            ri = car_slots[j][0]
            old = MESHES[int(recs[ri][5])]
            recs[ri] = recs[ri][:5] + (float(M[nm]),)
            counts[old] -= 1
            counts[nm] = counts.get(nm, 0) + 1
            free.remove(j)

    # buses at the bus park landmark: the original IndianBus row, then a row of the vehicle-pack buses
    bp = next((it for it in L_ if it["id"] == "bus_park"), None)
    if bp:
        e0, n0 = bp["position_local_m"][:2]
        for r in range(2):
            for c in range(5):
                e, n = e0 - 14 + c * 4.0, n0 - 8 + r * 15.0
                bus = "IndianBus" if r == 0 else vehicle_mix.pick("bus", paint)
                put(bus, e, n, float(ter.z(e, n)), 0.0 + rng.uniform(-2, 2))  # long axis north-south

    a = np.asarray(recs, dtype="<f4")
    with open(os.path.join(SOUT, "street.ginst"), "wb") as fh:
        fh.write(b"GINS")
        fh.write(struct.pack("<II", 1, len(a)))
        fh.write(a.tobytes())
    json.dump(MESHES, open(os.path.join(SOUT, "street_meshes.json"), "w"), indent=1)
    # ElectricPole mesh (Data/assets_norm, 9 m): cross-arms 1.78 m wide at 7.4 m and 8.3 m above its base, across the road.
    json.dump({"_source": "make_street.py; z_base = pole mesh base (terrain - 0.3 m); arm_en = cross-arm direction (east, north)",
               "pole_h_m": 9.0, "arm_z_m": [7.4, 8.3], "arm_half_m": 0.85, "poles": poles},
              open(os.path.join(SOUT, "street_poles.json"), "w"), indent=0)
    print(f"street props: {len(a):,} {counts}; parked vehicles skipped in no-go zones: {skipped}")
    print(f"electric poles: {pole_stats}")


if __name__ == "__main__":
    main()
