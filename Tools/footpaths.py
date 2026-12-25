"""Raised footpaths along town roads (playtest 2026-10-15: "you need to build the footpaths as well").

butwal_data/roads.geojson carries footpath_widths_m only where the source/survey gave them (mostly the Mahendra Hwy
trunk). assign(features) adds kerbed footpaths, in place, to the paved main-road classes in Data/footpath_rules.json
on each side where the road is built up (building footprints within `urban_probe_m` of the kerb along at least
`urban_fraction` of the part) and leaves room to the buildings: width = min(class default, setback percentile -
clearance), dropped below `min_width_m`. Survey widths (Data/survey_derived/footpath_observations.json, median per
part side, read-only survey) override the class default where present. Existing widths are never changed; bridges,
raised-highway parts and straight passages are skipped. Results are cached in Data/footpaths_auto.json (keyed by the
rules, roads.geojson and buildings.geojson stamps) so every apply_level_overrides call gives the same answer fast.
All widths are ESTIMATES unless the survey gave them.
"""
import hashlib
import json
import os

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "Data")
RULES = os.path.join(OUT, "footpath_rules.json")
CACHE = os.path.join(OUT, "footpaths_auto.json")
SURVEY = os.path.join(OUT, "survey_derived", "footpath_observations.json")
_MEMO = {}


def _stamp(data):
    h = hashlib.sha1()
    for path in (RULES, SURVEY, os.path.join(data, "roads.geojson"), os.path.join(data, "buildings.geojson")):
        if os.path.exists(path):
            st = os.stat(path)
            h.update(f"{path}:{st.st_size}:{int(st.st_mtime)}".encode())
    return h.hexdigest()


def _survey_widths(rules):
    """{(part_id, side 0 = left / 1 = right): median survey width}."""
    if not os.path.exists(SURVEY):
        return {}
    try:
        obs = json.load(open(SURVEY, encoding="utf-8"))
    except Exception:
        return {}
    recs = obs.get("records", obs) if isinstance(obs, dict) else obs
    acc = {}
    for r in recs if isinstance(recs, list) else []:
        pid = r.get("part_id")
        if not pid or float(r.get("part_distance_m") or r.get("distance_m") or 0.) > rules["survey_snap_m"]:
            continue
        for side, keys in ((0, ("left_width_m", "footpath_left_m")), (1, ("right_width_m", "footpath_right_m"))):
            for k in keys:
                v = r.get(k)
                try:
                    v = float(v)
                except (TypeError, ValueError):
                    continue
                if v > 0:
                    acc.setdefault((pid, side), []).append(v)
                break
    return {k: float(np.median(v)) for k, v in acc.items()}


def compute(features, data):
    import road_profile as rp
    rules = json.load(open(RULES, encoding="utf-8"))
    fp = rp.footprints(data)
    polys = list(shapely.get_parts(fp)) if not fp.is_empty else []
    tree = shapely.STRtree(polys)
    survey = _survey_widths(rules)
    excl = [x.lower() for x in rules.get("exclude_names", [])]
    near_ok = [np.asarray(q, float) for q in rules.get("keep_near_local_m", [])]
    out = {}
    for f in features:
        p = f["properties"]
        cls = p.get("class")
        spec = rules["classes"].get(cls)
        if not spec or p.get("bridge") or p.get("_raised") or p.get("_straight_passage") or p.get("_overpass_lower"):
            continue
        if any(float(w or 0) > 0 for w in (p.get("footpath_widths_m") or [])):
            continue
        if p.get("part_id") in rules.get("exclude_parts", []):
            continue
        if (p.get("surface") or "") in rules.get("skip_surfaces", []):
            continue
        name = str(p.get("name") or "").lower()
        if any(x in name for x in excl):
            cl0 = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)[:, :2]
            line0 = shapely.LineString(cl0) if len(cl0) > 1 else None
            if line0 is None or not any(line0.distance(shapely.Point(q)) < rules["keep_near_radius_m"] for q in near_ok):
                continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        if len(cl) < 2:
            continue
        xy = cl[:, :2]
        s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        if s[-1] < rules["min_part_length_m"]:
            continue
        ss = np.arange(0., s[-1], rules["sample_m"])
        P = np.c_[np.interp(ss, s, xy[:, 0]), np.interp(ss, s, xy[:, 1])]
        T = np.gradient(P, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        Nl = np.c_[-T[:, 1], T[:, 0]]
        half = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.) / 2
        widths = [0., 0.]
        for side, sg in ((0, 1.), (1, -1.)):
            sv = survey.get((p["part_id"], side))
            kerb = P + sg * Nl * half
            probe = P + sg * Nl * (half + rules["urban_probe_m"])
            rays = shapely.linestrings(np.stack([kerb, probe], axis=1))
            # setback from the kerb to the first footprint along each ray (probe length where none)
            d = np.full(len(P), rules["urban_probe_m"])
            if polys:
                ri, pi = tree.query(rays, predicate="intersects")
                if len(ri):
                    hitd = shapely.distance(shapely.points(kerb[ri]),
                                            shapely.intersection(rays[ri], np.asarray(polys, dtype=object)[pi]))
                    np.minimum.at(d, ri, hitd)
            hit = d < rules["urban_probe_m"]
            if sv is None and hit.mean() < rules["urban_fraction"]:
                continue
            room = float(np.percentile(d, rules["setback_percentile"])) - rules["clearance_m"]
            want = sv if sv is not None else float(spec["width_m"])
            w = round(min(want, room), 2)
            if w >= rules["min_width_m"]:
                widths[side] = w
        if any(widths):
            out[p["part_id"]] = {"w": widths, "h": float(spec.get("kerb_height_m", .15)),
                                 "survey": [survey.get((p["part_id"], k)) is not None for k in (0, 1)]}
    return out


_BUSY = []  # re-entry guard: compute() -> road_profile.footprints() -> footprint_clips -> apply_profile -> assign()


def assign(features, data=None):
    """Add footpath widths/heights to features in place (idempotent). Returns the number of parts given footpaths."""
    if _BUSY:  # nested call while the table is being computed: footprints only need the carriageways, not footpaths
        return 0
    _BUSY.append(1)
    try:
        return _assign(features, data)
    finally:
        _BUSY.pop()


def _assign(features, data=None):
    import road_profile as rp
    data = data or rp.DATA
    if not os.path.exists(RULES):
        return 0
    key = _stamp(data)
    table = _MEMO.get(key)
    if table is None and os.path.exists(CACHE):
        try:
            c = json.load(open(CACHE, encoding="utf-8"))
            if c.get("stamp") == key:
                table = c["parts"]
        except Exception:
            table = None
    if table is None:
        table = compute(features, data)
        try:
            json.dump({"stamp": key, "parts": table, "_source": "Tools/footpaths.py (generated; delete-safe cache)"},
                      open(CACHE, "w", encoding="utf-8"), indent=0)
        except OSError:
            pass
    _MEMO[key] = table
    n = 0
    for f in features:
        p = f["properties"]
        t = table.get(p.get("part_id"))
        if t is None or p.get("_footpaths_auto"):
            continue
        if any(float(w or 0) > 0 for w in (p.get("footpath_widths_m") or [])):
            continue
        p["footpath_widths_m"] = list(t["w"])
        p["footpath_heights_m"] = [t["h"], t["h"]]
        p["_footpaths_auto"] = True
        n += 1
    _inner_off(features)
    return n


def _inner_off(features):
    """Divided roads (paired one-way carriageways, the medians of make_medians sit between them): no footpath on the
    median side. Playtest 2026-10-15: medians are narrow, fenced and grassed; the data's 2 m inner footpaths overlapped them."""
    cand = []
    for f in features:
        p = f["properties"]
        if p.get("_inner_fp_off") is not None or p.get("oneway") not in (True, "yes", "1", 1):
            continue
        if p.get("class") not in ("trunk", "primary", "secondary", "tertiary") or p.get("bridge"):
            continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        if len(cl) < 2:
            continue
        cand.append((p, shapely.LineString(cl[:, :2])))
    if len(cand) < 2:
        return
    tree = shapely.STRtree([ln for _, ln in cand])
    for i, (p, ln) in enumerate(cand):
        fw = list(p.get("footpath_widths_m") or [0, 0])
        if not any(float(w or 0) > 0 for w in fw):
            p["_inner_fp_off"] = False
            continue
        mid = ln.interpolate(.5, normalized=True)
        a, b = ln.interpolate(max(0., ln.project(mid) - 2.)), ln.interpolate(min(ln.length, ln.project(mid) + 2.))
        tx, ty = b.x - a.x, b.y - a.y
        best = None
        for j in tree.query(mid.buffer(25.)):
            if j == i:
                continue
            q, other = cand[j]
            d = other.distance(mid)
            if d < 4. or d > 25.:
                continue
            s2 = other.project(mid)
            c2, e2 = other.interpolate(max(0., s2 - 2.)), other.interpolate(min(other.length, s2 + 2.))
            ox, oy = e2.x - c2.x, e2.y - c2.y
            if tx * ox + ty * oy > 0:  # same direction: not the opposite carriageway
                continue
            if best is None or d < best[0]:
                pt = other.interpolate(s2)
                best = (d, np.sign(tx * (pt.y - mid.y) - ty * (pt.x - mid.x)))  # +1: partner on the left
        if best is None:
            p["_inner_fp_off"] = False
            continue
        side = 0 if best[1] > 0 else 1  # footpath_widths_m[0] = left of travel
        fw[side] = 0.
        p["footpath_widths_m"] = fw
        p["_inner_fp_off"] = True
