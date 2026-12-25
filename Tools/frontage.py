"""Street-level frontages: remove the DSM 'bank' between roads and buildings on flat ground (make_terrain step),
and re-base building ground/floor z to it (Data/frontage_z.json, read by make_meshes / make_facade_specs / make_props /
make_street through building_z()).

Why: butwal_data terrain is a smoothed ALOS AW3D30 surface. AW3D30 is a surface model, so town blocks keep part of
their roof bump (build_package's open-area 'bare' fit removes only the town-scale plane), while build_package then
carves every road corridor down to the open-road level. On flat bazaar streets that leaves a 1-3 m grassy bank from
the back of the footpath up to the building line, with the buildings (ground_z = that terrain) sitting on top.

Reference surface R: the smoothed centreline z of every ground road (open, bare-earth samples), interpolated by
normalized gaussian convolution on a 4 m grid. On flat ground (30-60 m scale source slope < S_FULL, fading out by
S_NONE) terrain within FRONT_M of a road is limited to R + road lift + ALLOW_M + CROSS_FALL * distance, fading back
over BLEND_M. Only lowering, at most MAX_LOWER_M; hillside streets (Chure foothills) keep their real slopes; water,
bridge decks and overpass cut corridors are excluded. Buildings whose centroid terrain was lowered get ground_z
lowered by the same amount and their floor at most PLINTH_MAX_M above that ground. Remove Data/frontage_z.json (and
regenerate the terrain without this step) to revert.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

import numpy as np
import shapely
import shapely.geometry
from scipy import ndimage

OUT = gp("Data")
import sys as _sys  # noqa: E402
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I runs: sibling terrain_source
import terrain_source  # noqa: E402  (GALLI_DATA_DIR / GALLI_TERRAIN_DIR / Data/terrain_source.json)
DATA = terrain_source.data_dir()  # default map_data
PATH = os.path.join(OUT, "frontage_z.json")
GRID_M = 4.0
SIGMA_M = 12.0          # road-surface interpolation (normalized convolution)
MIN_WEIGHT = 0.02       # R undefined where too few road samples contribute (far from roads)
SLOPE_SIGMA_M = 150.0   # large-scale source slope deciding flat (bazaar) vs hillside; town-block DSM bumps (<100 m) vanish at this scale
S_FULL, S_NONE = 0.04, 0.08  # on SLOPE_SIGMA_M-smoothed source terrain
FRONT_M = 25.0          # from the road centreline edge (half width) to the end of the full-strength zone
BLEND_M = 10.0
ROAD_LIFT_M = 0.06      # roads_v2 surface lift
ALLOW_M = 0.15          # frontage may sit this far above the road surface at the road edge ...
CROSS_FALL = 0.02       # ... plus 2 % rising away from the road
MAX_LOWER_M = 4.0
PLINTH_MAX_M = 0.6
GROUND_ROAD_RULE = "sampled carved heightfield"


def _smoothstep(t):
    t = np.clip(t, 0., 1.)
    return t * t * (3 - 2 * t)


class Reference:
    """R (road surface), D (distance to the nearest road edge) and S (large-scale slope) on a 4 m grid."""

    def __init__(self, features, bounds, data=DATA, slope_fn=None):
        e0, e1, n0, n1 = bounds
        self.e0, self.n1, self.res = e0, n1, GRID_M
        self.w = int(np.ceil((e1 - e0) / GRID_M)) + 1
        self.h = int(np.ceil((n1 - n0) / GRID_M)) + 1
        zsum = np.zeros((self.h, self.w))
        wsum = np.zeros((self.h, self.w))
        seed = np.zeros((self.h, self.w), bool)
        half = np.zeros((self.h, self.w))
        for f in features:
            p = f["properties"]
            if p.get("z_rule") != GROUND_ROAD_RULE or p.get("bridge") or p.get("_overpass_lower"):
                continue  # decks/culverts and sunken underpass approaches are not ground references
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            if len(cl) < 2:
                continue
            s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
            ss = np.unique(np.r_[np.arange(0., s[-1], 1.0), s[-1]])
            e, n, z = (np.interp(ss, s, cl[:, k]) for k in range(3))
            r = np.rint((n1 - n) / GRID_M).astype(int)
            c = np.rint((e - e0) / GRID_M).astype(int)
            ok = (r >= 0) & (r < self.h) & (c >= 0) & (c < self.w)
            np.add.at(zsum, (r[ok], c[ok]), z[ok])
            np.add.at(wsum, (r[ok], c[ok]), 1.)
            seed[r[ok], c[ok]] = True
            width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
            half[r[ok], c[ok]] = np.maximum(half[r[ok], c[ok]], width / 2)
        sig = SIGMA_M / GRID_M
        num = ndimage.gaussian_filter(zsum, sig)
        den = ndimage.gaussian_filter(wsum, sig)
        self.weight = den
        self.R = np.where(den > MIN_WEIGHT, num / np.maximum(den, 1e-12), np.nan)
        dist, (ir, ic) = ndimage.distance_transform_edt(~seed, sampling=GRID_M, return_indices=True)
        self.D = np.maximum(dist - half[ir, ic], 0.)
        if slope_fn is None:
            self.S = self._slope(data)
        else:  # tests: slope_fn(E, N) on the 4 m grid
            yy, xx = np.mgrid[0:self.h, 0:self.w]
            self.S = slope_fn(self.e0 + xx * GRID_M, self.n1 - yy * GRID_M)

    def _slope(self, data):
        S = np.full((self.h, self.w), np.inf)
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        E, N = self.e0 + xx * GRID_M, self.n1 - yy * GRID_M
        for name in ("outer", "core"):  # core 1 m wins where it exists
            g = json.load(open(os.path.join(terrain_source.terrain_dir(data), f"{name}.meta.json"), encoding="utf-8"))["metadata"]["grid"]
            res = float(g["grid_spacing_m"])
            src = np.load(os.path.join(terrain_source.terrain_dir(data), f"{name}_height_m.npy")).astype(np.float32)
            step = max(int(round(GRID_M / res)), 1)
            sub = ndimage.gaussian_filter(src, SLOPE_SIGMA_M / res, mode="nearest")[::step, ::step]
            gy, gx = np.gradient(sub, res * step)
            slope = np.hypot(gx, gy)
            (w, n) = g["local_northwest_vertex_m"]
            rr, cc = (n - N) / (res * step), (E - w) / (res * step)
            ok = (rr >= 0) & (rr <= slope.shape[0] - 1) & (cc >= 0) & (cc <= slope.shape[1] - 1)
            S[ok] = ndimage.map_coordinates(slope, [rr[ok], cc[ok]], order=1)
            del src, sub
        return S

    def sample(self, grid, e, n):
        rr = (self.n1 - np.asarray(n, float)) / GRID_M
        cc = (np.asarray(e, float) - self.e0) / GRID_M
        g = np.nan_to_num(grid, nan=-1e6) if grid is self.R else grid
        out = ndimage.map_coordinates(g, [rr, cc], order=1, mode="nearest")
        if grid is self.R:
            out = np.where(out < -1e5, np.nan, out)
        return out

    def limit(self, e, n):
        """(max allowed terrain z, strength 0..1) at points; strength 0 where the rule does not apply."""
        R = self.sample(self.R, e, n)
        D = self.sample(self.D, e, n)
        S = self.sample(self.S, e, n)
        cap = R + ROAD_LIFT_M + ALLOW_M + CROSS_FALL * D
        strength = (1 - _smoothstep((S - S_FULL) / (S_NONE - S_FULL))) * (1 - _smoothstep((D - FRONT_M) / BLEND_M))
        strength = np.where(np.isfinite(R), strength, 0.)
        return cap, strength


def grade_terrain(height, north_max, east_min, features, exclude=None, block=1024, slope_fn=None):
    """Lower DSM banks on flat ground in a 1 m lattice (row 0 = north_max), in place. Returns (Reference, stats)."""
    rows, cols = height.shape
    ref = Reference(features, (east_min, east_min + cols - 1, north_max - (rows - 1), north_max), slope_fn=slope_fn)
    changed, max_lower, total = 0, 0., 0.
    for r0 in range(0, rows, block):
        r1 = min(r0 + block, rows)
        n = north_max - np.arange(r0, r1, dtype=float)
        for c0 in range(0, cols, block):
            c1 = min(c0 + block, cols)
            e = east_min + np.arange(c0, c1, dtype=float)
            E, N = np.meshgrid(e, n)
            # quick reject: no road reference anywhere in this block
            if not np.any(np.isfinite(ref.sample(ref.R, E[::64, ::64].ravel(), N[::64, ::64].ravel()))):
                continue
            cap, strength = ref.limit(E.ravel(), N.ravel())
            cap, strength = cap.reshape(E.shape), strength.reshape(E.shape)
            view = height[r0:r1, c0:c1]
            excess = np.nan_to_num(np.clip(view - cap, 0., MAX_LOWER_M) * strength)
            if exclude is not None and not exclude.is_empty:
                box = shapely.box(e[0], n[-1], e[-1], n[0])
                if exclude.intersects(box):
                    excess[shapely.contains_xy(exclude, E, N)] = 0.
            m = excess > 1e-3
            if np.any(m):
                view[m] -= excess[m]
                changed += int(m.sum())
                max_lower = max(max_lower, float(excess.max()))
                total += float(excess[m].sum())
    return ref, {"lowered_vertices": changed, "max_lowered_m": round(max_lower, 3), "lowered_volume_m3": round(total)}


def building_points(buildings):
    """Centroid + footprint vertices of every building with a ground z: (list of (index, point count), (k, 2) array)."""
    spans, pts = [], []
    for i, f in enumerate(buildings):
        p = f["properties"]
        c = p.get("centroid_local_m")
        if not c or p.get("ground_z_m") is None:
            continue
        q = [np.asarray(c[:2], float)[None]]
        if p.get("footprint_local_m"):
            q.append(shapely.get_coordinates(shapely.geometry.shape(p["footprint_local_m"])))
        q = np.vstack(q)
        spans.append((i, len(q)))
        pts.append(q)
    return spans, (np.vstack(pts) if pts else np.zeros((0, 2)))


def building_overrides(buildings, spans, z_before, z_after, settle=None):
    """{osm_id: {ground_z_m, finished_floor_z_m, lowered_m}} for buildings whose terrain was lowered.

    spans from building_points(); z_before/z_after: terrain at those points before/after grade_terrain.
    settle: geometry (e.g. an embankment low area); lowered buildings touching it sit exactly on the lowest terrain
    of their footprint (the lowering varies across a footprint there, so 'source ground + min change' could float)."""
    out = {}
    k = 0
    for i, cnt in spans:
        p = buildings[i]["properties"]
        zb, za = z_before[k:k + cnt], z_after[k:k + cnt]
        k += cnt
        d = float(np.min(za - zb))
        in_settle = (settle is not None and not settle.is_empty and p.get("footprint_local_m")
                     and settle.intersects(shapely.geometry.shape(p["footprint_local_m"])))
        if d > -0.05:
            continue  # terrain not lowered here: the source ground/floor stay
        # The building sits on the lowest graded point of its footprint (its street front on flat ground).
        ground = float(za.min()) if in_settle else min(float(p["ground_z_m"]) + d, float(za.min()))
        floor0 = float(p.get("finished_floor_z_m") or p["ground_z_m"])
        floor = ground + min(max(floor0 - float(p["ground_z_m"]), 0.), PLINTH_MAX_M)
        out[p["osm_id"]] = {"ground_z_m": round(ground, 3), "finished_floor_z_m": round(floor, 3),
                            "lowered_m": round(float(p["ground_z_m"]) - ground, 3)}
    return out


def bilinear(height, north_max, east_min, e, n):
    """Bilinear sample of a 1 m lattice (row 0 = north_max)."""
    r = np.clip(north_max - np.asarray(n, float), 0, height.shape[0] - 1.001)
    c = np.clip(np.asarray(e, float) - east_min, 0, height.shape[1] - 1.001)
    r0, c0 = np.floor(r).astype(int), np.floor(c).astype(int)
    fr, fc = r - r0, c - c0
    return ((height[r0, c0] * (1 - fc) + height[r0, c0 + 1] * fc) * (1 - fr)
            + (height[r0 + 1, c0] * (1 - fc) + height[r0 + 1, c0 + 1] * fc) * fr)


def apply(height, north_max, east_min, features, buildings, exclude=None, path=PATH, slope_fn=None, z_before=None,
          settle=None):
    """make_terrain step: grade frontages in place and write Data/frontage_z.json. Returns stats.

    z_before: terrain at building_points() sampled before earlier make_terrain steps (embankment lowering, road
    carve), so those changes re-base buildings too; default = sampled now (frontage grading only)."""
    spans, pts = building_points(buildings)
    zb = bilinear(height, north_max, east_min, pts[:, 0], pts[:, 1]) if z_before is None else z_before
    ref, stats = grade_terrain(height, north_max, east_min, features, exclude, slope_fn=slope_fn)
    za = bilinear(height, north_max, east_min, pts[:, 0], pts[:, 1])
    ov = building_overrides(buildings, spans, zb, za, settle)
    stats["buildings_rebased"] = len(ov)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as stream:
        json.dump({"_source": "Hand-maintained, written by make_terrain (Tools/frontage.py): building ground/floor z "
                              "re-based to the graded street-level frontage. Delete to fall back to butwal_data z.",
                   "params": {"front_m": FRONT_M, "blend_m": BLEND_M, "allow_m": ALLOW_M, "cross_fall": CROSS_FALL,
                              "s_full": S_FULL, "s_none": S_NONE, "slope_sigma_m": SLOPE_SIGMA_M,
                              "max_lower_m": MAX_LOWER_M, "plinth_max_m": PLINTH_MAX_M},
                   "stats": stats, "buildings": ov}, stream, indent=0)
    os.replace(tmp, path)
    _CACHE.pop(path, None)
    return stats


_CACHE = {}


def building_z(p, path=PATH):
    """(ground_z, finished_floor_z) of a butwal_data building, with Data/frontage_z.json applied when present."""
    if path not in _CACHE:
        _CACHE[path] = json.load(open(path, encoding="utf-8")).get("buildings", {}) if os.path.exists(path) else {}
    ov = _CACHE[path].get(p.get("osm_id"))
    ground = float(p.get("ground_z_m"))
    floor = float(p.get("finished_floor_z_m") or ground)
    if ov:
        return float(ov["ground_z_m"]), float(ov["finished_floor_z_m"])
    return ground, floor
