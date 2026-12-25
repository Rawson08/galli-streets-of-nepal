"""Disjoint terrain-draped road/footpath polygons for make_meshes.

Call build_roads_v2(ter) in place of build_roads(ter). No files are written.
Returns diagnostics and the ground surface polygons for independent validation.
Bridges and nonzero layers are delegated to the original build_roads function.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import time
import types
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from shapely.geometry import LineString, Point, box

GRID_M = 2.0
SURFACE_LIFT_M = 0.06
TERRAIN_ERROR_M = 0.058  # Preserve >=2mm terrain clearance with the specified 6cm lift.
MAJOR = {"trunk", "trunk_link", "secondary", "tertiary"}


def _host(ter=None):
    # Also works when make_meshes is executed as __main__, without a second tiles dict.
    names = ["__main__", type(ter).__module__ if ter is not None else "make_meshes", "make_meshes"]
    if __package__:
        names.append(__package__ + ".make_meshes")
    for name in names:
        module = sys.modules.get(name)
        if module is not None and all(hasattr(module, a) for a in
                                      ("Terrain", "tiles", "build_roads", "SLOTS")):
            return module
    spec = importlib.util.spec_from_file_location("make_meshes", Path(__file__).with_name("make_meshes.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _road_profile():
    if "road_profile" not in sys.modules:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    import road_profile
    return road_profile


def _polygons(geom):
    if geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        yield geom
    elif hasattr(geom, "geoms"):
        for part in geom.geoms:
            yield from _polygons(part)


def _node_interfaces(polygons):
    """Give both sides of every material boundary identical <=2m vertices."""
    nonempty = [geom.boundary for geom in polygons.values() if not geom.is_empty]
    if not nonempty:
        return polygons
    linework = shapely.segmentize(shapely.union_all(nonempty), GRID_M)
    faces = shapely.get_parts(shapely.polygonize(shapely.get_parts(linework)))
    points = shapely.get_coordinates(shapely.point_on_surface(faces))
    return {slot: shapely.union_all(faces[shapely.contains_xy(geom, points[:, 0], points[:, 1])])
            for slot, geom in polygons.items()}


def _grid_ring(ring, ter=None):
    """Same lattice intersections as the top mesh, for watertight wall tops."""
    source = shapely.get_coordinates(shapely.segmentize(ring, GRID_M))
    points = []
    for a, b in zip(source[:-1], source[1:]):
        delta = b - a
        cuts = [0.]
        for axis in range(2):
            if abs(delta[axis]) < 1e-12:
                continue
            lo, hi = sorted((a[axis], b[axis]))
            gridlines = np.arange(math.floor(lo / GRID_M) + 1, math.ceil(hi / GRID_M)) * GRID_M
            cuts.extend(((gridlines - a[axis]) / delta[axis]).tolist())
        points.extend(a + u * delta for u in sorted(set(cuts)) if 0 <= u < 1)
    points.append(source[-1])
    points = np.round(points, 9)
    if ter is None:
        return points
    mid = (points[:-1] + points[1:]) / 2
    origins = np.floor(mid / GRID_M) * GRID_M
    steps = _terrain_steps(ter, origins[:, 0], origins[:, 1])
    for axis in range(2):
        on_edge = np.abs(mid[:, axis] / GRID_M - np.round(mid[:, axis] / GRID_M)) < 1e-8
        other = origins.copy()
        other[:, axis] -= GRID_M
        other_step = _terrain_steps(ter, other[:, 0], other[:, 1])
        steps[on_edge] = np.minimum(steps[on_edge], other_step[on_edge])
    refined = []
    for a, b, step in zip(points[:-1], points[1:], steps):
        cuts = [0.]
        for axis in range(2):
            delta = b[axis] - a[axis]
            if abs(delta) < 1e-12:
                continue
            lo, hi = sorted((a[axis], b[axis]))
            values = np.arange(math.floor(lo / step) + 1, math.ceil(hi / step)) * step
            cuts.extend(((values - a[axis]) / delta).tolist())
        refined.extend(a + u * (b - a) for u in sorted(set(cuts)) if 0 <= u < 1)
    refined.append(points[-1])
    return np.round(refined, 9)


def _clean_line(p, ter):
    cl = np.asarray(p["centreline_local_m"], dtype=np.float64)
    if len(cl) < 2:
        return None
    cl = cl[np.r_[True, np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1) > 0.05]]
    cl = cl[[ter.inside(e, n) for e, n in cl[:, :2]]]
    return cl if len(cl) >= 2 else None


class CentrelineField:
    """Exact nearest *segment* z, interpolated along that segment (not nearest sample).

    Equal-distance ties use the highest source z, independent of input ordering.
    The same field is shared by all ground materials, so junction edges agree.
    """
    def __init__(self, lines):
        self.a = np.concatenate([cl[:-1] for cl in lines])
        self.b = np.concatenate([cl[1:] for cl in lines])
        self.delta = self.b[:, :2] - self.a[:, :2]
        self.length2 = np.sum(self.delta ** 2, axis=1)
        self.tree = shapely.STRtree(shapely.linestrings(np.stack((self.a[:, :2], self.b[:, :2]), axis=1)))

    def z(self, xy):
        xy = np.asarray(xy)
        qi, si = self.tree.query_nearest(shapely.points(xy), all_matches=True)
        u = np.clip(np.sum((xy[qi] - self.a[si, :2]) * self.delta[si], axis=1)
                    / self.length2[si], 0, 1)
        result = np.full(len(xy), -np.inf)
        np.maximum.at(result, qi, self.a[si, 2] + u * (self.b[si, 2] - self.a[si, 2]))
        return result


class FootpathField:
    def __init__(self, polygons, heights):
        self.tree = shapely.STRtree(polygons)
        self.heights = np.asarray(heights)

    def height(self, xy):
        # Include both sources at a shared boundary, despite overlay roundoff.
        points = shapely.points(xy)
        qi, pi = self.tree.query(points, predicate="dwithin", distance=1e-7)
        h = np.zeros(len(xy))
        np.maximum.at(h, qi, self.heights[pi])
        missing = h == 0
        if np.any(missing):
            h[missing] = self.heights[self.tree.nearest(points[missing])]
        return h


def _terrain_steps(ter, x, y):
    """Conservative interpolation error bound for the 1m bilinear terrain.

    A 2m cell spans four terrain patches. Bound the deviation from its coarse
    bilinear fit plus triangle interpolation error. Refined cells lie within
    individual 1m patches, where error <= |mixed difference| * step² / 4.
    Keep this below 5.8cm, preserving clearance with the specified 6cm lift.
    """
    xx = x[:, None] + np.repeat(np.arange(3), 3)
    yy = y[:, None] + np.tile(np.arange(3), 3)
    h = ter.z(xx.ravel(), yy.ravel()).reshape(-1, 3, 3)
    second_x = np.abs(h[:, 0] + h[:, 2] - 2 * h[:, 1]).max(axis=1)
    second_y = np.abs(h[:, :, 0] + h[:, :, 2] - 2 * h[:, :, 1]).max(axis=1)
    mixed_big = np.abs(h[:, 0, 0] - h[:, 0, 2] - h[:, 2, 0] + h[:, 2, 2])
    mixed_unit = np.abs(h[:, :-1, :-1] - h[:, :-1, 1:]
                        - h[:, 1:, :-1] + h[:, 1:, 1:]).max(axis=(1, 2))
    step = np.full(len(x), 2.)
    refine = second_x + second_y + mixed_big / 4 > TERRAIN_ERROR_M
    step[refine] = 1.
    while np.any(refine & (mixed_unit * step ** 2 / 4 > TERRAIN_ERROR_M)):
        finer = refine & (mixed_unit * step ** 2 / 4 > TERRAIN_ERROR_M)
        step[finer] /= 2
    return step


def _edge_nodes(geom, x, y, spacing):
    """Insert fine neighbour's edge vertices without refining the whole cell."""
    def ring_nodes(ring):
        coords = np.asarray(ring.coords)
        result = []
        for a, b in zip(coords[:-1], coords[1:]):
            cuts = [0.]
            for fixed_axis, fixed_value, along_axis, step in (
                    (0, x, 1, spacing[0]), (0, x + 2, 1, spacing[1]),
                    (1, y, 0, spacing[2]), (1, y + 2, 0, spacing[3])):
                if abs(a[fixed_axis] - fixed_value) > 1e-8 or abs(b[fixed_axis] - fixed_value) > 1e-8:
                    continue
                delta = b[along_axis] - a[along_axis]
                if abs(delta) < 1e-12:
                    continue
                lo, hi = sorted((a[along_axis], b[along_axis]))
                values = np.arange(math.floor(lo / step) + 1, math.ceil(hi / step)) * step
                cuts.extend(((values - a[along_axis]) / delta).tolist())
            result.extend(a + u * (b - a) for u in sorted(set(cuts)) if 0 <= u < 1)
        result.append(coords[-1])
        return result
    parts = [shapely.Polygon(ring_nodes(p.exterior), [ring_nodes(r) for r in p.interiors])
             for p in _polygons(geom)]
    return parts[0] if len(parts) == 1 else shapely.MultiPolygon(parts)


def _patches(poly):
    """Clip bounded patches while preserving vertices on rectangle borders."""
    minx, miny, maxx, maxy = poly.bounds
    chunk = 32.0
    pad = 1e-6  # Keep source vertices on clip borders; fast clipping can discard them.
    for y0 in np.arange(math.floor(miny / chunk) * chunk, maxy, chunk):
        strip = shapely.clip_by_rect(poly, minx - 1, y0 - pad, maxx + 1, y0 + chunk + pad)
        if not strip.is_valid:
            strip = poly.intersection(box(minx - 1, y0, maxx + 1, y0 + chunk))
        else:
            strip = strip.intersection(box(minx - 1, y0, maxx + 1, y0 + chunk))
        if strip.is_empty:
            continue
        sx0, _, sx1, _ = strip.bounds
        for x0 in np.arange(math.floor(sx0 / chunk) * chunk, sx1, chunk):
            patch = shapely.clip_by_rect(strip, x0 - pad, y0 - pad,
                                         x0 + chunk + pad, y0 + chunk + pad)
            if not patch.is_valid:
                patch = strip.intersection(box(x0, y0, x0 + chunk, y0 + chunk))
            else:
                patch = patch.intersection(box(x0, y0, x0 + chunk, y0 + chunk))
            if patch.is_empty or patch.area < 1e-12:
                continue
            yield patch


def _patch_triangles(patch, grid, ter):
    a, b, c, d = patch.bounds
    xs = np.arange(math.floor(a / grid) * grid, c, grid)
    ys = np.arange(math.floor(b / grid) * grid, d, grid)
    x, y = np.meshgrid(xs, ys)
    cells = shapely.box(x.ravel(), y.ravel(), x.ravel() + grid, y.ravel() + grid)
    clipped = shapely.intersection(patch, cells)
    keep = shapely.area(clipped) > 1e-12
    clipped = clipped[keep]
    if ter is not None and len(clipped):
        cx, cy = x.ravel()[keep], y.ravel()[keep]
        all_steps = _terrain_steps(ter, np.concatenate((cx, cx - 2, cx + 2, cx, cx)),
                                   np.concatenate((cy, cy, cy, cy - 2, cy + 2)))
        all_steps = all_steps.reshape(5, -1)
        steps, neighbours = all_steps[0], all_steps[1:].T
        more_nodes = np.any(neighbours < steps[:, None], axis=1)
        for i in np.flatnonzero(more_nodes):
            clipped[i] = _edge_nodes(clipped[i], cx[i], cy[i], np.minimum(steps[i], neighbours[i]))
        refined = []
        for i in np.flatnonzero(steps < grid):
            sx, sy = np.meshgrid(np.arange(cx[i], cx[i] + grid, steps[i]),
                                 np.arange(cy[i], cy[i] + grid, steps[i]))
            subcells = shapely.box(sx.ravel(), sy.ravel(), sx.ravel() + steps[i], sy.ravel() + steps[i])
            subparts = shapely.intersection(clipped[i], subcells)
            refined.extend(subparts[shapely.area(subparts) > 1e-12])
        if refined:
            clipped = np.concatenate((clipped[steps == grid], np.asarray(refined, dtype=object)))
    tt = shapely.get_parts(shapely.constrained_delaunay_triangles(clipped))
    xy = shapely.get_coordinates(tt).reshape(-1, 4, 2)[:, :3]
    if len(xy):
        xy = np.round(xy, 9)
        cross = ((xy[:, 1, 0] - xy[:, 0, 0]) * (xy[:, 2, 1] - xy[:, 0, 1])
                 - (xy[:, 1, 1] - xy[:, 0, 1]) * (xy[:, 2, 0] - xy[:, 0, 0]))
        xy[cross < 0] = xy[cross < 0, ::-1]
        xy = xy[np.abs(cross) > 1e-12]
    return xy


def _triangulate(poly, grid=GRID_M, ter=None, executor=None):
    """Grid-cell CDT with holes, boundary constraints and interior grid points.

    Geometry workers only read terrain and their private patches. Tile emission
    stays on the caller thread; ordered, bounded futures make output deterministic.
    """
    patches = _patches(shapely.segmentize(poly, grid))
    if executor is None:
        for patch in patches:
            xy = _patch_triangles(patch, grid, ter)
            if len(xy):
                yield xy
        return
    pending = deque()
    for patch in patches:
        pending.append(executor.submit(_patch_triangles, patch, grid, ter))
        if len(pending) >= 8:
            xy = pending.popleft().result()
            if len(xy):
                yield xy
    while pending:
        xy = pending.popleft().result()
        if len(xy):
            yield xy


ROAD_LEVEL_SLOTS = {"RoadPavers": "Footpath", "RoadConcrete": "BridgeSide"}
SURFACE_OVERRIDES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "surface_overrides.json")


def _apply_surface_overrides(polygons):
    """Survey-observed surface patches (Data/surface_overrides.json): move existing carriageway area inside each circle
    (east/north/radius_m) or polygon (polygon_local_m) to another slot. No new geometry, so z field and kerbs are unchanged."""
    if not os.path.exists(SURFACE_OVERRIDES):
        return
    for a in json.load(open(SURFACE_OVERRIDES, encoding="utf-8")).get("areas", []):
        area = (shapely.Polygon(a["polygon_local_m"]) if a.get("polygon_local_m")
                else Point(a["east"], a["north"]).buffer(float(a["radius_m"])))
        polygons.setdefault(a["slot"], shapely.GeometryCollection())  # e.g. "RoadPavers" (pavers at road level)
        moved = []
        for slot in ("Road", "RoadMinor", "Track"):
            if slot != a["slot"] and not polygons[slot].is_empty:
                moved.append(polygons[slot].intersection(area))
                polygons[slot] = polygons[slot].difference(area)
        polygons[a["slot"]] = shapely.union_all([polygons[a["slot"]]] + moved)
        print(f"roads_v2: surface override -> {a['slot']} {sum(m.area for m in moved):.0f} m2 ({a.get('src', '')[:40]})", flush=True)


def _batches(generator, size=20000):
    chunks, count = [], 0
    for tris in generator:
        chunks.append(tris)
        count += len(tris)
        if count >= size:
            yield np.concatenate(chunks)
            chunks, count = [], 0
    if chunks:
        yield np.concatenate(chunks)


def _emit_top(host, ter, field, geom, slot, fp_field=None, executor=None):
    count = 0
    caches = {}  # Reuse tile vertices, including material-interface vertices.
    for poly in _polygons(geom):
        for tris in _batches(_triangulate(poly, ter=ter, executor=executor)):
            xy, inverse = np.unique(tris.reshape(-1, 2), axis=0, return_inverse=True)
            z = np.maximum(ter.z(xy[:, 0], xy[:, 1]), field.z(xy)) + SURFACE_LIFT_M
            if fp_field is not None:
                z += fp_field.height(xy)
            xyz = np.column_stack((xy, z))
            centres = tris.mean(axis=1)
            inv = inverse.reshape(-1, 3)
            low_key = host.tile_of(*centres.min(axis=0))
            high_key = host.tile_of(*centres.max(axis=0))
            if low_key == high_key:
                groups = [(low_key, np.arange(len(tris)))]
            else:
                keys = np.floor(centres / host.TILE_M).astype(np.int64)
                unique_keys, which = np.unique(keys, axis=0, return_inverse=True)
                groups = [(tuple(key), np.flatnonzero(which == i)) for i, key in enumerate(unique_keys)]
            for key, triangle_indices in groups:
                tile = host.tiles[key]
                cache = caches.setdefault(key, {})
                vertex_map = np.empty(len(xyz), dtype=np.int64)
                for i in np.unique(inv[triangle_indices]):
                    p = tuple(map(float, xyz[i]))
                    xy_key = p[:2]
                    v = cache.get(xy_key)
                    if v is None:
                        v = tile.vert(p, (0, 0, 1), (p[0] / 4, p[1] / 4))
                        cache[xy_key] = v
                    vertex_map[i] = v
                for a, b, c in vertex_map[inv[triangle_indices]].tolist():
                    tile.add_tri(a, b, c, slot)
            count += len(tris)
    return count


def _emit_walls(host, ter, field, footpaths, carriageways, fp_field):
    kerb_segments = outer_segments = 0
    boundary = shapely.get_parts(carriageways.boundary)
    bc, bi = shapely.get_coordinates(boundary, return_index=True)
    valid = bi[:-1] == bi[1:]
    segments = shapely.linestrings(np.stack((bc[:-1][valid], bc[1:][valid]), axis=1))
    edge_tree = shapely.STRtree(segments)
    # Exterior rings CCW / hole rings CW: polygon lies on the left; wall faces right.
    for poly in _polygons(shapely.orient_polygons(footpaths)):
        for ring in (poly.exterior, *poly.interiors):
            xy = _grid_ring(ring, ter)
            base = np.maximum(ter.z(xy[:, 0], xy[:, 1]), field.z(xy)) + SURFACE_LIFT_M
            top = base + fp_field.height(xy)
            mid = (xy[:-1] + xy[1:]) / 2
            # Difference-created junction mouth edges are included, not just original offsets.
            midpoint_geom = shapely.points(mid)
            nearest = edge_tree.nearest(midpoint_geom)
            kerb = shapely.distance(midpoint_geom, segments[nearest]) < 1e-7
            ground = ter.z(xy[:, 0], xy[:, 1])
            for i, is_kerb in enumerate(kerb):
                lower = base[i:i + 2] if is_kerb else ground[i:i + 2]
                if not np.any(top[i:i + 2] > lower + 1e-8):
                    continue
                pair = xy[i:i + 2]
                length = np.linalg.norm(pair[1] - pair[0])
                if length < 1e-8:
                    continue
                host.side_wall(pair, top[i:i + 2], lower, np.array([0., length]), "Footpath", False)
                kerb_segments += int(is_kerb)
                outer_segments += int(not is_kerb)
    return kerb_segments, outer_segments


def _legacy(host, ter, features):
    if not features:
        return 0
    # A private globals view calls the real implementation, without monkeypatching
    # json.load, host globals, or the input file. Its helpers share host.tiles.
    globals_copy = dict(host.build_roads.__globals__)
    globals_copy["json"] = types.SimpleNamespace(load=lambda stream: {"features": features})
    fn = types.FunctionType(host.build_roads.__code__, globals_copy, "build_roads_legacy")
    starts = {key: len(tile.tri) for key, tile in host.tiles.items()}
    fn(ter)
    # The retained ribbon can invert a top triangle at a tight bend. Keep its
    # geometry/deck code path and repair only the winding to meet Tile convention.
    top_slots = {host.SLOT[s] for s in ("Road", "RoadMinor", "Track", "Footpath", "BridgeDeck")}
    fixes = 0
    for key, tile in host.tiles.items():
        for i in range(starts.get(key, 0), len(tile.tri)):
            a, b, c = tile.tri[i]
            if tile.mat[i] not in top_slots or tile.nrm[a][2] < .99:
                continue
            p, q, r = tile.pos[a], tile.pos[b], tile.pos[c]
            cross = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            if cross < 0:
                tile.tri[i] = (a, c, b)
                fixes += 1
            elif cross == 0:
                raise ValueError("Degenerate legacy road/footpath top triangle")
    return fixes


def build_roads_v2(ter):
    host = _host(ter)
    began = time.perf_counter()
    with open(Path(host.DATA) / "roads.geojson", encoding="utf-8") as stream:
        features = json.load(stream)["features"]
    smoothed = _road_profile().apply_profile(features)  # same z make_terrain carved; decks untouched
    groups = {s: [] for s in ("Road", "RoadMinor", "Track")}
    lines, foot_sources, heights, legacy = [], [], [], []
    b = ter.m["local_bounds_m"]
    extent = box(b["east"][0], b["north"][0], b["east"][1], b["north"][1])
    for ft in features:
        p = ft["properties"]
        if p.get("bridge") or float(p.get("layer") or 0) != 0:
            legacy.append(ft)
            continue
        cl = _clean_line(p, ter)
        if cl is None:
            continue
        lines.append(cl)
        cls = p["class"]
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
        unpaved = cls in host.UNPAVED and (p.get("surface") or "") not in host.PAVED_SURFACES
        slot = "Track" if unpaved else "Road" if cls in MAJOR else "RoadMinor"
        line = LineString(cl[:, :2])
        road = line.buffer(width / 2, cap_style="flat", join_style="round")
        if p.get("_passage_polygon_local_m"):  # road_profile straight passage: constant width between its walls
            road = road.union(shapely.Polygon(p["_passage_polygon_local_m"]))
        groups[slot].append(road.intersection(extent))
        fw = p.get("footpath_widths_m") or [0, 0]
        fh = p.get("footpath_heights_m") or [0.15, 0.15]
        for side in range(2):
            w = float(fw[side] or 0) if side < len(fw) else 0.
            if w <= 0:
                continue
            sign = 1 if side == 0 else -1
            outer = line.buffer(sign * (width / 2 + w), single_sided=True, join_style="round")
            inner = line.buffer(sign * width / 2, single_sided=True, join_style="round")
            foot_sources.append(outer.difference(inner).intersection(extent))
            heights.append(float(fh[side] or .15) if side < len(fh) else .15)
    polygons = {}
    occupied = shapely.GeometryCollection()
    for slot, sources in groups.items():
        polygons[slot] = shapely.union_all(sources).difference(occupied)
        occupied = shapely.union_all([occupied, polygons[slot]])
    polygons["Footpath"] = shapely.union_all(foot_sources).difference(occupied)
    _apply_surface_overrides(polygons)
    polygons = _node_interfaces(polygons)
    field = CentrelineField(lines) if lines else None
    fp_field = FootpathField(foot_sources, heights) if foot_sources else None
    overlay_seconds = time.perf_counter() - began
    print(f"roads_v2: overlay {overlay_seconds:.2f}s", flush=True)
    top_counts = {}
    with ThreadPoolExecutor(max_workers=4, thread_name_prefix="roads_v2") as executor:
        for slot, geom in polygons.items():
            # Road-level material variants from surface overrides (no kerb, carriageway z): "RoadPavers" = pavers
            # (Footpath material), "RoadConcrete" = weathered grey concrete (BridgeSide material).
            top_counts[slot] = (_emit_top(host, ter, field, geom, ROAD_LEVEL_SLOTS.get(slot, slot),
                                        fp_field if slot == "Footpath" else None, executor)
                                if not geom.is_empty else 0)
            print(f"roads_v2: {slot} {top_counts[slot]:,} triangles; "
                  f"elapsed {time.perf_counter() - began:.2f}s", flush=True)
    walls = (_emit_walls(host, ter, field, polygons["Footpath"], occupied, fp_field)
             if fp_field else (0, 0))
    before = sum(len(t.tri) for t in host.tiles.values())
    ground_tile_triangles = {key: len(t.tri) for key, t in host.tiles.items()}
    legacy_winding_fixes = _legacy(host, ter, legacy)
    legacy_count = sum(len(t.tri) for t in host.tiles.values()) - before
    result = dict(polygons=polygons, carriageways=occupied, centrelines=lines, field=field,
                  ground_parts=len(lines), legacy_parts=len(legacy), top_triangles=top_counts,
                  kerb_segments=walls[0], outer_drop_segments=walls[1],
                  legacy_triangles=legacy_count, overlay_seconds=overlay_seconds,
                  legacy_winding_fixes=legacy_winding_fixes,
                  ground_tile_triangles=ground_tile_triangles, smoothed_parts=smoothed,
                  seconds=time.perf_counter() - began)
    print(f"roads_v2: {len(lines)} ground, {len(legacy)} legacy parts; "
          f"{sum(top_counts.values()):,} top triangles; {result['seconds']:.2f}s")
    return result
