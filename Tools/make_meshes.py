"""Butwal roads / buildings / water -> tiled .gmesh files for UGalliEditorLibrary::CreateStaticMeshFromGMesh.

Geometry is built in right-handed local metres (east, north, up) with counter-clockwise outward faces and written
in UE axes (X = north, Y = east, Z = up, cm). The axis swap mirrors the winding to clockwise, which is UE's front face.
Run: python -I Tools/make_meshes.py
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
from collections import defaultdict

import numpy as np
import shapely
from shapely.geometry import shape, Polygon, MultiPolygon

import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
OUT = gp("Data")
MESH_DIR = os.path.join(OUT, "gmesh")
TILE_M = 500.0

# Material slots (names are matched by ue_build_world.py).
PASTEL_SLOTS = [f"Wall_Pastel{i}" for i in range(6)]
SLOTS = ["Road", "RoadMinor", "Track", "Footpath", "BridgeDeck", "BridgeSide",
         *PASTEL_SLOTS, "Wall_OldBrick", "Wall_Bazaar", "Roof", "Water", "RiverBed",
         "ConcretePale", "MetalDark", "MetalGrey", "SolarPanel", "IslandGrass", "Bronze", "PedestalOchre", "StoneDark", "StatueGrey", "Garland",
         "KerbYellow", "LampHead", "BandRed", "BandWhite", "BandBlue", "AdBox", "PoliceBlue", "SignWhite", "RoofTin", "BenchBrown", "SeatTeal", "ConeOrange", "GateGreen", "MapPanel", "Kerb"]
# Road parts replaced by a detailed kit (make_bridge.py) instead of the generic ribbon.
SKIP_PART_IDS = {"27032646_0", "1457963589_0"}  # Tinau and Danav River bridge kits (make_bridge.py)
# OSM building footprints replaced by detailed kits: w984178175 = Traffic Chowk community police room (26 m2, data gave 22 m height).
SKIP_BUILDING_IDS = {"w984178175"}
# OSM footprints whose centroid falls on a modelled Jitgadhi feature (make_jitgadhi): (centre east, north, radius m).
JITGADHI_CLEAR = [(-655.0, 168.0, 16.5), (-695.0, 144.0, 8.0), (-675.0, 182.0, 6.0), (-640.0, 205.0, 13.0), (-655.0, 199.0, 5.0)]
SLOT = {n: i for i, n in enumerate(SLOTS)}
STYLE_SLOT = {"pastel_RCC_flat_roof_brick_infill": None,  # one of PASTEL_SLOTS per building
              "old_RCC_brick_with_balconies": "Wall_OldBrick",
              "glass_ACP_bazaar_RCC": "Wall_Bazaar"}
ROAD_LIFT = {"trunk": 0.10, "trunk_link": 0.09, "secondary": 0.09, "tertiary": 0.08, "unclassified": 0.07,
             "residential": 0.06, "living_street": 0.06, "service": 0.05, "rest_area": 0.05}
UNPAVED = {"track", "path", "footway", "steps"}
# Playtest 2026-10-14: asphalt-tagged OSM tracks (29 km) rendered as gravel. Surface tag wins over class.
PAVED_SURFACES = {"asphalt", "paved", "concrete", "paving_stones", "concrete:plates", "sett"}
PASTELS = [(236, 214, 176), (214, 226, 200), (240, 200, 190), (205, 220, 235), (245, 235, 205),
           (226, 200, 225), (250, 250, 245), (230, 180, 140), (200, 230, 225)]


class Terrain:
    """Bilinear sampler over the exact landscape lattice written by make_terrain.py."""

    def __init__(self):
        m = json.load(open(os.path.join(OUT, "butwal_height.meta.json")))
        self.m = m
        sx, sy = m["size_x_north"], m["size_y_east"]
        a = np.fromfile(m["raw"], dtype="<u2").reshape(sy, sx).astype(np.float64)  # [east, north]
        lz, zs = m["location_cm"][2], m["scale"][2]
        self.h = (lz + (a - 32768.0) * zs / 128.0) / 100.0
        self.n0 = m["local_bounds_m"]["north"][0]
        self.e0 = m["local_bounds_m"]["east"][0]

    def z(self, e, n):
        e = np.asarray(e, dtype=np.float64) - self.e0
        n = np.asarray(n, dtype=np.float64) - self.n0
        e = np.clip(e, 0, self.h.shape[0] - 1.001)
        n = np.clip(n, 0, self.h.shape[1] - 1.001)
        ie, inn = np.floor(e).astype(int), np.floor(n).astype(int)
        fe, fn = e - ie, n - inn
        h = self.h
        return ((h[ie, inn] * (1 - fe) + h[ie + 1, inn] * fe) * (1 - fn)
                + (h[ie, inn + 1] * (1 - fe) + h[ie + 1, inn + 1] * fe) * fn)

    def inside(self, e, n):
        b = self.m["local_bounds_m"]
        return b["east"][0] <= e <= b["east"][1] and b["north"][0] <= n <= b["north"][1]


class Tile:
    def __init__(self, slots=None):
        """slots: material slot names of this tile (default SLOTS); make_clutter.py writes tiles with its own short list."""
        self.pos, self.nrm, self.uv, self.col, self.tri, self.mat = [], [], [], [], [], []
        self.slots = SLOTS if slots is None else list(slots)
        self.slot_index = SLOT if slots is None else {n: i for i, n in enumerate(self.slots)}

    def vert(self, p, nrm, uv, col=(255, 255, 255)):
        self.pos.append(p)
        self.nrm.append(nrm)
        self.uv.append(uv)
        self.col.append(col)
        return len(self.pos) - 1

    def add_tri(self, a, b, c, slot):
        self.tri.append((a, b, c))
        self.mat.append(self.slot_index[slot])

    def quad(self, p0, p1, p2, p3, nrm, uvs, slot, col=(255, 255, 255)):
        """p0..p3 counter-clockwise seen from the normal side (right-handed east/north/up)."""
        i = [self.vert(p, nrm, uv, col) for p, uv in zip((p0, p1, p2, p3), uvs)]
        self.add_tri(i[0], i[1], i[2], slot)
        self.add_tri(i[0], i[2], i[3], slot)

    def write(self, path):
        P = np.asarray(self.pos, dtype=np.float64)  # east, north, up (m)
        lo, hi = P.min(0), P.max(0)
        piv = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        rel = (P - piv) * 100.0
        ue_pos = np.stack([rel[:, 1], rel[:, 0], rel[:, 2]], 1).astype("<f4")
        N = np.asarray(self.nrm, dtype=np.float64)
        ue_n = np.stack([N[:, 1], N[:, 0], N[:, 2]], 1).astype("<f4")
        uv = np.asarray(self.uv, dtype="<f4")
        col = np.asarray(self.col, dtype=np.uint8)
        col = np.concatenate([col, np.full((len(col), 1), 255, np.uint8)], 1)
        vrec = np.zeros(len(P), dtype=[("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("c", "u1", 4)])
        vrec["p"], vrec["n"], vrec["uv"], vrec["c"] = ue_pos, ue_n, uv, col
        with open(path, "wb") as f:
            f.write(b"GMSH")
            f.write(struct.pack("<IIII", 1, len(P), len(self.tri), len(self.slots)))
            f.write(struct.pack("<ddd", piv[1] * 100.0, piv[0] * 100.0, piv[2] * 100.0))
            for s in self.slots:
                b = s.encode("utf-8")
                f.write(struct.pack("<H", len(b)))
                f.write(b)
            f.write(vrec.tobytes())
            f.write(np.asarray(self.tri, dtype="<u4").tobytes())
            f.write(np.asarray(self.mat, dtype="<u2").tobytes())


tiles = defaultdict(Tile)


def tile_of(e, n):
    return (int(math.floor(e / TILE_M)), int(math.floor(n / TILE_M)))


def offset_line(pts, d):
    """Offset a polyline (N,2) by d metres to the left; returns (N,2) plus per-point left normals."""
    p = np.asarray(pts, dtype=np.float64)
    t = np.zeros_like(p)
    t[1:-1] = p[2:] - p[:-2]
    t[0] = p[1] - p[0]
    t[-1] = p[-1] - p[-2]
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    left = np.stack([-t[:, 1], t[:, 0]], 1)
    return p + left * d, left


def ribbon(tile_pts, a_xy, b_xy, za, zb, dist, width_lr, slot):
    """Strip between left polyline a and right polyline b (both N points)."""
    for i in range(len(a_xy) - 1):
        e, n = (a_xy[i][0] + b_xy[i][0]) / 2, (a_xy[i][1] + b_xy[i][1]) / 2
        t = tiles[tile_of(e, n)]
        q0 = (b_xy[i][0], b_xy[i][1], zb[i])
        q1 = (b_xy[i + 1][0], b_xy[i + 1][1], zb[i + 1])
        q2 = (a_xy[i + 1][0], a_xy[i + 1][1], za[i + 1])
        q3 = (a_xy[i][0], a_xy[i][1], za[i])
        uvs = [(0, dist[i] / 4), (0, dist[i + 1] / 4), (width_lr / 4, dist[i + 1] / 4), (width_lr / 4, dist[i] / 4)]
        t.quad(q0, q1, q2, q3, (0, 0, 1), uvs, slot)


def side_wall(top_xy, ztop, zbot, dist, slot, outward_left):
    """Vertical wall along a polyline from zbot up to ztop; faces left if outward_left."""
    for i in range(len(top_xy) - 1):
        a, b = top_xy[i], top_xy[i + 1]
        if not outward_left:
            a, b = b, a
            zt0, zt1, zb0, zb1 = ztop[i + 1], ztop[i], zbot[i + 1], zbot[i]
        else:
            zt0, zt1, zb0, zb1 = ztop[i], ztop[i + 1], zbot[i], zbot[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nrm = (-dy / L, dx / L, 0.0)
        # Seen from the left of a->b, b is on the viewer's left: b-bottom, a-bottom, a-top, b-top is CCW.
        p0, p1, p2, p3 = (b[0], b[1], zb1), (a[0], a[1], zb0), (a[0], a[1], zt0), (b[0], b[1], zt1)
        t = tiles[tile_of((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]
        t.quad(p0, p1, p2, p3, nrm, [(L / 4, 0), (0, 0), (0, 1), (L / 4, 1)], slot)


def build_roads(ter):
    g = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import road_profile  # smoothed z, matching the make_terrain carve (bridges untouched)
    road_profile.apply_profile(g["features"])
    count = 0
    for ft in g["features"]:
        p = ft["properties"]
        cl = np.asarray(p["centreline_local_m"], dtype=np.float64)
        if len(cl) < 2:
            continue
        keep = np.r_[True, np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1) > 0.05]
        cl = cl[keep]
        inside = np.array([ter.inside(e, n) for e, n in cl[:, :2]])
        cl = cl[inside]  # parts beyond the landscape need terrain there first
        if len(cl) < 2:
            continue
        if p.get("part_id") in SKIP_PART_IDS:
            continue
        cls = p["class"]
        bridge = bool(p.get("bridge"))
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.0)
        if cls in UNPAVED:
            width = max(1.5, min(width, 3.0))
        unpaved = cls in UNPAVED and (p.get("surface") or "") not in PAVED_SURFACES  # OSM 'track' tagged asphalt is a paved lane
        slot = "Track" if unpaved else ("Road" if cls in ("trunk", "trunk_link", "secondary", "tertiary") else "RoadMinor")
        lift = ROAD_LIFT.get(cls, 0.04)
        xy = cl[:, :2]
        dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        L, _ = offset_line(xy, width / 2)
        Rr, _ = offset_line(xy, -width / 2)
        if bridge:
            zc = cl[:, 2] + 0.02
            zl = zr = zc
        else:
            zc = cl[:, 2]
            zl = np.maximum(zc, ter.z(L[:, 0], L[:, 1])) + lift
            zr = np.maximum(zc, ter.z(Rr[:, 0], Rr[:, 1])) + lift
        ribbon(None, L, Rr, zl, zr, dist, width, "BridgeDeck" if bridge else slot)

        if bridge:
            thick = float(p.get("deck_thickness_m") or 1.0)
            side_wall(L, zl + 1.0, zl - thick, dist, "BridgeSide", True)    # parapet + slab edge, left
            side_wall(Rr, zr + 1.0, zr - thick, dist, "BridgeSide", False)  # right
            ribbon(None, Rr, L, zr - thick, zl - thick, dist, width, "BridgeSide")  # underside (faces down)
        else:
            fw = p.get("footpath_widths_m") or [0, 0]
            fh = p.get("footpath_heights_m") or [0.15, 0.15]
            for side, (w_fp, h_fp) in enumerate(zip(fw, fh)):
                if not w_fp or w_fp <= 0:
                    continue
                sgn = 1 if side == 0 else -1
                inner, _ = offset_line(xy, sgn * width / 2)
                outer, _ = offset_line(xy, sgn * (width / 2 + w_fp))
                zin = (zl if sgn > 0 else zr) + float(h_fp or 0.15)
                zout = np.maximum(zin, ter.z(outer[:, 0], outer[:, 1]) + 0.05)
                if sgn > 0:
                    ribbon(None, outer, inner, zout, zin, dist, w_fp, "Footpath")
                    side_wall(inner, zin, zin - float(h_fp or 0.15) - 0.05, dist, "Kerb", False)
                else:
                    ribbon(None, inner, outer, zin, zout, dist, w_fp, "Footpath")
                    side_wall(inner, zin, zin - float(h_fp or 0.15) - 0.05, dist, "Kerb", True)
        count += 1
    print(f"roads: {count} parts")


def ring_ccw(coords):
    c = np.asarray(coords, dtype=np.float64)[:, :2]
    if np.allclose(c[0], c[-1]):
        c = c[:-1]
    area = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    return c if area > 0 else c[::-1]


FACADE_INDEX = os.path.join(OUT, "facades", "index.json")
FACADE_IDS = {it["osm_id"] for it in json.load(open(FACADE_INDEX))} if os.path.exists(FACADE_INDEX) else set()
SURVEY_PATH = os.path.join(OUT, "survey_overrides.json")
SURVEY = json.load(open(SURVEY_PATH, encoding="utf-8")) if os.path.exists(SURVEY_PATH) else {}


def home_rect():
    """PRIVATE: footprint (house + front garden + 1 m) of an optional private custom building from Data/private/home_place.json (not in the repo), or None."""
    p = os.path.join(OUT, "private", "home_place.json")
    if not os.path.exists(p):
        return None
    h = json.load(open(p))
    c = np.array([h["east"], h["north"]])
    f = np.array(h["street_dir_en"])
    s = np.array([f[1], -f[0]])
    hw = h["half_width_m"] + 1.0
    pts = [c + s * a + f * b for a, b in ((-hw, h["front_min_m"] - 1.0), (hw, h["front_min_m"] - 1.0),
                                          (hw, h["front_max_m"]), (-hw, h["front_max_m"]))]
    return Polygon(pts)


def build_buildings(ter, rng):
    home = home_rect()
    n_home = 0
    g = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))
    skipped, built, outside = [], 0, 0
    for ft in g["features"]:
        p = ft["properties"]
        if p.get("osm_id") in SKIP_BUILDING_IDS:
            continue
        if p.get("osm_id") in FACADE_IDS:
            continue  # detailed Blender building (Tools/blender_facades.py) replaces the box
        if SURVEY.get(p.get("osm_id"), {}).get("no_box"):
            continue  # surveyed as open yard / compound / parking / vacant / demolished (survey brief 6)
        cx_, cy_ = p["centroid_local_m"][:2]
        if any((cx_ - a) ** 2 + (cy_ - b) ** 2 < r * r for a, b, r in JITGADHI_CLEAR):
            continue  # replaced by the Jitgadhi kit
        if home is not None and shape(p["footprint_local_m"]).intersects(home):
            n_home += 1  # replaced by the private custom model
            continue
        if p.get("straddles_road_centreline"):
            skipped.append({"osm_id": p["osm_id"], "roads": p.get("centreline_conflict_road_part_ids"),
                            "centroid_local_m": p.get("centroid_local_m")})
            continue
        cx, cy = p["centroid_local_m"][:2]
        if not ter.inside(cx, cy):
            outside += 1
            continue
        import footprint_clips  # Data/footprint_clips.json: reserved passages (underpass) stay clear
        geom, clip_status = footprint_clips.clip_feature_geom(p)
        if clip_status:
            print(f"buildings: {p['osm_id']} {clip_status}", flush=True)
        if geom is None:
            continue
        polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
        # Heights are area estimates in butwal_data (playtest 2026-10-12: "way too tall"). Interim: 3.0 m per storey (Nepal
        # norm) and the floor at most 0.9 m above ground (some floors followed a raised road, up to 364 m). Survey data
        # (Data/survey_overrides.json, survey brief 6) replaces both when present.
        storeys = max(int(p.get("storeys") or 1), 1)
        h = max(storeys * 3.0, 2.6) if p.get("height_basis") == "area estimate" else max(float(p.get("height_estimate_m") or 3.0), 2.5)
        import frontage  # Data/frontage_z.json: buildings re-based to street-level frontages
        ground, floor = frontage.building_z(p)
        floor = min(floor, ground + 0.9)
        ov = SURVEY.get(p.get("osm_id"))
        if ov:
            if ov.get("storeys"):
                h = max(int(ov["storeys"]) * 3.0, 2.6)
            if ov.get("height_m"):
                h = float(ov["height_m"])
        slot = STYLE_SLOT.get(p.get("style")) or PASTEL_SLOTS[rng.integers(len(PASTEL_SLOTS))]
        col = PASTELS[rng.integers(len(PASTELS))]
        for poly in polys:
            if poly.is_empty or poly.area < 2.0:
                continue
            poly = shapely.make_valid(poly.buffer(0))
            if poly.is_empty or not isinstance(poly, (Polygon, MultiPolygon)):
                continue
            ext = ring_ccw(list(poly.exterior.coords)) if isinstance(poly, Polygon) else None
            if ext is None:
                continue
            gz = ter.z(ext[:, 0], ext[:, 1])
            base = float(min(gz.min(), floor)) - 0.3
            top = floor + h
            rings = [ext] + [ring_ccw(list(r.coords))[::-1] for r in poly.interiors]
            for ring in rings:
                n = len(ring)
                perim = 0.0
                for i in range(n):
                    a, b = ring[i], ring[(i + 1) % n]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    L = math.hypot(dx, dy)
                    if L < 1e-3:
                        continue
                    nrm = (dy / L, -dx / L, 0.0)  # outward for a CCW ring
                    t = tiles[tile_of(a[0], a[1])]
                    vb, vt = base / 3.0, top / 3.0
                    t.quad((a[0], a[1], base), (b[0], b[1], base), (b[0], b[1], top), (a[0], a[1], top), nrm,
                           [(perim / 3, vb), ((perim + L) / 3, vb), ((perim + L) / 3, vt), (perim / 3, vt)], slot, col)
                    perim += L
            for tri in shapely.constrained_delaunay_triangles(poly).geoms:
                c = ring_ccw(list(tri.exterior.coords))
                t = tiles[tile_of(c[0][0], c[0][1])]
                ids = [t.vert((x, y, top), (0, 0, 1), (x / 5, y / 5), col) for x, y in c[:3]]
                t.add_tri(ids[0], ids[1], ids[2], "Roof")
            built += 1
    json.dump(skipped, open(os.path.join(OUT, "skipped_buildings.json"), "w"), indent=1)
    print(f"buildings: {built} built, {len(skipped)} skipped (straddle road centreline), {outside} outside landscape, {n_home} replaced by private model")


def build_water(ter):
    meta = json.load(open(os.path.join(terrain_source.terrain_dir(DATA), "core.meta.json"), encoding="utf-8"))["metadata"]["grid"]
    surf = np.load(os.path.join(terrain_source.terrain_dir(DATA), "core_water_surface_m.npy"))
    w0, n0 = meta["local_northwest_vertex_m"]
    step = 2
    s = surf[::step, ::step]
    valid = ~np.isnan(s)
    rows, cols = s.shape
    quads = 0
    for r in range(rows - 1):
        vr = valid[r] & valid[r + 1]
        cs = np.nonzero(vr[:-1] & vr[1:])[0]
        for c in cs:
            pts = []
            for rr, cc in ((r + 1, c), (r + 1, c + 1), (r, c + 1), (r, c)):  # SW, SE, NE, NW = CCW from above
                e, n = w0 + cc * step, n0 - rr * step
                pts.append((e, n, float(s[rr, cc]) + 0.02))
            t = tiles[tile_of(pts[0][0], pts[0][1])]
            t.quad(*pts, (0, 0, 1), [(p[0] / 8, p[1] / 8) for p in pts], "Water")
            quads += 1
    print(f"water: {quads} quads (2 m)")


def build_riverbed(ter, cell=3.0):
    """Tinau bed (riverbed_extent + dry_gravel_bars polygons) as a pebble surface draped 10 cm over the terrain."""
    g = json.load(open(os.path.join(DATA, "water.geojson"), encoding="utf-8"))
    polys = [shapely.make_valid(shape(f["properties"]["geometry_local_m"])) for f in g["features"]
             if f["properties"].get("kind") in ("riverbed_extent", "dry_gravel_bars") and f["properties"].get("geometry_local_m")]
    if not polys:
        return
    bed = shapely.union_all(polys)
    minx, miny, maxx, maxy = bed.bounds
    xs = np.arange(minx, maxx, cell)
    ys = np.arange(miny, maxy, cell)
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(bed, X + cell / 2, Y + cell / 2)
    Z = ter.z(X, Y) + 0.10
    quads = 0
    for r, c in np.argwhere(inside[:-1, :-1]):
        pts = [(X[r, c], Y[r, c], Z[r, c]), (X[r, c + 1], Y[r, c + 1], Z[r, c + 1]),
               (X[r + 1, c + 1], Y[r + 1, c + 1], Z[r + 1, c + 1]), (X[r + 1, c], Y[r + 1, c], Z[r + 1, c])]  # CCW from above
        if not ter.inside(pts[0][0], pts[0][1]):
            continue
        t = tiles[tile_of(pts[0][0], pts[0][1])]
        t.quad(*pts, (0, 0, 1), [(p[0] / 4, p[1] / 4) for p in pts], "RiverBed")
        quads += 1
    print(f"riverbed: {quads} quads ({cell:.0f} m)")


def write_teleports():
    L = json.load(open(os.path.join(DATA, "landmarks.json"), encoding="utf-8"))
    order = ["traffic_chowk", "tinau_bridge_mahendra", "jitgadhi", "fulbari", "milan_chowk", "golpark", "bus_park",
             "lph", "mahendra_chowk", "devinagar_tinau_bridge", "horizon_chowk", "shanti_chowk", "buddhanagar", "bmc",
             "jama_masjid", "amarpath", "sub_metro_office", "lions_eye", "hyatt"]
    by_id = {it["id"]: it for it in L["confirmed_landmarks"] if it.get("position_local_m")}
    ids = [i for i in order if i in by_id] + [i for i in by_id if i not in order]
    # Correction 2026-10-12 (butwal_dossier/owner_refs.md): butwal_data's milan_chowk point sits on the
    # Mahendra x Siddhartha crossing, which is Rajmarg Chauraha; the real Milan Chowk is further north (position TBD).
    rename = {"milan_chowk": "Rajmarg Chauraha (Lakhan Chowk)",
              "majuwa_bridge": "Danav River Bridge"}  # playtest 2026-10-14: bridge sign reads "Danav River Bridge", 112.20 m, 3 spans (Google name outdated)
    seen, out = set(), []
    for i in ids:
        it = dict(by_id[i])
        it["name"] = rename.get(i, it["name"])
        e, n, z = it["position_local_m"]
        key = (round(e), round(n))
        if key in seen:
            continue
        seen.add(key)
        out.append({"id": i, "name": it["name"], "ue_cm": [n * 100.0, e * 100.0, z * 100.0]})
    # Extra: the middle of the Mahendra Hwy Tinau bridge deck (detail kit), as stop 3.
    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    bcl = next(f["properties"]["centreline_local_m"] for f in roads if f["properties"]["part_id"] == "27032646_0")
    me, mn, mz = bcl[len(bcl) // 2]
    out.insert(2, {"id": "tinau_bridge_deck", "name": "Tinau bridge deck", "ue_cm": [mn * 100.0, me * 100.0, mz * 100.0]})
    # Milan Chowk (survey F1, SV pano Sep 2024 at 27.690803, 83.465085; matches local knowledge: between Traffic Chowk and Rajmarg).
    # Position is the SV camera, not a surveyed junction centre; z from terrain at teleport time.
    mce, mcn = (83.465085 - 83.4662) * 111320 * math.cos(math.radians(27.7019)), (27.690803 - 27.7019) * 110574
    out.insert(6, {"id": "milan_chowk_sv", "name": "Milan Chowk", "ue_cm": [mcn * 100.0, mce * 100.0, 0.0]})
    # Rajmarg Chauraha: stand on the road 14 m south of the central island (make_junctions), not the off-road landmark point.
    for t in out:
        if t["id"] == "milan_chowk":
            t["ue_cm"] = [(-1786.2 - 16.0) * 100.0, -85.0 * 100.0, 0.0]  # 16 m south of the mapped junction island
            t["yaw"] = 0.0  # face north, at the island
    for t in out:
        if t["id"] == "jitgadhi":  # in front of the main gateway (make_jitgadhi.GATE), facing north
            t["ue_cm"] = [(144.0 - 14.0) * 100.0, -695.0 * 100.0, 0.0]
            t["yaw"] = 0.0
        if t["id"] == "traffic_chowk":
            t["yaw"] = 90.0  # face the mast (east)
    # Named places whose landmark point lies off the road (tour 2026-10-15: Milan Chowk, Golpark spawned behind
    # buildings): stand on the nearest drivable road within 60 m, facing the landmark point. Hand-placed stops kept.
    import shapely
    import road_profile
    hand = {"milan_chowk", "jitgadhi", "traffic_chowk", "tinau_bridge_deck"}
    drv = [shapely.LineString(np.asarray(f["properties"]["centreline_local_m"])[:, :2]) for f in roads
           if len(f["properties"]["centreline_local_m"]) > 1
           and f["properties"]["class"] not in ("path", "footway", "steps", "track", "pedestrian", "cycleway",
                                                    "service")]  # yard / alley service lanes are not a place's street
    dtree = shapely.STRtree(drv)
    fpu = road_profile.footprints()
    for t in out:
        if t["id"] in hand:
            continue
        e, n = t["ue_cm"][1] / 100.0, t["ue_cm"][0] / 100.0
        q = shapely.Point(e, n)
        j = dtree.nearest(q)
        d = drv[j].distance(q)
        if d < 4.0 and not (not fpu.is_empty and fpu.distance(q) < 1.0):
            continue
        if d > 60.0:
            continue
        s = drv[j].project(q)
        r = drv[j].interpolate(s)
        t["ue_cm"] = [r.y * 100.0, r.x * 100.0, 0.0]
        # face ALONG the road (drivable; a bridge landmark would otherwise face the parapet), in the direction that
        # points more toward the landmark
        a, b = drv[j].interpolate(max(0., s - 1.)), drv[j].interpolate(min(drv[j].length, s + 1.))
        te, tn = b.x - a.x, b.y - a.y
        if te * (e - r.x) + tn * (n - r.y) < 0:
            te, tn = -te, -tn
        t["yaw"] = math.degrees(math.atan2(te, tn))
        t["snapped_from_m"] = round(d, 1)
    # Traffic Chowk police room (make_trafficchowk): stand on the road east of it, facing west.
    out.insert(1, {"id": "tc_police_room", "name": "Traffic Chowk police room", "ue_cm": [72.5 * 100.0, 14.0 * 100.0, 0.0], "yaw": 270.0})
    hp = os.path.join(OUT, "private", "home_place.json")
    if os.path.exists(hp):  # PRIVATE: stand on the street in front of the gate, facing the house
        h = json.load(open(hp))
        f = np.array(h["street_dir_en"])
        p = np.array([h["east"], h["north"]]) + f * (h["front_max_m"] + 4.0)
        out.insert(0, {"id": "home", "name": "Private placement", "ue_cm": [float(p[1]) * 100.0, float(p[0]) * 100.0, 0.0],
                       "yaw": math.degrees(math.atan2(-f[0], -f[1]))})
    # QA: next to the first park mango tree (vegetation.ginst mesh 2), for close-up material checks. Keep last.
    vg = os.path.join(OUT, "vegetation.ginst")
    if os.path.exists(vg):
        a = np.fromfile(vg, dtype="<f4", offset=12).reshape(-1, 6)
        mango = a[a[:, 5] == 2.0]
        if len(mango):
            out.append({"id": "qa_mango", "name": "QA park mango", "ue_cm": [float(mango[0, 0]) - 900.0, float(mango[0, 1]), 0.0], "yaw": 0.0})
    # QA viewpoints for the survey correction review (appended after qa_mango so earlier tour indices stay stable).
    def on_part(pid, target, back_m):
        """Point on road part `pid` back_m before the vertex nearest `target`, facing the target."""
        cl = np.asarray(next(f["properties"]["centreline_local_m"] for f in roads if f["properties"]["part_id"] == pid))[:, :2]
        k = int(np.argmin(np.hypot(*(cl - np.asarray(target)).T)))
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(cl, axis=0).T))]
        side = 1 if d[k] < d[-1] / 2 else -1  # step back along the longer side of the part
        j = int(np.argmin(np.abs(d - (d[k] + side * back_m))))
        e, n = cl[j]
        return [n * 100.0, e * 100.0, 0.0], math.degrees(math.atan2(target[0] - e, target[1] - n))
    for qid, name, pid, tgt, back in (("qa_tinau_portal", "QA Tinau underpass portal (lower road)", "117484949_0", (-697.0, 248.0), 30.0),
                                      ("qa_tc_south_gap", "QA Traffic Chowk south median gap", "45313664_0", (15.0, -123.0), 35.0),
                                      ("qa_tinau_portal_s", "QA Tinau underpass portal (south approach)", "347255079_0", (-697.0, 248.0), 30.0)):
        try:
            cm, yaw = on_part(pid, tgt, back)
            out.append({"id": qid, "name": name, "ue_cm": cm, "yaw": yaw})
        except StopIteration:
            pass
    # TC-C2/C3 open median gap (Data/medians.json gap n -114..-132): stand north of it on the median line, facing south.
    out.append({"id": "qa_tc_gap_c2c3", "name": "QA TC median gap C2/C3", "ue_cm": [-100.0 * 100.0, -10.2 * 100.0, 0.0], "yaw": 191.0})
    # Traffic Chowk east frontage rise behind the booth (survey review 07:46): stand on the road west of it, facing east.
    out.append({"id": "qa_tc_east_frontage", "name": "QA TC east frontage", "ue_cm": [-0.3 * 100.0, 20.0 * 100.0, 0.0], "yaw": 90.0})
    # survey 12:28Z review requests: TC north-arm median from on top of it (Data/medians.json tc_north_siddhartha_planted).
    out.append({"id": "qa_tc_north_median", "name": "QA TC north-arm median", "ue_cm": [40.0 * 100.0, 15.5 * 100.0, 0.0], "yaw": 10.0})
    out.append({"id": "qa_buspark_yard", "name": "QA Bus Park paved yard (visible part)", "ue_cm": [-745.0 * 100.0, -138.0 * 100.0, 0.0], "yaw": 90.0})
    # Playtest 2026-10-13 22:40Z: altitude mismatch at the Tinau bridge and beyond (appended last: indices stay stable).
    for qid, name, (e, n), (te, tn) in (
            ("qa_tinau_bridge_west_abutment", "QA Tinau bridge west abutment (Mahendra Hwy)", (-612.0, 234.5), (-588.0, 231.0)),
            ("qa_mahendra_embankment_mid", "QA Mahendra Hwy embankment midway (Mainabagar)", (-810.0, 256.0), (-900.0, 265.0)),
            ("qa_manimukunda_junction", "QA Manimukunda road junction / khola bridge", (-985.0, 272.0), (-1029.0, 267.0)),
            # Playtest 2026-10-14: descending approaches into the low area, and TC main street levelling.
            ("qa_new_road_north_descent", "QA New Road north of the highway (descending approach)", (-623.73, 340.56),
             (-662.62, 321.25)),  # on the Ganesh Path centreline, along its longest straight (44 m, drive test)
            ("qa_lions_eye_approach", "QA Lions Eye Hospital approach (from the highway)", (-795.0, 258.0), (-786.0, 290.0)),
            ("qa_tc_main_street", "QA Traffic Chowk main street along the carriageways", (-14.0, -100.0), (4.0, 0.0)),
            # Playtest 2026-10-14: underpass passage, looking through it both ways from inside, exactly along the straight
            # passage axis (level_overrides straight_passages: (-689.05, 263.53) -> (-699.40, 224.89), 195.0 deg).
            ("qa_underpass_inside_looking_south", "QA underpass inside, looking south (Gadhi Tole)", (-692.67, 250.01),
             (-699.40, 224.89)),
            ("qa_underpass_inside_looking_north", "QA underpass inside, looking north (New Road)", (-695.78, 238.42),
             (-689.05, 263.53)),
            # Playtest 2026-10-14: New Road -> Mahendra Hwy stairs (level_overrides "stairs"), from the path at the bottom.
            ("qa_newroad_stairs_bottom", "QA New Road stairs up to the highway (bottom, looking up)", (-654.0, 254.8),
             (-659.0, 245.2)),
            # Playtest 2026-10-14 raised-highway rework + Danav River Bridge (level_overrides raised_highways, stairs, islands).
            ("qa_hwy_east_e2_up_ramp", "QA Mahendra Hwy east approach E2, looking west up the ramp", (-251.8, 175.9),
             (-293.8, 206.8)),
            ("qa_stairs_s1_bottom", "QA east approach stairs S1 (bottom, looking up)", (-290.7, 224.8), (-289.5, 206.0)),
            ("qa_bridge_w1_houses_below", "QA Tinau bridge west end W1, looking at the houses below", (-590.5, 233.0),
             (-615.0, 212.0)),
            ("qa_mainabagar_island", "QA Mainabagar junction island", (-852.0, 261.0), (-871.0, 255.0)),
            ("qa_danav_deck_along", "QA Danav River Bridge deck, looking along it", (-746.9, -8.6), (-637.1, -69.5)),
            ("qa_danav_beside_ground", "QA Danav River Bridge from the east market ground", (-624.9, -162.5),
             (-690.0, -37.0)),
            # Playtest 2026-10-15 environment pass: markings / footpaths / textures (make_markings, footpaths).
            ("qa_zebra_mahendra_crossing", "QA zebra + yellow edge lines, Mahendra crossing (survey site)", (-218.0, -45.0),
             (-221.0, -23.0)),
            ("qa_rajmarg_arrows", "QA turn arrows / stop line, Rajmarg Chauraha south approach", (-91.0, -1845.0),
             (-90.0, -1800.0)),
            ("qa_dharma_path_zebra", "QA town road footpaths + zebra, Dharma Path (survey site)", (559.0, -1260.0),
             (559.0, -1237.0)),
            ("qa_laxmi_path_board", "QA Laxmi Path direction board (S03, survey label)", (111.5, -3328.2),
             (107.3, -3328.2)),
            ("qa_rajmarg_footbridge", "QA Rajmarg south-approach footbridge (RJ03 reconstruction)", (-91.6, -1812.0),
             (-86.0, -1838.0)),
            ("qa_tinau_east_join", "QA Tinau bridge east join (approach -> deck, facing west)", (-338.3, 206.4),
             (-353.2, 207.8))):
        out.append({"id": qid, "name": name, "ue_cm": [n * 100.0, e * 100.0, 0.0],
                    "yaw": math.degrees(math.atan2(te - e, tn - n))})
    json.dump(out, open(os.path.join(OUT, "teleports.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"teleports: {len(out)}")


def main():
    # A legacy spec/index must not bypass the shared resolution gate.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from character_output_guard import require_saved_assignment
    require_saved_assignment("make_meshes.py")
    os.makedirs(MESH_DIR, exist_ok=True)
    ter = Terrain()
    rng = np.random.default_rng(7)
    info = None
    if os.environ.get("GALLI_ROADS", "v2") == "v2":
        # Codex job 2026-10-12 (reviewed): unioned road surfaces, junction kerbs, terrain-following triangulation.
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from roads_v2 import build_roads_v2
        info = build_roads_v2(ter)
        print(f"roads v2: {info.get('ground_parts', '?') if isinstance(info, dict) else 'done'} ground parts")
    else:
        build_roads(ter)
    import make_bridge
    make_bridge.build_bridge(sys.modules[__name__], ter)
    make_bridge.build_danav_bridge(sys.modules[__name__], ter)
    import make_junctions
    make_junctions.build_junctions(sys.modules[__name__], ter)
    import make_jitgadhi
    make_jitgadhi.build_jitgadhi(sys.modules[__name__], ter)
    import make_trafficchowk
    make_trafficchowk.build_traffic_chowk(sys.modules[__name__], ter)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import make_medians  # Hand-maintained observed medians (Data/medians.json)
    make_medians.build_medians(sys.modules[__name__], ter)
    import make_cut_walls  # vertical retaining walls of overpass lower-road cuts (Data/level_overrides.json)
    make_cut_walls.build_cut_walls(sys.modules[__name__], ter)
    import make_stairs  # pedestrian stairs up the highway embankment (Data/level_overrides.json "stairs")
    make_stairs.build_stairs(sys.modules[__name__], ter)
    make_stairs.build_islands(sys.modules[__name__], ter)  # kerbed junction islands (level_overrides "islands")
    make_stairs.build_footbridges(sys.modules[__name__], ter)  # pedestrian footbridges (level_overrides "footbridges")
    make_stairs.build_highway_edges(sys.modules[__name__], ter)  # side-specific highway edges (level_overrides "highway_edges")
    import raised_highway  # retaining walls where the raised-highway fill meets building footprints
    import road_profile
    raised_roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    road_profile.apply_profile(raised_roads)
    raised_highway.build_fill_walls(sys.modules[__name__], raised_roads)
    import ground_patches  # Hand-maintained draped ground patches (Data/ground_patches.json), cut away under roads
    exclude = (shapely.union_all([info["carriageways"], info["polygons"]["Footpath"]])
               if isinstance(info, dict) and "carriageways" in info else None)
    ground_patches.emit(sys.modules[__name__], ter, exclude)
    build_buildings(ter, rng)
    build_water(ter)
    build_riverbed(ter)
    write_teleports()
    index = []
    for (tx, ty), t in sorted(tiles.items()):
        if not t.tri:
            continue
        name = f"T_{tx + 100:03d}_{ty + 100:03d}"
        path = os.path.join(MESH_DIR, name + ".gmesh")
        t.write(path)
        index.append({"name": name, "path": path, "tris": len(t.tri), "verts": len(t.pos)})
    json.dump(index, open(os.path.join(OUT, "gmesh_index.json"), "w"), indent=1)
    print(f"tiles: {len(index)}, triangles: {sum(i['tris'] for i in index):,}")


if __name__ == "__main__":
    main()
