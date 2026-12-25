"""Neighbourhood character zones (survey CHARACTER-* batches) -> per-building zone / type assignment + styling profiles.

Source: the latest READY batch <workspace>/dot_work/survey/out/character/CHARACTER-* (by name; GALLI_CHARACTER_BATCH
overrides). Approved ESTIMATED zoning, confidence LOW: zones.csv (polygons in lon/lat, or street lists of
partial OSM ways whose geometry is in the batch's *_osm_sanitized.json), priority (higher wins), types.csv (A1/A3/B1
qualitative profiles), surface_exceptions.geojson (water/woodland/agricultural/park/institution extents).

Rules (notes.md): precise per-building survey rows (Data/survey_overrides.json) and manual correction files
(Data/manual_corrections*.json) always override; nearest-type fallback is DISABLED, so a building outside every zone
keeps the existing use-based fallback (basis "use_fallback"); A3 NZ-A3-OLDWEST-PROVISIONAL keeps old brick/timber
character (profile "A3_OLDWEST"), never the permanent market-block recipe.

Our interpretation (not the survey's):
- polygon zones: a building belongs when its footprint centroid is inside the polygon.
- street-list zones: a building belongs when its footprint is within 25 m of the listed way portions AND one of its
  frontage edges (make_facade_specs.frontage_flags) faces that road: the edge's outward normal is within 60 deg of the
  direction from the edge midpoint to the nearest point of the way portion, and that point is within 28 m.
- overlaps: highest zone priority wins; equal priority -> first in zones.csv.
- surface exceptions (by footprint centroid): river/water, woodland, agricultural, park/garden -> flag "in_exception"
  (building kept; no clutter/bikes/signs; residential palette); institution extents -> flag "institution" (no shop
  signs/awnings/goods; plain finishes, no zone shop upgrade).
PROFILES below are hand-maintained, ILLUSTRATIVE numbers derived from the qualitative types.csv text (survey measured no
shares or densities). make_facade_specs.py (palette/material/shutters/glazing) and make_clutter.py (densities) read them.
Run (writes Data/character_assign.json; make_facade_specs.py also does this itself):
python -I Tools/character_zones.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import csv
import json
import os
import shutil
import sys
import time

import numpy as np
import shapely
import shapely.ops
from character_resolution import ResolutionContext, PendingResolutionError, require_resolved
from shapely.geometry import LineString, MultiLineString, Point, Polygon, shape
from shapely.strtree import STRtree

ROOT = gp("@ws/dot_work/survey/out/character")
ANCHOR = (743189.9630886554, 3066615.0644775545)  # EPSG:32644 easting/northing of local (0, 0)
DATA_OUT = gp("Data")
ASSIGN = os.environ.get("GALLI_CHARACTER_ASSIGN") or os.path.join(DATA_OUT, "character_assign.json")
STREET_NEAR_M = 25.0
STREET_FACE_TOL_M = 3.0  # frontage edge midpoint may sit a little further than the footprint's nearest corner
FACE_COS = 0.5  # edge outward normal within 60 deg of the direction to the listed road
EXCEPTION_KINDS = {"river_or_water_surface", "woodland_surface", "agricultural_surface", "park_or_garden_surface"}
INSTITUTION_KINDS = {"institution_tagged_extent"}

_COM = ["#e2cfa8", "#d9a982", "#c98d6a", "#e6d8b8", "#c9c070", "#d8b48a", "#efe3c2", "#b9b2a6", "#e8bfa0", "#d2a868",
        "#c7d0cc", "#e0c070"]  # = make_facade_specs.PAL_COMMERCIAL
_RES = ["#b8d6a8", "#f0b48c", "#ecd9a8", "#ee9a6a", "#e6cc70", "#c4dfb8", "#f2c9a0", "#a9d0c4", "#f0e6d0", "#e2a088",
        "#9fcc98", "#f4bf88"]  # = make_facade_specs.PAL_RESIDENTIAL
A3_PAL = ["#efe3c2", "#f2c9c9", "#f2d36b", "#f4e6b0", "#eab0b8", "#e8c860", "#f6efd8", "#f0a8a0", "#e9d27a", "#f3d9c4",
          "#e6b8c8", "#f5e08a"]  # cream / pink / yellow (types.csv A3)
B2_PAL = ["#b8b4d8", "#9cc0d8", "#8fd0c4", "#f0b8c0", "#f2c6a6", "#ecd98a", "#f2f0ea", "#c4c4c0", "#a9b8e0", "#e8a8b0",
          "#d8d0e8", "#b0d8d0"]
OLDWEST_PAL = ["#cbb79a", "#b9a48a", "#d4c4a8", "#a89a86", "#c8b49c", "#bfae96", "#d8ccb4", "#b4a08c", "#c2b8a6", "#d0bca0",
               "#a99886", "#cdbfa9"]  # muted, aged plaster beside bare brick (A3 old-west provisional)
PLAIN_PAL = ["#f2f0ea", "#e6e2d6", "#d8d6ce", "#ece2c6"]  # institution extents: plain finishes
# Every value ILLUSTRATIVE (types.csv gives no measured shares). None = keep the current generic rule exactly.
#   glazed: share of 3 m shop bays with a glass front (make_parts; generic rule = every 4th bay)
#   shop_upgrade: share of street-facing, non-surveyed, not-commercial-by-data buildings given shops (zone estimate)
#   sign_bay: share of shop bays with a board; upper_sign / vertical_sign: share of shop buildings with a stacked
#   first-floor board row / a projecting vertical board; awning / goods / carts: shares of shop bays;
#   bikes_shop: two-wheelers per 30 m of shop frontage (uniform range); bikes_house: chance per house frontage edge;
#   drop_fifths: service drops to n/5 of street-facing buildings; bundle: cable bundles on its roads; strands: range.
FALLBACK = dict(palette_com=None, palette_res=None, trim_red=None, shutters=None, brick=None, glazed=None, shop_upgrade=0.0,
                sign_bay=1.0, upper_sign=0.0, vertical_sign=0.0, awning=0.40, awning_slots=None, goods=0.20, carts=0.0,
                bikes_shop=(4, 10), bikes_house=0.15, drop_fifths=2, bundle=False, strands=(6, 13))
PROFILES = {
    "A1": dict(FALLBACK, palette_com=_COM, palette_res=_COM, glazed=0.40, shop_upgrade=0.5, upper_sign=0.30, awning=0.30,
               goods=0.20, bikes_shop=(5, 10), bikes_house=0.20, bundle=True),  # highway bazaar; rooftop ad frames: not done
    "A3": dict(FALLBACK, palette_com=A3_PAL, palette_res=A3_PAL, trim_red=0.6, shutters=["#3d7a4a", "#6e2a2e", "#2f6a50", "#7a3a34"],
               glazed=0.20, shop_upgrade=0.75, upper_sign=0.15, vertical_sign=0.25, awning=0.60,
               awning_slots=["AwningBlue", "CrateYellow", "AwningGreen", "AwningTin"], goods=0.50, carts=0.25,
               bikes_shop=(7, 13), bikes_house=0.30, drop_fifths=3, bundle=True, strands=(10, 17)),
    # Same densities as A3, but NOT the permanent market-block recipe: muted aged finishes, ~40 % bare brick, few glass fronts.
    "A3_OLDWEST": dict(FALLBACK, palette_com=OLDWEST_PAL, palette_res=OLDWEST_PAL, trim_red=0.15,
                       shutters=["#5a4a3a", "#6e2a2e", "#4a5a4a", "#7a7a74"], brick=0.40, glazed=0.05, shop_upgrade=0.5,
                       upper_sign=0.0, vertical_sign=0.15, awning=0.60, awning_slots=["AwningTin", "AwningGreen", "AwningTin", "AwningRed"],
                       goods=0.45, carts=0.15, bikes_shop=(6, 12), bikes_house=0.25, drop_fifths=3, bundle=True, strands=(10, 17)),
    # CHARACTER-20261013-004 B2 (west-bank older dense lanes): lavender/blue/turquoise/pink/peach/yellow/white/grey plaster with
    # exposed brick, low sheet covers, no wide footpath, thin-to-dense wire runs; no type-wide goods. Values illustrative.
    "B2": dict(FALLBACK, palette_com=B2_PAL, palette_res=B2_PAL, trim_red=0.1, shutters=["#5a4a3a", "#4a6a8a", "#7a7a74"],
               brick=0.30, glazed=0.0, shop_upgrade=0.0, sign_bay=0.5, awning=0.15, awning_slots=["AwningTin"], goods=0.0,
               bikes_shop=(3, 6), bikes_house=0.30, drop_fifths=4, bundle=False),
    # CHARACTER-20261013-005 A2 Mahendra Hwy frontage, two variants (survey: must stay distinct). WEST_GREEN: scattered mixed
    # fronts with green/open gaps and gravel/earth forecourts -> sparse shops, few signs/goods. EAST_URBAN_WORKS: urban strip
    # with works/larger rear forms and dusty forecourts -> A1-like signage, fewer awnings. Values illustrative.
    "A2_WEST": dict(FALLBACK, palette_com=_COM, palette_res=_RES, glazed=0.10, shop_upgrade=0.15, sign_bay=0.7, awning=0.15,
                    goods=0.10, bikes_shop=(3, 7), bikes_house=0.15, drop_fifths=2, bundle=False),
    "A2_EAST": dict(FALLBACK, palette_com=_COM, palette_res=_COM, glazed=0.25, shop_upgrade=0.4, upper_sign=0.15, awning=0.20,
                    goods=0.15, bikes_shop=(4, 9), bikes_house=0.20, drop_fifths=2, bundle=True),
    # CHARACTER-20261013-006 B3 peri-urban settlement edge (SW): agricultural lanes, soft margins, open parcels, trees and
    # compounds -> sparse shops/signs, no goods, light wires, bikes at gates. Morphology only; values illustrative.
    "B3": dict(FALLBACK, palette_com=_RES, palette_res=_RES, brick=0.15, glazed=0.0, shop_upgrade=0.0, sign_bay=0.5, awning=0.10,
               goods=0.0, bikes_shop=(2, 5), bikes_house=0.15, drop_fifths=2, bundle=False),
    "B1": dict(FALLBACK, palette_com=_RES, palette_res=_RES, glazed=0.15, shop_upgrade=0.0, sign_bay=0.6, awning=0.10,
               goods=0.05, bikes_shop=(3, 6), bikes_house=0.20, drop_fifths=3, bundle=False),  # potted plants / gates: not done
}
INSTITUTION = dict(FALLBACK, palette_com=PLAIN_PAL, palette_res=PLAIN_PAL, trim_red=0.0, glazed=0.0, sign_bay=0.0, awning=0.0,
                   goods=0.0, bikes_house=0.15)
EXCEPTION = dict(FALLBACK, palette_com=_RES, palette_res=_RES, sign_bay=0.0, awning=0.0, goods=0.0, bikes_shop=(0, 0),
                 bikes_house=0.0, drop_fifths=0)


def profile_key(zone_id, type_id):
    if type_id == "A3" and zone_id and "OLDWEST" in zone_id:
        return "A3_OLDWEST"
    if type_id == "A2":
        return "A2_WEST" if zone_id and "WEST" in zone_id else "A2_EAST"
    if type_id == "A4":  # CHARACTER-20261013-003: OLDWEST now references A4 (old bazaar: brick/render/timber, varied fronts)
        return "A3_OLDWEST"
    return type_id


def profile_of(spec_or_row):
    """Profile dict for a facade spec / assignment row (keys char_type + zone_flags); FALLBACK when unzoned."""
    decision = spec_or_row.get("resolution")
    if decision is not None and (decision.get("allow_new_treatment") is not True
                                 or decision.get("status") != "resolved"
                                 or decision.get("schema") != "galli.character-resolution.v1"):
        raise PendingResolutionError("profile_of: unresolved record cannot use a generic profile")
    flags = spec_or_row.get("zone_flags") or spec_or_row.get("flags") or []
    if flags and decision is None:
        raise PendingResolutionError("profile_of: legacy exception flags require pinned provenance review")
    if decision is not None:
        flags = decision.get("active_flags", [])
    key = spec_or_row.get("char_type")
    if key is not None and key not in PROFILES:
        raise PendingResolutionError("profile_of: unsupported/reference-only type cannot use FALLBACK: " + str(key))
    if "in_exception" in flags:
        return EXCEPTION
    if "institution" in flags:
        return INSTITUTION
    return PROFILES.get(spec_or_row.get("char_type"), FALLBACK)


def find_batch(root=ROOT):
    """Latest READY CHARACTER-* batch directory (by name), or None."""
    env = os.environ.get("GALLI_CHARACTER_BATCH")
    if env:
        return env if os.path.exists(os.path.join(env, "zones.csv")) else None
    if not os.path.isdir(root):
        return None
    for name in sorted(os.listdir(root), reverse=True):
        d = os.path.join(root, name)
        if name.startswith("CHARACTER-") and os.path.exists(os.path.join(d, "READY.json")) and os.path.exists(os.path.join(d, "zones.csv")):
            return d
    return None


_TR = None


def to_local(lon, lat):
    """lon/lat (WGS84) -> local metres (east, north) = EPSG:32644 minus ANCHOR."""
    global _TR
    if _TR is None:
        from pyproj import Transformer
        _TR = Transformer.from_crs("EPSG:4326", "EPSG:32644", always_xy=True)
    x, y = _TR.transform(np.asarray(lon, float), np.asarray(lat, float))
    return np.stack([np.asarray(x) - ANCHOR[0], np.asarray(y) - ANCHOR[1]], -1)


def _way_portion(nodes, frm, to):
    """Local polyline of an OSM way between (segment_index, fraction) positions."""
    xy = to_local([g["lon"] for g in nodes], [g["lat"] for g in nodes])

    def at(pos):
        i = min(int(pos["segment_index"]), len(xy) - 2)
        return xy[i] + (xy[i + 1] - xy[i]) * float(pos["fraction"])
    i0, i1 = int(frm["segment_index"]), int(to["segment_index"])
    pts = [at(frm)] + [xy[k] for k in range(i0 + 1, min(i1, len(xy) - 2) + 1)] + [at(to)]
    return LineString(pts)


def load_zones(batch):
    """[{zone_id, type_id, priority, confidence, kind ('polygon'|'roads'), geom (local), order}]"""
    ways = {}
    for fn in os.listdir(batch):
        if fn.endswith("_osm_sanitized.json"):
            for e in json.load(open(os.path.join(batch, fn), encoding="utf-8")).get("elements", []):
                if e.get("type") == "way" and e.get("geometry"):
                    ways.setdefault(e["id"], e["geometry"])
    zones = []
    for k, r in enumerate(csv.DictReader(open(os.path.join(batch, "zones.csv"), encoding="utf-8"))):
        g = json.loads(r["geometry"])
        z = dict(zone_id=r["zone_id"], type_id=r["type_id"], priority=float(r["priority"]), confidence=r["confidence"], order=k)
        z["source_metadata"] = {key: value for key, value in r.items() if key != "geometry"}
        if r["geometry_type"] == "polygon":
            rings = [to_local([p[0] for p in ring], [p[1] for p in ring]) for ring in g]
            z.update(kind="polygon", geom=shapely.make_valid(Polygon(rings[0], rings[1:])))
        elif r["geometry_type"] == "osm_way_ids":
            parts, missing = [], []
            for s in g["osm_way_segments"]:
                if s["osm_way_id"] in ways:
                    parts.append(_way_portion(ways[s["osm_way_id"]], s["from"], s["to"]))
                else:
                    missing.append(s["osm_way_id"])
            z.update(kind="roads", geom=MultiLineString([list(p.coords) for p in parts]), missing_ways=missing)
        else:
            raise ValueError(f"{r['zone_id']}: unknown geometry_type {r['geometry_type']}")
        zones.append(z)
    return zones


def resolution_context(batch, zones=None):
    return ResolutionContext.from_batch(batch, load_zones(batch) if zones is None else zones, PROFILES, ANCHOR)


def load_exceptions(batch):
    """Full metadata + local geometry; reference evidence is NOT automatic styling."""
    return resolution_context(batch).exceptions


def assign(buildings, batch, precise=frozenset(), context=None):
    """buildings: [{osm_id, poly (local footprint Polygon), ring (N,2 CCW), front [bool per edge]}].
    precise: osm_ids with survey / correction rows (recorded; they override styling in make_facade_specs).
    -> {osm_id: {zone_id, type_id, char_type, zone_confidence, flags, basis}}, summary dict"""
    context = context or resolution_context(batch)
    zones = list(context.zones.values())
    exc = context.exceptions
    cents = [b["poly"].centroid for b in buildings]
    best = [None] * len(buildings)  # (priority, -order, zone)

    def offer(i, z):
        key = (z["priority"], -z["order"])
        if best[i] is None or key > best[i][0]:
            best[i] = (key, z)

    tree = STRtree([b["poly"] for b in buildings])
    for z in zones:
        if z["kind"] == "polygon":
            shapely.prepare(z["geom"])
            for i in tree.query(z["geom"]):
                if z["geom"].contains(cents[i]):
                    offer(int(i), z)
        else:
            near = z["geom"].buffer(STREET_NEAR_M)
            for i in tree.query(near):
                b = buildings[int(i)]
                if b["poly"].distance(z["geom"]) > STREET_NEAR_M:
                    continue
                ring = np.asarray(b["ring"])
                for k, f in enumerate(b["front"]):
                    if not f:
                        continue
                    a_, b_ = ring[k], ring[(k + 1) % len(ring)]
                    L = float(np.hypot(*(b_ - a_)))
                    out = np.array([(b_ - a_)[1], -(b_ - a_)[0]]) / max(L, 1e-6)
                    mid = (a_ + b_) / 2
                    q = shapely.ops.nearest_points(z["geom"], Point(*mid))[0]
                    v = np.array([q.x, q.y]) - mid
                    dv = float(np.hypot(*v))
                    if dv <= STREET_NEAR_M + STREET_FACE_TOL_M and float(out @ v) >= FACE_COS * dv:
                        offer(int(i), z)
                        break
    rows, summary = {}, {"zones": {}, "types": {}, "flags": {}, "use_fallback": 0, "precise_rows_in_zones": 0}
    for i, b in enumerate(buildings):
        flags = []
        if best[i] is None:
            row = dict(zone_id=None, type_id=None, char_type=None, zone_confidence=None, basis="use_fallback")
            summary["use_fallback"] += 1
        else:
            z = best[i][1]
            row = dict(zone_id=z["zone_id"], type_id=z["type_id"], char_type=profile_key(z["zone_id"], z["type_id"]),
                       zone_confidence=z["confidence"], basis="zone_estimate")
            summary["zones"][z["zone_id"]] = summary["zones"].get(z["zone_id"], 0) + 1
            summary["types"][row["char_type"]] = summary["types"].get(row["char_type"], 0) + 1
            summary["precise_rows_in_zones"] += b["osm_id"] in precise
        row["flags"] = sorted(flags)
        row["precise_row"] = b["osm_id"] in precise
        # Assignment describes the candidate; resolution governs NEW output.
        if b.get("frontage_association"):
            row["frontage_association"] = b["frontage_association"]
        if b.get("explicit_exclusions"):
            row["explicit_exclusions"] = b["explicit_exclusions"]
        row["resolution"] = context.resolve(row, cents[i], precise=row["precise_row"])
        for f in flags:
            summary["flags"][f] = summary["flags"].get(f, 0) + 1
        rows[b["osm_id"]] = row
    summary["zone_list"] = [{k: z[k] for k in ("zone_id", "type_id", "priority", "kind")} | ({"missing_ways": z["missing_ways"]} if z.get("missing_ways") else {})
                            for z in zones]
    summary["resolution_statuses"] = {status: sum(r["resolution"]["status"] == status for r in rows.values()) for status in ("resolved", "pending", "excluded")}
    summary["exceptions"] = len(exc)
    return rows, summary


def write_assign(rows, summary, batch, path=ASSIGN):
    """Writes the assignment (previous file moved to .trash/<ts>, never deleted)."""
    require_resolved(rows, "character assignment write")
    from character_output_guard import require_current_provenance
    require_current_provenance(rows, "character assignment write", os.path.basename(batch))
    production_assign = os.path.join(DATA_OUT, "character_assign.json")
    if (os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(production_assign))
            and os.path.exists(path)):
        with open(path, encoding="utf-8") as existing:
            existing_ids = set(json.load(existing).get("buildings", {}))
        if set(rows) != existing_ids:
            raise PendingResolutionError("partial scope cannot replace city assignment; use a fresh isolated output")
    if os.path.exists(path):
        dst = os.path.join(gp(".trash"), "character_" + time.strftime("%Y%m%d_%H%M%S"))
        os.makedirs(dst, exist_ok=True)
        shutil.move(path, os.path.join(dst, os.path.basename(path)))
    json.dump({"_source": "Tools/character_zones.py from " + os.path.basename(batch) + " (approved ESTIMATED zoning, "
               "confidence low; precise survey/correction rows override; nearest-type fallback disabled)",
               "batch": os.path.basename(batch), "summary": summary, "buildings": rows},
              open(path, "w", encoding="utf-8"), indent=0, ensure_ascii=False)


def load_assign(path=ASSIGN):
    """{osm_id: row} or None when no assignment file exists."""
    if not os.path.exists(path):
        return None
    return json.load(open(path, encoding="utf-8"))["buildings"]


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import make_facade_specs as mfs
    batch = find_batch()
    if batch is None:
        print("character zones: no READY CHARACTER-* batch found; nothing written (generation keeps the use-based fallback)")
        return
    buildings, precise = mfs.collect_buildings()
    rows, summary = assign(buildings, batch, precise)
    write_assign(rows, summary, batch)
    print(f"character zones ({os.path.basename(batch)}): {len(rows)} buildings -> {ASSIGN}")
    print(json.dumps({k: summary[k] for k in ("zones", "types", "flags", "use_fallback", "precise_rows_in_zones")}))


if __name__ == "__main__":
    main()
