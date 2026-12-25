"""Full dataset checks; run with the scoped Butwal python.exe -I.

Writes only Data/roads_v2_check and the explicitly requested job report.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import sys
sys.dont_write_bytecode = True
sys.stdout.reconfigure(line_buffering=True)
import importlib.util
import gc
import json
import os
from pathlib import Path
import time

import numpy as np
import shapely
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent.parent / "Data" / "roads_v2_check" / ".mplconfig")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from roads_v2 import ROAD_LEVEL_SLOTS  # noqa: E402
OUT = HERE.parent / "Data" / "roads_v2_check"
REPORT = Path(gp("@ws/_bmad-output/v6/codex_jobs/roads_v2_report.md"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def xyz_tri(tile, count=None):
    return np.asarray(tile.pos)[np.asarray(tile.tri[:count], dtype=int)]


def centreline_checks(host, ter, result, plots=True):
    # Original 2m samples plus segment midpoints: measure emitted triangle planes.
    samples = np.concatenate([np.concatenate((cl, (cl[:-1] + cl[1:]) / 2))
                              for cl in result["centrelines"]])
    sampled_z = np.full(len(samples), -np.inf)
    below = winding = 0
    max_terrain_penetration = 0.
    terrain_samples = 0
    colors = {"Road": "#e19b35", "RoadMinor": "#739cca", "Track": "#ad8157",
              "Footpath": "#df65b0", "BridgeDeck": "#59bda3", "BridgeSide": "#339986"}
    windows = [("traffic_chowk", "Traffic Chowk", (0, 0)),
               ("rajmarg_chauraha", "Rajmarg Chauraha", (-62, -1808))]
    if not plots:
        windows = []
    figures = []
    for name, title, (x, y) in windows:
        fig, ax = plt.subplots(figsize=(9, 9))
        ax.set(xlim=(x - 150, x + 150), ylim=(y - 150, y + 150),
               xlabel="East (m)", ylabel="North (m)", title=f"{title} — 300 m window")
        ax.set_aspect("equal")
        ax.set_facecolor("#f4f2eb")
        figures.append((name, fig, ax, x, y))
    # Road-level variants (RoadPavers, RoadConcrete) are emitted with another slot's material: compare per emitted slot.
    mesh_area = {ROAD_LEVEL_SLOTS.get(s, s): 0. for s in result["polygons"]}
    for key, tile in sorted(host.tiles.items()):
        all_xyz = xyz_tri(tile)
        all_slots = np.asarray(tile.mat)
        count = result["ground_tile_triangles"].get(key, 0)
        xyz = all_xyz[:count]
        slots = all_slots[:count]
        cross = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
        top = np.isin(slots, [host.SLOT[s] for s in mesh_area]) & (cross[:, 2] != 0)
        # Walls have zero projected area. All remaining ground faces must face up.
        declared_normals = np.asarray(tile.nrm)[np.asarray(tile.tri)[:, 0]]
        # BridgeSide counts only where the ground pass used it (RoadConcrete); legacy bridge sides were never in scope.
        ground = np.arange(len(all_slots)) < count
        in_scope = np.isin(all_slots, [host.SLOT[s] for s in (*mesh_area, "BridgeDeck") if s != "BridgeSide"])
        all_top = ((in_scope | (ground & (all_slots == host.SLOT["BridgeSide"])))
                   & (declared_normals[:, 2] > .99))
        all_cross_z = np.cross(all_xyz[:, 1] - all_xyz[:, 0], all_xyz[:, 2] - all_xyz[:, 0])[:, 2]
        winding += int(np.count_nonzero(all_cross_z[all_top] <= 0))
        for slot in mesh_area:
            mesh_area[slot] += float(np.abs(cross[top & (slots == host.SLOT[slot]), 2]).sum() / 2)
        road = top & (slots != host.SLOT["Footpath"])
        rxyz = xyz[road]
        if len(rxyz):
            polys = shapely.polygons(rxyz[:, :, :2])
            lo = rxyz[:, :, :2].min(axis=(0, 1))
            hi = rxyz[:, :, :2].max(axis=(0, 1))
            candidate = np.flatnonzero(np.all(samples[:, :2] >= lo - 1e-8, axis=1)
                                       & np.all(samples[:, :2] <= hi + 1e-8, axis=1))
            tree = shapely.STRtree(polys)
            qi, ti = tree.query(shapely.points(samples[candidate, :2]), predicate="dwithin", distance=2e-8)
            if len(qi):
                a = rxyz[ti, 0]
                b = rxyz[ti, 1] - a
                c = rxyz[ti, 2] - a
                d = samples[candidate[qi], :2] - a[:, :2]
                det = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
                u = (d[:, 0] * c[:, 1] - d[:, 1] * c[:, 0]) / det
                v = (b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]) / det
                zz = a[:, 2] + u * b[:, 2] + v * c[:, 2]
                np.maximum.at(sampled_z, candidate[qi], zz)
            del tree, polys
        # Terrain checks on all top faces: vertices, centroid, edge midpoints,
        # and a barycentric 1/4 grid (15 samples/triangle, <=0.71m spacing).
        tt = xyz[top]
        for start in range(0, len(tt), 20000):
            q = tt[start:start + 20000]
            worst = np.zeros(len(q))
            for i in range(5):
                for j in range(5 - i):
                    pp = (q[:, 0] * i + q[:, 1] * j + q[:, 2] * (4 - i - j)) / 4
                    dz = ter.z(pp[:, 0], pp[:, 1]) - pp[:, 2]
                    worst = np.maximum(worst, dz)
                    terrain_samples += len(q)
            below += int(np.count_nonzero(worst > .02))
            if len(worst):
                max_terrain_penetration = max(max_terrain_penetration, float(worst.max()))
        for name, fig, ax, x, y in figures:
            xy = all_xyz[:, :, :2]
            visible = (np.any(xy[:, :, 0] >= x - 150, axis=1)
                       & np.any(xy[:, :, 0] <= x + 150, axis=1)
                       & np.any(xy[:, :, 1] >= y - 150, axis=1)
                       & np.any(xy[:, :, 1] <= y + 150, axis=1))
            for slot, color in colors.items():
                use = visible & (all_slots == host.SLOT[slot])
                if np.any(use):
                    ax.add_collection(PolyCollection(xy[use], facecolors=color, edgecolors="none", antialiased=False))
    assert winding == 0, f"{winding} downward top faces"
    valid = np.isfinite(sampled_z)
    deviations = np.abs(sampled_z[valid] - samples[valid, 2])
    maxi = np.flatnonzero(valid)[np.argmax(deviations)]
    for name, fig, ax, x, y in figures:
        ax.legend(handles=[Patch(color=c, label=s) for s, c in colors.items()], loc="upper right")
        ax.grid(alpha=.2)
        fig.tight_layout()
        fig.savefig(OUT / (name + ".png"), dpi=180)
        plt.close(fig)
    return dict(winding_failures=winding, triangles_below_terrain_minus_002=below,
                terrain_test_samples=terrain_samples, max_terrain_penetration_m=max_terrain_penetration,
                centreline_samples=len(samples), covered_centreline_samples=int(valid.sum()),
                missing_centreline_samples=int((~valid).sum()),
                max_abs_surface_minus_centreline_m=float(deviations.max()),
                p99_abs_surface_minus_centreline_m=float(np.percentile(deviations, 99)),
                worst_centreline_xyz_m=samples[maxi].tolist(), worst_surface_z_m=float(sampled_z[maxi]),
                emitted_projected_area_m2=mesh_area)


def synthetic_checks(host, v2):
    # Concavity, holes and narrow features: actual CDT coverage, not centroid filtering.
    poly = shapely.Polygon([(0, 0), (10, 0), (10, 10), (6, 10), (6, 4), (4, 4), (4, 10), (0, 10)],
                           holes=[[(1, 1), (1, 3), (3, 3), (3, 1)]])
    tris = np.concatenate(list(v2._triangulate(poly)))
    geoms = shapely.polygons(tris)
    union = shapely.union_all(geoms)
    assert abs(shapely.area(geoms).sum() - poly.area) < 1e-7
    assert union.symmetric_difference(poly).area < 1e-7
    assert np.all(shapely.covered_by(geoms, poly))
    # Nonuniform z verifies interpolation on segments and deterministic crossing ties.
    field = v2.CentrelineField([np.array([[0., 0., 1.], [10., 0., 3.]]),
                               np.array([[5., -5., 5.], [5., 5., 5.]])])
    assert np.allclose(field.z(np.array([[1., 0.], [5., 0.]])), [1.2, 5.])
    # The material with fewer original boundary nodes must gain the neighbour's
    # junction nodes, and both meshes must have identical seam edge segments.
    high = shapely.box(0, 0, 10, 10)
    low = shapely.box(3.3, -4, 7.7, 0)
    surfaces = v2._node_interfaces({"Road": high, "RoadMinor": low})
    seam = high.boundary.intersection(low.boundary)
    edges = []
    for surface in surfaces.values():
        tri = np.concatenate(list(v2._triangulate(surface)))
        pairs = tri[:, [[0, 1], [1, 2], [2, 0]], :].reshape(-1, 2, 2)
        swap = ((pairs[:, 0, 0] > pairs[:, 1, 0])
                | ((pairs[:, 0, 0] == pairs[:, 1, 0]) & (pairs[:, 0, 1] > pairs[:, 1, 1])))
        pairs[swap] = pairs[swap, ::-1]
        unique, count = np.unique(pairs.reshape(-1, 4), axis=0, return_counts=True)
        boundary = unique[count == 1].reshape(-1, 2, 2)
        shared = shapely.dwithin(shapely.points(boundary.mean(axis=1)), seam, 1e-8)
        edges.append(boundary[shared])
    assert np.array_equal(edges[0], edges[1]), ("mismatched material seam vertices", edges)
    class SharpTerrain:
        def z(self, x, y):
            return 12 * np.maximum(0, 1 - np.abs(x - 1)) * np.maximum(0, 1 - np.abs(y - 1))
    ter = SharpTerrain()
    tri = np.concatenate(list(v2._triangulate(shapely.box(0, 0, 4, 4), ter=ter)))
    heights = ter.z(tri[:, :, 0], tri[:, :, 1]) + .06
    for i in range(5):
        for j in range(5 - i):
            q = (tri[:, 0] * i + tri[:, 1] * j + tri[:, 2] * (4 - i - j)) / 4
            z = (heights[:, 0] * i + heights[:, 1] * j + heights[:, 2] * (4 - i - j)) / 4
            assert np.all(z >= ter.z(q[:, 0], q[:, 1]) - .02)
    wide = shapely.box(0, 0, 68, 36)
    serial = np.concatenate(list(v2._triangulate(wide, ter=ter)))
    with v2.ThreadPoolExecutor(max_workers=4) as executor:
        parallel = np.concatenate(list(v2._triangulate(wide, ter=ter, executor=executor)))
    assert np.array_equal(serial, parallel), "parallel patch output differs"
    print("synthetic: concavity, hole, coverage, material seams and nearest-segment checks passed", flush=True)


def legacy_nonbridge_checks(host, v2, ter):
    """Separately measure the nonzero-layer, nonbridge ribbon exception."""
    with open(Path(host.DATA) / "roads.geojson", encoding="utf-8") as stream:
        features = [f for f in json.load(stream)["features"]
                    if not f["properties"].get("bridge") and float(f["properties"].get("layer") or 0) != 0]
    lines = [v2._clean_line(f["properties"], ter) for f in features]
    lines = [line for line in lines if line is not None]
    assert not host.tiles, "legacy validation requires an empty tile dictionary"
    v2._legacy(host, ter, features)
    result = dict(centrelines=lines, polygons={s: shapely.GeometryCollection()
                                              for s in ("Road", "RoadMinor", "Track", "Footpath")},
                  ground_tile_triangles={k: len(t.tri) for k, t in host.tiles.items()})
    checks = centreline_checks(host, ter, result, plots=False)
    checks["parts"] = len(features)
    host.tiles.clear()
    return checks


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    host, v2 = load("make_meshes"), load("roads_v2")
    synthetic_checks(host, v2)
    ter = host.Terrain()
    legacy_checks = legacy_nonbridge_checks(host, v2, ter)
    start = time.perf_counter()
    host.build_roads(ter)
    baseline_seconds = time.perf_counter() - start
    baseline = sum(len(t.tri) for t in host.tiles.values())
    host.tiles.clear()
    gc.collect()
    result = v2.build_roads_v2(ter)
    metrics = {k: v for k, v in result.items() if k not in
               ("polygons", "carriageways", "centrelines", "field", "ground_tile_triangles")}
    total_area = sum(p.area for p in result["polygons"].values())
    union_area = shapely.union_all(list(result["polygons"].values())).area
    metrics.update(polygon_sum_area_m2=total_area, polygon_union_area_m2=union_area,
                   overlap_percent=100 * (total_area - union_area) / union_area,
                   baseline_triangles=baseline, baseline_seconds=baseline_seconds,
                   total_triangles=sum(len(t.tri) for t in host.tiles.values()))
    print(json.dumps(metrics, indent=2), flush=True)
    assert abs(total_area - union_area) / union_area <= .001
    checks = centreline_checks(host, ter, result)
    metrics.update(checks)
    metrics["legacy_nonbridge"] = legacy_checks
    metrics["all_nonbridge_max_abs_surface_minus_centreline_m"] = max(
        checks["max_abs_surface_minus_centreline_m"], legacy_checks["max_abs_surface_minus_centreline_m"])
    (OUT / "checks.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(checks, indent=2), flush=True)
    expected = {}
    for slot, geom in result["polygons"].items():
        slot = ROAD_LEVEL_SLOTS.get(slot, slot)
        expected[slot] = expected.get(slot, 0.) + geom.area
    for slot, area in expected.items():
        assert abs(checks["emitted_projected_area_m2"][slot] - area) / max(area, 1) < .001, (
            slot, checks["emitted_projected_area_m2"][slot], area)
    assert checks["triangles_below_terrain_minus_002"] == 0, checks["triangles_below_terrain_minus_002"]
    mesh_dir = OUT / "gmesh"
    mesh_dir.mkdir(exist_ok=True)
    index = []
    for (tx, ty), tile in sorted(host.tiles.items()):
        name = f"T_{tx + 100:03d}_{ty + 100:03d}"
        path = mesh_dir / (name + ".gmesh")
        tile.write(path)
        index.append(dict(name=name, path=str(path), tris=len(tile.tri), verts=len(tile.pos)))
    (OUT / "gmesh_index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    (OUT / "checks.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    assert result["seconds"] < 180, "generation exceeds three-minute target"
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(f"""# roads_v2

Built `galli_ue/Tools/roads_v2.py`: flat-cap, round-join buffers at supplied section widths; union/difference priority Road > RoadMinor > Track; side-specific footpath strips minus every ground carriageway; shared nearest-segment height field; constrained terrain triangulation on a <=2 m grid, refined locally using bilinear terrain curvature; matching material/cell/wall edge vertices; kerbs at junction mouths and outer terrain drop faces. Uses the existing Tile/slot/tile_of/side_wall helpers. Bridges/nonzero layers call the original ribbon/deck implementation through private filtered function globals; generator unchanged. Repairs {result['legacy_winding_fixes']} inverted legacy top triangle(s) after emission.

Call `build_roads_v2(ter)` instead of `build_roads(ter)`; import from the Tools module directory (under `-I`, add that directory to `sys.path` or load by importlib). It emits into the active make_meshes tiles, including when make_meshes runs as __main__, and returns validation metadata. Four geometry threads triangulate private patches; ordered emission stays on the caller thread. No output files are written by the module. Run the standalone `test_roads_v2.py` with the full specified Python interpreter and `-I` to reproduce these checks and isolated gmeshes.

- Parts: {result['ground_parts']:,} ground; {result['legacy_parts']:,} legacy (all {result['ground_parts'] + result['legacy_parts']:,} retained).
- Generation: {result['seconds']:.2f} s (overlay {result['overlay_seconds']:.2f} s); target <180 s.
- Ground polygon sum / union: {total_area:,.6f} / {union_area:,.6f} m²; overlap {metrics['overlap_percent']:.9f}% (limit 0.1%). Emitted top area agrees per material within 0.1%.
- Triangles: {metrics['total_triangles']:,} vs old {baseline:,} ({metrics['total_triangles']/baseline:.2f}×); top {sum(result['top_triangles'].values()):,}; kerb faces {result['kerb_segments']:,} quads; outer drops {result['outer_drop_segments']:,} quads.
- Centreline max |emitted surface − source z|: {checks['max_abs_surface_minus_centreline_m']:.6f} m; p99 {checks['p99_abs_surface_minus_centreline_m']:.6f} m; {checks['covered_centreline_samples']:,}/{checks['centreline_samples']:,} source/midpoint samples covered. Worst source point {checks['worst_centreline_xyz_m']}, surface z {checks['worst_surface_z_m']:.6f} m.
- Ground top triangles below terrain −0.02 m: {checks['triangles_below_terrain_minus_002']:,} (15 barycentric samples/triangle, {checks['terrain_test_samples']:,} tests). Downward top faces: {checks['winding_failures']}. Concavity/hole/nearest-segment synthetic checks pass.
- Retained nonbridge layer parts ({legacy_checks['parts']}): centreline max deviation {legacy_checks['max_abs_surface_minus_centreline_m']:.6f} m; below-terrain triangles {legacy_checks['triangles_below_terrain_minus_002']:,}; winding failures {legacy_checks['winding_failures']}. These keep the old draping logic as requested.
- Artifacts: `Data/roads_v2_check/checks.json`, `gmesh_index.json`, `gmesh/*.gmesh`, `traffic_chowk.png`, `rajmarg_chauraha.png` (300 m, slot colors).

Limits: ground vertices use max(terrain, nearest source segment z)+0.06, so terrain/source disagreement can exceed the lift; this is reported rather than clamped. Terrain penetration validation uses dense samples; the generation refinement uses a conservative <=0.058 m bilinear interpolation error bound. Overlap/height checks concern the new ground surfaces; preserved legacy elevated parts can overlap them in projection. Same-level footpath overlaps use the greatest source kerb height at common vertices. Tiles are assigned per triangle centroid, not geometrically clipped to 500 m borders. Road UVs use continuous east/north coordinates /4; original legacy UVs/lifts and source dimensions/heights remain unchanged estimates. No make_meshes, UE Content/Source/project or input data edits; no Unreal run.
""", encoding="utf-8")


if __name__ == "__main__":
    if "--legacy-only" in sys.argv:
        host, v2 = load("make_meshes"), load("roads_v2")
        checks = legacy_nonbridge_checks(host, v2, host.Terrain())
        print(json.dumps(checks, indent=2))
        path = OUT / "checks.json"
        metrics = json.loads(path.read_text(encoding="utf-8"))
        metrics["legacy_nonbridge"] = checks
        metrics["all_nonbridge_max_abs_surface_minus_centreline_m"] = max(
            metrics["max_abs_surface_minus_centreline_m"], checks["max_abs_surface_minus_centreline_m"])
        path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        REPORT.write_text(REPORT.read_text(encoding="utf-8") +
                          f"\nRetained nonbridge layer validation ({checks['parts']} parts): "
                          f"centreline max deviation {checks['max_abs_surface_minus_centreline_m']:.6f} m; "
                          f"{checks['covered_centreline_samples']:,}/{checks['centreline_samples']:,} samples covered; "
                          f"below-terrain triangles {checks['triangles_below_terrain_minus_002']:,}; "
                          f"winding failures {checks['winding_failures']}. Original draping retained as requested.\n",
                          encoding="utf-8")
    else:
        main()
