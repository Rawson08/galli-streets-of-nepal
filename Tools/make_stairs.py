"""Pedestrian concrete stairs up highway embankments (Data/level_overrides.json "stairs", laid out by
road_profile.stairs): a bottom landing, one solid block per tread, a top landing at the highway edge, and a solid
concrete side wall (parapet, wall_height_m above the treads) on each side. road_profile.cut_stairs lowers the terrain
under them. All dimensions are nominal (NOT measured); see each entry's basis. Entries with "max_flight_risers" and
more risers than that are switchbacks (road_profile._dogleg_layout): flights along the slope, 180-degree turn landings.
"""
import json
import os

import numpy as np

from make_bridge import Frame, box

SLOT = "BridgeSide"  # weathered concrete, same as the overpass walls
BASE_M = 0.4         # each block reaches this far below the previous walking level (no gaps over the cut terrain)


def segments(st):
    """[(s0, s1, walking z)] of the landings and treads, bottom to top."""
    lb, t, n = st["landing_bottom"], st["tread"], st["n"]
    out = [(0., lb, st["z_bottom"])] if lb > 0 else []
    out += [(lb + (k - 1) * t, lb + k * t, st["z_bottom"] + k * st["riser"]) for k in range(1, n)]
    out.append((lb + (n - 1) * t, st["length"], st["z_top"]))
    return out


def build_stairs(mm, ter, features=None):
    import road_profile
    if features is None:
        features = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(features)
    count = 0
    for st in road_profile.stairs(features):
        if st.get("pieces"):  # dogleg / switchback (entry max_flight_risers): blocks + walls laid out by road_profile
            fr = Frame(st["origin"], st["origin"] + st["u"])
            for x0, x1, y0, y1, z, _, _ in st["pieces"]:
                box(mm, fr, x0, x1, y0, y1, z - 2 * st["riser"] - road_profile.STAIR_BASE_M, z, SLOT)
            for x0, x1, y0, y1, zb, zt in st["walls"]:
                box(mm, fr, x0, x1, y0, y1, zb, zt, SLOT)
            count += 1
            print(f"stairs {st['id']}: dogleg {st['flights']} flights x {st['flight_risers']} risers x "
                  f"{st['riser']:.3f} m, {st['width']:.1f} m wide, {len(st['pieces'])} blocks, {len(st['walls'])} "
                  f"wall pieces, footprint {st['extent'][0]:.1f} x {st['extent'][1]:.1f} m "
                  f"(clear {st['avoid_clear']:.2f} m)", flush=True)
            continue
        fr = Frame(st["p0"], st["p0"] + st["u"] * st["length"])
        half = st["width"] / 2
        prev = st["z_bottom"]
        for s0, s1, z in segments(st):
            base = min(prev, z) - st["riser"] - BASE_M
            box(mm, fr, s0, s1, -half, half, base, z, SLOT)
            for t0, t1 in ((half, half + st["wall"]), (-half - st["wall"], -half)):
                box(mm, fr, s0, s1, t0, t1, base, z + st["rail_m"], SLOT)
            prev = z
        count += 1
        print(f"stairs {st['id']}: {st['n']} risers x {st['riser']:.3f} m, {st['width']:.1f} m wide, "
              f"{st['length']:.1f} m long", flush=True)
    return count


def _island_layout(ov, by):
    """Side-road geometry for one "islands" entry: centreline from the highway outward, arc s, the s of the highway
    edge, the highway half width. None when the parts are missing."""
    import shapely
    side, hw = by.get(ov["side_part"]), [p for p in by.values() if p["part_id"].split("~")[0] == ov["highway_part"]
                                          and not p.get("bridge")]
    if side is None or not hw:
        return None
    near = shapely.Point(ov["near_local_m"])
    h = min(hw, key=lambda p: shapely.LineString(np.asarray(p["centreline_local_m"])[:, :2]).distance(near))
    hline = shapely.LineString(np.asarray(h["centreline_local_m"])[:, :2])
    cl = np.asarray(side["centreline_local_m"], float)
    if np.linalg.norm(cl[-1, :2] - ov["near_local_m"]) < np.linalg.norm(cl[0, :2] - ov["near_local_m"]):
        cl = cl[::-1]  # from the highway outward
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
    half_hw = float(h.get("kerb_to_kerb_section_width_m") or 7.5) / 2
    d = np.array([hline.distance(shapely.Point(p)) for p in cl[:, :2]])
    s_edge = float(np.interp(half_hw, d, s))
    half_side = float(side.get("kerb_to_kerb_section_width_m") or side.get("carriageway_width_m") or 6.) / 2
    return {"cl": cl, "s": s, "s_edge": s_edge, "half_hw": half_hw, "half_side": half_side, "hline": hline,
            "at": lambda q: np.r_[np.interp(q, s, cl[:, 0]), np.interp(q, s, cl[:, 1])],
            "zs": lambda q: np.interp(q, s, cl[:, 2])}


def _flare_wings(ov, L):
    """Flared mouth (playtest 2026-10-14: the road widens at the highway, curves round the island and slopes down):
    a circular kerb return of radius_m on each side of the side road, from the highway edge to the side-road edge,
    clipped clear of building footprints. -> (Frame along the side road from the highway edge, shapely geometry of
    the paved wings in (s, t) frame coordinates, kerb polylines in frame coordinates)."""
    import shapely
    import road_profile
    fl = ov["flare"]
    R, hs = float(fl.get("radius_m", 12.)), L["half_side"]
    fr = Frame(L["at"](L["s_edge"]), L["at"](L["s_edge"] + R + 2.))
    a = np.linspace(0., np.pi / 2, 25)
    wings, kerbs = [], []
    for sg in (1, -1):
        # arc centre (R, sg * (hs + R)): from (0, sg * (hs + R)) on the highway edge to (R, sg * hs) on the road edge
        arc = np.c_[R - R * np.cos(a), sg * (hs + R - R * np.sin(a))]
        ring = np.r_[[[-1.5, sg * (hs - .3)], [-1.5, sg * (hs + R)]], arc, [[R, sg * (hs - .3)]]]
        wings.append(shapely.Polygon(ring).buffer(0))
        kerbs.append(arc)
    geom = shapely.union_all(wings)
    fp = road_profile.footprints()
    if not fp.is_empty:
        area = shapely.box(-2., -(hs + R + 2.), R + 3., hs + R + 2.)
        corners = [fr.world(x, y, 0.)[:2] for x, y in area.exterior.coords]
        near = shapely.intersection(fp, shapely.Polygon(corners).buffer(1.))
        if not near.is_empty:
            M = np.array([[fr.u[0], fr.u[1]], [fr.v[0], fr.v[1]]])
            near = shapely.transform(near, lambda xy: (xy - fr.p0) @ M.T)
            near = near.buffer(float(fl.get("footprint_clear_m", .3)))
            geom = geom.difference(near)
            kerbs = [k[~shapely.contains_xy(near, k[:, 0], k[:, 1])] for k in kerbs]
    return fr, geom, kerbs


def _flare_footways(ov, L, fr):
    """Footways behind the kerb returns (survey pilot 2026-10-15: separate hard footways/kerbs along the Mainabagar
    mouth): a footway_m band outside each return arc, raised kerb_height_m, clipped clear of footprints. Frame coords."""
    import shapely
    import road_profile
    fl = ov["flare"]
    fw = float(fl.get("footway_m", 0.))
    if fw <= 0:
        return shapely.Polygon()
    R, hs = float(fl.get("radius_m", 12.)), L["half_side"]
    bands = []
    for sg in (1, -1):
        c = shapely.Point(R, sg * (hs + R))
        ring = c.buffer(R, quad_segs=24).difference(c.buffer(R - fw, quad_segs=24))
        quarter = shapely.box(0., min(sg * hs, sg * (hs + R)), R, max(sg * hs, sg * (hs + R)))
        bands.append(ring.intersection(quarter))
    g = shapely.union_all(bands)
    fp = road_profile.footprints()
    if not fp.is_empty and not g.is_empty:
        area = shapely.box(-2., -(hs + R + 2.), R + 3., hs + R + 2.)
        corners = [fr.world(x, y, 0.)[:2] for x, y in area.exterior.coords]
        near = shapely.intersection(fp, shapely.Polygon(corners).buffer(1.))
        if not near.is_empty:
            M = np.array([[fr.u[0], fr.u[1]], [fr.v[0], fr.v[1]]])
            near = shapely.transform(near, lambda xy: (xy - fr.p0) @ M.T).buffer(float(fl.get("footprint_clear_m", .3)))
            g = g.difference(near)
    return g.buffer(0)


def flare_polygons(features):
    """World (e, n) polygons of the flared island mouths (the raised-highway fill keeps clear of them)."""
    import shapely
    import road_profile
    by = {f["properties"]["part_id"]: f["properties"] for f in features}
    out = []
    for ov in road_profile.load_level_overrides().get("islands", []):
        L = _island_layout(ov, by) if ov.get("flare") else None
        if L is None:
            continue
        fr, geom, _ = _flare_wings(ov, L)
        geom = shapely.union_all([geom, _flare_footways(ov, L, fr)])
        out.append(shapely.transform(geom, lambda st: fr.p0 + st[:, :1] * fr.u + st[:, 1:2] * fr.v))
    return shapely.union_all(out) if out else shapely.Polygon()


def _build_flare(mm, ov, L):
    import shapely
    import road_profile
    fr, geom, kerbs = _flare_wings(ov, L)
    lift = road_profile.STAIR_LIFT_M - .02  # just under the side-road ribbon where they overlap

    def z(x):
        return float(L["zs"](L["s_edge"] + max(x, 0.))) + lift

    n = 0
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(geom)):
        c = np.asarray(t.exterior.coords)[:3]
        if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) < 0:
            c = c[::-1]
        w = [fr.world(x, y, z(x)) for x, y in c]
        tile = mm.tiles[mm.tile_of(w[0][0], w[0][1])]
        ids = [tile.vert(p, (0., 0., 1.), (p[0] / 4, p[1] / 4)) for p in w]
        tile.add_tri(*ids, "Road")
        n += 1
    # skirt round the outer boundary (no gap where the ground falls away), then a low concrete kerb on the returns
    for poly in shapely.get_parts(geom):
        ring = np.asarray(poly.exterior.coords)
        if not shapely.LinearRing(ring).is_ccw:
            ring = ring[::-1]
        for (x0, y0), (x1, y1) in zip(ring[:-1], ring[1:]):
            ln = float(np.hypot(x1 - x0, y1 - y0))
            if ln < 1e-3:
                continue
            p0, p1 = fr.world(x0, y0, 0.), fr.world(x1, y1, 0.)
            za, zb = z(x0), z(x1)
            nw = fr.normal((y1 - y0) / ln, -(x1 - x0) / ln, 0.)  # outward = right of travel on a ccw ring
            tile = mm.tiles[mm.tile_of(p0[0], p0[1])]
            tile.quad((p0[0], p0[1], za - 3.), (p1[0], p1[1], zb - 3.), (p1[0], p1[1], zb), (p0[0], p0[1], za), nw,
                      [(0, 0), (ln / 4, 0), (ln / 4, .75), (0, .75)], "BridgeSide")
    kh, kw = float(ov["flare"].get("kerb_height_m", .15)), .2
    for k in kerbs:
        for (x0, y0), (x1, y1) in zip(k[:-1], k[1:]):
            if np.hypot(x1 - x0, y1 - y0) > 2.:  # gap left by a footprint clip
                continue
            p0, p1 = np.array(fr.world(x0, y0, 0.)[:2]), np.array(fr.world(x1, y1, 0.)[:2])
            kf = Frame(p0, p1)
            box(mm, kf, 0., kf.length + .02, -kw / 2, kw / 2, min(z(x0), z(x1)) - .3, max(z(x0), z(x1)) + kh,
                "ConcretePale")
    fwg = _flare_footways(ov, L, fr)
    if not fwg.is_empty:
        lift_f = lift + kh
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(fwg)):
            c = np.asarray(t.exterior.coords)[:3]
            if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) < 0:
                c = c[::-1]
            w = [fr.world(x, y, z(x) + kh) for x, y in c]
            tile = mm.tiles[mm.tile_of(w[0][0], w[0][1])]
            ids = [tile.vert(p, (0., 0., 1.), (p[0] / 4, p[1] / 4)) for p in w]
            tile.add_tri(*ids, "Footpath")
        for poly in shapely.get_parts(fwg):
            ring = np.asarray(poly.exterior.coords)
            if not shapely.LinearRing(ring).is_ccw:
                ring = ring[::-1]
            for (x0, y0), (x1, y1) in zip(ring[:-1], ring[1:]):
                ln = float(np.hypot(x1 - x0, y1 - y0))
                if ln < 1e-3:
                    continue
                p0, p1 = fr.world(x0, y0, 0.), fr.world(x1, y1, 0.)
                za, zb = z(x0) + kh, z(x1) + kh
                nw = fr.normal((y1 - y0) / ln, -(x1 - x0) / ln, 0.)
                tile = mm.tiles[mm.tile_of(p0[0], p0[1])]
                tile.quad((p0[0], p0[1], za - 3.), (p1[0], p1[1], zb - 3.), (p1[0], p1[1], zb), (p0[0], p0[1], za), nw,
                          [(0, 0), (ln / 4, 0), (ln / 4, .75), (0, .75)], "BridgeSide")
        print(f"island {ov['id']}: footways {fwg.area:.0f} m2", flush=True)
    print(f"island {ov['id']}: flared mouth radius {ov['flare'].get('radius_m', 12.)} m, "
          f"{geom.area:.0f} m2 paved, {n} triangles", flush=True)
    return geom.area


def _build_oval(mm, ov, fr, s_c, z, kh):
    """Oval kerbed island (kerb ring, grass top) centred s_c along the frame, long axis across the side road
    (parallel to the highway)."""
    a, b = float(ov.get("width_m", 2.8)) / 2, float(ov.get("length_m", 5.5)) / 2  # half axes along s, along t
    k = 24
    th = np.linspace(0., 2 * np.pi, k + 1)
    pts = [(s_c + a * np.cos(q), b * np.sin(q)) for q in th]
    top = fr.world(s_c, 0., z + kh)
    tile = mm.tiles[mm.tile_of(top[0], top[1])]
    ci = tile.vert(top, (0., 0., 1.), (0., 0.))
    ring = [tile.vert(fr.world(x, y, z + kh), (0., 0., 1.), ((x - s_c) / 2, y / 2)) for x, y in pts[:-1]]
    slot = ov.get("top_slot", "IslandGrass")
    for j in range(k):
        tile.add_tri(ci, ring[j], ring[(j + 1) % k], slot)
    for j in range(k):
        (x0, y0), (x1, y1) = pts[j], pts[j + 1]
        q = (th[j] + th[j + 1]) / 2
        nw = fr.normal(np.cos(q) / a, np.sin(q) / b, 0.)
        ln = float(np.hypot(nw[0], nw[1])) or 1.
        nw = (nw[0] / ln, nw[1] / ln, 0.)
        w0, w1 = fr.world(x0, y0, 0.), fr.world(x1, y1, 0.)
        tile.quad((w0[0], w0[1], z - .3), (w1[0], w1[1], z - .3), (w1[0], w1[1], z + kh), (w0[0], w0[1], z + kh), nw,
                  [(j / 4, 0), ((j + 1) / 4, 0), ((j + 1) / 4, .2), (j / 4, .2)], ov.get("kerb_slot", "KerbYellow"))


def build_islands(mm, ter, features=None):
    """Raised kerbed traffic islands (Data/level_overrides.json "islands"): a kerbed block (or, "shape": "oval", a
    grass-topped oval with its long axis along the highway) in the mouth of the side road, with a flag-coloured
    (crimson/blue banded) post and, with "flare", a widened mouth (_flare_wings). Sizes are ESTIMATES."""
    import road_profile
    if features is None:
        features = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(features)
    by = {f["properties"]["part_id"]: f["properties"] for f in features}
    count = 0
    for ov in road_profile.load_level_overrides().get("islands", []):
        L = _island_layout(ov, by)
        if L is None:
            print(f"island {ov['id']}: parts missing, skipped", flush=True)
            continue
        if ov.get("flare"):
            _build_flare(mm, ov, L)
        s0 = L["s_edge"] + float(ov.get("offset_from_highway_edge_m", 2.5))
        length, width = float(ov.get("length_m", 3.)), float(ov.get("width_m", 1.2))
        kh = float(ov.get("kerb_height_m", .18))
        if ov.get("shape") == "oval":
            fr = Frame(L["at"](s0 - 1.), L["at"](s0 + 1.))
            z = float(L["zs"](s0)) + road_profile.STAIR_LIFT_M
            _build_oval(mm, ov, fr, 1., z, kh)
            cx, cy = L["at"](s0)
            post_s = 1.
        else:
            p0, p1 = L["at"](s0), L["at"](s0 + length)
            fr = Frame(p0, p1)
            z = float(L["zs"](s0 + length / 2)) + road_profile.STAIR_LIFT_M
            box(mm, fr, 0., fr.length, -width / 2, width / 2, z - .3, z + kh, "KerbYellow", top_slot="ConcretePale")
            cx, cy = (p0 + p1) / 2
            post_s = fr.length / 2
        ph, pw = float(ov.get("post_height_m", 2.)), float(ov.get("post_half_width_m", .07))
        bands = int(round(ph / .25))
        for k in range(bands):
            box(mm, fr, post_s - pw, post_s + pw, -pw, pw, z + kh + k * ph / bands,
                z + kh + (k + 1) * ph / bands, "BandRed" if k % 2 == 0 else "BandBlue")
        count += 1
        print(f"island {ov['id']}: centre ({cx:.1f}, {cy:.1f}), {length:.1f} x {width:.1f} m, top {z + kh:.2f} m",
              flush=True)
    return count


def fill_flares(height, north_max, east_min, features, slope_h_per_v=1.5):
    """Raise the terrain (in place, 1 m lattice) under the flared island mouths to just below the paving, with
    slope_h_per_v side slopes down to the existing ground; never lowers, never under footprints or water."""
    import shapely
    import road_profile
    by = {f["properties"]["part_id"]: f["properties"] for f in features}
    fp, water = road_profile.footprints(), road_profile.water_geom()
    out = {}
    for ov in road_profile.load_level_overrides().get("islands", []):
        L = _island_layout(ov, by) if ov.get("flare") else None
        if L is None:
            continue
        fr, geom, _ = _flare_wings(ov, L)
        geom = shapely.union_all([geom, _flare_footways(ov, L, fr)])
        g = shapely.transform(geom, lambda st: fr.p0 + st[:, :1] * fr.u + st[:, 1:2] * fr.v)
        x0, y0, x1, y1 = g.bounds
        pad = 8.
        r0, r1 = max(int(np.floor(north_max - y1 - pad)), 0), min(int(np.ceil(north_max - y0 + pad)) + 1, height.shape[0])
        c0, c1 = max(int(np.floor(x0 - pad - east_min)), 0), min(int(np.ceil(x1 + pad - east_min)) + 1, height.shape[1])
        N, E = np.meshgrid(north_max - np.arange(r0, r1, dtype=float), east_min + np.arange(c0, c1, dtype=float),
                           indexing="ij")
        s = (E - fr.p0[0]) * fr.u[0] + (N - fr.p0[1]) * fr.u[1]
        top = L["zs"](L["s_edge"] + np.clip(s, 0., None)) - .03
        dist = shapely.distance(g, shapely.points(E.ravel(), N.ravel())).reshape(E.shape)
        tz = top - dist / slope_h_per_v
        win = height[r0:r1, c0:c1]
        mask = tz > win
        area = shapely.box(E.min() - 1., N.min() - 1., E.max() + 1., N.max() + 1.)
        near_fp = shapely.intersection(fp, area.buffer(3.)).buffer(road_profile.FRONT_STRIP_M) if not fp.is_empty else fp
        for h in (near_fp, shapely.intersection(water, area) if not water.is_empty else water):
            if not h.is_empty:
                mask &= ~shapely.contains_xy(h, E, N)
        out[ov["id"]] = {"filled_m2": int(mask.sum()), "max_fill_m": round(float((tz - win)[mask].max()), 2)
                         if mask.any() else 0.}
        win[mask] = tz[mask]
    return out


def _as_list(v):
    return v if isinstance(v, list) else [v]


def _sloped_slab(mm, a, b, width, z0, z1, slot, top_slot, thick=.35):
    """Straight sloped slab from plan point a (top z0) to b (top z1), width across; CCW faces with outward normals."""
    fr = Frame(a, b)
    W = fr.world
    L, h = fr.length, width / 2
    def quad(pts, nrm, sl):
        mm.tiles[mm.tile_of(pts[0][0], pts[0][1])].quad(*pts, nrm, [(0, 0), (1, 0), (1, 1), (0, 1)], sl)
    quad([W(0, -h, z0), W(L, -h, z1), W(L, h, z1), W(0, h, z0)], fr.normal(0, 0, 1), top_slot)  # top (t increasing)
    quad([W(0, h, z0 - thick), W(L, h, z1 - thick), W(L, -h, z1 - thick), W(0, -h, z0 - thick)], fr.normal(0, 0, -1),
         slot)  # bottom
    for t, sg in ((h, 1.), (-h, -1.)):
        pts = [W(0, t, z0 - thick), W(L, t, z1 - thick), W(L, t, z1), W(0, t, z0)]
        if sg > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        quad(pts, fr.normal(0, sg, 0), slot)
    for s_, sg, zz in ((0., -1., z0), (L, 1., z1)):  # ends
        pts = [W(s_, -h, zz - thick), W(s_, h, zz - thick), W(s_, h, zz), W(s_, -h, zz)]
        if sg < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        quad(pts, fr.normal(sg, 0, 0), slot)


def _rail_along(mm, a, b, width, z0, z1, h=1.0):
    """Handrails (top rail + posts every 1.5 m) on both sides of a sloped run."""
    fr = Frame(a, b)
    for t in (-width / 2, width / 2):
        k = 0.
        while k <= fr.length:
            z = z0 + (z1 - z0) * k / fr.length
            box(mm, fr, max(0., k - .03), min(fr.length, k + .03), t - .03, t + .03, z, z + h, "MetalGrey")
            k += 1.5
        _sloped_slab(mm, a + fr.v * t, b + fr.v * t, .06, z0 + h, z1 + h, "MetalGrey", "MetalGrey", thick=.06)


def build_footbridges(mm, ter, features=None):
    """Pedestrian footbridges over a road (Data/level_overrides.json "footbridges"): a deck across the carriageways at
    clear_m above the road, green fascia, handrails, piers, and a straight stair flight at each end running along the
    road on the roadside strip. All placement and dimensions are editable ESTIMATES (see each entry's basis)."""
    import road_profile
    count = 0
    for fb in road_profile.load_level_overrides().get("footbridges", []):
        c = np.asarray(fb["centre_local_m"], float)
        across = np.asarray(fb["across_unit"], float)
        across /= np.linalg.norm(across)
        along = np.array([across[1], -across[0]])  # 90 deg clockwise: the road direction
        if float(np.dot(along, fb.get("stairs_toward", along))) < 0:
            along = -along
        z_road = float(fb["road_z_m"])
        z_walk = z_road + float(fb["clear_m"]) + float(fb.get("deck_thick_m", .45))
        w, half = float(fb.get("deck_width_m", 2.4)), float(fb["span_m"]) / 2
        p0, p1 = c - across * half, c + across * half
        fr = Frame(p0, p1)
        zb = z_walk - float(fb.get("deck_thick_m", .45))
        box(mm, fr, 0., fr.length, -w / 2, w / 2, zb, z_walk, "BridgeSide", top_slot="ConcretePale")
        for side in (-1, 1):  # green fascia panels + handrail posts/top rail
            t0 = side * w / 2
            box(mm, fr, 0., fr.length, min(t0, t0 + side * .06), max(t0, t0 + side * .06), zb - .1, z_walk + .6,
                "GateGreen")
            box(mm, fr, 0., fr.length, min(t0, t0 - side * .05), max(t0, t0 - side * .05), z_walk + 1.0, z_walk + 1.06,
                "MetalGrey")
            k = 0.
            while k <= fr.length:
                box(mm, fr, max(0., k - .025), min(fr.length, k + .025), min(t0, t0 - side * .05),
                    max(t0, t0 - side * .05), z_walk, z_walk + 1.0, "MetalGrey")
                k += 1.5
        for off in fb.get("pier_offsets_m", [-half + .5, half - .5]):  # piers (0.45 m square) down to the road
            pc = c + across * float(off)
            pf = Frame(pc - along * .225, pc + along * .225)
            box(mm, pf, 0., pf.length, -.225, .225, z_road - .3, zb, "BridgeSide")
        # ends (fb["ends"]["-1"/"1"]): straight stair flight or Z-shaped accessible ramp, along the road
        z_land = float(fb.get("landing_z_m", z_road + .15))
        rise = z_walk - z_land
        notes = []
        for end, cfg in [(e, c) for e in (-1, 1)
                         for c in _as_list((fb.get("ends") or {}).get(str(e), {"type": "stairs"}))]:
            toward = np.asarray(cfg.get("toward", along), float)
            toward = toward / np.linalg.norm(toward)
            if cfg.get("type") == "zramp":
                rw, legs = float(cfg.get("width_m", 1.5)), int(cfg.get("legs", 3))
                slope = float(cfg.get("slope", .1))
                run = rise / slope / legs  # metres per leg
                out = across * end  # legs step outward from the bridge end, away from the road
                start_pt = c + across * end * (half - rw / 2) + toward * (w / 2)
                z = z_walk
                for k in range(legs):
                    d = toward if k % 2 == 0 else -toward
                    e_pt = start_pt + d * run
                    _sloped_slab(mm, start_pt, e_pt, rw, z, z - rise / legs, "BridgeSide", "ConcretePale")
                    _rail_along(mm, start_pt, e_pt, rw, z, z - rise / legs)
                    z -= rise / legs
                    if k < legs - 1:  # flat landing beyond the leg end, spanning to the next (outward) leg
                        mid = e_pt + d * (rw / 2)
                        _sloped_slab(mm, mid - out * (rw / 2), mid + out * (rw + .1 + rw / 2), rw, z, z,
                                     "BridgeSide", "ConcretePale")
                    start_pt = e_pt + out * (rw + .1)
                notes.append(f"end {end}: Z ramp {legs} legs x {run:.1f} m at 1:{1 / slope:.0f}")
            else:
                n = max(1, int(round(rise / .17)))
                riser, tread, fw = rise / n, .28, float(fb.get("stair_width_m", 1.6))
                top = c + across * end * (half - fw / 2)
                sf = Frame(top + toward * (w / 2), top + toward * (w / 2 + n * tread))
                for k in range(n):  # tread k: top at z_walk - (k+1) * riser, solid to the landing level
                    ztop = z_walk - (k + 1) * riser
                    box(mm, sf, k * tread, (k + 1) * tread, -fw / 2, fw / 2, z_land - .3, ztop, "BridgeSide",
                        top_slot="ConcretePale")
                for sd in (-1, 1):  # flight handrails on the stringers
                    tt = sd * fw / 2
                    for k in range(0, n, 4):
                        zt = z_walk - (k + 1) * riser
                        box(mm, sf, k * tread, k * tread + .05, min(tt, tt - sd * .05), max(tt, tt - sd * .05), zt,
                            zt + 1.0, "MetalGrey")
                notes.append(f"end {end}: stairs {n} x {riser:.3f} m")
        # green sign panel on the span face (fb["sign_face"]: +1 / -1 along) and a small green-roofed top shelter
        if fb.get("sign_face"):
            sg = float(fb["sign_face"])
            sp = Frame(c - across * half * .45, c + across * half * .45)
            t0 = sg * (w / 2 + .08)
            box(mm, sp, 0., sp.length, min(t0, t0 + sg * .05), max(t0, t0 + sg * .05), zb - .9, zb + .35, "GateGreen")
        if fb.get("shelter_end"):
            se = float(fb["shelter_end"])
            sc = c + across * se * (half - 2.5)
            sf2 = Frame(sc - across * 2., sc + across * 2.)
            for ps in (0., sf2.length):
                for pt in (-w / 2 + .1, w / 2 - .1):
                    box(mm, sf2, max(0., ps - .05), min(sf2.length, ps + .05), pt - .05, pt + .05, z_walk, z_walk + 2.4,
                        "MetalGrey")
            box(mm, sf2, -.3, sf2.length + .3, -w / 2 - .4, w / 2 + .4, z_walk + 2.4, z_walk + 2.5, "GateGreen")
        count += 1
        print(f"footbridge {fb['id']}: span {fb['span_m']} m, walk z {z_walk:.2f} m; " + "; ".join(notes), flush=True)
    return count


def footbridge_polygons():
    """World polygons of the footbridge stair flights and piers (clutter keeps clear of them)."""
    import shapely
    import road_profile
    out = []
    for fb in road_profile.load_level_overrides().get("footbridges", []):
        c = np.asarray(fb["centre_local_m"], float)
        across = np.asarray(fb["across_unit"], float)
        across /= np.linalg.norm(across)
        along = np.array([across[1], -across[0]])
        if float(np.dot(along, fb.get("stairs_toward", along))) < 0:
            along = -along
        half, w, fw = float(fb["span_m"]) / 2, float(fb.get("deck_width_m", 2.4)), float(fb.get("stair_width_m", 1.6))
        for end, cfg in [(e, c) for e in (-1, 1)
                         for c in _as_list((fb.get("ends") or {}).get(str(e), {"type": "stairs"}))]:
            toward = np.asarray(cfg.get("toward", along), float)
            toward = toward / np.linalg.norm(toward)
            if cfg.get("type") == "zramp":
                rw, legs = float(cfg.get("width_m", 1.5)), int(cfg.get("legs", 3))
                run = 7. / float(cfg.get("slope", .1)) / legs + rw + 1.  # generous: leg + landing
                wide = legs * (rw + .1)
                top = c + across * end * (half - rw / 2 + wide / 2 - rw / 2)
                a, b = top + toward * (w / 2 - rw - 1.), top + toward * (w / 2 + run)
                out.append(shapely.LineString([a, b]).buffer(wide / 2 + .5, cap_style="flat"))
            else:
                top = c + across * end * (half - fw / 2)
                a, b = top + toward * (w / 2), top + toward * (w / 2 + 12.)
                out.append(shapely.LineString([a, b]).buffer(fw / 2 + .5, cap_style="flat"))
        for off in fb.get("pier_offsets_m", []):
            out.append(shapely.Point(c + across * float(off)).buffer(1.0))
    return shapely.union_all(out) if out else shapely.Polygon()


def highway_edge_sections(cl, s_from, s_to, step=2.0):
    """Shared mitered sections: neighboring slab quads meet at exactly the same corners.

    Keep original centreline bend stations as well as the regular samples. Independent
    per-segment Frames leave wedges/overlaps on curves (r7 QA49). This changes mesh
    joins only; road profiles, footway width/height and neighborhood levels are unchanged.
    """
    cl = np.asarray(cl, float)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
    lo, hi = max(0., min(s_from, s_to)), min(float(s[-1]), max(s_from, s_to))
    if hi <= lo:
        return np.empty(0), np.empty((0, 2)), np.empty((0, 2)), np.empty(0)
    bends = np.unique(np.r_[lo, s[(s > lo) & (s < hi)], hi])
    regular = np.arange(lo, hi, step)
    # Original stations often nearly coincide with regular samples. Keep the
    # original bend, rather than introducing a zero-length or millimetre slab.
    nearest = np.searchsorted(bends, regular).clip(1, len(bends) - 1)
    distance = np.minimum(abs(regular - bends[nearest]), abs(regular - bends[nearest - 1]))
    ss = np.unique(np.r_[bends, regular[distance > min(.25, step / 4.)]])
    xy = np.c_[np.interp(ss, s, cl[:, 0]), np.interp(ss, s, cl[:, 1])]
    keep = [0]
    for k in range(1, len(xy) - 1):
        if np.linalg.norm(xy[k] - xy[keep[-1]]) >= .25:
            keep.append(k)
    # Preserve the exact end section, removing a nearby intermediate sample.
    if len(keep) > 1 and np.linalg.norm(xy[-1] - xy[keep[-1]]) < .25:
        keep.pop()
    keep.append(len(xy) - 1)
    ss, xy = ss[keep], xy[keep]
    d = np.diff(xy, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    normals = np.c_[-d[:, 1], d[:, 0]]
    left = np.vstack([normals[0], normals[:-1] + normals[1:], normals[-1]])
    left /= np.maximum(np.linalg.norm(left, axis=1), 1e-9)[:, None]
    reference = np.vstack([normals, normals[-1]])
    left /= np.maximum(np.sum(left * reference, axis=1), .25)[:, None]
    return ss, xy, left, np.interp(ss, s, cl[:, 2]) + .06


def build_highway_edges(mm, ter, features=None):
    """Side-specific highway edge treatments (Data/level_overrides.json "highway_edges"): on one side a raised footway
    (kerb + slab) with a long grille strip at its road edge, on the other a pipe railing at the edge. Placed along a
    road part between arc stations; z = profile centreline + roads_v2 surface lift. Dimensions are ESTIMATES."""
    import shapely
    import road_profile
    if features is None:
        features = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(features)
    by = {f["properties"]["part_id"]: f["properties"] for f in features}
    count = 0
    for ov in road_profile.load_level_overrides().get("highway_edges", []):
        p = by.get(ov["part"])
        if p is None:
            print(f"highway edge {ov['id']}: part missing, skipped", flush=True)
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
        half = float(p.get("kerb_to_kerb_section_width_m") or 7.5) / 2
        s0, s1 = sorted((float(ov["s_from"]), float(ov["s_to"])))
        s0, s1 = max(0., s0), min(float(s[-1]), s1)  # clamp to the part
        joined = ov['id'] == 'tinau_east_approach_sidewalks'
        if joined:
            ss, edge_xy, edge_left, edge_z = highway_edge_sections(cl, s0, s1)
        else:
            # Keep the released west approach geometry outside this E2 repair.
            ss = np.unique(np.r_[np.arange(s0, s1, 2.), s1])
            edge_xy = np.c_[np.interp(ss, s, cl[:, 0]), np.interp(ss, s, cl[:, 1])]
            edge_z = np.interp(ss, s, cl[:, 2]) + .06
        for i, (a, b) in enumerate(zip(ss[:-1], ss[1:])):
            fr = Frame(edge_xy[i], edge_xy[i + 1])
            za, zb = edge_z[i:i + 2]

            def edge_point(k, offset, height):
                if not joined:
                    return fr.world(0. if k == i else fr.length, offset, height)
                e, n = edge_xy[k] + edge_left[k] * offset
                return (float(e), float(n), float(height))
            z = min(za, zb)
            W = fr.world

            def q(t0, t1, dz, slot):  # top strip between offsets t0 < t1, sloped with the road (CCW from above)
                pts = [edge_point(i, t0, za + dz), edge_point(i + 1, t0, zb + dz),
                       edge_point(i + 1, t1, zb + dz), edge_point(i, t1, za + dz)]
                uv = [(p[0] / 4., p[1] / 4.) for p in pts]
                mm.tiles[mm.tile_of(pts[0][0], pts[0][1])].quad(*pts, (0., 0., 1.), uv, slot)

            def face(tt, sgn, top_dz):  # vertical face at offset tt, outward normal sgn * v, down 1.5 m into the fill
                pts = [edge_point(i, tt, za - 1.5), edge_point(i + 1, tt, zb - 1.5),
                       edge_point(i + 1, tt, zb + top_dz), edge_point(i, tt, za + top_dz)]
                uv = [(a / 4., (za - 1.5) / 4.), (b / 4., (zb - 1.5) / 4.),
                      (b / 4., (zb + top_dz) / 4.), (a / 4., (za + top_dz) / 4.)]
                if sgn > 0:  # seen from +v (left of the frame), +u runs to the viewer's left: reverse for CCW
                    pts = [pts[1], pts[0], pts[3], pts[2]]
                    uv = [uv[1], uv[0], uv[3], uv[2]]
                mm.tiles[mm.tile_of(pts[0][0], pts[0][1])].quad(*pts, fr.normal(0., sgn, 0.), uv, "BridgeSide")

            for key, sgn in (("right", -1.), ("left", 1.)):
                cfg = ov.get(key)
                if not cfg:
                    continue
                fw = float(cfg.get("footway_m", 0.))
                kh, gw = float(cfg.get("kerb_h", .18)), float(cfg.get("grille_w", 0.))
                t_in = sgn * half
                if fw > 0:  # raised footway: optional grille strip at the kerb, slab beyond, kerb + outer faces
                    t_out = sgn * (half + fw)
                    t_g = t_in + sgn * gw
                    if gw > 0:
                        q(min(t_in, t_g), max(t_in, t_g), kh + .005, "MetalDark")
                    q(min(t_g, t_out), max(t_g, t_out), kh, "ConcretePale")
                    face(t_in, -sgn, kh)   # kerb face looks back toward the road
                    face(t_out, sgn, kh)   # outer face looks away from the road
                else:
                    t_out, kh = t_in, 0.
                if cfg.get("rail_h"):  # pipe railing at the outer edge (inset from it)
                    rh, inset = float(cfg["rail_h"]), float(cfg.get("inset_m", .3))
                    t = t_out - sgn * inset if fw > 0 else t_in + sgn * inset
                    zz = z + kh
                    box(mm, fr, 0., fr.length, t - .03, t + .03, zz + rh - .05, zz + rh, "MetalGrey")
                    box(mm, fr, 0., fr.length, t - .03, t + .03, zz + rh * .5 - .03, zz + rh * .5 + .03, "MetalGrey")
                    box(mm, fr, 0., .06, t - .03, t + .03, zz - .3, zz + rh, "MetalGrey")
        count += 1
        print(f"highway edge {ov['id']}: {s1 - s0:.0f} m on part {ov['part']}", flush=True)
    return count
