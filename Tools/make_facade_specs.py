"""Per-building facade specs for Tools/blender_facades.py.

For every building in an area (default: 200 m around Traffic Chowk + the surveyed buildings), writes one JSON spec:
footprint (local metres, relative to the footprint centroid, CCW), which edges face a street (frontage), storeys,
storey height, colours, ground-floor shutters, balconies, signboard text, rooftop items. Survey values
(Data/survey_overrides.json) win; otherwise deterministic defaults from butwal_data (style/use/storeys).
Rooftop tanks (+ colour) / stair heads / sheet canopies / unfinished tops (+ rebar column stubs) / solar heaters / dishes /
clothes lines / parapets / balconies / lane shops / wall finish are
rolled per building from Data/building_rules.json (seeded by osm_id; each rule carries a survey-or-estimate basis).
kit Facade_Gapfill_v002 rules (2026-10-15): timber windows, running-bond brick, ACP front cladding, tiled/ACP beam bands
and fictional sample-shop boards per shutter bay (dot_signs) - see building_rules.json timber_windows / brick_type /
front_clad / beam_band / shop_signs_dot.
Run: python -I Tools/make_facade_specs.py [radius_m]
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import hashlib
import json
import math
import os
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, shape
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontage  # noqa: E402
import footprint_clips  # noqa: E402

CLIP_LOG = []  # footprint clip results, written to Data/facades/clip_log.json

import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
from balcony_observations import facade_balcony_from_override, estimate_observation
from ground_use_observations import ground_use_spec_fields
DATA = terrain_source.data_dir()  # default map_data
OUT = os.environ.get("GALLI_FACADES_OUT") or gp("Data/facades")  # env: scratch runs while UE reads Data
SURVEY = gp("Data/survey_overrides.json")
MANUAL = gp("Data/manual_corrections.json")  # Hand-maintained, from survey correction guides (wins over survey)
# butwal_data storeys are area estimates (46,790 of 46,911): up to 7 floors on big footprints. Butwal bazaar blocks are mostly
# 2-4 floors (playtest 2026-10-13: heights wrong), so unsurveyed buildings are capped until the survey gives a count.
STOREY_CAP = {"glass_ACP_bazaar_RCC": 5}
CENTRES = [(15.5, -0.3)]  # Traffic Chowk
# Butwal facades are strongly coloured (survey + T1 photos): saturated yellow, pink, sky blue, mint, peach, cream, terracotta.
# survey CHARACTER-20261013-001 (Street View 2024, qualitative): A1 highway bazaar walls are mostly SUBDUED (cream, white,
# pale grey, muted peach/tan, local yellow-green) with saturation in signs/trims/glazing; A3 market blocks cream/pink/yellow
# with red accents; B1 residential lanes pastel green/peach/cream/orange. Shutters green/maroon/grey. Buildings in a
# CHARACTER-002+ zone use Tools/character_zones.PROFILES; outside every zone commercial vs residential use picks (fallback).
# Tour 20261013_091651: a literal reading of "subdued" rendered the bazaar near-white (playtests had already called pale
# walls washed out). Keep the survey hues but at mid-tone strength: tans, peach, terracotta, yellow-green, a few creams.
PAL_COMMERCIAL = ["#e2cfa8", "#d9a982", "#c98d6a", "#e6d8b8", "#c9c070", "#d8b48a", "#efe3c2", "#b9b2a6", "#e8bfa0", "#d2a868",
                  "#c7d0cc", "#e0c070"]
PAL_RESIDENTIAL = ["#b8d6a8", "#f0b48c", "#ecd9a8", "#ee9a6a", "#e6cc70", "#c4dfb8", "#f2c9a0", "#a9d0c4", "#f0e6d0", "#e2a088",
                   "#9fcc98", "#f4bf88"]
SHUTTERS = ["#3d7a4a", "#6e2a2e", "#8a8a86", "#4a6a8a", "#2f6a50", "#7a3a34"]
PASTEL = ["#f2c94c", "#f28b9b", "#7fb8e6", "#8fd3b0", "#f6a96b", "#efe3c2", "#c9705a", "#b9a3e3", "#f4f1ea", "#e6d06a", "#9ad0d8", "#ef9f7a"]
COLOUR_WORDS = {"yellow": "#f2c94c", "pink": "#f28b9b", "green": "#8fd3b0", "blue": "#7fb8e6", "white": "#f2f0ea",
                "cream": "#ece2c6", "orange": "#e8b07a", "red": "#c8635a", "grey": "#c4c4c0", "gray": "#c4c4c0",
                "peach": "#f0c8a8", "brown": "#9a7454", "salmon": "#e8957a", "terracotta": "#c9705a", "buff": "#d8c39a",
                "beige": "#e6d8b8", "turquoise": "#3fb3a8", "mint": "#9ad8c0", "maroon": "#7a2e2e", "purple": "#9a7ac8",
                "lilac": "#b9a3e3", "sky": "#7fb8e6", "lime": "#c9d36a"}


RULES_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "building_rules.json")  # playtest 2026-10-15: no copy-paste look
RULES = json.load(open(RULES_PATH, encoding="utf-8"))


# kit Facade_Gapfill_v002 fictional sample-shop phrases (signs/sign_definitions.json); artwork variants: Tools/render_signs.py
SIGN_TEXT = {"dot_grocer": "नमुना किराना", "dot_clothing": "नमुना कपडा पसल", "dot_eatery": "नमुना भोजनालय"}


def roll(oid, key):
    """Deterministic uniform [0, 1) per building and rule (independent of the legacy `seed`)."""
    return int(hashlib.md5(f"{oid}:{key}".encode()).hexdigest()[:8], 16) / 4294967296.0


def pick(oid, key, items):
    return items[int(roll(oid, key) * len(items)) % len(items)]


def weighted(oid, key, weights):
    r, acc = roll(oid, key), 0.0
    tot = sum(weights.values()) or 1.0
    for k, w in weights.items():
        acc += w / tot
        if r < acc:
            return k
    return list(weights)[-1]


def building_kind(p, mc, commercial, storeys, flags, area):
    K = RULES["kinds"]
    use = p.get("use")
    if mc.get("canopy"):
        return "canopy"
    if use in K["temple_uses"]:
        return "temple"
    if use in K["institution_uses"] or "institution" in flags:
        return "institution"
    if use in K["industrial_uses"] or (storeys <= 1 and area >= K["industrial_single_storey_min_area_m2"]):
        return "industrial"
    if commercial:
        return "shop_1st" if storeys <= 1 else "mixed"
    return "residential"


def colour_of(text, default):
    t = (text or "").lower()
    hits = [(t.find(w), c) for w, c in COLOUR_WORDS.items() if w in t]
    return min(hits)[1] if hits else default  # first colour named = main wall colour


def load_overrides():
    survey = json.load(open(SURVEY, encoding="utf-8")) if os.path.exists(SURVEY) else {}
    manual = {}
    for mp in (MANUAL, MANUAL.replace(".json", "_ext.json")):  # _ext: Milan/BusPark/Tinau/Hospital guides (bound 2026-10-13)
        if os.path.exists(mp):
            manual.update({k: v for k, v in json.load(open(mp, encoding="utf-8")).items() if not k.startswith("_") and k not in manual})
    return survey, manual


def frontage_flags(ring, tree):
    """Edges whose outward side has a road within 14 m (probe 7 m out, 7 m radius)."""
    front = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        L = float(np.hypot(*(b - a)))
        mid = (a + b) / 2
        out = np.array([(b - a)[1], -(b - a)[0]]) / max(L, 1e-6)
        probe = Point(*(mid + out * 7.0)).buffer(7.0)
        front.append(bool(L > 2.0 and len(tree.query(probe, predicate="intersects")) > 0))
    return front


def collect_buildings(radius=20000.0):
    """Geometry pass: [{osm_id, p, sv, mc, poly, ring, front}] for every building that gets a spec, + set of osm_ids with a
    precise survey / correction row. Shared with Tools/character_zones.py."""
    survey, manual = load_overrides()
    roads = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    lines = [LineString(np.asarray(f["properties"]["centreline_local_m"])[:, :2]) for f in roads
             if f["properties"]["class"] not in ("path", "footway", "steps") and len(f["properties"]["centreline_local_m"]) > 1]
    tree = STRtree(lines)
    busy_cls = set(RULES["shops"]["busy_road_classes"])
    busy_lines = [LineString(np.asarray(f["properties"]["centreline_local_m"])[:, :2]) for f in roads
                  if f["properties"]["class"] in busy_cls and len(f["properties"]["centreline_local_m"]) > 1]
    busy_tree = STRtree(busy_lines) if busy_lines else None
    B = json.load(open(os.path.join(DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    priv = None
    pp = gp("Data/private/home_place.json")
    if os.path.exists(pp):
        h = json.load(open(pp))
        priv = Point(h["east"], h["north"]).buffer(25.0)  # an optional private placement brings its own model
    out, precise = [], set()
    for f in B:
        p = f["properties"]
        oid = p["osm_id"]
        sv = survey.get(oid)
        mc = manual.get(oid) or {}
        if sv or mc:
            precise.add(oid)
        if not mc and p.get("use") == "shelter" and p.get("height_basis") == "area estimate":
            mc = {"canopy": True, "canopy_h": 3.5, "roof_colour": "#7a7e80"}  # bus-park stalls/shelters (survey BusPark guide): open, not 4-7 storeys
        if mc:
            sv = dict(sv or {})
        c = p["centroid_local_m"]
        near = any(math.hypot(c[0] - a, c[1] - b) < radius for a, b in CENTRES)
        if not (near or sv) or p.get("straddles_road_centreline") or (sv and sv.get("no_box")):
            continue
        g, clip_status = footprint_clips.clip_feature_geom(p)  # Data/footprint_clips.json (underpass passage etc.)
        if clip_status:
            CLIP_LOG.append({"osm_id": oid, "status": clip_status})
        if g is None:
            continue
        poly = max(getattr(g, "geoms", [g]), key=lambda x: x.area) if not g.is_empty else None
        if poly is None or poly.geom_type != "Polygon" or poly.area < 8:
            continue
        if priv is not None and poly.intersects(priv):
            continue
        poly = poly.simplify(0.15)
        ring = np.asarray(poly.exterior.coords)[:-1]
        if not shapely.Polygon(ring).exterior.is_ccw:
            ring = ring[::-1]
        busy = busy_tree is not None and any(frontage_flags(ring, busy_tree))
        out.append({"osm_id": oid, "p": p, "sv": sv, "mc": mc, "poly": poly, "ring": ring, "front": frontage_flags(ring, tree),
                    "busy": busy})
    return out, precise


def main():
    radius = float(sys.argv[1]) if len(sys.argv) > 1 else 200.0
    items, precise = collect_buildings(radius)
    # survey CHARACTER zones (Tools/character_zones.py). No READY batch -> zone is None = exactly the use-based rules below.
    import character_zones as cz
    batch = cz.find_batch()
    if batch is None:
        raise cz.PendingResolutionError("facades: no pinned character context; keep existing outputs")
    zone = None
    if batch is not None:
        zone, summary = cz.assign(items, batch, precise)
        cz.require_resolved(zone, "facade generation")  # whole-batch guard before assignment/spec/index output
        from character_output_guard import require_current_provenance
        require_current_provenance(zone, "facade generation", os.path.basename(batch))
        cz.write_assign(zone, summary, batch)
        brief = {k: summary[k] for k in ("types", "flags", "use_fallback")}
        print(f"character zones ({os.path.basename(batch)}): {json.dumps(brief)}")
    os.makedirs(OUT, exist_ok=True)
    index = []
    for it in items:
        p, sv, mc, poly, ring, front = it["p"], it["sv"], it["mc"], it["poly"], it["ring"], it["front"]
        oid = it["osm_id"]
        cx, cy = poly.centroid.coords[0]
        rnd = int(hashlib.md5(oid.encode()).hexdigest()[:8], 16)
        zr = zone.get(oid) if zone is not None else None
        P = cz.profile_of(zr) if zr else cz.FALLBACK
        flags = (zr or {}).get("flags") or []
        osm_st = max(int(p.get("storeys") or 1), 1)
        if p.get("height_basis") == "area estimate":
            osm_st = min(osm_st, STOREY_CAP.get(p.get("style"), 4))
        storeys = mc.get("storeys") or (sv or {}).get("storeys") or osm_st
        commercial = mc.get("commercial") or p.get("use") == "commercial_residential" or p.get("style") == "glass_ACP_bazaar_RCC" or bool((sv or {}).get("shop_names"))
        basis = None
        if zr is not None:
            if "commercial" in mc:
                commercial = bool(mc["commercial"])  # correction rows always win
            elif "institution" in flags and not (sv or {}).get("shop_names"):
                commercial, basis = False, "institution_extent"
            elif (not commercial and not sv and not flags and any(front) and P["shop_upgrade"] > 0
                  and (rnd >> 16) % 1000 < P["shop_upgrade"] * 1000):
                commercial, basis = True, "zone_estimate"  # ILLUSTRATIVE share of street-facing buildings given shops
        ctype = (zr or {}).get("char_type")
        SR = RULES["shops"]
        if (commercial and not sv and not mc and basis is None and not it.get("busy") and ctype not in SR["market_zones"]
                and roll(oid, "lane_shop") >= SR["lane_corner_shop_share"]):
            commercial, basis = False, "lane_no_shop"  # building_rules.json shops: estimate-only shops off busy roads
        style = p.get("style")
        area = float(poly.area)
        kind = building_kind(p, mc, commercial, int(storeys), flags, area)
        if P["palette_com"]:
            pal = P["palette_com"] if commercial else P["palette_res"]
            default_col = pal[rnd % len(pal)]
        else:
            default_col = (PAL_COMMERCIAL if commercial else PAL_RESIDENTIAL)[rnd % 12]
        base_col = mc.get("colour") or colour_of((sv or {}).get("facade_colour"), default_col)
        # Older RCC houses: only some are left as bare brick; most are plastered and painted (2026-10-13: whole districts
        # rendered as dark bare brick, e.g. all 1,249 west of the Tinau). Survey facade_material always wins.
        if P["brick"] is not None:  # zone share (A3 old-west provisional ~40 %), any style
            mat_default = "brick" if (rnd >> 4) % 100 < P["brick"] * 100 else "plaster"
        else:
            mat_default = "brick" if style == "old_RCC_brick_with_balconies" and rnd % 10 < 3 else "plaster"
        if "institution" in flags:
            mat_default = "plaster"
        # building_rules.json finish: wider colour spread (pastel / bright / raw concrete / exposed brick) for buildings
        # without a surveyed or corrected colour. Locked zones (tested palettes) keep the zone pick.
        FR, PALS = RULES["finish"], RULES["palettes"]
        finish = "survey" if (mc.get("colour") or colour_of((sv or {}).get("facade_colour"), None)) else "zone"
        locked = ctype in FR["locked_types"] or any(f in flags for f in FR["locked_flags"]) or kind in ("temple", "canopy")
        if finish == "zone" and not locked:
            wts = dict(FR["weights"].get(ctype) or FR["weights"]["commercial" if commercial else "default"])
            if P["brick"] is not None or kind == "institution" or (sv or {}).get("facade_material"):
                wts.pop("brick", None)  # zone brick share / survey material already decide brick
            finish = weighted(oid, "finish", wts)
            if finish in ("pastel", "bright", "raw_concrete"):
                pal = [c for c in PALS[finish] if not (ctype == "A3_OLDWEST" and c in cz.A3_PAL)]
                base_col = pick(oid, "finish_col", pal)
            elif finish == "brick" and mat_default == "plaster":
                mat_default = "brick"
        material = (sv or {}).get("facade_material") or mat_default
        if material == "brick" and finish != "survey":
            finish = "brick"
        trim_red = (rnd % 3 == 0) if P["trim_red"] is None else ((rnd >> 8) % 100 < P["trim_red"] * 100)
        trim = mc.get("trim") or ("#b0463c" if trim_red else (pick(oid, "trim", PALS["trims"]) if P["trim_red"] is None else "#f4f2ea"))
        # ---- rooftop + balcony rules (building_rules.json). Survey rooftop_structure "none" only excludes an added roof
        # enclosure (stair head / canopy); it says nothing about tanks (ZONE-FEATURE-INVENTORY-20261015-002 handoff).
        rs = ((sv or {}).get("rooftop_structure") or "").lower()
        open_top = bool(mc.get("open_top")) or any(w in rs for w in ("tin", "canopy", "shed", "sheet"))
        roof_none = rs == "none"
        st_i = int(storeys)
        OT, UF = RULES["open_top_canopy"], RULES["unfinished_top"]
        free = not sv and not mc  # unsurveyed: rules may add roof items
        if (free and not open_top and kind in OT["kinds"] and st_i >= OT["min_storeys"]
                and roll(oid, "open_top") < OT["share"].get(ctype, OT["share"]["default"])):
            open_top = True
        unfinished = (free and not open_top and kind in UF["kinds"] and st_i >= UF["min_storeys"] and "institution" not in flags
                      and roll(oid, "unfinished") < UF["share"].get(ctype, UF["share"]["default"]))
        WT = RULES["water_tank"]
        tshare = WT["share"].get(kind, {}).get("1" if st_i <= 1 else "2+", 0.0)
        tanks = 1 if roll(oid, "tank") < tshare else 0
        if tanks and area >= WT["second_tank_min_roof_area_m2"] and roll(oid, "tank2") < WT["second_tank_share"]:
            tanks = 2
        SH = RULES["stair_head"]["share"].get(kind)
        stair_head = bool(SH and st_i >= 2 and not roof_none and not open_top and not mc.get("canopy")
                          and roll(oid, "stair") < SH["2" if st_i == 2 else "3+"])
        # kit Rooftop_Assets_v001 items (building_rules.json tank_colour / solar_heater / rebar_columns / roof_canopy / dish /
        # clothes_line; all ESTIMATE). Placed by Tools/make_parts.py; survey/correction rows get none of the optional items.
        band = "1" if st_i <= 1 else "2+"
        tank_colours = [weighted(oid, f"tank_col{k}", RULES["tank_colour"]["weights"]) for k in range(tanks)]
        SO = RULES["solar_heater"]
        sshare = SO["share"].get(kind, {}).get(band, 0.0)
        if band == "2+" and kind in ("residential", "mixed") and ctype in SO["by_zone"]:
            sshare = SO["by_zone"][ctype]
        solar = free and not open_top and roll(oid, "solar") < sshare
        RC = RULES["rebar_columns"]
        rebar = unfinished and roll(oid, "rebar") < RC["share_of_unfinished"]
        stub_h = float(weighted(oid, "stub_h", RC["stub_height_weights"])) if rebar else None
        RCN = RULES["roof_canopy"]
        roof_canopy = (free and not open_top and not unfinished and kind in RCN["kinds"] and st_i >= RCN["min_storeys"]
                       and roll(oid, "roof_canopy") < RCN["share"].get(ctype, RCN["share"]["default"]))
        dish = free and not open_top and roll(oid, "dish") < RULES["dish"]["share"].get(kind, 0.0)
        clothes = free and not open_top and st_i >= 2 and roll(oid, "clothes") < RULES["clothes_line"]["share"].get(kind, 0.0)
        if unfinished:
            parapet = "none"
        else:
            parapet = weighted(oid, "parapet", RULES["parapet"]["share"])
        BR = RULES["balconies"]["share"]
        if sv:
            balconies, balcony_observation = facade_balcony_from_override(sv)
        else:
            bshare = BR.get(kind, 0.0) if kind not in ("residential", "mixed") or style != "old_RCC_brick_with_balconies" else BR[style]
            bz = RULES["balconies"].get("by_zone", {}).get(ctype)
            if bz is not None and kind in ("residential", "mixed"):
                bshare = bz
            balconies = st_i >= 2 and roll(oid, "balcony") < bshare
            balcony_observation = estimate_observation(balconies)
        sh_pal = P["shutters"] or SHUTTERS
        # ---- kit Facade_Gapfill_v002 (building_rules.json timber_windows / brick_type / front_clad / beam_band /
        # shop_signs_dot; all ESTIMATE shares, recipes in dot_inbox/World_Assets_v002/Facade_Gapfill_v002/recipes).
        old_char = style == "old_RCC_brick_with_balconies" or ctype == "A3_OLDWEST"
        TW = RULES["timber_windows"]["share"]
        tw_share = 0.0
        if kind not in ("temple", "canopy", "institution", "industrial") and "institution" not in flags:
            tw_share = (TW["old_brick"] if material == "brick" else TW["old_plaster"]) if old_char else (TW["other_brick"] if material == "brick" else 0.0)
        window_type = "timber" if roll(oid, "timber_win") < tw_share else "grille"
        brick_type = None
        if material == "brick":  # old_brick_timber_windows recipe: running-bond brick carrier around timber windows
            brick_type = "running" if window_type == "timber" else weighted(oid, "brick_type", RULES["brick_type"]["weights"])
        FCL = RULES["front_clad"]["share"]
        front_clad, clad_colour = None, None
        if (commercial and kind in ("mixed", "shop_1st") and st_i >= 2 and material != "brick" and finish != "survey" and not mc
                and not locked and ctype != "A3_OLDWEST"
                and roll(oid, "front_clad") < FCL.get(style, FCL.get(ctype, FCL["default"]))):
            front_clad, clad_colour = "acp", pick(oid, "clad_col", RULES["palettes"]["acp"])
        BBW = RULES["beam_band"]["weights"]
        if front_clad == "acp":
            beam_band = "acp"  # glass_acp_commercial recipe: ACP band over the shop front
        elif kind == "institution" or "institution" in flags:
            beam_band = weighted(oid, "beam_band", BBW["institution"])
        else:
            beam_band = weighted(oid, "beam_band", BBW.get(ctype) or BBW["commercial" if commercial else "default"])
        surveyed_sign = ((sv or {}).get("shop_names") or "").split("|")[0].strip() or None
        dot_signs = []
        SD = RULES["shop_signs_dot"]
        if (commercial and not surveyed_sign and not mc.get("canopy") and P["sign_bay"] > 0
                and roll(oid, "dot_signs") < SD["building_share"].get(ctype, SD["building_share"]["default"])):
            for i in range(len(ring)):  # bays exactly as make_parts.py / make_clutter.py lay out the shutters
                L = float(np.hypot(*(ring[(i + 1) % len(ring)] - ring[i])))
                if not front[i] or L < 2.8:
                    continue
                nb = int(L // 3.05)
                w = 3.0 if nb >= 1 else 2.7
                nb = max(nb, 1)
                off = (L - nb * (w + 0.05)) / 2
                for j in range(nb):
                    if P["sign_bay"] < 1.0 and roll(oid, f"dsb{i}_{j}") >= P["sign_bay"]:
                        continue
                    ph = weighted(oid, f"dsp{i}_{j}", SD["phrase_weights"])
                    var = int(roll(oid, f"dsv{i}_{j}") * SD["variants_per_phrase"]) % SD["variants_per_phrase"]
                    dot_signs.append([i, round(off + j * (w + 0.05), 3), w, f"dot_{ph.split('_', 1)[1]}_v{var}"])
        ground_z, floor_z = frontage.building_z(p)  # Data/frontage_z.json (street-level frontages) when present
        spec = {
            "osm_id": oid, "centroid": [cx, cy], "ground_z": ground_z,
            "floor_z": min(floor_z, ground_z + 0.9),
            "footprint": [[float(x - cx), float(y - cy)] for x, y in ring], "frontage": front,
            "storeys": int(storeys), "storey_h": 3.0, "ground_h": 3.4 if commercial else 3.0,
            "colour": base_col, "trim": trim, "material": material, "finish": finish, "kind": kind,
            "shutters": commercial and not mc.get("canopy"), "shutter_colour": mc.get("shutter_colour") or colour_of((sv or {}).get("notes"), sh_pal[(rnd // 7) % len(sh_pal)]),
            "balconies": balconies,
            "balcony_observation": balcony_observation,
            # 'sign' = the building has its own boards (make_clutter then adds no generic atlas boards): a surveyed shop
            # name (render_signs Edge board on the longest frontage) or survey sample boards per shop bay (dot_signs).
            "sign": surveyed_sign or (SIGN_TEXT[dot_signs[0][3].rsplit("_v", 1)[0]] if dot_signs else None),
            "sign_source": "survey" if surveyed_sign else ("dot_sample_art" if dot_signs else None),
            "dot_signs": dot_signs, "window_type": window_type, "brick_type": brick_type,
            "front_clad": front_clad, "clad_colour": clad_colour, "beam_band": beam_band,
            "rooftop_tank": tanks > 0, "tanks": tanks, "tank_stand": tanks > 0 and roll(oid, "stand") < WT["stand_share"],
            "tank_on_stairhead": stair_head and roll(oid, "tank_on_sh") < WT["on_stairhead_share"],
            "tank_scale": round(WT["scale_range"][0] + roll(oid, "tank_scale") * (WT["scale_range"][1] - WT["scale_range"][0]), 3),
            "stair_head": stair_head, "parapet": parapet, "unfinished_top": unfinished, "roof_seed": int(roll(oid, "roof_pos") * 1e6),
            "tank_colours": tank_colours, "solar_heater": bool(solar), "rebar_columns": bool(rebar), "column_stub_m": stub_h,
            "roof_canopy": bool(roof_canopy), "dish": bool(dish), "clothes_line": bool(clothes),
            "canopy": bool(mc.get("canopy")), "canopy_h": mc.get("canopy_h"), "roof_colour": mc.get("roof_colour"),
            # Project rule 2026-10-14: an open rooftop metal canopy/shed is NOT a storey. Survey rooftop_structure values like
            # tin_shed/canopy add an open posts + sheet-roof band above the counted storeys (blender_facades open_top).
            "open_top": open_top,
            "corrected": bool(mc),
            "surveyed": bool(sv), "sv_capture": (sv or {}).get("sv_capture"), "seed": rnd,
        }
        if zr is not None:  # only with a zone batch: unzoned output stays byte-identical to the pre-zone specs
            spec.update({"zone_id": zr["zone_id"], "char_type": zr["char_type"], "zone_confidence": zr["zone_confidence"],
                         "zone_flags": flags, "zone_basis": zr["basis"], "commercial_basis": basis, "glazed_share": P["glazed"], "resolution": zr["resolution"]})
        # Observation transport only: existing model switches and resolution stay separate.
        spec.update(ground_use_spec_fields(sv))
        path = os.path.join(OUT, f"{oid}.json")
        json.dump(spec, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        index.append({"osm_id": oid, "spec": path, "surveyed": bool(sv)})
    json.dump(index, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    json.dump(CLIP_LOG, open(os.path.join(OUT, "clip_log.json"), "w", encoding="utf-8"), indent=1)
    for c in CLIP_LOG:
        print(f"facade specs: {c['osm_id']} {c['status']}")
    print(f"facade specs: {len(index)} buildings ({sum(i['surveyed'] for i in index)} surveyed) -> {OUT}")

if __name__ == "__main__":
    main()
