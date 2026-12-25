"""Hand-maintained footprint clips (Data/footprint_clips.json): keep reserved passages clear of generated buildings.

Each clip is a polygon (local metres). A building footprint that intersects it is replaced by footprint - clip for
every generated form of that building (make_facade_specs -> Blender facade + parts, make_meshes boxes, make_street
shutters, make_props tanks). The building itself is not deleted: if the remainder is a sliver (area < MIN_AREA_M2 or
narrower than MIN_WIDTH_M) it is skipped for this build and logged as 'suppressed by <clip id>'. Remove a clip from
the JSON to revert it. butwal_data is never edited.

"auto_carriageway" (playtest 2026-10-14: "trim anything that disturbs the road"): when enabled, every footprint is also
clipped against the drawn carriageway of every ground road (the roads_v2 Road/RoadMinor/Track polygons: section width,
straight passages included; not footpaths, medians or decks), grown by margin_m. Classes in exclude_classes
(pedestrian paths/steps that OSM runs through arcades and passages) are left out. Same sliver rule; set
"enabled": false to revert.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

import shapely
from shapely.geometry import shape

OUT = gp("Data")
PATH = os.path.join(OUT, "footprint_clips.json")
MIN_AREA_M2 = 6.0
MIN_WIDTH_M = 1.5

_CACHE = {}
_AUTO = {}
AUTO_EXCLUDE = ("path", "footway", "steps", "pedestrian", "cycleway", "bridleway", "corridor", "elevator")


def auto_settings(path=PATH):
    """The 'auto_carriageway' entry ({} when absent or disabled)."""
    if not os.path.exists(path):
        return {}
    a = json.load(open(path, encoding="utf-8")).get("auto_carriageway") or {}
    return a if a.get("enabled") else {}


def carriageways(path=PATH, features=None):
    """(STRtree, [polygon]) of the drawn carriageways grown by the auto margin; None when auto clipping is off.

    features: roads.geojson features (default butwal_data), level overrides applied here (straightened passages)."""
    if path in _AUTO and features is None:
        return _AUTO[path]
    default = features is None
    a = auto_settings(path)
    if not a:
        if default:
            _AUTO[path] = None
        return None
    import numpy as np
    import road_profile
    if features is None:
        features = json.load(open(os.path.join(road_profile.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    features = json.loads(json.dumps(features))
    road_profile.apply_level_overrides(features)
    margin = float(a.get("margin_m", 0.15))
    skip = set(a.get("exclude_classes", AUTO_EXCLUDE))
    polys = []
    for f in features:
        p = f["properties"]
        if p.get("bridge") or float(p.get("layer") or 0) != 0 or p.get("class") in skip:
            continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        if len(cl) < 2:
            continue
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
        g = shapely.LineString(cl[:, :2]).buffer(width / 2 + margin, cap_style="flat", join_style="round")
        if p.get("_passage_polygon_local_m"):
            g = g.union(shapely.Polygon(p["_passage_polygon_local_m"]).buffer(margin, join_style="mitre"))
        if not g.is_empty:
            polys.append(g)
    out = (shapely.STRtree(polys), polys)
    if default:
        _AUTO[path] = out
    return out


def clips(path=PATH):
    """[(clip id, prepared polygon)]; empty if the file is absent."""
    if path not in _CACHE:
        out = []
        if os.path.exists(path):
            for c in json.load(open(path, encoding="utf-8")).get("clips", []):
                g = shapely.make_valid(shapely.Polygon(c["polygon_local_m"]))
                shapely.prepare(g)
                out.append((c["id"], g))
        _CACHE[path] = out
    return _CACHE[path]


def clip(geom, path=PATH):
    """(geometry or None, status). status: '' untouched, 'clipped by <id>', 'suppressed by <id>'."""
    status = ""
    for cid, g in clips(path):
        if geom is None or geom.is_empty or not g.intersects(geom):
            continue
        rest = shapely.make_valid(geom.difference(g))
        polys = [q for q in getattr(rest, "geoms", [rest]) if q.geom_type == "Polygon" and not q.is_empty]
        keep = [q for q in polys if q.area >= MIN_AREA_M2 and not q.buffer(-MIN_WIDTH_M / 2).is_empty]
        if not keep:
            return None, f"suppressed by {cid}"
        geom = keep[0] if len(keep) == 1 else shapely.MultiPolygon(keep)
        status = f"clipped by {cid}"
    auto = carriageways(path)
    if auto is not None and geom is not None and not geom.is_empty:
        tree, polys = auto
        idx = [i for i in tree.query(geom, predicate="intersects")]
        if idx:
            cut = shapely.union_all([polys[i] for i in idx])
            if cut.intersection(geom).area > 1e-4:
                rest = shapely.make_valid(geom.difference(cut))
                parts = [q for q in getattr(rest, "geoms", [rest]) if q.geom_type == "Polygon" and not q.is_empty]
                keep = [q for q in parts if q.area >= MIN_AREA_M2 and not q.buffer(-MIN_WIDTH_M / 2).is_empty]
                if not keep:
                    return None, "suppressed by carriageway"
                geom = keep[0] if len(keep) == 1 else shapely.MultiPolygon(keep)
                status = (status + "; " if status else "") + "clipped by carriageway"
    return geom, status


def clip_feature_geom(props, path=PATH):
    """Clipped footprint geometry of a butwal_data building (or None when suppressed) and the status."""
    return clip(shapely.make_valid(shape(props["footprint_local_m"])), path)
