"""Smoothed longitudinal road profiles, shared by make_terrain (carve) and make_meshes/roads_v2 (surfaces).

roads.geojson centreline z is the carved terrain sampled every 2 m (build_package.py). Seed collisions in that
carve, Tinau/canal bank cuts and junction overwrites leave single-vertex steps of up to ~6.7 m on otherwise gentle
roads. Per ground road: despike (arc-length median), low-pass (gaussian), then on one merged junction graph
(same xy -> one node -> one z) enforce a max grade by class, raised to 1.25x the 30 m terrain trend on real hills.
'deck over void' parts (bridges/culverts) and their abutment nodes are pinned to the source z. Roads that run into
the Tinau bed are not pinned there (a pinned bed pulled 6 m cuttings back through town junctions), so such a
step becomes a symmetric ramp.

load_profile() caches Data/road_profile.json (keyed on roads.geojson size/mtime, Data/level_overrides.json + parameters).
apply_profile(features) applies the level overrides and swaps the smoothed z into centreline_local_m in memory;
source data is never written.
apply_level_overrides(features) (Hand-maintained Data/level_overrides.json): an 'overpass' cuts the named upper part
into ground / deck-over-void / ground at the crossing (deck pinned at the source highway z, drawn by the legacy
bridge ribbon) and puts the named lower parts' crossing vertices on their own level (no shared junction node with
the upper road), pinned at upper z - clearance - deck thickness, so the lower road stays continuous below.
An 'embankment' (same file) keeps the named highway parts at their source z (pinned) and lowers a low-area polygon
(roads here; terrain in make_terrain; buildings via frontage) to highway z - drop_m, keeping local relief, with
side slopes at the highway and a smooth blend at the polygon boundary (see Embankment).
carve_terrain(height, north_max, east_min) flattens the 1 m landscape lattice to the same z under each road.
Run (rebuild the cache): python -I Tools/road_profile.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import copy
import hashlib
import json
import os
import sys

import numpy as np
import shapely
from scipy import ndimage, sparse
from scipy.sparse import csgraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling modules (raised_highway, make_stairs)

import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
OUT = gp("Data")
CACHE = os.path.join(OUT, "road_profile.json")
LEVEL_OVERRIDES = os.path.join(OUT, "level_overrides.json")
FRONT_STRIP_M = 0.5    # nominal (NOT measured) open strip kept between a cut/wall and a building footprint (0.5: passage walls fit between the lane and clipped fronts)
WALL_MIN_CUT_M = 0.5   # a 'retaining_walls' lower road is cut with vertical sides where it lies this far below terrain
#                        (level_overrides 'local_blends' portal entries may lower it for their parts: wing walls)
DESPIKE_SIGMA_M = 2.5  # low-area ground: bumps more than DESPIKE_TOL_M above this gaussian are clipped
DESPIKE_TOL_M = 0.3
DESPIKE_TOE_M = 6.0    # ... within the fill slope + this far past its toe, along the embankment highway parts only
FP_BLEND_M = 3.0       # full lowering under footprints fades over this distance around them
BANK_FALL = 0.5        # water-bank floor falls 0.5 m per m beyond 3 m from the bed (1:2 bank, nominal)
SHOULDER_SLOPE = 1 / 1.5  # default fill slope (V/H) wrapping a 'local_blends' shoulder (nominal 1.5H:1V)
WATER_BANK_M = 15.0    # land this close to water is not lowered below the adjacent bed + 0.3 m
EMB_EXCLUDE_M = 12.0   # road vertices this close to an embankment highway are not neighbourhood-level samples
JOIN_M = 3.0           # lower-road vertices this close to the upper centreline are its crossing vertices
GROUND_RULE = "sampled carved heightfield"
VERSION = 18
MEDIAN_M = 15.0        # despike window (full width, arc length)
SIGMA_M = 5.0          # low-pass gaussian sigma
TREND_SIGMA_M = 30.0   # terrain low-pass for the trend that keeps real hill grades
TREND_FACTOR = 1.25    # allowed grade = max(class limit, factor * trend grade)
PIN_TAPER_M = 15.0     # smoothing fades in over this arc length from a pinned (abutment) vertex
BLEND_M = 5.0          # terrain carve blend beyond the rendered road half width
SKIRT_M = 1.0          # flatten one lattice step past the rendered edge, so bilinear terrain at the edge = road z
MIN_FLAT_HALF_M = 1.5  # flatten at least this far from a centreline: covers the 4 lattice vertices round it
MAX_CARVE_CHANGE_M = 25.0  # sanity bound: legit carve changes are <= ~7 m (gorge shelf); more means bad input
MAX_SEED_SLOPE = 1.0   # carve grade between seeds is clamped to 100% (steps included)
KEY_M = 0.01          # vertices closer than this (rounded) are one junction node
MAX_GRADE = {"trunk": .08, "trunk_link": .08, "primary": .08, "primary_link": .08,
             "secondary": .08, "secondary_link": .08,
             "track": .20, "path": .20, "footway": .20, "cycleway": .20, "bridleway": .20,
             "pedestrian": .20, "steps": 1.0}
DEFAULT_GRADE = .15    # tertiary, residential, unclassified, service, living_street, ...
WATER_KINDS = {"riverbed_extent", "canal", "stream", "ditch", "drain", "danav", "lined_canal_intake", "weir"}
PARAMS = dict(version=VERSION, median=MEDIAN_M, sigma=SIGMA_M, trend=TREND_SIGMA_M, factor=TREND_FACTOR,
              taper=PIN_TAPER_M, key=KEY_M, grades=MAX_GRADE, default=DEFAULT_GRADE)


def is_pinned_road(p):
    return p.get("z_rule") != GROUND_RULE or bool(p.get("bridge"))


JUNCTION_WEIGHT = {"trunk": 10., "trunk_link": 10., "primary": 10., "primary_link": 10., "secondary": 5.,
                   "secondary_link": 5., "tertiary": 3., "tertiary_link": 3.}


def _junction_weight(p):
    """At a shared junction node the major road dominates the common z (minor roads ramp to meet it), so a side
    street cannot lift or sink one carriageway of a divided highway against the other."""
    return JUNCTION_WEIGHT.get(p.get("class"), 1.)


def max_grade(cls):
    return MAX_GRADE.get(cls, DEFAULT_GRADE)


def _arc(xy):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def _smoothstep(t):
    t = np.clip(t, 0., 1.)
    return t * t * (3 - 2 * t)


class TerrainTrend:
    """Grade of the source terrain low-passed at TREND_SIGMA_M, along a direction (core 1 m over outer 4 m).

    Real hills (Chure foothills) keep their grade at this scale; single-vertex steps and spikes do not.
    """

    def __init__(self, data=DATA):
        self.grids = []
        for name in ("core", "outer"):
            g = json.load(open(os.path.join(terrain_source.terrain_dir(data), f"{name}.meta.json"), encoding="utf-8"))["metadata"]["grid"]
            res = float(g["grid_spacing_m"])
            h = ndimage.gaussian_filter(np.load(os.path.join(terrain_source.terrain_dir(data), f"{name}_height_m.npy")).astype(np.float32),
                                        TREND_SIGMA_M / res, mode="nearest")
            d_row, d_col = np.gradient(h, res)
            self.grids.append((g["local_northwest_vertex_m"], res, d_col, -d_row))  # row 0 = north
            del h, d_row

    def __call__(self, xy, tangent):
        xy = np.atleast_2d(xy)
        out = np.zeros(len(xy))
        done = np.zeros(len(xy), dtype=bool)
        for (w, n), res, d_east, d_north in self.grids:
            r = (n - xy[:, 1]) / res
            c = (xy[:, 0] - w) / res
            ok = ~done & (r >= 0) & (r <= d_east.shape[0] - 1) & (c >= 0) & (c <= d_east.shape[1] - 1)
            if np.any(ok):
                ge = ndimage.map_coordinates(d_east, [r[ok], c[ok]], order=1)
                gn = ndimage.map_coordinates(d_north, [r[ok], c[ok]], order=1)
                out[ok] = np.abs(ge * tangent[ok, 0] + gn * tangent[ok, 1])
            done |= ok
        return out


def smooth_line(s, z, pin=None):
    """Despike + low-pass one profile; returns the smoothed z.

    Filtering runs on a 1 m resample of the endpoint-detrended profile, so a straight grade is unchanged.
    pin: bool per vertex; smoothing weight rises from 0 at a pinned vertex to 1 at PIN_TAPER_M.
    """
    s = np.asarray(s, float)
    z = np.asarray(z, float)
    length = s[-1]
    if len(s) < 3 or length < 4.0:
        return z.copy()
    ss = np.unique(np.r_[np.arange(0., length, 1.0), length])
    line = z[0] + (z[-1] - z[0]) * ss / length
    resid = np.interp(ss, s, z) - line
    despiked = ndimage.median_filter(resid, size=int(MEDIAN_M) | 1, mode="reflect")
    low = ndimage.gaussian_filter1d(despiked, SIGMA_M, mode="reflect")
    out = np.interp(s, ss, low + line)
    if pin is not None and np.any(pin):
        d = np.min(np.abs(s[:, None] - s[pin][None, :]), axis=1)
        w = _smoothstep(d / PIN_TAPER_M)
        out = z + w * (out - z)
    return out


def _envelope(n, rows, cols, weights, src, src_val, sign):
    """sign=+1: min over sources of (v + path cost); sign=-1: max of (v - cost). Unreached -> +-inf."""
    if not len(src):
        return np.full(n, np.inf * sign)
    ref = np.max(src_val) if sign < 0 else np.min(src_val)
    off = sign * (src_val - ref) + 1e-9
    r = np.r_[rows, np.full(len(src), n)]
    c = np.r_[cols, src]
    w = np.r_[weights, off]
    graph = sparse.csr_matrix((w, (r, c)), shape=(n + 1, n + 1))
    dist = csgraph.dijkstra(graph, directed=True, indices=n)[:n]
    return ref + sign * dist


def segment_limits(xy, cls, trend):
    """Allowed |grade| per segment: class limit, raised to TREND_FACTOR x the terrain trend on real hills."""
    d = np.diff(xy, axis=0)
    length = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
    return np.maximum(max_grade(cls), TREND_FACTOR * trend((xy[:-1] + xy[1:]) / 2, d / length[:, None]))


def build_profile(features, trend=None, hold_embankments=True):
    """Smoothed z per feature (list aligned with centreline vertices) plus statistics.

    trend(xy, unit_tangent) -> terrain trend grade; defaults to TerrainTrend() over butwal_data/terrain.
    """
    if trend is None:
        trend = TerrainTrend()
    lines = [np.asarray(f["properties"]["centreline_local_m"], float).reshape(-1, 3) for f in features]
    pinned_road = [is_pinned_road(f["properties"]) or (hold_embankments and bool(f["properties"].get("_embankment")))
                   or bool(f["properties"].get("_raised")) for f in features]  # raised highway: its target profile
    # One node per rounded xy, shared by every road through it.
    all_xy = np.concatenate([cl[:, :2] for cl in lines])
    levels = np.concatenate([np.asarray(f["properties"].get("_node_level") or np.zeros(len(cl)), np.int64)
                             for f, cl in zip(features, lines)])
    keys = np.c_[np.round(all_xy / KEY_M).astype(np.int64), levels]  # same xy on another level is another node
    _, node_of, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    node_of = node_of.ravel()
    n_nodes = len(counts)
    starts = np.r_[0, np.cumsum([len(cl) for cl in lines])]
    nodes = [node_of[starts[i]:starts[i + 1]] for i in range(len(lines))]
    roads_at = np.zeros(n_nodes, dtype=np.int64)
    for nd in nodes:
        np.add.at(roads_at, np.unique(nd), 1)
    pinned = np.zeros(n_nodes, dtype=bool)
    pin_sum = np.zeros(n_nodes)
    pin_cnt = np.zeros(n_nodes)
    for cl, nd, pr in zip(lines, nodes, pinned_road):
        if pr:
            pinned[nd] = True
            np.add.at(pin_sum, nd, cl[:, 2])
            np.add.at(pin_cnt, nd, 1)
    ground = [i for i, pr in enumerate(pinned_road) if not pr]
    # Level-override pins (lower road under an overpass) are caps, not smoothing pins: the road keeps its natural
    # profile and only drops into the portal at the grade limit, so the ramp is as short as the limit allows.
    cap_sum = np.zeros(n_nodes)
    cap_cnt = np.zeros(n_nodes)
    for i in ground:
        pz = features[i]["properties"].get("_pin_z")
        if pz:
            pz = np.array([np.nan if v is None else v for v in pz], float)
            m = np.isfinite(pz)
            np.add.at(cap_sum, nodes[i][m], pz[m])
            np.add.at(cap_cnt, nodes[i][m], 1)
    pin_z = np.where(pin_cnt > 0, pin_sum / np.maximum(pin_cnt, 1), np.nan)

    # 1. Per-road despike / low-pass; 2. one value per shared node; 3. linear correction between nodes.
    smoothed, arcs, limits = {}, {}, {}
    for i in ground:
        cl, nd = lines[i], nodes[i]
        s = _arc(cl[:, :2])
        smoothed[i], arcs[i] = smooth_line(s, cl[:, 2], pinned[nd]), s
        mg = features[i]["properties"].get("_max_grade")
        limits[i] = (np.full(max(len(cl) - 1, 0), float(mg)) if mg
                     else segment_limits(cl[:, :2], features[i]["properties"].get("class"), trend))
    node_sum = np.zeros(n_nodes)
    node_cnt = np.zeros(n_nodes)
    for i in ground:
        wgt = _junction_weight(features[i]["properties"])
        np.add.at(node_sum, nodes[i], wgt * smoothed[i])
        np.add.at(node_cnt, nodes[i], wgt)
    node_z = np.where(pinned, pin_z, node_sum / np.maximum(node_cnt, 1))
    for i in ground:
        nd, s = nodes[i], arcs[i]
        anchor = pinned[nd] | (roads_at[nd] > 1)
        if np.any(anchor):
            # Linear between shared nodes; fades out over PIN_TAPER_M towards a free (dead) end.
            sa = s[anchor]
            corr = np.interp(s, sa, node_z[nd[anchor]] - smoothed[i][anchor])
            beyond = np.maximum(sa[0] - s, s - sa[-1]).clip(0)
            smoothed[i] = smoothed[i] + corr * (1 - _smoothstep(beyond / PIN_TAPER_M))
    node_sum[:] = 0
    node_cnt[:] = 0
    for i in ground:
        wgt = _junction_weight(features[i]["properties"])
        np.add.at(node_sum, nodes[i], wgt * smoothed[i])
        np.add.at(node_cnt, nodes[i], wgt)
    node_z = np.where(pinned, pin_z, node_sum / np.maximum(node_cnt, 1))

    # Divided-road carriageway pairs: before the grade limit, couple the two smoothed profiles (mean + capped cross-fall);
    # node values are shared, so side streets meeting a carriageway node follow the coupled level.
    pairs = {}
    for i in ground:
        pid = features[i]["properties"].get("_carriageway_pair")
        if pid:
            pairs.setdefault(pid, []).append(i)
    for pid, members in pairs.items():
        if len(members) != 2:
            continue
        cap = float(features[members[0]]["properties"].get("_pair_cross_fall", .02))
        new = {}
        for k in (0, 1):
            me, ot = members[k], members[1 - k]
            line_o = shapely.LineString(lines[ot][:, :2])
            pts = shapely.points(lines[me][:, :2])
            d = shapely.distance(pts, line_o)
            z_me = node_z[nodes[me]]
            z_o = np.interp(shapely.line_locate_point(line_o, pts), arcs[ot], node_z[nodes[ot]])
            lim = cap * d
            z_new = (z_me + z_o) / 2 + np.clip(z_me - z_o, -lim, lim) / 2
            w = 1 - _smoothstep((d - 20.) / 10.)
            new[me] = z_me + w * (z_new - z_me)
        for me, z in new.items():
            free = ~pinned[nodes[me]]
            node_z[nodes[me][free]] = z[free]
    # 4. Max grade on the graph: mean of the largest grade-limited minorant and smallest majorant,
    #    clamped into the cones of the pinned nodes (both steps keep the grade limit).
    a_list, b_list, w_list = [], [], []
    for i in ground:
        nd, s = nodes[i], arcs[i]
        a, b = nd[:-1], nd[1:]
        keep = a != b
        cost = limits[i][keep] * np.diff(s)[keep] + 1e-9
        a_list.append(a[keep])
        b_list.append(b[keep])
        w_list.append(cost)
    if a_list:
        a = np.concatenate(a_list)
        b = np.concatenate(b_list)
        cost = np.concatenate(w_list)
        both = ~(pinned[a] & pinned[b])
        a, b, cost = a[both], b[both], cost[both]
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        pair, inv = np.unique(np.c_[lo, hi], axis=0, return_inverse=True)
        best = np.full(len(pair), np.inf)
        np.minimum.at(best, inv.ravel(), cost)
        rows = np.r_[pair[:, 0], pair[:, 1]]
        cols = np.r_[pair[:, 1], pair[:, 0]]
        weights = np.r_[best, best]
    else:
        rows = cols = np.zeros(0, int)
        weights = np.zeros(0)
    used = np.zeros(n_nodes, dtype=bool)
    for i in ground:
        used[nodes[i]] = True
    allsrc = np.flatnonzero(used)
    under = _envelope(n_nodes, rows, cols, weights, allsrc, node_z[allsrc], +1)
    over = _envelope(n_nodes, rows, cols, weights, allsrc, node_z[allsrc], -1)
    pins = np.flatnonzero(pinned & used)
    cap = _envelope(n_nodes, rows, cols, weights, pins, pin_z[pins], +1)
    floor = _envelope(n_nodes, rows, cols, weights, pins, pin_z[pins], -1)
    final = node_z.copy()  # unused (deck-only) nodes keep their value
    mid = (under[used] + over[used]) / 2
    infeasible = np.zeros(n_nodes, dtype=bool)
    infeasible[used] = floor[used] > cap[used] + 1e-6
    final[used] = np.clip(mid, floor[used], cap[used])
    final[infeasible] = (floor[infeasible] + cap[infeasible]) / 2
    capn = np.flatnonzero(cap_cnt > 0)
    if len(capn):
        cone = _envelope(n_nodes, rows, cols, weights, capn, cap_sum[capn] / cap_cnt[capn], +1)
        final[used] = np.minimum(final[used], cone[used])
    final[pinned] = pin_z[pinned]

    result = []
    for i, (cl, nd) in enumerate(zip(lines, nodes)):
        result.append(cl[:, 2].copy() if pinned_road[i] else final[nd])
    delta = np.concatenate([result[i] - lines[i][:, 2] for i in ground]) if ground else np.zeros(1)
    stats = dict(ground_parts=len(ground), pinned_parts=len(lines) - len(ground), nodes=int(n_nodes),
                 junction_nodes=int(np.sum(roads_at > 1)), pinned_nodes=int(pinned.sum()),
                 infeasible_nodes=int(np.sum(infeasible & used)), override_cap_nodes=int(len(capn)),
                 abs_change_m_p50_p99_max=[float(np.percentile(np.abs(delta), 50)),
                                           float(np.percentile(np.abs(delta), 99)),
                                           float(np.max(np.abs(delta)))])
    return result, stats


def _source_key(path, overrides_path=None):
    overrides_path = overrides_path or LEVEL_OVERRIDES
    st = os.stat(path)
    ov = (hashlib.sha256(open(overrides_path, "rb").read()).hexdigest() if os.path.exists(overrides_path) else None)
    key = {"roads_geojson_size": st.st_size, "roads_geojson_mtime_ns": st.st_mtime_ns, "params": PARAMS,
           "level_overrides_sha256": ov}
    if not terrain_source.is_default():  # another terrain/vector source (FABDEM) must not reuse the ALOS cache
        key["terrain_dir"] = os.path.normpath(terrain_source.terrain_dir())
        key["roads_geojson"] = os.path.normpath(path)
    return key


def load_level_overrides(path=None):
    path = path or LEVEL_OVERRIDES
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def _sub_line(cl, s, s0, s1):
    """Centreline between arc lengths s0 < s1, with interpolated end vertices."""
    inner = cl[(s > s0 + 1e-6) & (s < s1 - 1e-6)]
    ends = [np.array([np.interp(v, s, cl[:, k]) for k in range(3)]) for v in (s0, s1)]
    return np.vstack([ends[0], inner, ends[1]])


def _gauss_fill(e, n, z, x0, y1, w, h, res, sigma):
    """Normalized-convolution interpolation of scattered (e, n, z) onto a grid; (values, weight)."""
    zs, ws = np.zeros((h, w)), np.zeros((h, w))
    r = np.rint((y1 - n) / res).astype(int)
    c = np.rint((e - x0) / res).astype(int)
    ok = (r >= 0) & (r < h) & (c >= 0) & (c < w)
    np.add.at(zs, (r[ok], c[ok]), z[ok])
    np.add.at(ws, (r[ok], c[ok]), 1.)
    num, den = ndimage.gaussian_filter(zs, sigma / res), ndimage.gaussian_filter(ws, sigma / res)
    return num / np.maximum(den, 1e-12), den


class Embankment:
    """A highway on fill above a low neighbourhood (Data/level_overrides.json 'embankments').

    Neighbourhood level L = smoothed z of the ground roads in and around the low area (bare-earth samples; highway
    parts, decks and road vertices within EMB_EXCLUDE_M of the highway excluded). Target T = highway z at the nearest
    highway point - drop_m, or, with a 'target_profile', a gentle profile along the route (see target()).
    delta = max(0, L - T) only lowers (never below T - dip_allowance_m), keeps local relief, and is weighted by
      - the ground level: full where L is within level_tolerance_m of the highway z (ground the 30 m source DEM
        smeared up to highway level), shrinking linearly to 0 over level_fade_m more (real higher ground kept),
      - the low area: 1 inside the polygon, smoothstep to 0 over boundary_blend_m outside it,
      - the embankment side slope: 0 within the highway half width + 1 m, 1 beyond side_slope * drop_m more
        (not for lower parts of an overpass, which pass under the highway at neighbourhood level).
    All values come from the override (nominal unless it says otherwise). Built from the features BEFORE lowering.
    """

    def __init__(self, ov, features):
        self.ov = ov
        self.drop = float(ov["drop_m"])
        self.blend = float(ov.get("boundary_blend_m", 40.))
        self.slope_w = float(ov.get("side_slope_h_per_v", 1.5)) * self.drop
        self.tol = float(ov.get("level_tolerance_m", 1.5))
        self.fade = float(ov.get("level_fade_m", 2.0))
        self.west_taper = float(ov.get("west_taper_m", 0.))
        self.dip = float(ov.get("dip_allowance_m", 0.5))
        self.poly = shapely.Polygon(ov["low_area_polygon_local_m"])
        shapely.prepare(self.poly)
        names = set(ov["highway_parts"])
        hw = [f["properties"] for f in features
              if (f["properties"].get("part_id") in names or f["properties"].get("_overpass_parent") in names)
              and not is_pinned_road(f["properties"])]
        if not hw:
            raise ValueError(f"embankment {ov['id']}: no highway parts found")
        self.hw_ids = {p["part_id"] for p in hw}
        self.hw = [np.asarray(p["centreline_local_m"], float).reshape(-1, 3) for p in hw]
        self.hw_half = max(float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 7.) for p in hw) / 2
        self.hw_lines = shapely.MultiLineString([cl[:, :2] for cl in self.hw])
        self.hw_west = float(min(cl[:, 0].min() for cl in self.hw))
        shapely.prepare(self.hw_lines)
        # Other parts of the same road (keep_road_names, e.g. the highway beyond the fill) are never lowered and
        # get the same side-slope protection, so the low area cannot sink the road where it is not on fill.
        keep = set(ov.get("keep_road_names", []))
        self.keep_ids = {f["properties"].get("part_id") for f in features
                         if keep and (f["properties"].get("name") or "") in keep}
        kl = [np.asarray(f["properties"]["centreline_local_m"], float).reshape(-1, 3)[:, :2] for f in features
              if f["properties"].get("part_id") in self.keep_ids and len(f["properties"]["centreline_local_m"]) > 1]
        self.keep_lines = shapely.MultiLineString(kl) if kl else None
        if self.keep_lines is not None:
            shapely.prepare(self.keep_lines)
        x0, y0, x1, y1 = self.poly.buffer(self.blend + 60.).bounds
        self.res = 4.0
        self.x0, self.y1 = x0, y1
        self.w, self.h = int((x1 - x0) / self.res) + 1, int((y1 - y0) / self.res) + 1
        pts = []
        for f in features:
            q = f["properties"]
            if q.get("part_id") in self.hw_ids or is_pinned_road(q):
                continue
            cl = np.asarray(q["centreline_local_m"], float).reshape(-1, 3)
            if len(cl) < 2:
                continue
            s = _arc(cl[:, :2])
            ss = np.unique(np.r_[np.arange(0., s[-1], 2.), s[-1]])
            e, n, z = (np.interp(ss, s, cl[:, k]) for k in range(3))
            far = shapely.distance(shapely.points(np.c_[e, n]), self.hw_lines) > EMB_EXCLUDE_M
            pts.append(np.c_[e, n, z][far])
        pts = np.concatenate(pts) if pts else np.zeros((0, 3))
        near, wn = _gauss_fill(pts[:, 0], pts[:, 1], pts[:, 2], x0, y1, self.w, self.h, self.res, 15.)
        wide, ww = _gauss_fill(pts[:, 0], pts[:, 1], pts[:, 2], x0, y1, self.w, self.h, self.res, 45.)
        L = np.where(wn > .05, near, np.where(ww > .005, wide, np.nan))
        if np.isnan(L).all():
            raise ValueError(f"embankment {ov['id']}: no neighbourhood roads")
        # Far from any road: nearest defined level (continuous field, no abrupt edge of the lowering).
        _, (ir, ic) = ndimage.distance_transform_edt(np.isnan(L), return_indices=True)
        self.L = L[ir, ic]
        self.profile = None
        tp = ov.get("target_profile")
        if tp:
            # Neighbourhood target along the route (local description: gentle fall/rise), not a constant offset
            # from the highway: T(east) = (highway z at ref_en - drop) + dz(east), piecewise linear through the
            # control points (by east coordinate; this stretch runs west-east), held east of the first point and
            # rising at grade_beyond_west west of the last. The local drop H - T never exceeds max_drop_m.
            xs = np.array([float(c["en"][0]) for c in tp["points"]])
            dz = np.array([float(c["dz_m"]) for c in tp["points"]])
            order = np.argsort(xs)
            ref = np.asarray(tp["ref_en"], float)
            self.profile = (xs[order], dz[order], float(tp.get("grade_beyond_west", 0.)),
                            float(self.highway_z(ref[:1], ref[1:])[0][0]) - self.drop,
                            float(tp.get("max_drop_m", self.drop + self.tol)))

    def _grid(self, grid, e, n):
        rr = (self.y1 - np.asarray(n, float)) / self.res
        cc = (np.asarray(e, float) - self.x0) / self.res
        g = np.nan_to_num(grid, nan=-1e6)
        out = ndimage.map_coordinates(g, [rr, cc], order=1, mode="nearest")
        return np.where(out < -1e5, np.nan, out)

    def highway_z(self, e, n):
        pts = shapely.points(np.c_[np.asarray(e, float).ravel(), np.asarray(n, float).ravel()])
        best = np.full(len(pts), np.inf)
        z = np.zeros(len(pts))
        for cl in self.hw:
            line = shapely.LineString(cl[:, :2])
            d = shapely.distance(pts, line)
            s = shapely.line_locate_point(line, pts)
            zz = np.interp(s, _arc(cl[:, :2]), cl[:, 2])
            better = d < best
            best[better], z[better] = d[better], zz[better]
        return z, best

    def target(self, e, n):
        """Neighbourhood target level T and the local drop below the highway H - T at points."""
        H, _ = self.highway_z(e, n)
        if self.profile is None:
            return H - self.drop, np.full(len(H), self.drop)
        xs, dz, grade, t_ref, max_drop = self.profile
        x = np.ravel(np.asarray(e, float))
        T = t_ref + np.interp(x, xs, dz) + grade * np.maximum(xs[0] - x, 0.)
        T = np.maximum(T, H - max_drop)
        return T, H - T

    def floor(self, e, n):
        """Lowest level the lowering may reach: target - dip_allowance_m (ground already lower is kept as is)."""
        return self.target(e, n)[0] - self.dip

    def delta(self, e, n, under_highway=False):
        """Lowering (>= 0) at points; under_highway=True skips the side-slope weight (overpass lower roads)."""
        e = np.asarray(e, float).ravel()
        n = np.asarray(n, float).ravel()
        H, d_hw = self.highway_z(e, n)
        L = self._grid(self.L, e, n)
        # Ground the smoothed source puts within level_tolerance_m of the highway is the hidden low area: it goes to
        # H - drop. Ground higher than that (the town rising north) keeps a lowering that shrinks linearly to 0 over
        # level_fade_m more, so the mapping L -> L - delta stays continuous (natural slopes x (1 + (drop+tol)/fade)).
        T, d0 = self.target(e, n)
        rise = np.nan_to_num(L - H, nan=1e9)
        base = np.where(rise <= self.tol, np.nan_to_num(L - T, nan=0.),
                        np.maximum(d0 + self.tol, 0.) * np.clip(1 - (rise - self.tol) / self.fade, 0., 1.))
        base = np.maximum(base, 0.)
        outside = shapely.distance(shapely.points(np.c_[e, n]), self.poly)
        w = 1 - _smoothstep(outside / max(self.blend, 1e-6))
        if self.west_taper > 0:  # past the west end of the fill the ground rises slowly back to natural
            w = w * (1 - _smoothstep((self.hw_west - e) / self.west_taper))
        if not under_highway:
            if self.keep_lines is not None:
                d_hw = np.minimum(d_hw, shapely.distance(shapely.points(np.c_[e, n]), self.keep_lines))
            w = w * np.clip((d_hw - self.hw_half - 1.) / max(self.slope_w, 1e-6), 0., 1.)  # plane fill slope
        return base * w


_EMBANKMENTS = {}


def embankments(features=None, overrides=None):
    """Embankment objects of the current overrides (built from source features before lowering; cached by id)."""
    if overrides is None:
        overrides = load_level_overrides()
    out = []
    for ov in overrides.get("embankments", []):
        key = (ov["id"], json.dumps(ov, sort_keys=True))
        if key not in _EMBANKMENTS:
            if features is None:
                features = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
                apply_level_overrides(features, {k: v for k, v in overrides.items() if k != "embankments"})
            _EMBANKMENTS[key] = Embankment(ov, features)
        out.append(_EMBANKMENTS[key])
    return out


def lower_terrain(height, north_max, east_min, embs=None, water=None, block=512, fp=None):
    """make_terrain step (before the road carve): lower a 1 m lattice by every embankment's delta, in place.

    Water polygons (Tinau bed, canals, khola) are left untouched, and land within WATER_BANK_M of water is never
    lowered below the highest adjacent bed + 0.3 m (no stream bed left standing above the lowered ground).
    Under building footprints (fp, default butwal_data) the fill side slope does not apply: a house next to the
    highway keeps the low ground under its whole footprint instead of being buried in the slope.
    Returns stats per embankment."""
    data_run = embs is None
    if embs is None:
        embs = embankments()
    if water is None:
        water = water_geom()
    if fp is None:
        fp = footprints()
    rows, cols = height.shape
    import raised_highway  # raised highways (data run only): the DEM mound around them goes back to natural ground
    stats = raised_highway.demound_terrain(height, north_max, east_min) if data_run else {}
    for emb in embs:
        x0, y0, x1, y1 = emb.poly.buffer(emb.blend).bounds
        r0, r1 = max(int(np.floor(north_max - y1)), 0), min(int(np.ceil(north_max - y0)) + 1, rows)
        c0, c1 = max(int(np.floor(x0 - east_min)), 0), min(int(np.ceil(x1 - east_min)) + 1, cols)
        area, vol, top = 0, 0., 0.
        for rr in range(r0, r1, block):
            for cc in range(c0, c1, block):
                ra, ca = min(rr + block, r1), min(cc + block, c1)
                N, E = np.meshgrid(north_max - np.arange(rr, ra, dtype=float), east_min + np.arange(cc, ca, dtype=float),
                                   indexing="ij")
                d = emb.delta(E.ravel(), N.ravel()).reshape(E.shape)
                if not fp.is_empty:
                    box_ = shapely.box(float(E.min()), float(N.min()), float(E.max()), float(N.max())).buffer(FP_BLEND_M)
                    if fp.intersects(box_):
                        inb = shapely.contains_xy(fp, E, N)
                        if inb.any():
                            # Full (no side slope) lowering under footprints, blended out over FP_BLEND_M around them,
                            # so the fill does not leave sharp wedges/mounds between houses.
                            dist = ndimage.distance_transform_edt(~inb)
                            near = dist < FP_BLEND_M
                            full = emb.delta(E[near], N[near], under_highway=True)
                            w = 1 - _smoothstep(dist[near] / FP_BLEND_M)
                            d[near] = d[near] + w * (full - d[near])
                old = height[rr:ra, cc:ca]
                d = np.minimum(d, np.maximum(old - emb.floor(E.ravel(), N.ravel()).reshape(E.shape), 0.))
                if not water.is_empty:
                    m = int(WATER_BANK_M)
                    pr0, pr1, pc0, pc1 = max(rr - m, 0), min(ra + m, rows), max(cc - m, 0), min(ca + m, cols)
                    PN, PE = np.meshgrid(north_max - np.arange(pr0, pr1, dtype=float),
                                         east_min + np.arange(pc0, pc1, dtype=float), indexing="ij")
                    wet = shapely.contains_xy(water, PE, PN)
                    if wet.any():
                        # Floor from the NEAREST bed cell (Euclidean), falling at BANK_FALL beyond 3 m: a smooth bank,
                        # not the square plateaus/pyramids a max-filter left along the khola (QA42).
                        dist, (ir, ic) = ndimage.distance_transform_edt(~wet, return_indices=True)
                        bed = height[pr0:pr1, pc0:pc1][ir, ic]
                        floor = bed + 0.3 - BANK_FALL * np.maximum(dist - 3., 0.)
                        sl = (slice(rr - pr0, rr - pr0 + (ra - rr)), slice(cc - pc0, cc - pc0 + (ca - cc)))
                        floor, within = floor[sl], dist[sl] <= WATER_BANK_M
                        d[wet[sl]] = 0.
                        d = np.where(within, np.minimum(d, np.maximum(old - floor, 0.)), d)
                height[rr:ra, cc:ca] -= d
                m = d > 1e-3
                area += int(m.sum())
                vol += float(d[m].sum())
                top = max(top, float(d.max()) if d.size else 0.)
        # Despike the lowered ground: the 30 m DSM keeps building/tree bumps that, once the neighbourhood is lowered,
        # stand as pointed mounds along the fill toes (QA42). Only on the fill slope + toe band (DESPIKE_TOE_M) of the
        # embankment's own highway parts, inside its low-area polygon (no boundary expansion), clip ground more than
        # DESPIKE_TOL_M above its DESPIKE_SIGMA_M gaussian. Water banks (smooth EDT floor already), building
        # footprints + FP_BLEND_M (thresholds/compounds) and the highway corridor are left as they are.
        win = height[r0:r1, c0:c1]
        N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                           indexing="ij")
        band = emb.hw_lines.buffer(emb.hw_half + 1. + emb.slope_w + DESPIKE_TOE_M).difference(
            emb.hw_lines.buffer(emb.hw_half + 1.)).intersection(emb.poly)
        if not water.is_empty:
            band = band.difference(water.buffer(WATER_BANK_M))
        if not fp.is_empty:
            band = band.difference(shapely.intersection(fp, band.envelope.buffer(FP_BLEND_M)).buffer(FP_BLEND_M))
        inside = shapely.contains_xy(band, E, N)
        smooth = ndimage.gaussian_filter(win, DESPIKE_SIGMA_M, mode="nearest")
        excess = np.clip(win - smooth - DESPIKE_TOL_M, 0., None) * inside
        win -= excess
        stats[emb.ov["id"]] = {"lowered_m2": area, "lowered_volume_m3": round(vol), "max_lowered_m": round(top, 2),
                               "despiked_m2": int((excess > 1e-3).sum()), "despike_max_m": round(float(excess.max()), 2)}
    return stats


def _apply_carriageway_pair(features, ov):
    """Level the two one-way carriageways of a divided road against each other (source z, before smoothing).

    The source samples each carriageway separately from a 30 m surface model, so carriageways 14 m apart differ by
    up to ~1 m and roads_v2 (nearest-centreline z) shows that as a step at the median line. Each vertex takes the
    mean of its own z and the partner's z at the nearest point, plus the original side-to-side difference capped at
    max_cross_fall x gap; full where the partner is within pair_gap_m, fading out by pair_gap_m + 10 m.
    """
    by_id = {f["properties"].get("part_id"): f["properties"] for f in features}
    pa, pb = (by_id.get(pid) for pid in ov["parts"])
    if pa is None or pb is None:
        print(f"road_profile: carriageway pair {ov['id']} skipped, unknown parts {ov['parts']}", flush=True)
        return False
    cap = float(ov.get("max_cross_fall", .02))
    gap_m = float(ov.get("pair_gap_m", 20.))
    src = [np.asarray(q["centreline_local_m"], float).reshape(-1, 3) for q in (pa, pb)]
    lines = [shapely.LineString(c[:, :2]) for c in src]
    arcs = [_arc(c[:, :2]) for c in src]
    out = []
    for k in (0, 1):
        me, other, line_o, s_o = src[k], src[1 - k], lines[1 - k], arcs[1 - k]
        pts = shapely.points(me[:, :2])
        d = shapely.distance(pts, line_o)
        z_o = np.interp(shapely.line_locate_point(line_o, pts), s_o, other[:, 2])
        diff = me[:, 2] - z_o
        lim = cap * d
        z_new = (me[:, 2] + z_o) / 2 + np.clip(diff, -lim, lim) / 2
        w = 1 - _smoothstep((d - gap_m) / 10.)
        out.append(me[:, 2] + w * (z_new - me[:, 2]))
    for q, c, z in zip((pa, pb), src, out):
        c = c.copy()
        c[:, 2] = z
        q["centreline_local_m"] = c.tolist()
        q["_carriageway_pair"] = ov["id"]
        q["_pair_cross_fall"] = cap
    print(f"road_profile: carriageway pair {ov['id']}: max side-to-side change "
          f"{max(np.max(np.abs(z - c[:, 2])) for z, c in zip(out, src)):.2f} m", flush=True)
    return True


def _apply_deck_level(features, ov):
    """Re-level a short 'deck over void' (khola bridge) whose source z is not the road level beside it.

    The deck goes linear between the adjoining ground roads' source z at sample_m from each abutment (beyond the
    source's 30 m junction blend), and those roads' vertices within sample_m are re-graded linearly from that sample
    to the new deck end, removing the hump. Returns False (and reports) if the part or its neighbours are missing.
    """
    by_id = {f["properties"].get("part_id"): f["properties"] for f in features}
    deck = by_id.get(ov["part"])
    if deck is None:
        print(f"road_profile: deck level {ov['id']} skipped, unknown part {ov['part']}", flush=True)
        return False
    dcl = np.asarray(deck["centreline_local_m"], float).reshape(-1, 3)
    sample = float(ov.get("sample_m", 80.))
    ends = []
    for end in (dcl[0, :2], dcl[-1, :2]):
        best = None
        for p in by_id.values():
            if p is deck or is_pinned_road(p):
                continue
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            for rev in (False, True):
                c = cl[::-1] if rev else cl
                d = np.linalg.norm(c[0, :2] - end)
                if d < 1.0 and (best is None or d < best[0]):
                    best = (d, p, rev)
        if best is None:
            print(f"road_profile: deck level {ov['id']} skipped, no ground road at an abutment", flush=True)
            return False
        _, p, rev = best
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        c = cl[::-1] if rev else cl
        s = _arc(c[:, :2])
        z_far = float(np.interp(min(sample, s[-1]), s, c[:, 2]))
        ends.append((p, rev, z_far))
    s_deck = _arc(dcl[:, :2])
    z0, z1 = ends[0][2], ends[1][2]
    dcl[:, 2] = z0 + (z1 - z0) * s_deck / max(s_deck[-1], 1e-9)
    deck["centreline_local_m"] = dcl.tolist()
    deck["_deck_level"] = ov["id"]
    for (p, rev, z_far), z_end in zip(ends, (z0, z1)):
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        c = cl[::-1] if rev else cl
        s = _arc(c[:, :2])
        near = s < sample
        c[near, 2] = z_end + (z_far - z_end) * s[near] / sample
        p["centreline_local_m"] = (c[::-1] if rev else c).tolist()
        p["_deck_level_neighbour"] = ov["id"]
    print(f"road_profile: deck level {ov['id']}: {ov['part']} -> {z0:.2f}..{z1:.2f} m", flush=True)
    return True


def _apply_straight_passage(features, ov):
    """Straighten the lower-road parts of a passage onto one axis (in memory; vertex count and z kept).

    Vertices of each part's run near the axis that project between axis_from and axis_to are snapped onto it; over
    blend_m beyond either end their lateral offset fades back to the OSM line (smoothstep). Part ends that meet inside
    the axis (two ways joining under a deck) are snapped to one shared point. Each part gets a per-vertex
    '_passage_width_m' (width_m on the straight run, None elsewhere) so the cut, walls and portal frames keep a constant
    width, and the first part carries the straight '_passage_polygon_local_m' that roads_v2 adds to its surface."""
    by_id = {f["properties"].get("part_id"): f["properties"] for f in features}
    missing = [pid for pid in ov["parts"] if pid not in by_id]
    if missing:
        print(f"road_profile: straight passage {ov['id']} skipped, unknown parts {missing}", flush=True)
        return False
    a0, a1 = np.asarray(ov["axis_from"], float), np.asarray(ov["axis_to"], float)
    length = float(np.linalg.norm(a1 - a0))
    d = (a1 - a0) / length
    nrm = np.array([-d[1], d[0]])
    blend = float(ov.get("blend_m", 10.))
    reach = float(ov.get("max_offset_m", 8.))
    width = float(ov["width_m"])
    ends = []
    for pid in ov["parts"]:
        p = by_id[pid]
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        t = (cl[:, :2] - a0) @ d
        off = (cl[:, :2] - a0) @ nrm
        near = (t >= -blend) & (t <= length + blend) & (np.abs(off) <= reach)
        if not near.any():
            print(f"road_profile: straight passage {ov['id']}: {pid} does not reach the axis", flush=True)
            continue
        # The contiguous run around the vertex nearest the axis middle (a long way may pass the area again).
        k = int(np.argmin(np.where(near, np.abs(t - length / 2) + np.abs(off), np.inf)))
        lo, hi = k, k
        while lo > 0 and near[lo - 1]:
            lo -= 1
        while hi < len(cl) - 1 and near[hi + 1]:
            hi += 1
        run = np.arange(lo, hi + 1)
        tt = np.clip(t[run], -blend, length + blend)
        outside = np.maximum(np.maximum(-tt, tt - length), 0.)
        keep = _smoothstep(outside / blend)
        cl[run, :2] = a0 + np.outer(tt, d) + np.outer(off[run] * keep, nrm)
        p["centreline_local_m"] = cl.tolist()
        widths = [None] * len(cl)
        for i in run[(tt >= 0) & (tt <= length)]:
            widths[i] = width
        p["_passage_width_m"] = widths
        p["_straight_passage"] = ov["id"]
        for i in (0, len(cl) - 1):
            if lo <= i <= hi and 0 < tt[i - lo] < length:
                ends.append((p, i, float(tt[i - lo])))
    # Monotonic along the axis (projection can fold near-duplicate source vertices back on themselves).
    for pid in ov["parts"]:
        p = by_id[pid]
        if p.get("_straight_passage") != ov["id"]:
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        idx = [i for i, w in enumerate(p["_passage_width_m"]) if w is not None]
        if len(idx) > 1:
            t = (cl[idx, :2] - a0) @ d
            sign = 1. if t[-1] >= t[0] else -1.
            t = sign * np.maximum.accumulate(sign * t)
            cl[idx, :2] = a0 + np.outer(t, d)
            p["centreline_local_m"] = cl.tolist()
    # Two ways meeting inside the straight run share one end point (no jog under the deck); vertices of a way that
    # overshoot that point are held at it.
    if len(ends) == 2 and abs(ends[0][2] - ends[1][2]) < float(ov.get("join_m", 4.)):
        tm = (ends[0][2] + ends[1][2]) / 2
        for p, i, te in ends:
            cl = np.asarray(p["centreline_local_m"], float)
            idx = np.array([j for j, w in enumerate(p["_passage_width_m"]) if w is not None])
            t = (cl[idx, :2] - a0) @ d
            ahead = te > np.median(t)  # the way approaches the joint from lower t
            t = np.minimum(t, tm) if ahead else np.maximum(t, tm)
            t[idx == i] = tm
            cl[idx, :2] = a0 + np.outer(t, d)
            p["centreline_local_m"] = cl.tolist()
    first = by_id[ov["parts"][0]]
    half = width / 2
    first["_passage_polygon_local_m"] = [list(a0 + nrm * half), list(a1 + nrm * half), list(a1 - nrm * half),
                                         list(a0 - nrm * half), list(a0 + nrm * half)]
    print(f"road_profile: straight passage {ov['id']}: {len(ov['parts'])} parts on one axis "
          f"({np.degrees(np.arctan2(d[0], d[1])) % 360:.1f} deg, {length:.0f} m + {blend:.0f} m blends)", flush=True)
    return True


def passage_widths(p):
    """Per-vertex passage width (np.nan off a straight passage) of a part."""
    w = p.get("_passage_width_m")
    n = len(p["centreline_local_m"])
    return np.array([np.nan if v is None else float(v) for v in w], float) if w else np.full(n, np.nan)



def _shift_pair_inward(features, ov):
    """Paired one-way carriageways mapped too far apart (OSM centrelines 14 m apart at Traffic Chowk with 8.5 m
    carriageways leave a ~5.5 m grass gap; playtest 2026-10-15: medians are narrow): move each vertex toward the partner
    so the edge-to-edge gap becomes target_edge_gap_m (the median), keeping vertex counts (profile z still applies).
    Only where the partner is within pair_gap_m; idempotent via '_pair_shift'."""
    parts = [f["properties"] for f in features if f["properties"].get("part_id") in ov["parts"]]
    if len(parts) != 2 or any(p.get("_pair_shift") for p in parts):
        return False
    lines = [shapely.LineString(np.asarray(p["centreline_local_m"], float)[:, :2]) for p in parts]
    target = float(ov["target_edge_gap_m"])
    reach = float(ov.get("pair_gap_m", 20.))
    moved = 0
    for k, p in enumerate(parts):
        other, q = lines[1 - k], parts[1 - k]
        cw = float(p.get("carriageway_width_m") or 7.) / 2 + float(q.get("carriageway_width_m") or 7.) / 2
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        for i in range(len(cl)):
            pt = shapely.Point(cl[i, :2])
            d = other.distance(pt)
            if d > reach or d < 1e-3:
                continue
            shift = max(0., (d - cw - target) / 2.)
            if shift <= 0.:
                continue
            tgt = other.interpolate(other.project(pt))
            v = np.array([tgt.x - cl[i, 0], tgt.y - cl[i, 1]]) / d
            cl[i, :2] += v * shift
            moved += 1
        p["centreline_local_m"] = cl.tolist()
        p["_pair_shift"] = ov["id"]
    print(f"road_profile: carriageway pair {ov['id']}: {moved} vertices moved inward to a {target} m edge gap",
          flush=True)
    return True

def apply_level_overrides(features, overrides=None):
    """Apply Data/level_overrides.json 'overpasses' to a roads.geojson feature list in place (idempotent).

    Returns the ids applied. Unknown part ids are reported and skipped, so a stale override never breaks a build.
    """
    if overrides is None:
        overrides = load_level_overrides()
    applied = []
    for zp in overrides.get("z_pins", []):  # fixed deck heights (bridge kits): every vertex of the part at z_m
        for f in features:
            p = f["properties"]
            if p.get("part_id") == zp["part"] and p.get("_z_pin") != zp["id"]:
                cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
                cl[:, 2] = float(zp["z_m"])
                p["centreline_local_m"] = cl.tolist()
                p["_z_pin"] = zp["id"]  # not added to 'applied' (tests compare that with the override list)
    for ov in overrides.get("straight_passages", []):  # before the overpasses: deck crossing / walls use the axis
        if any(f["properties"].get("_straight_passage") == ov["id"] for f in features):
            applied.append(ov["id"])
            continue
        if _apply_straight_passage(features, ov):
            applied.append(ov["id"])
    for ov in overrides.get("overpasses", []):
        if any(f["properties"].get("_overpass") == ov["id"] for f in features):
            applied.append(ov["id"])
            continue
        by_id = {f["properties"].get("part_id"): i for i, f in enumerate(features)}
        missing = [pid for pid in [ov["upper_part"], *ov["lower_parts"]] if pid not in by_id]
        if missing:
            print(f"road_profile: level override {ov['id']} skipped, unknown parts {missing}", flush=True)
            continue
        iu = by_id[ov["upper_part"]]
        pu = features[iu]["properties"]
        cl = np.asarray(pu["centreline_local_m"], float).reshape(-1, 3)
        line = shapely.LineString(cl[:, :2])
        s = _arc(cl[:, :2])
        lower = []
        for pid in ov["lower_parts"]:
            p = features[by_id[pid]]["properties"]
            cll = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            lower.append((p, shapely.distance(shapely.points(cll[:, :2]), line) < JOIN_M))
        hits = [line.project(shapely.Point(xy)) for p, near in lower
                for xy in np.asarray(p["centreline_local_m"], float)[near, :2]]
        if not hits:
            print(f"road_profile: level override {ov['id']} skipped, lower parts do not reach the upper part", flush=True)
            continue
        sc = float(np.mean(hits))
        a = max(sc - ov["deck_span_m"] / 2, 0.)
        b = min(sc + ov["deck_span_m"] / 2, s[-1])
        z_low = float(np.interp(sc, s, cl[:, 2])) - ov["clearance_m"] - ov["deck_thickness_m"]
        if ov.get("lower_z_rule") == "natural":  # passage floor at natural ground; the raised highway sets the deck
            import raised_highway
            cross_xy = np.asarray(line.interpolate(sc).coords[0])
            nz = raised_highway.natural_z(cross_xy[0], cross_xy[1], overrides)
            z_low = nz if nz is not None else z_low
        pieces = []
        if a > .5:
            pieces.append((pu["part_id"], _sub_line(cl, s, 0., a), False))
        pieces.append((pu["part_id"] + "~overpass", _sub_line(cl, s, a, b), True))
        if s[-1] - b > .5:
            pieces.append((pu["part_id"] + "~east" if a > .5 else pu["part_id"], _sub_line(cl, s, b, s[-1]), False))
        new = []
        for pid, part, deck in pieces:
            q = copy.deepcopy(pu)
            q.update(part_id=pid, centreline_local_m=part.tolist(), length_m=float(_arc(part[:, :2])[-1]),
                     _overpass_parent=pu["part_id"])
            q.pop("terrain_z_samples_m", None)
            if deck:
                q.update(bridge=True, layer=max(1, int(q.get("layer") or 0) + 1), culvert=False,
                         z_rule="deck over void", deck_thickness_m=ov["deck_thickness_m"], _overpass=ov["id"])
            new.append({"type": "Feature", "id": pid, "geometry": None, "properties": q})
        features[iu:iu + 1] = new
        for p, near in lower:
            p["_node_level"] = [-1 if k else 0 for k in near]
            p["_pin_z"] = [z_low if k else None for k in near]
            p["_overpass_lower"] = ov["id"]
            if ov.get("retaining_walls"):
                # Walls only on the portal approaches: vertices within cut_extent_m of the crossing.
                cross = np.asarray(line.interpolate(sc).coords[0])
                cll = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
                p["_cut_wall_margin_m"] = float(ov.get("cut_margin_m", 0.5))
                p["_cut_wall"] = (np.linalg.norm(cll[:, :2] - cross, axis=1) <= float(ov["cut_extent_m"])).tolist()
        applied.append(ov["id"])
    for ov in overrides.get("deck_levels", []):
        if any(f["properties"].get("_deck_level") == ov["id"] for f in features):
            applied.append(ov["id"])
            continue
        if _apply_deck_level(features, ov):
            applied.append(ov["id"])
    for ov in overrides.get("carriageway_pairs", []):
        if any(f["properties"].get("_carriageway_pair") == ov["id"] for f in features):
            applied.append(ov["id"])
            continue
        if ov.get("target_edge_gap_m") is not None:
            _shift_pair_inward(features, ov)
        if _apply_carriageway_pair(features, ov):
            applied.append(ov["id"])
    for ov in overrides.get("raised_highways", []):  # after the overpass split: the deck piece takes the profile
        if any(f["properties"].get("_raised") == ov["id"] for f in features):
            applied.append(ov["id"])
            continue
        import raised_highway
        if raised_highway.apply(features, ov, overrides):
            applied.append(ov["id"])
    for ov in overrides.get("embankments", []):
        if any(f["properties"].get("_embankment_low") == ov["id"] or f["properties"].get("_embankment") == ov["id"]
               for f in features):
            applied.append(ov["id"])
            continue
        try:
            emb = embankments(features, {**{k: v for k, v in overrides.items() if k != "embankments"},
                                         "embankments": [ov]})[0]
        except ValueError as err:
            print(f"road_profile: {err}; skipped", flush=True)
            continue
        lowered = 0
        for f in features:
            p = f["properties"]
            if p.get("part_id") in emb.hw_ids:
                p["_embankment"] = ov["id"]  # held at its own smoothed z (pinned in build_profile)
                if ov.get("highway_max_grade"):
                    p["_max_grade"] = float(ov["highway_max_grade"])
                continue
            if is_pinned_road(p):
                continue
            if p.get("part_id") in emb.keep_ids:
                p["_embankment"] = ov["id"]  # same road beyond the fill: held at its own smoothed z, not lowered
                continue
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            if len(cl) == 0 or not emb.poly.buffer(emb.blend).intersects(shapely.LineString(cl[:, :2]) if len(cl) > 1
                                                                          else shapely.Point(cl[0, :2])):
                continue
            d = emb.delta(cl[:, 0], cl[:, 1], under_highway=bool(p.get("_overpass_lower")))
            d = np.minimum(d, np.maximum(cl[:, 2] - emb.floor(cl[:, 0], cl[:, 1]), 0.))
            if np.any(d > 1e-3):
                cl[:, 2] -= d
                p["centreline_local_m"] = cl.tolist()
                p["_embankment_low"] = ov["id"]
                lowered += 1
        print(f"road_profile: embankment {ov['id']}: {lowered} road parts lowered", flush=True)
        applied.append(ov["id"])
    import footpaths  # playtest 2026-10-15: kerbed footpaths on town main roads (Data/footpath_rules.json, cached)
    footpaths.assign(features)  # not an override id: callers/tests compare 'applied' with the override list
    return applied


def load_profile(features=None, data=DATA, cache=CACHE, rebuild=False):  # noqa: C901
    """{part_id: [z per centreline vertex]} for every feature; builds and caches if stale."""
    path = os.path.join(data, "roads.geojson")
    key = json.loads(json.dumps(_source_key(path)))
    if not rebuild and os.path.exists(cache):
        try:
            stored = json.load(open(cache, encoding="utf-8"))
            if stored.get("key") == key:
                return stored
        except (ValueError, OSError):
            pass
    if features is None:
        features = json.load(open(path, encoding="utf-8"))["features"]
    apply_level_overrides(features)
    ids = [f["properties"]["part_id"] for f in features]
    if len(set(ids)) != len(ids):
        raise ValueError("road_profile: part_id is not unique in roads.geojson")
    if any(f["properties"].get("_embankment") for f in features):
        # Embankment highways are held at their own smoothed profile, computed on the network BEFORE the
        # neighbourhood is lowered (else lowered side roads drag the highway down at every junction), with their
        # highway_max_grade; then pinned while the lowered neighbourhood roads ramp up to them.
        ovs = load_level_overrides()
        base = json.load(open(path, encoding="utf-8"))["features"]
        apply_level_overrides(base, {k: v for k, v in ovs.items() if k != "embankments"})
        held = {f["properties"]["part_id"]: f["properties"] for f in features if f["properties"].get("_embankment")}
        for f in base:
            q = held.get(f["properties"].get("part_id"))
            if q is not None and q.get("_max_grade"):
                f["properties"]["_max_grade"] = q["_max_grade"]
        zs0, _ = build_profile(base, hold_embankments=False)
        for f, z in zip(base, zs0):
            q = held.get(f["properties"].get("part_id"))
            if q is not None:
                cl = np.asarray(q["centreline_local_m"], float).reshape(-1, 3)
                cl[:, 2] = z
                q["centreline_local_m"] = cl.tolist()
    zs, stats = build_profile(features)
    stored = {"key": key, "stats": stats,
              "parts": {pid: np.round(z, 4).tolist() for pid, z in zip(ids, zs)}}
    cache = os.path.abspath(cache)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    tmp = cache + ".tmp"
    with open(tmp, "w", encoding="utf-8") as stream:
        json.dump(stored, stream, separators=(",", ":"))
    os.replace(tmp, cache)
    print(f"road_profile: wrote {cache}; {json.dumps(stats)}", flush=True)
    return stored


def apply_profile(features, profile=None, overrides=None):
    """Apply level overrides, then swap smoothed z into each feature's centreline_local_m (in memory, in place).

    Returns the number changed. overrides: level-override dict (default Data/level_overrides.json).
    """
    apply_level_overrides(features, overrides)
    if profile is None:
        profile = load_profile()
    parts = profile["parts"]
    changed = 0
    for f in features:
        p = f["properties"]
        z = parts.get(p.get("part_id"))
        cl = p.get("centreline_local_m")
        if z is None or cl is None or len(z) != len(cl) or is_pinned_road(p):
            continue
        p["centreline_local_m"] = [[c[0], c[1], float(zz)] for c, zz in zip(cl, z)]
        changed += 1
    return changed


def cut_half(p):
    """Half width of a retaining-wall cut: section + widest footpath + margin, the margin never below one 1 m
    lattice step (SKIRT_M), else bilinear terrain at the road edge would mix in the uncut bank."""
    width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
    foot = max([float(w or 0) for w in (p.get("footpath_widths_m") or [0])] + [0.])
    return width / 2 + foot + max(float(p.get("_cut_wall_margin_m") or 0.), SKIRT_M)


_FOOTPRINTS = {}


def footprints(data=DATA):
    """Union of butwal_data building footprints (prepared, cached)."""
    if data not in _FOOTPRINTS:
        path = os.path.join(data, "buildings.geojson")
        import footprint_clips  # the generated (clipped) footprints, so passage walls are not stopped by them
        geoms = []
        if os.path.exists(path):
            for f in json.load(open(path, encoding="utf-8"))["features"]:
                if f["properties"].get("footprint_local_m"):
                    g, _ = footprint_clips.clip_feature_geom(f["properties"])
                    if g is not None:
                        geoms.append(g)
        u = shapely.union_all(geoms) if geoms else shapely.Polygon()
        shapely.prepare(u)
        _FOOTPRINTS[data] = u
    return _FOOTPRINTS[data]


def cut_halves(p, fp=None):
    """Per-vertex cut half width: cut_half(p), narrowed to keep FRONT_STRIP_M clear of building footprints, but never
    below road + footpath + one 1 m lattice step (else the uncut bank shows at the road edge). With the default
    0.5 m margin that floor equals cut_half, so the cut is already minimal; a footprint closer than that (inside the
    road or within 1 m of its edge) cannot be cleared without moving it and is reported, not touched."""
    if fp is None:
        fp = footprints()
    cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
    width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
    foot = max([float(w or 0) for w in (p.get("footpath_widths_m") or [0])] + [0.])
    pw = passage_widths(p)
    margin = cut_half(p) - width / 2 - foot
    width = np.where(np.isnan(pw), width, pw)  # straight passage: constant width
    full = width / 2 + foot + margin
    if fp.is_empty:
        return full
    d = shapely.distance(shapely.points(cl[:, :2]), fp)
    return np.clip(d - FRONT_STRIP_M, np.minimum(width / 2 + foot + SKIRT_M, full), full)


def cut_corridors(features, fp=None):
    """Union of the retaining-wall cut corridors (apply_level_overrides already applied to features)."""
    parts = []
    for f in features:
        p = f["properties"]
        flag = p.get("_cut_wall")
        if not flag or not any(flag):
            continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        idx = np.flatnonzero(flag)
        halves = cut_halves(p, fp)
        for run in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            for a in range(max(run[0] - 1, 0), min(run[-1] + 1, len(cl) - 1)):  # per segment: local width
                seg = shapely.LineString(cl[a:a + 2, :2])
                if seg.length > 0:
                    parts.append(seg.buffer(min(halves[a], halves[a + 1]), cap_style="flat"))
    return shapely.union_all(parts) if parts else shapely.Polygon()


def local_blends(overrides=None, kind=None):
    """Data/level_overrides.json 'local_blends' entries (explicit, editable, flagged ESTIMATE), optionally one kind:
    'shoulder' (a side road ramping onto an embankment highway gets flat shoulders of width_m each side within
    radius_m of location_local_m, then the ground is clamped into a side_slope_h_per_v fill slope from the road level)
    or 'portal_wing' (retaining-wall lower roads in part_ids: walls run down to wall_min_cut_m, caps grade into the
    terrain)."""
    if overrides is None:
        overrides = load_level_overrides()
    return [b for b in overrides.get("local_blends", []) if kind is None or b.get("kind") == kind]


def wall_min_cut(part_id, overrides=None):
    """Least cut (m) at which a retaining-wall lower road gets vertical sides: WALL_MIN_CUT_M or a portal entry's."""
    cuts = [float(b["wall_min_cut_m"]) for b in local_blends(overrides, "portal_wing")
            if part_id in b.get("part_ids", []) and b.get("wall_min_cut_m") is not None]
    return min(cuts + [WALL_MIN_CUT_M])


def portal_cap_grades(part_id, overrides=None):
    """True where a portal entry grades the planted wall caps of this lower road down into the terrain (QA46)."""
    return any(part_id in b.get("part_ids", []) and b.get("cap_grades_to_terrain")
               for b in local_blends(overrides, "portal_wing"))


def _seeds(features, profile, fp=None, overrides=None):
    """0.5 m centreline seeds in carve priority order (trunk/primary last).

    Columns: e, n, z, half width, carve flag, unit tangent e, n, dz/ds (so pixels between seeds follow the grade),
    source z, source dz/ds, retaining-wall min cut (0 = no wall; half = section + footpaths + cut margin, no skirt),
    shoulder width (0 = none; 'local_blends' shoulder entry: half + width flat, then the fill wraps at the slope),
    shoulder slope (V/H).
    """
    parts = profile["parts"]
    shoulders = {}
    for b in local_blends(overrides, "shoulder"):
        shoulders.setdefault(b["part_id"], []).append(b)
    order = sorted(range(len(features)),
                   key=lambda i: 0 if features[i]["properties"]["class"] in ("trunk", "primary") else 1,
                   reverse=True)
    out = []
    for i in order:
        p = features[i]["properties"]
        if p.get("bridge"):
            continue  # decks stand over voids; the carve never fills under them
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        if len(cl) < 2:
            continue
        z = np.asarray(parts.get(p["part_id"], cl[:, 2]), float)
        z0 = cl[:, 2]
        s = _arc(cl[:, :2])
        if s[-1] <= 0:
            continue
        ss = np.unique(np.r_[np.arange(0., s[-1], 0.5), s[-1]])
        e = np.interp(ss, s, cl[:, 0])
        n = np.interp(ss, s, cl[:, 1])
        # Tangent and grades as central differences over +-0.5 m of arc: the source has duplicate vertices
        # (2e-6 m apart, z differing by up to 3 m) whose per-segment slope would be ~1e6.
        lo, hi = np.clip(ss - .5, 0, s[-1]), np.clip(ss + .5, 0, s[-1])
        span = np.maximum(hi - lo, 1e-6)
        tangent = np.c_[np.interp(hi, s, cl[:, 0]) - np.interp(lo, s, cl[:, 0]),
                        np.interp(hi, s, cl[:, 1]) - np.interp(lo, s, cl[:, 1])]
        tangent /= np.maximum(np.linalg.norm(tangent, axis=1), 1e-9)[:, None]
        slope = np.clip((np.interp(hi, s, z) - np.interp(lo, s, z)) / span, -MAX_SEED_SLOPE, MAX_SEED_SLOPE)
        slope0 = np.clip((np.interp(hi, s, z0) - np.interp(lo, s, z0)) / span, -MAX_SEED_SLOPE, MAX_SEED_SLOPE)
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
        foot = max([float(w or 0) for w in (p.get("footpath_widths_m") or [0])] + [0.])
        pw = passage_widths(p)
        normal = np.maximum(np.interp(ss, s, np.where(np.isnan(pw), width, pw)) / 2 + foot + SKIRT_M, MIN_FLAT_HALF_M)
        flag = p.get("_cut_wall")
        wall = (np.interp(ss, s, np.asarray(flag, float)) > .5) if flag else np.zeros(len(ss), bool)
        half = np.where(wall, np.interp(ss, s, cut_halves(p, fp)) if flag else normal, normal)
        active = np.full(len(ss), not is_pinned_road(p))
        sh_w = np.zeros(len(ss))
        sh_k = np.full(len(ss), SHOULDER_SLOPE)
        for b in shoulders.get(p["part_id"], []) if not is_pinned_road(p) else []:
            near = np.hypot(e - b["location_local_m"][0], n - b["location_local_m"][1]) <= float(b["radius_m"])
            near &= ~wall
            sh_w = np.where(near, float(b["width_m"]), sh_w)
            sh_k = np.where(near, 1. / float(b.get("side_slope_h_per_v", 1. / SHOULDER_SLOPE)), sh_k)
        half = np.where(sh_w > 0, np.maximum(half, width / 2 + foot + sh_w), half)
        cut = wall * wall_min_cut(p["part_id"], overrides) if flag else np.zeros(len(ss))
        out.append(np.c_[e, n, np.interp(ss, s, z), half, active, tangent, slope,
                         np.interp(ss, s, z0), slope0, cut, sh_w, sh_k])
    return np.concatenate(out) if out else np.zeros((0, 13))



STAIR_LIFT_M = 0.06  # roads_v2 draws road tops this far above the profile z; stairs meet them there
STAIR_SHOULDER_M = 2.5  # lower ground beside a stair is raised toward it over this distance (nominal)


def stairs(features, overrides=None, avoid=None):
    """Pedestrian stairs of Data/level_overrides.json 'stairs' entries, laid out on the smoothed profile.

    features: roads with apply_profile already applied. Each stair runs straight up the embankment perpendicular to
    the highway piece nearest near_local_m: a bottom landing, n risers (rise / riser_m rounded) with n-1 treads of
    tread_m, then a top landing that ends at the highway carriageway edge. Bottom z = the connected path's z at its
    nearest vertex, top z = the highway z (both + STAIR_LIFT_M). Returns dicts: p0 (bottom, local e/n), u (unit,
    uphill), width, n, riser, tread, landing_bottom, landing_top, z_bottom, z_top, length, polygon (incl. side walls).

    Dogleg (entry "max_flight_risers", 2026-10-16): when n exceeds it the stair becomes a switchback of equal flights
    (<= max_flight_risers risers each) with 180-degree turn landings, laid out by _dogleg_layout inside the straight
    stair's length and clear of footprints/water/bridges/cuts (_dogleg). Extra keys then: flights, flight_risers,
    flight_run, row_pitch, origin (highway-edge point of the frame), pieces (walking blocks in the frame), walls,
    p0 = the bottom landing's exit; polygon = all blocks + walls. dogleg_z samples it; make_stairs draws it.
    """
    if overrides is None:
        overrides = load_level_overrides()
    out = []
    # avoid: geometry a dogleg keeps clear of (default _stair_avoid on the first dogleg entry; tests pass their own)
    by_id = {f["properties"].get("part_id"): f["properties"] for f in features}
    for ov in overrides.get("stairs", []):
        near = np.asarray(ov["near_local_m"], float)
        cands = [p for p in by_id.values() if (p.get("part_id") or "").split("~")[0] == ov["highway_part"]
                 and not p.get("bridge") and len(p["centreline_local_m"]) > 1]
        path = by_id.get(ov.get("connects_part")) if ov.get("connects_part") else None
        if not cands or (ov.get("connects_part") and path is None and not ov.get("natural_bottom")):
            print(f"road_profile: stairs {ov['id']} skipped (highway/path part missing)", flush=True)
            continue
        hw = min(cands, key=lambda p: shapely.LineString(np.asarray(p["centreline_local_m"])[:, :2])
                 .distance(shapely.Point(near)))
        cl = np.asarray(hw["centreline_local_m"], float)
        line = shapely.LineString(cl[:, :2])
        sc = line.project(shapely.Point(near))
        c = np.asarray(line.interpolate(sc).coords[0])
        q = np.asarray(line.interpolate(min(sc + 1., line.length)).coords[0]) -             np.asarray(line.interpolate(max(sc - 1., 0.)).coords[0])
        q /= np.linalg.norm(q)
        nrm = np.array([-q[1], q[0]])
        toward = np.asarray(ov.get("side_toward_local_m", near), float)  # foot side when near is on the highway
        if (toward - c) @ nrm < 0:
            nrm = -nrm
        z_top = float(np.interp(sc, _arc(cl[:, :2]), cl[:, 2])) + STAIR_LIFT_M
        if path is not None:
            pc = np.asarray(path["centreline_local_m"], float)
            z_bottom = float(pc[np.argmin(np.linalg.norm(pc[:, :2] - near, axis=1)), 2]) + STAIR_LIFT_M
        else:  # natural ground at the foot (raised highway model), iterated once for the stair length
            import raised_highway
            half0 = float(cands[0].get("kerb_to_kerb_section_width_m") or 7.5) / 2
            foot = c + nrm * (half0 + 6.)
            for _ in range(3):
                nz = raised_highway.natural_z(foot[0], foot[1], overrides)
                z_bottom = (nz if nz is not None else z_top - 3.) + STAIR_LIFT_M
                n_est = max(int(round((z_top - z_bottom) / float(ov.get("riser_m", .17)))), 2)
                foot = c + nrm * (half0 + float(ov.get("landing_top_m", 1.)) + (n_est - 1) * float(ov.get("tread_m", .28))
                                  + float(ov.get("landing_bottom_m", 1.2)))
        rise = z_top - z_bottom
        if rise < 0.3:
            print(f"road_profile: stairs {ov['id']} skipped (rise {rise:.2f} m)", flush=True)
            continue
        n = max(int(round(rise / float(ov.get("riser_m", .17)))), 2)
        tread = float(ov.get("tread_m", .28))
        lb, lt = float(ov.get("landing_bottom_m", 1.2)), float(ov.get("landing_top_m", 1.0))
        half_hw = float(hw.get("kerb_to_kerb_section_width_m") or hw.get("carriageway_width_m") or 7.) / 2             + max([float(w or 0) for w in (hw.get("footpath_widths_m") or [0])] + [0.])
        length = lb + (n - 1) * tread + lt
        top = c + nrm * half_hw
        u = -nrm  # uphill: from the bottom toward the highway
        p0 = top - u * length
        w = float(ov.get("width_m", 1.8))
        wall = float(ov.get("wall_thickness_m", .15))
        h = w / 2 + wall
        v = np.array([-u[1], u[0]])
        poly = [p0 + v * h, top + v * h, top - v * h, p0 - v * h, p0 + v * h]
        st = dict(id=ov["id"], p0=p0, u=u, width=w, wall=wall, n=n, riser=rise / n, tread=tread,
                  landing_bottom=lb, landing_top=lt, z_bottom=z_bottom, z_top=z_top, length=length,
                  rail_m=float(ov.get("wall_height_m", .9)), polygon=shapely.Polygon(poly))
        split = _flight_split(rise, ov)
        if split is not None:
            if avoid is None:
                avoid = _stair_avoid(features)
            st.update(_dogleg(ov, top, u, split, z_bottom, z_top, length, w, wall, tread, st["rail_m"],
                              connected=path is not None, avoid=avoid))
        out.append(st)
    return out


STAIR_MAX_RISER_M = .18      # tests: no riser above this
STAIR_TURN_LANDING_M = 1.5   # dogleg turn landing depth along the flights (1.2-1.5 m public stairs)
STAIR_BASE_M = .4            # stair blocks reach this far below the previous walking level
STAIR_FOOTPRINT_CLEAR_M = .3


def _flight_split(rise, ov):
    """(flights F, risers per flight k) when the entry's max_flight_risers splits it into a dogleg, else None.
    Every flight gets the same riser count (equal runs, so the turn landings line up); risers stay <= 0.18 m."""
    mf = int(ov.get("max_flight_risers") or 0)
    n = max(int(round(rise / float(ov.get("riser_m", .17)))), 2)
    if mf < 2 or n <= mf:
        return None
    F = int(np.ceil(n / mf))
    while True:
        k = max(2, int(round(n / F)))
        while rise / (F * k) > STAIR_MAX_RISER_M:
            k += 1
        if k <= mf:
            return F, k
        F += 1


def _stair_avoid(features):
    """What a dogleg must keep clear of: building footprints (+ STAIR_FOOTPRINT_CLEAR_M), water, bridge decks and
    the overpass lower-road cuts (+5 m, the underpass wing walls)."""
    geoms = []
    fp = footprints()
    if not fp.is_empty:
        geoms.append(fp.buffer(STAIR_FOOTPRINT_CLEAR_M))
    wg = water_geom()
    if not wg.is_empty:
        geoms.append(wg)
    for f in features:
        p = f["properties"]
        if p.get("bridge") and len(p.get("centreline_local_m") or []) > 1:
            half = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 7.) / 2
            geoms.append(shapely.LineString(np.asarray(p["centreline_local_m"])[:, :2]).buffer(half + 1.))
    try:
        cc = cut_corridors(features)
        if not cc.is_empty:
            geoms.append(cc.buffer(5.))
    except Exception as e:  # noqa: BLE001  (no overpasses in a synthetic set)
        print(f"road_profile: stairs avoid: cut corridors skipped ({e})", flush=True)
    return shapely.union_all(geoms) if geoms else shapely.Polygon()


def _dogleg_layout(ov, F, k, rise, z_bottom, z_top, L, w, t, tread, rail, mirror, dy, connected):
    """Switchback down the embankment face in the stair frame (x along u: 0 = highway edge, stair at x < 0; y along
    v). F flights of k risers each run ALONG the slope (+-y) in rows stepping down it; row r (0 = top) sits where the
    straight flight would be at that height (pitch L / F, never closer than the two walls), so the rows follow the
    fill slope. Flights alternate direction and meet on 180-degree turn landings (turn_landing_m deep) that span the
    two rows. Top landing at the top row's end, flush with the highway edge (open toward it); bottom landing at the
    bottom row's end, open downhill (toward the original foot). Returns pieces [x0, x1, y0, y1, z, row, kind] (flat
    walking blocks: treads and landings) and walls [x0, x1, y0, y1, z_base, z_top]."""
    h = rise / (F * k)
    R = (k - 1) * tread
    Ld = float(ov.get("turn_landing_m", STAIR_TURN_LANDING_M))
    Lt = max(float(ov.get("landing_top_m", 1.)), 1.2)
    Lb = max(float(ov.get("landing_bottom_m", 1.2)), w)
    pitch = max(L / F, w + 2 * t + .3)
    off0 = max(pitch / 2 - w / 2, t + .1)
    x_hi = [-off0 - r * pitch for r in range(F)]
    x_lo = [x - w for x in x_hi]
    asc = [mirror * (1 if r % 2 == 0 else -1) for r in range(F)]

    def end(r, top, length):  # y range of a landing at row r's top / bottom end
        at_hi = (asc[r] > 0) == top
        return (R, R + length) if at_hi else (-length, 0.)

    pieces = []
    for r in range(F):
        z0 = z_top - (r + 1) * k * h  # level the flight in row r starts from
        for i in range(1, k):
            y0, y1 = ((i - 1) * tread, i * tread) if asc[r] > 0 else (R - i * tread, R - (i - 1) * tread)
            pieces.append([x_lo[r], x_hi[r], y0, y1, z0 + i * h, r, "tread"])
        if r + 1 < F:  # turn landing at row r+1's top end = row r's bottom end
            pieces.append([x_lo[r + 1], x_hi[r], *end(r + 1, True, Ld), z0, r + .5, "turn"])
    pieces.append([x_lo[0], 0., *end(0, True, Lt), z_top, 0, "top"])
    x_foot = min(x_lo[-1], -L)  # the bottom landing reaches the original foot (path end / fill toe)
    pieces.append([x_foot, x_hi[-1], *end(F - 1, False, Lb), z_bottom, F - 1, "bottom"])
    for p in pieces:
        p[2] += dy
        p[3] += dy
    open_sides = {"top": "x1", "bottom": "x0"}
    eps = 1e-6

    def covered(a, side):
        """[lo, hi] intervals along side `side` of piece a covered by a touching continuation piece."""
        out = []
        for b in pieces:
            if b is a or abs(b[4] - a[4]) > h + 1e-6:
                continue
            if side in ("x0", "x1"):
                xa = a[0] if side == "x0" else a[1]
                xb = b[1] if side == "x0" else b[0]
                if abs(xa - xb) < eps:
                    lo, hi = max(a[2], b[2]), min(a[3], b[3])
                    if hi > lo + eps:
                        out.append((lo, hi))
            else:
                ya = a[2] if side == "y0" else a[3]
                yb = b[3] if side == "y0" else b[2]
                if abs(ya - yb) < eps:
                    lo, hi = max(a[0], b[0]), min(a[1], b[1])
                    if hi > lo + eps:
                        out.append((lo, hi))
        return out

    def free(a, side, shrink=False):
        """Uncovered intervals of a side; shrink: pull ends that meet a covered stretch back by the wall thickness
        (the neighbour's own side wall occupies that corner)."""
        if open_sides.get(a[6]) == side:
            return []
        lo, hi = (a[2], a[3]) if side in ("x0", "x1") else (a[0], a[1])
        segs = [(lo, hi)]
        cov = sorted(covered(a, side))
        for c0, c1 in cov:
            nxt = []
            for s0, s1 in segs:
                if c1 <= s0 + eps or c0 >= s1 - eps:
                    nxt.append((s0, s1))
                    continue
                if c0 > s0 + eps:
                    nxt.append((s0, c0))
                if c1 < s1 - eps:
                    nxt.append((c1, s1))
            segs = nxt
        if shrink and cov:
            segs = [(s0 + (t if s0 > lo + eps else 0.), s1 - (t if s1 < hi - eps else 0.)) for s0, s1 in segs]
        return [s for s in segs if s[1] - s[0] > 1e-3]

    walls = []
    hw_side = x_hi[0]
    for a in pieces:
        base = a[4] - 2 * h - STAIR_BASE_M
        for side in ("x0", "x1", "y0", "y1"):
            for s0, s1 in free(a, side, shrink=True):
                # extend over the corner where the perpendicular side carries a wall too (closed corners)
                if side in ("x0", "x1"):
                    corners = (("y0", a[2]), ("y1", a[3]))
                else:
                    corners = (("x0", a[0]), ("x1", a[1]))
                (c_lo, v_lo), (c_hi, v_hi) = corners
                at = a[0] if side == "x0" else a[1] if side == "x1" else a[2] if side == "y0" else a[3]
                lo_ext = t if abs(s0 - v_lo) < eps and any(f0 - eps <= at <= f1 + eps for f0, f1 in free(a, c_lo)) else 0.
                hi_ext = t if abs(s1 - v_hi) < eps and any(f0 - eps <= at <= f1 + eps for f0, f1 in free(a, c_hi)) else 0.
                top = a[4] + rail
                if side == "x1" and abs(a[1] - hw_side) < eps:
                    top = max(top, z_top + rail)  # parapet: the highway edge stands above the top row
                if side == "x0":
                    walls.append([a[0] - t, a[0], s0 - lo_ext, s1 + hi_ext, base, top])
                elif side == "x1":
                    walls.append([a[1], a[1] + t, s0 - lo_ext, s1 + hi_ext, base, top])
                elif side == "y0":
                    walls.append([s0 - lo_ext, s1 + hi_ext, a[2] - t, a[2], base, top])
                else:
                    walls.append([s0 - lo_ext, s1 + hi_ext, a[3], a[3] + t, base, top])
    return pieces, walls, dict(h=h, R=R, pitch=pitch, x_hi=x_hi, x_lo=x_lo)


def _frame_poly(origin, u, rects):
    v = np.array([-u[1], u[0]])
    polys = []
    for r in rects:
        x0, x1, y0, y1 = r[:4]
        polys.append(shapely.Polygon([origin + u * x + v * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]))
    return shapely.union_all(polys)


def _dogleg(ov, top, u, split, z_bottom, z_top, L, w, t, tread, rail, connected, avoid):
    """Dogleg/switchback layout for one stairs entry: tries both turn hands and lateral shifts (0.25 m steps, up to
    8 m) and keeps the first that stays clear of `avoid` (footprints + clearance, water, bridges, cuts); prefers the
    bottom landing on the original axis when a path connects there, else the whole stair centred on it."""
    F, k = split
    rise = z_top - z_bottom
    best = None
    offs = [0.] + [sg * a for a in np.arange(.25, 8.01, .25) for sg in (1., -1.)]
    for off in offs:
        for mirror in (1, -1):
            pieces, walls, info = _dogleg_layout(ov, F, k, rise, z_bottom, z_top, L, w, t, tread, rail, mirror, 0.,
                                                 connected)
            if connected:
                b = next(p for p in pieces if p[6] == "bottom")
                pref = -(b[2] + b[3]) / 2
            else:
                ys = [p[2] for p in pieces + walls] + [p[3] for p in pieces + walls]
                pref = -(min(ys) + max(ys)) / 2
            dy = pref + off
            pieces, walls, info = _dogleg_layout(ov, F, k, rise, z_bottom, z_top, L, w, t, tread, rail, mirror, dy,
                                                 connected)
            poly = _frame_poly(top, u, pieces + walls)
            clear = float(poly.distance(avoid)) if not avoid.is_empty else 1e9
            if best is None or clear > best[0]:
                best = (clear, pieces, walls, info, mirror, dy, poly)
            if clear > 0.:
                break
        if best[0] > 0.:
            break
    clear, pieces, walls, info, mirror, dy, poly = best
    if clear <= 0.:
        print(f"road_profile: stairs {ov['id']}: WARNING no clear dogleg position (best overlaps by {-clear:.2f})",
              flush=True)
    b = next(p for p in pieces if p[6] == "bottom")
    v = np.array([-u[1], u[0]])
    foot = top + u * b[0] + v * (b[2] + b[3]) / 2
    xs = [p[0] for p in pieces + walls]
    ys = [p[2] for p in pieces + walls] + [p[3] for p in pieces + walls]
    return dict(n=F * k, riser=info["h"], flights=F, flight_risers=k, flight_run=info["R"], row_pitch=info["pitch"],
                turn_landing=float(ov.get("turn_landing_m", STAIR_TURN_LANDING_M)), mirror=mirror, shift=dy,
                origin=np.asarray(top, float), pieces=pieces, walls=walls, polygon=poly, p0=foot,
                extent=(-min(xs), max(ys) - min(ys)), avoid_clear=clear)


def dogleg_z(st, E, N):
    """(min walking z within reach, inverse-distance walking z, distance to the nearest walking block) of a dogleg
    stair at world points E, N (arrays)."""
    u = st["u"]
    v = np.array([-u[1], u[0]])
    X = (E - st["origin"][0]) * u[0] + (N - st["origin"][1]) * u[1]
    Y = (E - st["origin"][0]) * v[0] + (N - st["origin"][1]) * v[1]
    P = np.asarray([p[:5] for p in st["pieces"]], float)
    dx = np.maximum(np.maximum(P[:, 0][:, None] - X.ravel()[None], X.ravel()[None] - P[:, 1][:, None]), 0.)
    dyy = np.maximum(np.maximum(P[:, 2][:, None] - Y.ravel()[None], Y.ravel()[None] - P[:, 3][:, None]), 0.)
    d = np.hypot(dx, dyy)  # (pieces, points)
    z = P[:, 4][:, None]
    dmin = d.min(0)
    reach = d <= dmin[None] + st["wall"] + .05
    zmin = np.where(reach, z, np.inf).min(0)
    wgt = 1. / np.maximum(d, .05) ** 2
    zidw = (wgt * z).sum(0) / wgt.sum(0)
    return zmin.reshape(X.shape), zidw.reshape(X.shape), dmin.reshape(X.shape), X, Y


def stair_z(st, s):
    """Walking surface z along a stair (s from its bottom end): landings flat, flight as discrete treads."""
    k = np.clip(np.floor((np.asarray(s, float) - st["landing_bottom"]) / st["tread"]) + 1, 0, st["n"])
    return st["z_bottom"] + k * st["riser"]


def cut_stairs(height, north_max, east_min, features, overrides=None, avoid=None):
    """Set the terrain under each stair (+0.5 m) to 0.3 m below its treads (the fill never covers the steps and no
    void shows under them), and raise lower ground beside it over the next STAIR_SHOULDER_M (fill shoulders)."""
    total = 0
    for st in stairs(features, overrides, avoid):
        if st.get("pieces"):
            total += _cut_dogleg(height, north_max, east_min, st)
            continue
        x0, y0, x1, y1 = st["polygon"].buffer(.5 + STAIR_SHOULDER_M).bounds
        r0, r1 = max(int(np.floor(north_max - y1)), 0), min(int(np.ceil(north_max - y0)) + 1, height.shape[0])
        c0, c1 = max(int(np.floor(x0 - east_min)), 0), min(int(np.ceil(x1 - east_min)) + 1, height.shape[1])
        N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                           indexing="ij")
        dist = shapely.distance(st["polygon"], shapely.points(E, N))
        s = (E - st["p0"][0]) * st["u"][0] + (N - st["p0"][1]) * st["u"][1]
        z = stair_z(st, np.clip(s, 0., st["length"])) - .3
        win = height[r0:r1, c0:c1]
        core = (dist <= .5) & (s >= -.5) & (s <= st["length"] + .5)
        w = np.where(core, 1., 1. - _smoothstep(np.clip((dist - .5) / STAIR_SHOULDER_M, 0., 1.)))
        w[(s < -.5) | (s > st["length"] + .5)] = 0.
        new = np.where(core, z, np.where(win < z, win + w * (z - win), win))
        changed = np.abs(new - win) > 1e-3
        win[:] = new
        total += int(changed.sum())
        print(f"stairs {st['id']}: {st['n']} risers of {st['riser']:.3f} m, treads {st['tread']:.2f} m, "
              f"{st['z_bottom']:.2f} -> {st['z_top']:.2f} m over {st['length']:.1f} m; terrain set {int(changed.sum())} px",
              flush=True)
    return total


def _cut_dogleg(height, north_max, east_min, st):
    """cut_stairs for a dogleg: within 0.5 m of the stair (walls included) the terrain is set 0.3 m below the lowest
    walking block in reach; beyond, over STAIR_SHOULDER_M, it is pulled into the band [walking z - 0.3, walking z +
    wall height - 0.1] of the inverse-distance walking z (raises low ground beside the rows, cuts fill that would
    overtop the side walls; the banks between the rows follow). The strip between the top row's parapet wall and the
    highway edge is left alone (the parapet retains it)."""
    poly = st["polygon"]
    x0, y0, x1, y1 = poly.buffer(.5 + STAIR_SHOULDER_M).bounds
    r0, r1 = max(int(np.floor(north_max - y1)), 0), min(int(np.ceil(north_max - y0)) + 1, height.shape[0])
    c0, c1 = max(int(np.floor(x0 - east_min)), 0), min(int(np.ceil(x1 - east_min)) + 1, height.shape[1])
    if r1 <= r0 or c1 <= c0:
        return 0
    N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                       indexing="ij")
    dist = shapely.distance(poly, shapely.points(E, N))
    zmin, zidw, dpiece, X, Y = dogleg_z(st, E, N)
    win = height[r0:r1, c0:c1]
    top_row = [p for p in st["pieces"] if p[5] == 0 and p[6] == "tread"]
    xw = max(p[1] for p in top_row) + st["wall"]
    ylo, yhi = min(p[2] for p in top_row), max(p[3] for p in top_row)
    keep = (X > xw) & (Y >= ylo - st["wall"]) & (Y <= yhi + st["wall"]) & (dpiece > 0.)
    core = (dist <= .5) & ~keep
    wt = np.where(keep, 0., 1. - _smoothstep(np.clip((dist - .5) / STAIR_SHOULDER_M, 0., 1.)))
    band = np.clip(win, zidw - .3, zidw + st["rail_m"] - .1)
    new = np.where(core, zmin - .3, win + wt * (band - win))
    changed = np.abs(new - win) > 1e-3
    win[:] = new
    print(f"stairs {st['id']}: dogleg {st['flights']} flights x {st['flight_risers']} risers of {st['riser']:.3f} m "
          f"(treads {st['tread']:.2f} m, run {st['flight_run']:.2f} m, rows {st['row_pitch']:.2f} m apart), "
          f"{st['z_bottom']:.2f} -> {st['z_top']:.2f} m, footprint {st['extent'][0]:.1f} x {st['extent'][1]:.1f} m; "
          f"terrain set {int(changed.sum())} px", flush=True)
    return int(changed.sum())


def water_geom(data=DATA):
    """Tinau bed + canal/stream channel polygons (local metres) from butwal_data/water.geojson; empty if absent."""
    path = os.path.join(data, "water.geojson")
    if not os.path.exists(path):
        return shapely.Polygon()
    parts = [shapely.from_geojson(json.dumps(f["properties"]["geometry_local_m"]))
             for f in json.load(open(path, encoding="utf-8"))["features"]
             if f["properties"].get("kind") in WATER_KINDS and f["properties"].get("geometry_local_m")]
    water = shapely.union_all(parts)
    shapely.prepare(water)
    return water


def carve_terrain(height, north_max, east_min, features=None, profile=None, block=512, water=None, overrides=None,
                  fp=None):
    """Flatten a 1 m lattice (row 0 = north_max, col 0 = east_min, both in local metres) under every ground road.

    Within the rendered half width (section + widest footpath + SKIRT_M) of any road the terrain is set to that
    road's smoothed z (the lowest, where roads overlap), so roads_v2 surfaces (max(terrain, field) + 6 cm) sit
    6 cm above it and no terrain shows inside a road polygon.
    Over the next BLEND_M only the profile change (smoothed - source z) is added, fading out (smoothstep), so the
    shoulders/cuttings build_package already blended are kept, not blended a second time. Culverts (deck over void)
    still claim their nearest pixels but leave the terrain unchanged. Like build_package, the Tinau bed and canal/
    stream channels are not filled by a road beside them, only under a road whose own centreline runs in them
    (riverbed tracks/fords, lanes mapped inside a stream). A lower road of a 'retaining_walls' overpass is cut only
    within its section + footpaths + cut margin, with no fade where it lies > WALL_MIN_CUT_M below the terrain
    (make_cut_walls draws the vertical concrete sides). Modifies height in place.
    water: protected polygon(s); defaults to water_geom(). fp: building footprints (default butwal_data) that a
    retaining-wall cut keeps FRONT_STRIP_M clear of.
    """
    if features is None:
        features = json.load(open(os.path.join(DATA, "roads.geojson"), encoding="utf-8"))["features"]
    apply_level_overrides(features, overrides)
    if profile is None:
        profile = load_profile()
    if water is None:
        water = water_geom()
    seeds = _seeds(features, profile, fp, overrides)
    in_water = shapely.contains_xy(water, seeds[:, 0], seeds[:, 1]) if not water.is_empty else np.zeros(len(seeds), bool)
    rows, cols = height.shape
    r = np.rint(north_max - seeds[:, 1]).astype(np.int64)
    c = np.rint(seeds[:, 0] - east_min).astype(np.int64)
    margin = int(np.ceil(seeds[:, 3].max() + max(BLEND_M, float((seeds[:, 11] / seeds[:, 12]).max())))) + 2         if len(seeds) else 0
    inside = (r >= -margin) & (r < rows + margin) & (c >= -margin) & (c < cols + margin)
    seeds, r, c, in_water = seeds[inside], r[inside], c[inside], in_water[inside]
    changed = 0
    max_change = 0.
    for r0 in range(0, rows, block):
        for c0 in range(0, cols, block):
            r1, c1 = min(r0 + block, rows), min(c0 + block, cols)
            rr0, cc0 = r0 - margin, c0 - margin
            pick = (r >= rr0) & (r < r1 + margin) & (c >= cc0) & (c < c1 + margin)
            if not np.any(pick & (seeds[:, 4] > 0)):
                continue
            idx = np.flatnonzero(pick)
            shape = (r1 - r0 + 2 * margin, c1 - c0 + 2 * margin)
            sl = (slice(margin, margin + r1 - r0), slice(margin, margin + c1 - c0))

            def nearest(ids):
                raster = np.zeros(shape, dtype=np.int64)
                raster[r[ids] - rr0, c[ids] - cc0] = ids + 1  # later (higher priority) seeds overwrite
                dist, (ir, ic) = ndimage.distance_transform_edt(raster == 0, return_indices=True)
                return raster[ir[sl], ic[sl]] - 1, dist[sl]

            pr, pc = np.mgrid[r0:r1, c0:c1]
            pe, pn = east_min + pc, north_max - pr
            bounds = shapely.box(east_min + c0, north_max - r1, east_min + c1, north_max - r0)
            wet = (shapely.contains_xy(water, pe, pn) if not water.is_empty and water.intersects(bounds)
                   else np.zeros(pe.shape, dtype=bool))

            def along_z(sd, z_col, slope_col):
                along = np.clip((pe - sd[:, :, 0]) * sd[:, :, 5] + (pn - sd[:, :, 1]) * sd[:, :, 6], -.5, .5)
                return sd[:, :, z_col] + sd[:, :, slope_col] * along

            # Flatten: a pixel inside ANY active road's half width takes the lowest such road z (not just the
            # nearest centreline's): a narrow lane beside a 20 m divided carriageway must not leave grass in it.
            # Seeds are grouped by half width so one distance transform per group finds each road's coverage.
            act = idx[seeds[idx, 4] > 0]
            flat = np.full(pe.shape, np.inf)
            for h in np.unique(np.round(seeds[act, 3] * 4) / 4):
                group = act[np.round(seeds[act, 3] * 4) / 4 == h]
                near_g, d_g = nearest(group)
                sd = seeds[near_g]
                cover = (d_g < sd[:, :, 3]) & ~(wet & ~in_water[near_g])
                if np.any(cover):
                    flat = np.where(cover, np.minimum(flat, along_z(sd, 2, 7)), flat)
            covered = np.isfinite(flat)
            # Blend: outside every road, the nearest centreline's profile change fades out over BLEND_M.
            near, d = nearest(idx)
            sd = seeds[near]
            zone = covered | ((sd[:, :, 4] > 0) & (d < sd[:, :, 3] + BLEND_M) & ~(wet & ~in_water[near]))
            if not np.any(zone):
                continue
            fade = 1 - _smoothstep((d - sd[:, :, 3]) / BLEND_M)
            view = height[r0:r1, c0:c1]
            new = np.where(covered, flat, view + fade * (along_z(sd, 2, 7) - along_z(sd, 8, 9)))
            # Shoulder seeds: beyond the flat shoulder the ground is clamped into the fill slope from the road level
            # (no grass wedge above the ramp edge, no ridge below it).
            sh = (sd[:, :, 11] > 0) & (sd[:, :, 4] > 0) & ~covered & ~(wet & ~in_water[near])
            if np.any(sh):
                t_sh = along_z(sd, 2, 7)
                reach = np.maximum(d - sd[:, :, 3], 0.) * sd[:, :, 12]
                clamped = np.clip(view, t_sh - reach, t_sh + reach)
                new = np.where(sh, clamped, new)
                zone |= sh & (d < sd[:, :, 3] + sd[:, :, 11] / sd[:, :, 12])
            # Retaining-wall cut: outside the corridor the terrain is not sloped down to a sunken road (vertical side).
            sunk = (sd[:, :, 10] > 0) & ~covered & (view - along_z(sd, 2, 7) > sd[:, :, 10])
            zone &= ~sunk
            diff = np.abs(new - view)[zone]
            max_change = max(max_change, float(diff.max()))
            changed += int(np.sum(diff > 1e-3))
            view[zone] = new[zone]
    if max_change > MAX_CARVE_CHANGE_M:
        raise ValueError(f"road_profile.carve_terrain: {max_change:.1f} m change exceeds {MAX_CARVE_CHANGE_M} m")
    return {"seeds": int(len(seeds)), "changed_vertices": changed, "max_change_m": max_change}


if __name__ == "__main__":
    prof = load_profile(rebuild=True)
    print(json.dumps(prof["stats"], indent=1))
