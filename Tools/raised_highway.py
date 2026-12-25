"""Highway raised on approach fill above natural ground (Data/level_overrides.json "raised_highways").

Correction 2026-10-14 (local knowledge + Street View Jun/Jul 2024): the Mahendra Hwy is RAISED on fill on both
sides of the Tinau bridge; the neighbourhoods around it stay at their natural (lower) ground. The 1 m source DEM
smears that fill into a broad mound around the highway, so:

- natural ground N: the DEM with the mound removed. Inside ring_m[0] of the raised highway N is a normalized
  gaussian of the DEM in the ring ring_m[0]..ring_m[1] (water excluded); the DEM is only ever lowered to it
  (demound), fading out over ring_fade_m, and only where the highway stands > 1 m above N (not under the bridge);
- highway z: control stations along the chain (local-knowledge points), PCHIP between them; each station's z is 'source'
  (as mapped), 'z_m' (absolute), 'natural_plus_m' (N there + x), 'overpass' (the underpass floor at N + clearance +
  deck), 'mean' (halfway between its neighbours) or 'of'/'dz_m' (another station + dz). Bridge kits in keep_parts
  are left alone; other chain parts (khola decks, the underpass deck piece) take the profile;
- side roads: only the access_parts meet the highway (at their own max grade); every other ground road is cut
  back to the fill toe where the highway stands > 0.5 m above natural (no at-grade join; stairs or nothing);
- fill: under the highway the terrain is raised to side slopes (side_slope_h_per_v) from the edge + shoulder down to
  natural ground; never over water, building footprints (+ FRONT_STRIP_M), other road surfaces or the underpass
  cut. Where a footprint lies inside the slope, a vertical retaining wall at the highway edge holds the fill
  (make_meshes: build_fill_walls).
All values are local-knowledge estimates or nominal (NOT measured); see each entry's basis.
"""
import json
import os

import numpy as np
import shapely
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

import road_profile as rp

WALL_GAP_M = 0.5     # retaining wall face this far outside the carriageway edge (nominal)
WALL_THICK_M = 0.3
PARAPET_M = 0.9      # wall top above the road edge (nominal safety parapet)
SLOT = "BridgeSide"  # weathered concrete
_NAT = {}


def entries(overrides=None):
    if overrides is None:
        overrides = rp.load_level_overrides()
    return overrides.get("raised_highways", [])


def _base(pid):
    return (pid or "").split("~")[0]


class Chain:
    """The raised highway's parts joined east->west into one polyline (source xy/z, chainage s)."""

    def __init__(self, ov, features):
        by = {}
        for f in features:
            p = f["properties"]
            if _base(p.get("part_id")) in ov["parts"]:
                by.setdefault(_base(p["part_id"]), []).append(p)
        pts = None
        for pid in ov["parts"]:
            for p in sorted(by.get(pid, []), key=lambda q: q["part_id"]):
                cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
                if len(cl) < 2:
                    continue
                if pts is None:  # orient the first part so that it ends where the next part starts
                    nxt = next((by[q][0] for q in ov["parts"][ov["parts"].index(pid) + 1:] if by.get(q)), None)
                    if nxt is not None:
                        ends = np.asarray(nxt["centreline_local_m"], float)[[0, -1], :2]
                        flip = np.linalg.norm(ends - cl[0, :2], axis=1).min() < np.linalg.norm(ends - cl[-1, :2],
                                                                                                axis=1).min()
                    else:
                        first = np.asarray(ov["stations"][0]["at"], float)
                        flip = np.linalg.norm(cl[-1, :2] - first) < np.linalg.norm(cl[0, :2] - first)
                    pts = cl[::-1].copy() if flip else cl.copy()
                    continue
                if np.linalg.norm(cl[-1, :2] - pts[-1, :2]) < np.linalg.norm(cl[0, :2] - pts[-1, :2]):
                    cl = cl[::-1]
                pts = np.r_[pts, cl[1:] if np.linalg.norm(cl[0, :2] - pts[-1, :2]) < .05 else cl]
        if pts is None:
            raise ValueError(f"raised highway {ov['id']}: no parts found")
        keep = np.r_[True, np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1) > 1e-6]
        self.xyz = pts[keep]
        self.s = rp._arc(self.xyz[:, :2])
        self.line = shapely.LineString(self.xyz[:, :2])
        # Beyond the stations the highway keeps its own (smoothed) profile: raw source z has DEM steps.
        self.z_smooth = rp.smooth_line(self.s, self.xyz[:, 2], np.zeros(len(self.s), bool))

    def project(self, xy):
        return float(self.line.project(shapely.Point(xy)))

    def source_z(self, s):
        return np.interp(s, self.s, self.xyz[:, 2])


class Natural:
    """Natural ground N near the raised highway (see module doc), on a 1 m grid from butwal_data/terrain/core."""

    def __init__(self, ov, chain, data=rp.DATA):
        r0, r1 = ov.get("ring_m", [45., 75.])
        self.r0, self.r1 = float(r0), float(r1)
        self.fade = float(ov.get("ring_fade_m", 15.))
        sigma = float(ov.get("ring_sigma_m", 20.))
        meta = json.load(open(os.path.join(rp.terrain_source.terrain_dir(data), "core.meta.json")))["metadata"]["grid"]
        core = np.load(os.path.join(rp.terrain_source.terrain_dir(data), "core_height_m.npy"), mmap_mode="r")
        w0, n0 = meta["local_northwest_vertex_m"]
        pad = self.r1 + 3 * sigma
        x0, y0, x1, y1 = chain.line.bounds
        x0, x1 = int(np.floor(x0 - pad)), int(np.ceil(x1 + pad))
        y0, y1 = int(np.floor(y0 - pad)), int(np.ceil(y1 + pad))
        r_a, c_a = max(int(n0 - y1), 0), max(int(x0 - w0), 0)
        r_b, c_b = min(int(n0 - y0) + 1, core.shape[0]), min(int(x1 - w0) + 1, core.shape[1])
        self.dem = np.asarray(core[r_a:r_b, c_a:c_b], float)
        self.north_max, self.east_min = float(n0 - r_a), float(w0 + c_a)
        N, E = self.grid()
        self.dist = shapely.distance(chain.line, shapely.points(E, N))
        water = rp.water_geom(data)
        wet = shapely.contains_xy(water, E, N) if not water.is_empty else np.zeros(E.shape, bool)
        # Each side of the highway has its own natural level (e.g. New Road rises north, Gadhi Tole lies low south).
        from scipy.spatial import cKDTree
        cs = np.arange(0., chain.s[-1], 1.)
        cxy = np.c_[np.interp(cs, chain.s, chain.xyz[:, 0]), np.interp(cs, chain.s, chain.xyz[:, 1])]
        tg = np.gradient(cxy, axis=0)
        tg /= np.maximum(np.linalg.norm(tg, axis=1), 1e-9)[:, None]
        _, i = cKDTree(cxy).query(np.c_[E.ravel(), N.ravel()])
        i = i.reshape(E.shape)
        left = ((E - cxy[i, 0]) * -tg[i, 1] + (N - cxy[i, 1]) * tg[i, 0]) >= 0
        ring = (self.dist >= self.r0) & (self.dist <= self.r1) & ~wet
        sides = []
        for m in (ring & left, ring & ~left):
            num = ndimage.gaussian_filter(np.where(m, self.dem, 0.), sigma)
            den = ndimage.gaussian_filter(m.astype(float), sigma)
            sides.append(np.where(den > 1e-3, num / np.maximum(den, 1e-12), np.nan))
        nl, nr = sides
        nl = np.where(np.isnan(nl), np.where(np.isnan(nr), self.dem, nr), nl)
        nr = np.where(np.isnan(nr), nl, nr)
        self.nmin = np.minimum(nl, nr)
        self.n = np.where(left, nl, nr)
        self.n = np.where(self.dist < 6., self.nmin, self.n)  # under the highway: the lower side
        self.wet = wet

    def grid(self):
        rows, cols = self.dem.shape
        return np.meshgrid(self.north_max - np.arange(rows, dtype=float), self.east_min + np.arange(cols, dtype=float),
                           indexing="ij")

    def sample(self, grid, e, n):
        r = np.clip(self.north_max - np.asarray(n, float), 0, grid.shape[0] - 1.001)
        c = np.clip(np.asarray(e, float) - self.east_min, 0, grid.shape[1] - 1.001)
        ri, ci = np.floor(r).astype(int), np.floor(c).astype(int)
        fr, fc = r - ri, c - ci
        return ((grid[ri, ci] * (1 - fc) + grid[ri, ci + 1] * fc) * (1 - fr)
                + (grid[ri + 1, ci] * (1 - fc) + grid[ri + 1, ci + 1] * fc) * fr)

    def z(self, e, n):
        """Natural ground: min(DEM, N) inside the ring, the DEM outside (smooth fade)."""
        dem = self.sample(self.dem, e, n)
        nat = np.minimum(dem, self.sample(self.n, e, n))
        d = self.sample(self.dist, e, n)
        w = 1 - rp._smoothstep(np.clip((d - self.r0) / self.fade, 0, 1))
        return dem - w * (dem - nat)


class Raised:
    """One raised_highways entry, built on source features (level overrides other than this one applied)."""

    def __init__(self, ov, features):
        self.ov = ov
        self.chain = Chain(ov, features)
        self.nat = Natural(ov, self.chain)
        self.keep = set(ov.get("keep_parts", []))
        self.half = float(ov.get("half_width_m", 3.75))
        self.slope = 1. / float(ov.get("side_slope_h_per_v", 1.5))
        self.shoulder = float(ov.get("shoulder_m", 1.0))
        self.stations = []
        st = ov["stations"]
        zs = {}
        ss = [self.chain.project(x["at"]) for x in st]
        for x, s in zip(st, ss):
            e, n = x["at"]
            if "z_m" in x:
                zs[x["name"]] = float(x["z_m"])
            elif "natural_plus_m" in x:
                zs[x["name"]] = float(self.nat.z(e, n)) + float(x["natural_plus_m"])
            elif x.get("rule") == "source":  # end stations: the smoothed profile the highway continues with
                end = x is st[0] or x is st[-1]
                zs[x["name"]] = float(np.interp(s, self.chain.s, self.chain.z_smooth) if end else self.chain.source_z(s))
            elif x.get("rule") == "overpass":
                zs[x["name"]] = float(self.nat.z(e, n)) + float(x["clearance_m"]) + float(x["deck_m"])
        for x in st:  # relative stations after the absolute ones
            if "of" in x:
                zs[x["name"]] = zs[x["of"]] + float(x.get("dz_m", 0.))
        for i, x in enumerate(st):
            if x.get("rule") == "mean":
                zs[x["name"]] = (zs[st[i - 1]["name"]] + zs[st[i + 1]["name"]]) / 2
        order = np.argsort(ss)
        self.st_s = np.asarray(ss)[order]
        self.st_z = np.asarray([zs[st[i]["name"]] for i in order])
        self.st_names = [st[i]["name"] for i in order]
        self.f = PchipInterpolator(self.st_s, self.st_z)
        # Height above natural ground along the chain (demound/disconnect/fill weight).
        cs = np.arange(0., self.chain.s[-1], 2.)
        cxy = np.c_[np.interp(cs, self.chain.s, self.chain.xyz[:, 0]), np.interp(cs, self.chain.s, self.chain.xyz[:, 1])]
        self.cs, self.cxy = cs, cxy
        self.ch = self.target(cs) - self.nat.z(cxy[:, 0], cxy[:, 1])
        bridge = np.zeros(len(cs), bool)
        for f in features:
            p = f["properties"]
            if _base(p.get("part_id")) in self.keep:
                cl = np.asarray(p["centreline_local_m"], float)
                bridge |= shapely.distance(shapely.points(cxy), shapely.LineString(cl[:, :2])) < 1.
        self.ch[bridge] = 0.  # the bridge kit spans the river: no demound / fill / disconnect there
        self.ch[(cs < self.st_s[0]) | (cs > self.st_s[-1])] = 0.  # only between the first and last station
        self.cbridge = bridge

    def target(self, s):
        s = np.asarray(s, float)
        z = np.interp(s, self.chain.s, self.chain.z_smooth)
        k = (s >= self.st_s[0]) & (s <= self.st_s[-1])
        return np.where(k, self.f(np.clip(s, self.st_s[0], self.st_s[-1])), z)

    def height_at(self, e, n):
        """Highway height above natural ground at the nearest chain sample (0 on the bridge / off the stretch)."""
        p = np.c_[np.asarray(e, float).ravel(), np.asarray(n, float).ravel()]
        from scipy.spatial import cKDTree
        if not hasattr(self, "_tree"):
            self._tree = cKDTree(self.cxy)
        _, i = self._tree.query(p)
        return self.ch[i].reshape(np.shape(e))

    def demound_delta(self, e, n, z):
        """How far to lower a point of DEM/source height z to natural ground (0 away from the raised stretch)."""
        d = shapely.distance(self.chain.line, shapely.points(np.c_[np.ravel(e), np.ravel(n)])).reshape(np.shape(e))
        w = 1 - rp._smoothstep(np.clip((d - self.nat.r0) / self.nat.fade, 0, 1))
        h = self.height_at(e, n)
        w = w * rp._smoothstep(np.clip(h - 1., 0, 1))
        nat = np.minimum(z, self.nat.sample(self.nat.n, e, n))
        return w * np.maximum(z - nat, 0.)


_RAISED = {}


def raised(features=None, overrides=None):
    """Raised objects of the current overrides, built from the SOURCE features (no overrides applied, so the chain
    is the unsplit OSM highway and nothing here depends on apply_level_overrides; cached)."""
    out = []
    ovs = overrides if overrides is not None else rp.load_level_overrides()
    for ov in entries(ovs):
        key = json.dumps(ov, sort_keys=True)
        if key not in _RAISED:
            if features is None:
                features = json.load(open(os.path.join(rp.DATA, "roads.geojson"), encoding="utf-8"))["features"]
            _RAISED[key] = Raised(ov, features)
        out.append(_RAISED[key])
    return out


def natural_z(e, n, overrides=None):
    """Natural ground at (e, n) from the first raised highway (None when there is none)."""
    r = raised(overrides=overrides)
    return float(r[0].nat.z(e, n)) if r else None


def apply(features, ov, overrides):
    """In place: highway z = target profile ('_raised'), neighbourhood roads lowered to natural ground
    ('_demound'), non-access side roads cut back to the fill toe ('_disconnected'). Idempotent via '_raised'."""
    rh = raised(overrides=overrides)
    rh = next(r for r in rh if r.ov["id"] == ov["id"])
    access = {a["part"]: a for a in ov.get("access", [])}
    lines = []
    for f in features:
        p = f["properties"]
        if _base(p.get("part_id")) in ov["parts"] and _base(p["part_id"]) not in rh.keep:
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            s = np.array([rh.chain.project(xy) for xy in cl[:, :2]])
            cl[:, 2] = rh.target(s)
            p["centreline_local_m"] = cl.tolist()
            p["_raised"] = ov["id"]
            if ov.get("highway_max_grade"):
                p["_max_grade"] = float(ov["highway_max_grade"])
            if not p.get("bridge"):
                lines.append(shapely.LineString(cl[:, :2]))
    hw = shapely.union_all(lines)
    out = []
    cut = 0
    for f in features:
        p = f["properties"]
        out.append(f)
        if p.get("_raised") or rp.is_pinned_road(p):
            continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        if len(cl) < 2:
            continue
        d = shapely.distance(hw, shapely.points(cl[:, :2]))
        if d.min() > rh.nat.r1 + rh.nat.fade:
            continue
        dz = rh.demound_delta(cl[:, 0], cl[:, 1], cl[:, 2])
        if np.any(dz > 1e-3):
            cl[:, 2] -= dz
            p["_demound"] = ov["id"]
        if p.get("_overpass_lower") or p.get("_straight_passage"):  # pass under the deck: never disconnected
            p["centreline_local_m"] = cl.tolist()
            continue
        a = access.get(p["part_id"])
        if a is not None:
            if a.get("max_grade"):
                p["_max_grade"] = float(a["max_grade"])
            p["centreline_local_m"] = cl.tolist()
            continue
        h = rh.height_at(cl[:, 0], cl[:, 1])
        reach = rh.half + rh.shoulder + np.maximum(h, 0.) / rh.slope + 1.
        drop = (d < reach) & (h > .5)
        p["centreline_local_m"] = cl.tolist()
        if not drop.any():
            continue
        keep = ~drop
        runs = np.split(np.flatnonzero(keep), np.flatnonzero(np.diff(np.flatnonzero(keep)) > 1) + 1)
        runs = [r for r in runs if len(r) >= 2]
        cut += 1
        out.pop()
        for k, r in enumerate(runs):
            q = json.loads(json.dumps(p)) if k else p
            q["centreline_local_m"] = cl[r].tolist()
            q["part_id"] = p["part_id"] if k == 0 else f"{p['part_id']}~cut{k}"
            q["_disconnected"] = ov["id"]
            q.pop("terrain_z_samples_m", None)
            q["length_m"] = float(rp._arc(cl[r, :2])[-1])
            out.append({**f, "properties": q} if k else f)
    features[:] = out
    print(f"road_profile: raised highway {ov['id']}: stations "
          + ", ".join(f"{n} {z:.2f}" for n, z in zip(rh.st_names, rh.st_z))
          + f"; {cut} side roads cut back to the fill toe", flush=True)
    return True


def demound_terrain(height, north_max, east_min, overrides=None):
    """Lower the DEM mound around each raised highway to natural ground (in place; water untouched)."""
    stats = {}
    for rh in raised(overrides=overrides):
        nat = rh.nat
        rows, cols = height.shape
        r0 = max(int(round(north_max - nat.north_max)), 0)
        c0 = max(int(round(nat.east_min - east_min)), 0)
        r1, c1 = min(r0 + nat.dem.shape[0], rows), min(c0 + nat.dem.shape[1], cols)
        win = height[r0:r1, c0:c1]
        N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                           indexing="ij")
        delta = rh.demound_delta(E, N, win)
        delta[nat.sample(nat.wet.astype(float), E, N) > .5] = 0.
        win -= delta
        stats[rh.ov["id"]] = {"lowered_m2": int((delta > 1e-3).sum()), "max_lowered_m": round(float(delta.max()), 2),
                              "volume_m3": round(float(delta.sum()))}
    return stats


def _seeds(features, rh):
    """0.5 m seeds of the raised ground parts: e, n, z, half, unit normal e, n."""
    out = []
    for f in features:
        p = f["properties"]
        if p.get("_raised") != rh.ov["id"] or p.get("bridge"):
            continue
        cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
        s = rp._arc(cl[:, :2])
        ss = np.unique(np.r_[np.arange(0., s[-1], .5), s[-1]])
        xy = np.c_[np.interp(ss, s, cl[:, 0]), np.interp(ss, s, cl[:, 1])]
        d = np.gradient(xy, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
        half = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 7.5) / 2
        out.append(np.c_[xy, np.interp(ss, s, cl[:, 2]), np.full(len(ss), half), -d[:, 1], d[:, 0]])
    return np.concatenate(out) if out else np.zeros((0, 6))


def wall_flags(features, rh, fp=None):
    """Per seed and side (+1 = left of travel, -1 = right): True where a footprint lies inside the fill slope."""
    seeds = _seeds(features, rh)
    if fp is None:
        fp = rp.footprints()
    flags = np.zeros((len(seeds), 2), bool)
    if not len(seeds):
        return seeds, flags
    h = np.maximum(seeds[:, 2] - rh.nat.z(seeds[:, 0], seeds[:, 1]), 0.)
    reach = seeds[:, 3] + rh.shoulder + h / rh.slope
    for j, side in enumerate((1, -1)):
        a = seeds[:, :2] + side * seeds[:, 4:6] * seeds[:, 3:4]
        b = seeds[:, :2] + side * seeds[:, 4:6] * (reach + rp.FRONT_STRIP_M)[:, None]
        segs = shapely.linestrings(np.stack([a, b], axis=1))
        flags[:, j] = shapely.intersects(segs, fp) & (h > .5)
    # close 1-2 m gaps, drop isolated flags (walls come in runs)
    for j in range(2):
        f = ndimage.binary_closing(flags[:, j], np.ones(9, bool))
        flags[:, j] = ndimage.binary_opening(f, np.ones(5, bool))
    return seeds, flags


def fill_terrain(height, north_max, east_min, features, overrides=None, fp=None):
    """Raise the terrain under each raised highway to its fill side slopes (in place). features: profile applied."""
    if fp is None:
        fp = rp.footprints()
    water = rp.water_geom()
    stats = {}
    for rh in raised(overrides=overrides):
        seeds, flags = wall_flags(features, rh, fp)
        if not len(seeds):
            continue
        h = np.maximum(seeds[:, 2] - rh.nat.z(seeds[:, 0], seeds[:, 1]), 0.)
        reach = seeds[:, 3] + rh.shoulder + h / rh.slope + 1.
        x0, y0 = seeds[:, 0].min() - reach.max(), seeds[:, 1].min() - reach.max()
        x1, y1 = seeds[:, 0].max() + reach.max(), seeds[:, 1].max() + reach.max()
        r0, r1 = max(int(np.floor(north_max - y1)), 0), min(int(np.ceil(north_max - y0)) + 1, height.shape[0])
        c0, c1 = max(int(np.floor(x0 - east_min)), 0), min(int(np.ceil(x1 - east_min)) + 1, height.shape[1])
        rows, cols = r1 - r0, c1 - c0
        raster = np.zeros((rows, cols), np.int64)
        rr = np.rint(north_max - seeds[:, 1]).astype(int) - r0
        cc = np.rint(seeds[:, 0] - east_min).astype(int) - c0
        ok = (rr >= 0) & (rr < rows) & (cc >= 0) & (cc < cols)
        raster[rr[ok], cc[ok]] = np.flatnonzero(ok) + 1
        dist, (ir, ic) = ndimage.distance_transform_edt(raster == 0, return_indices=True)
        near = raster[ir, ic] - 1
        sd = seeds[near]
        N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                           indexing="ij")
        off = (E - sd[:, :, 0]) * sd[:, :, 4] + (N - sd[:, :, 1]) * sd[:, :, 5]
        side = np.where(off >= 0, 0, 1)
        walled = np.where(side == 0, flags[near, 0], flags[near, 1])
        fz = sd[:, :, 2] - np.maximum(dist - sd[:, :, 3] - rh.shoulder, 0.) * rh.slope
        limit = np.where(walled, sd[:, :, 3] + WALL_GAP_M + WALL_THICK_M, np.inf)
        win = height[r0:r1, c0:c1]
        mask = (fz > win) & (dist <= limit) & (dist <= reach.max())
        mask &= ~(rh.height_at(E, N) <= 0.)
        box = shapely.box(x0, y0, x1, y1)
        near_fp = shapely.intersection(fp, box.buffer(2.)).buffer(rp.FRONT_STRIP_M) if not fp.is_empty             else shapely.Polygon()
        for g in (water, near_fp):
            if not g.is_empty and g.intersects(box):
                mask &= ~shapely.contains_xy(g.intersection(box), E, N)
        others = []
        for f in features:
            p = f["properties"]
            if p.get("_raised") or p.get("bridge") or float(p.get("layer") or 0) != 0:
                continue
            cl = np.asarray(p["centreline_local_m"], float).reshape(-1, 3)
            if len(cl) < 2:
                continue
            ls = shapely.LineString(cl[:, :2])
            if ls.intersects(box):
                w = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
                others.append(ls.buffer(w / 2, cap_style="flat"))
        others.append(rp.cut_corridors(features))
        import make_stairs  # flared junction mouths (level_overrides islands[].flare) are paved, not filled
        others.append(make_stairs.flare_polygons(features))
        g = shapely.union_all(others).intersection(box)
        if not g.is_empty:
            mask &= ~shapely.contains_xy(g, E, N)
        raise_by = (fz - win)[mask]
        win[mask] = fz[mask]
        stats[rh.ov["id"]] = {"filled_m2": int(mask.sum()),
                              "max_fill_m": round(float(raise_by.max()) if mask.any() else 0., 2),
                              "wall_m": round(float(flags.sum()) * .5, 1)}
    return stats


def build_fill_walls(mm, features):
    """Vertical concrete retaining walls (with a PARAPET_M parapet) at the raised highway edge where a footprint
    lies inside the fill slope; bottom at natural ground."""
    from make_bridge import Frame, box
    total = 0.
    for rh in raised():
        seeds, flags = wall_flags(features, rh)
        for j, side in enumerate((1, -1)):
            on = flags[:, j]
            for run in np.split(np.flatnonzero(on), np.flatnonzero(np.diff(np.flatnonzero(on)) > 1) + 1):
                if len(run) < 2:
                    continue
                for a, b in zip(run[:-1], run[1:]):
                    pa, pb = seeds[a, :2], seeds[b, :2]
                    if np.linalg.norm(pb - pa) < 1e-6 or np.linalg.norm(pb - pa) > 2.:
                        continue
                    fr = Frame(pa, pb)
                    t0 = side * (seeds[a, 3] + WALL_GAP_M)
                    t1 = t0 + side * WALL_THICK_M
                    zt = max(seeds[a, 2], seeds[b, 2]) + PARAPET_M
                    mid = (pa + pb) / 2 + side * seeds[a, 4:6] * (seeds[a, 3] + WALL_GAP_M + 1.)
                    zb = float(rh.nat.z(mid[0], mid[1])) - .5
                    box(mm, fr, 0., fr.length, min(t0, t1), max(t0, t1), zb, zt, SLOT)
                    total += fr.length
    print(f"raised highway fill walls: {total:.0f} m", flush=True)
    return total
