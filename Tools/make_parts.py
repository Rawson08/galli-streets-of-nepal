"""Place the kit's reusable parts (Galli_Parts_v003, approved split) on every facade-spec building.

Reads Data/facades/*.json (Tools/make_facade_specs.py) and writes one instance file per part:
Data/parts/<part>.ginst (GINS v1: x_cm, y_cm, z_cm, yaw_deg, scale, mesh_index=0) + Data/parts/index.json.
Part frame (glTF from the kit, verified 2026-10-13): pivot = bottom-left of the part on the wall face, +X along the wall
(left->right seen from the street), +Y up, +Z toward the street. In UE that is local X along, local Y out, Z up, so an
edge with direction u=(e,n) gets UE yaw = atan2(u_e, u_n); local +Y then points to the edge's outward side (CCW rings).
Rules (illustrative, not surveyed): shops get rolling shutters in 3.0/2.7 m bays on street edges; windows (1.6 or 1.2 m)
on every storey (denser on street edges); balcony rail centred on street edges of balcony buildings; floor beams and
corner pillars on street edges; parapet tiles along every roof edge. Roof: stair heads, tanks (black/blue/white), solar
heaters, open mono-pitch canopies, dishes, clothes lines and unfinished-top column stubs/rebar (kit Rooftop_Assets_v001).
kit Facade_Gapfill_v002: timber windows on spec window_type "timber" (1.6 m slots), wood doors there, tiled / ACP beam
bands from spec beam_band (building_rules.json timber_windows / beam_band).
Run: python -I Tools/make_parts.py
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
import random
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from balcony_observations import balcony_geometry_enabled, preflight_balcony_specs

import numpy as np
import shapely

SPECS = gp("Data/facades/index.json")
PARTS = gp("Art/dot/Galli_Parts_v003")
OUT = gp("Data/parts")
P = {  # part name -> glb stem, width (m)
    "shutter30": ("rolling_shutter_w3p00_h2p70", 3.0), "shutter27": ("rolling_shutter_w2p70_h2p70", 2.7),
    "window16": ("window_grill_w1p60_h1p40", 1.6), "window12": ("window_grill_w1p20_h1p40", 1.2),
    "rail": ("balcony_rail_w2p50_h1p00_d0p90", 2.5), "parapet": ("parapet_w2p40_h0p80_d0p20", 2.4),
    "beam": ("floor_beam_w3p00_h0p25_d0p25", 3.0), "pillar": ("wall_pillar_w0p30_h3p00_d0p25", 0.3),
    "gate": ("metal_gate_w2p65_h2p70", 2.65),
    "door_steel": ("steel_house_door_w1p00_h2p20__LOD0", 1.0), "door_wood": ("wood_house_door_w1p00_h2p20__LOD0", 1.0),
    "shopglass": ("shop_glass_front_w3p00_h2p70__LOD0", 3.0), "stairhead": ("roof_stairhead_w2p40_h2p70_d2p80__LOD0", 2.4),
    "tank": ("water_tank_ribbed__r0p58_h1p45_seated_lid", 1.18),
    # kit Galli_AssetLibrary_v002 water_tank_stand (1.35 x 1.35 x 0.65 m), joined to one mesh with a "Metal" slot -> Data/parts_extra
    "tank_stand": ("water_tank_stand_w1p35_h0p65__LOD0", 1.35),
    # kit World_Assets_v001/Rooftop_Assets_v001 (copied to Data/parts_extra; Blender +X along, +Y inward, front -Y = the
    # part frame above). Blue/white tanks = colour variants of the v006 seated-lid tank (same origin/envelope as "tank"),
    # each with its own LOD0/LOD1 pair from that release only.
    "tank_blue": ("water_tank_blue_existing_dimensions__LOD0", 1.18),
    "tank_white": ("water_tank_white_existing_dimensions__LOD0", 1.18),
    "solar": ("solar_heater_collector2x1_tank150proxy__LOD0", 2.0),
    "stub30": ("column_stub_w0p30_d0p30_h0p30__LOD0", 0.3), "stub55": ("column_stub_w0p30_d0p30_h0p55__LOD0", 0.3),
    "stub80": ("column_stub_w0p30_d0p30_h0p80__LOD0", 0.3),
    "rebar30": ("rebar_cage_w0p30_d0p30_h0p30__LOD0", 0.3), "rebar55": ("rebar_cage_w0p30_d0p30_h0p55__LOD0", 0.3),
    "rebar80": ("rebar_cage_w0p30_d0p30_h0p80__LOD0", 0.3),
    "col_cap": ("column_cap_w0p30_d0p30_h0p06__LOD0", 0.3),
    "roof_canopy": ("open_monopitch_canopy_w4_d3__LOD0", 4.0),
    "dish": ("dish_d0p80__LOD0", 0.8),
    "clothes_line": ("clothes_line_frame_w3_d1p5__LOD0", 3.0),
    # kit World_Assets_v002/Facade_Gapfill_v002 (copied to Data/parts_extra): timber window (same pivot/opening as
    # window_grill_w1p60_h1p40; roles Wood/Glass/Metal; LOD0 7,020 / LOD1 348 tris) and v003 floor-beam copies with only
    # the material renamed (CeramicTile / PaintedACP) and a metre box-projected UV0 (rcc_tiled_band / glass_acp_commercial).
    "window_timber": ("timber_window_w1p60_h1p40__LOD0", 1.6),
    "beam_tile": ("floor_beam_tiled_w3p00_h0p25_d0p25__LOD0", 3.0), "beam_acp": ("floor_beam_acp_w3p00_h0p25_d0p25__LOD0", 3.0),
}
BEAM_PART = {"concrete": "beam", "tile": "beam_tile", "acp": "beam_acp"}
TANK_PART = {"black": "tank", "blue": "tank_blue", "white": "tank_white"}
# footprint of each rooftop item in the part frame: (x0, x1 along the edge, y0, y1 inward), from the survey manifest bounds
FOOT = {"solar": (0.0, 2.0, -0.03, 1.19), "roof_canopy": (0.0, 4.0, 0.0, 3.0), "dish": (-0.25, 0.55, -0.42, 0.37),
        "clothes_line": (0.0, 3.0, 0.0, 1.5)}
CANOPY_LEG_M = 2.26  # canopy origin = low roof corner; legs reach Z=-2.26 m -> origin at deck + 2.26 m (survey README)
STUB_H = {0.30: "30", 0.55: "55", 0.80: "80"}
TANK_W, STAND_W, STAND_H = 1.18, 1.35, 0.65
SH_W, SH_D = 2.48, 2.9  # stairhead extents along the wall / into the roof (part frame)
# survey deliveries searched in this order for each glb stem (newest first).
SOURCES = [gp("Data/parts_extra"), gp("Art/dot/Galli_Connections_v006_r2"), gp("Art/dot/Galli_Parts_v005"),
           gp("Art/dot/Galli_Parts_v003")]
CULL_M = {"shutter30": 350, "shutter27": 350, "window16": 300, "window12": 300, "rail": 250, "parapet": 400,
          "beam": 250, "pillar": 250, "gate": 300, "door_steel": 250, "door_wood": 250, "shopglass": 350,
          "stairhead": 600, "tank": 600, "tank_stand": 400, "tank_blue": 600, "tank_white": 600, "solar": 500,
          "stub30": 300, "stub55": 300, "stub80": 300, "rebar30": 150, "rebar55": 150, "rebar80": 150, "col_cap": 250,
          "roof_canopy": 500, "dish": 300, "clothes_line": 150,
          "window_timber": 300, "beam_tile": 250, "beam_acp": 250}


def _rect(a, u, along, inward_off, w, d):
    """Footprint polygon of a part whose pivot sits `along` metres down edge direction u from a, `inward_off` inside."""
    inn = (-u[1], u[0])
    o = (a[0] + u[0] * along + inn[0] * inward_off, a[1] + u[1] * along + inn[1] * inward_off)
    return shapely.Polygon([o, (o[0] + u[0] * w, o[1] + u[1] * w), (o[0] + u[0] * w + inn[0] * d, o[1] + u[1] * w + inn[1] * d),
                            (o[0] + inn[0] * d, o[1] + inn[1] * d)]), o


def _foot(o, u, f):
    """Footprint polygon of a part with pivot o, edge direction u and part-frame extents f=(x0, x1, y0, y1 inward)."""
    inn = (-u[1], u[0])
    return shapely.Polygon([(o[0] + u[0] * x + inn[0] * y, o[1] + u[1] * x + inn[1] * y)
                            for x, y in ((f[0], f[2]), (f[1], f[2]), (f[1], f[3]), (f[0], f[3]))])


def _south_first(ring, edges):
    """Edges sorted so the one whose outward normal points most nearly south comes first (ring = (east, north), CCW:
    outward = (u_n, -u_e), so south-facing edges have the largest u_e). Solar collectors and dishes face that way."""
    n = len(ring)

    def ue(q):
        a, b = ring[q], ring[(q + 1) % n]
        return (b[0] - a[0]) / max(math.dist(a, b), 1e-6)
    return sorted(edges, key=lambda q: -ue(q))


def place_item(name, ring, edges, roof, used, put, z, rng, inward_choices, pad=0.15):
    """Free roof spot for a FOOT item: tries every edge in `edges` order with a few along/inward positions (rng-seeded);
    the spot must lie inside `roof` and clear (pad) of `used`. Returns True when placed."""
    n = len(ring)
    f = FOOT[name]
    w = f[1] - f[0]
    for q in edges:
        a, b = ring[q], ring[(q + 1) % n]
        L = math.dist(a, b)
        if L < w + 0.6:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for _ in range(5):
            along = 0.3 - f[0] + rng.random() * max(L - 0.6 - w, 0.0)
            inward = rng.choice(inward_choices)
            o = (a[0] + u[0] * along - u[1] * inward, a[1] + u[1] * along + u[0] * inward)
            poly = _foot(o, u, f)
            if roof.contains(poly) and not any(poly.buffer(pad).intersects(x) for x in used):
                used.append(poly)
                put(name, o, u, 0.0, z, 0.0)
                COUNT[name] += 1
                return True
    return False


def place_columns(s, ring, top, put, used, rng):
    """unfinished_top + rebar_columns: future-floor columns at every convex slab corner and every ~3.8 m along each edge
    (building_rules.json rebar_columns, ESTIMATE). Per column: stub + rebar cage at the stub top / rebar from the slab /
    stub + plain cap. Rebar cages sit at the concrete top independently of stub height (survey README)."""
    RC = RULES["rebar_columns"]
    full = shapely.Polygon(ring).buffer(0.02)
    hs = sorted(STUB_H)
    h0 = min(hs, key=lambda h: abs(h - float(s.get("column_stub_m") or 0.55)))
    n = len(ring)
    vw = RC["column_variant_weights"]
    for q in range(n):
        a, b = ring[q], ring[(q + 1) % n]
        L = math.dist(a, b)
        if L < 0.9:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        k = max(int(round((L - 0.3) / RC["spacing_m"])), 1)
        for j in range(k):  # the far corner is the next edge's j=0
            along = j * (L - 0.3) / k
            o = (a[0] + u[0] * along, a[1] + u[1] * along)
            poly = _foot(o, u, (0.0, 0.3, 0.0, 0.3))
            if not full.contains(poly) or any(poly.intersects(x) for x in used):
                continue
            h = h0
            if rng.random() < RC["height_jitter_share"]:
                h = hs[min(max(hs.index(h0) + rng.choice((-1, 1)), 0), len(hs) - 1)]
            r, acc, var = rng.random() * sum(vw.values()), 0.0, "stub_rebar"
            for kk, ww in vw.items():
                acc += ww
                if r < acc:
                    var = kk
                    break
            if var in ("stub_rebar", "stub_cap"):
                put("stub" + STUB_H[h], o, u, 0.0, top, 0.0)
            if var == "stub_cap":
                put("col_cap", o, u, 0.0, top + h, 0.0)
            else:
                hr = hs[rng.randrange(len(hs))]  # exposed bar length independent of the stub height
                put("rebar" + STUB_H[hr], o, u, 0.0, top + (h if var == "stub_rebar" else 0.0), 0.0)
            used.append(poly)
            COUNT["columns"] += 1


def place_roof(s, ring, top, put):
    """Stair head / water tanks / tank stands from the spec flags (make_facade_specs + Data/building_rules.json). Position
    varies per building (roof_seed): candidate spots along every roof edge, kept only if fully on the roof (0.25 m inside
    the parapet) and clear of the stair head and of the other tank."""
    n = len(ring)
    roof = shapely.Polygon(ring).buffer(-0.25)
    if roof.is_empty or roof.area < 4.0:
        return
    rs = int(s.get("roof_seed", s["seed"]))
    edges = [q for q in range(n) if math.dist(ring[q], ring[(q + 1) % n]) >= 1.6]
    if not edges:
        return
    edges.sort(key=lambda q: -math.dist(ring[q], ring[(q + 1) % n]))
    used = []
    sh_spot = None
    if s["stair_head"]:
        # prefer a back (non-street) edge, else any long edge; either end of the edge
        cand = [q for q in edges if not s["frontage"][q]] + [q for q in edges if s["frontage"][q]]
        start = rs % min(len(cand), 3)
        for t in range(len(cand) * 2):
            q = cand[(start + t // 2) % len(cand)]
            a, b = ring[q], ring[(q + 1) % n]
            L = math.dist(a, b)
            if L < 3.0:
                continue
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            along = 0.4 if ((rs >> 3) + t) & 1 == 0 else max(L - 0.4 - SH_W, 0.4)
            poly, _ = _rect(a, u, along, 0.0, SH_W, SH_D)
            if roof.buffer(0.3).contains(poly):
                put("stairhead", a, u, along, top, 0.0)
                used.append(poly)
                sh_spot = (a, u, along)
                break
    tanks = int(s.get("tanks", 1 if s.get("rooftop_tank") else 0))
    if tanks:
        place_tanks(s, ring, top, put, roof, edges, used, sh_spot, rs, tanks)
    # kit Rooftop_Assets_v001 items (spec flags from make_facade_specs / building_rules.json). Own rng per building so the
    # stair-head / tank spots above stay exactly as before.
    rng = random.Random(rs * 7919 + 17)
    if s.get("rebar_columns"):
        place_columns(s, ring, top, put, used, rng)
    if s.get("roof_canopy"):
        # low edge along the parapet, rising inward; legs stand on the deck: origin z = deck + 2.26 m
        place_item("roof_canopy", ring, edges, roof, used, put, top + CANOPY_LEG_M, rng, (0.3, 0.45))
    south = _south_first(ring, edges)
    if s.get("solar_heater"):
        place_item("solar", ring, south[:2] + edges, roof, used, put, top, rng, (0.35, 0.6, 1.0))
    if s.get("clothes_line"):
        place_item("clothes_line", ring, edges[rs % len(edges):] + edges[:rs % len(edges)], roof, used, put, top, rng,
                   (0.4, 0.9, 1.6))
    if s.get("dish"):
        place_item("dish", ring, south[:2] + edges, roof, used, put, top, rng, (0.7, 0.9), pad=0.05)


def place_tanks(s, ring, top, put, roof, edges, used, sh_spot, rs, tanks):
    n = len(ring)
    cols = list(s.get("tank_colours") or []) + ["black"] * tanks
    sc = float(s.get("tank_scale", 1.0))
    stand = bool(s.get("tank_stand"))
    placed = 0
    if sh_spot and s.get("tank_on_stairhead"):
        a, u, along = sh_spot  # on the stair-head slab (2.7 m), centred-ish
        _, o = _rect(a, u, along + 0.4 + ((rs >> 5) % 3) * 0.3, 0.5 + ((rs >> 7) % 3) * 0.3, 0, 0)
        put(TANK_PART[cols[0]], o, u, 0.0, top + 2.7, 0.0, min(sc, 1.0))
        placed = 1
    foot = STAND_W if stand else TANK_W * sc
    tries = 0
    while placed < tanks and tries < 3 * len(edges) + 6:
        q = edges[(rs + tries * 7) % len(edges)]
        a, b = ring[q], ring[(q + 1) % n]
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        frac = ((rs >> (tries % 11)) % 5) / 4.0  # 0, .25, .5, .75, 1 along the edge
        along = 0.35 + frac * max(L - 0.7 - foot, 0.0)
        inward = 0.4 + ((rs >> (tries % 7 + 2)) % 3) * 0.5
        poly, o = _rect(a, u, along, inward, foot, foot)
        tries += 1
        if not roof.contains(poly) or any(poly.buffer(0.15).intersects(x) for x in used):
            continue
        used.append(poly)
        if stand:
            put("tank_stand", o, u, 0.0, top, 0.0)
            d = (STAND_W - TANK_W * min(sc, 1.1)) / 2
            _, o2 = _rect(o, u, d, d, 0, 0)
            put(TANK_PART[cols[placed]], o2, u, 0.0, top + STAND_H, 0.0, min(sc, 1.1))
        else:
            put(TANK_PART[cols[placed]], o, u, 0.0, top, 0.0, sc)
        placed += 1
        stand = False  # a second tank sits on the slab
        foot = TANK_W * sc
    COUNT["tanks_wanted"] += tanks
    COUNT["tanks_placed"] += placed


COUNT = {"tanks_wanted": 0, "tanks_placed": 0, "columns": 0, "roof_canopy": 0, "solar": 0, "clothes_line": 0, "dish": 0}
RULES = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "building_rules.json"),
                       encoding="utf-8"))


def main(specs_path=None, output_dir=None, assignment_path=None):
    # A legacy spec/index must not bypass the shared resolution gate.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from character_output_guard import require_saved_assignment, require_spec_index, require_fresh_scope_output
    bounded = any(v is not None for v in (specs_path, output_dir, assignment_path))
    if bounded:
        if not all(v is not None for v in (specs_path, output_dir, assignment_path)):
            raise RuntimeError("bounded parts require explicit spec index, assignment and fresh output")
        OUT = str(require_fresh_scope_output(output_dir))
        SPECS = str(specs_path)
        require_spec_index(SPECS, "bounded parts", assignment_path, scoped=True)
    else:
        require_saved_assignment("make_parts.py")
        OUT, SPECS = globals()["OUT"], globals()["SPECS"]
        require_spec_index(SPECS, "make_parts.py specs")
    preflight_balcony_specs(SPECS)
    os.makedirs(OUT, exist_ok=not bounded)
    recs = {k: [] for k in P}
    index = json.load(open(SPECS))
    # Per-building part placement overrides (Data/part_overrides.json): e.g. shop fronts recessed flush on a wall that
    # stands at a lane edge. Footprints are never changed here.
    ovp = os.path.join(os.path.dirname(OUT), "part_overrides.json")
    overrides = json.load(open(ovp, encoding="utf-8")).get("buildings", {}) if os.path.exists(ovp) else {}
    road_lines = {}
    if overrides:
        import shapely
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import road_profile
        feats = json.load(open(os.path.join(road_profile.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        want = {o["near_road_part"] for o in overrides.values() if o.get("near_road_part")}
        for f in feats:
            pp = f["properties"]
            if pp["part_id"] in want:
                road_lines[pp["part_id"]] = (shapely.LineString([c[:2] for c in pp["centreline_local_m"]]),
                                             float(pp.get("kerb_to_kerb_section_width_m") or 3.) / 2)
    recessed = 0
    for it in index:
        s = json.load(open(it["spec"], encoding="utf-8"))
        if s.get("canopy"):
            continue  # open-sided canopy: no windows/doors/parapets
        cx, cy = s["centroid"]
        ring = [(cx + x, cy + y) for x, y in s["footprint"]]
        n = len(ring)
        floor = s["floor_z"]
        gh, sh, st = s["ground_h"], s["storey_h"], s["storeys"]
        top = floor + gh + (st - 1) * sh
        levels = [floor] + [floor + gh + k * sh for k in range(st - 1)]  # base z of each storey

        def put(name, a, u, along, z, out_off=0.0, scale=1.0):
            e = a[0] + u[0] * along + u[1] * out_off
            nn = a[1] + u[1] * along - u[0] * out_off
            yaw = math.degrees(math.atan2(u[0], u[1]))
            recs[name].append((nn * 100.0, e * 100.0, z * 100.0, yaw, scale, 0.0))

        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            L = math.dist(a, b)
            if L < 1.3:
                continue
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            front = s["frontage"][i]
            ov = overrides.get(s.get("osm_id"))
            recess = None
            if ov and ov.get("near_road_part") in road_lines:
                line, half = road_lines[ov["near_road_part"]]
                mid = shapely.Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if line.distance(mid) - half <= float(ov.get("edge_within_m", 1.5)):
                    recess = ov
            # parapet tiles along the roof edge (last tile pulled back to end at the corner); spec "parapet"
            # (building_rules.json): full / front (street edges only) / none (unfinished top, bare slab edge)
            pmode = s.get("parapet", "full")
            k = 0.0 if pmode == "full" or (pmode == "front" and front) else L
            while k < L - 0.05:
                put("parapet", a, u, min(k, max(L - 2.4, 0.0)), top)
                k += 2.4
            for lv, zb in enumerate(levels):
                h = gh if lv == 0 else sh
                shop_floor = lv == 0 and front and s["shutters"]
                if shop_floor:
                    nb = int(L // 3.05)
                    rs = s["seed"]
                    w, name = (3.0, "shutter30") if nb >= 1 else (2.7, "shutter27")
                    nb = max(nb, 1 if L >= 2.8 else 0)
                    o = (L - nb * (w + 0.05)) / 2
                    gs = s.get("glazed_share")  # survey CHARACTER zone profile (character_zones.py); absent -> every 4th bay
                    for j in range(nb):
                        glass = (j + rs) % 4 == 1 if gs is None else (rs // 11 + j * 37) % 100 < gs * 100
                        nm = "shopglass" if (w == 3.0 and glass) else name
                        off = 0.02
                        if recess and nm in recess.get("recess_parts", []):
                            off = float(recess.get("recess_out_m", -0.21))
                            recessed += 1
                        put(nm, a, u, o + j * (w + 0.05), zb + 0.02, off)
                    continue
                door_span = None
                if lv == 0 and front and L >= 2.6 and i == max(range(n), key=lambda q: s["frontage"][q] * math.dist(ring[q], ring[(q + 1) % n])):
                    dpos = 0.6 if L < 5.0 else L * 0.3
                    wood = s.get("window_type") == "timber" and RULES["timber_windows"].get("wood_door")
                    put("door_wood" if wood or not s["seed"] % 2 else "door_steel", a, u, dpos, zb, 0.0)
                    door_span = (dpos - 0.4, dpos + 1.4)
                pitch = 2.4 if front else 3.4
                nw = int((L - 0.6) // pitch)
                if nw < 1:
                    continue
                ww, name = (1.6, "window16") if pitch - 1.6 >= 0.6 and L >= 2.4 else (1.2, "window12")
                o = (L - nw * pitch) / 2 + (pitch - ww) / 2
                for j in range(nw):
                    x0 = o + j * pitch
                    if door_span and x0 < door_span[1] and x0 + ww > door_span[0]:
                        continue
                    part = "window_timber" if name == "window16" and s.get("window_type") == "timber" else name
                    # Timber asset extends 0.14 m inward from its opening pivot.
                    # Solid proxy walls have no opening: seat its back 1 cm outside
                    # the wall so the frame/glazing is visible, without moving floors.
                    put(part, a, u, x0, zb + 0.9, 0.15 if part == "window_timber" else 0.0)
            if front:
                for zb in levels[1:]:
                    kk = 0.0
                    while kk < L - 0.05:
                        put(BEAM_PART[s.get("beam_band") or "concrete"], a, u, min(kk, max(L - 3.0, 0.0)), zb - 0.12, 0.03)
                        kk += 3.0
                for zb in levels:
                    put("pillar", a, u, 0.0, zb, 0.03)
                    put("pillar", a, u, max(L - 0.3, 0.0), zb, 0.03)
                if balcony_geometry_enabled(s) and L >= 3.2:
                    for zb in levels[1:]:
                        put("rail", a, u, (L - 2.5) / 2, zb, 0.0)
        place_roof(s, ring, top, put)
    out_index = {}
    for name, rs in recs.items():
        arr = np.asarray(rs, dtype="<f4").reshape(-1, 6)
        path = os.path.join(OUT, f"{name}.ginst")
        with open(path, "wb") as fh:
            fh.write(b"GINS")
            fh.write(struct.pack("<II", 1, len(arr)))
            fh.write(arr.tobytes())
        glb = next((os.path.join(r, f) for src in SOURCES for r, _, fs in os.walk(src) for f in fs if f == P[name][0] + ".glb"), None)
        lod1 = glb.replace("__LOD0.glb", "__LOD1.glb") if glb and "__LOD0" in glb else None
        out_index[name] = {"ginst": path, "glb": glb, "lod1": lod1 if lod1 and os.path.exists(lod1) else None,
                           "count": len(arr), "cull_cm": CULL_M[name] * 100.0}
    json.dump(out_index, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    print(f"parts: {recessed} shop-front parts recessed by Data/part_overrides.json", flush=True)
    print(f"roof tanks: {COUNT['tanks_placed']} placed of {COUNT['tanks_wanted']} wanted (rest: no free roof spot)")
    print("rooftop items placed:", {k: v for k, v in COUNT.items() if not k.startswith("tanks")})
    print("parts placed:", {k: v["count"] for k, v in out_index.items()}, "total", sum(v["count"] for v in out_index.values()))


if __name__ == "__main__":
    main()
