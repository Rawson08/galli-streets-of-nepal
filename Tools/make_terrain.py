"""Butwal terrain -> UE Landscape import (raw uint16) on a 1 m lattice.

Core 1 m grid (butwal_data/terrain/core_*) padded to a valid Landscape size with the outer 4 m grid,
blended over a 30 m feather at the core extent edge. Landscape local X = north, Y = east (README UE mapping).
Run: python -I Tools/make_terrain.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import road_profile  # noqa: E402
import frontage  # noqa: E402
import shapely  # noqa: E402

import terrain_source  # noqa: E402
DATA = terrain_source.terrain_dir()  # default map_data/terrain; GALLI_TERRAIN_DIR / Data/terrain_source.json
OUT = gp("Data")
QUADS_PER_SECTION = 127
SECTIONS = 2
COMP = QUADS_PER_SECTION * SECTIONS  # 254 quads per component
FEATHER_M = 30.0


def load(name):
    meta = json.load(open(os.path.join(DATA, f"{name}.meta.json"), encoding="utf-8"))["metadata"]
    h = np.load(os.path.join(DATA, f"{name}_height_m.npy")).astype(np.float64)
    return meta, h


def main():
    os.makedirs(OUT, exist_ok=True)
    cmeta, core = load("core")
    ometa, outer = load("outer")
    cg, og = cmeta["grid"], ometa["grid"]
    c_w, c_n = cg["local_northwest_vertex_m"]  # west (east coord), north
    rows, cols = core.shape

    # Landscape covers the whole outer extent at 1 m (all of the data's roads/buildings sit on it);
    # the core keeps its native 1 m samples, the rest is the 4 m outer grid upsampled.
    o_w0, o_n0 = og["local_northwest_vertex_m"]
    o_e1, o_s1 = og["local_southeast_vertex_m"]
    span_n, span_e = o_n0 - o_s1, o_e1 - o_w0
    size_x = int(np.ceil(span_n / COMP)) * COMP + 1  # X = north
    size_y = int(np.ceil(span_e / COMP)) * COMP + 1  # Y = east
    north_max = o_n0
    east_min = o_w0
    north_min = north_max - (size_x - 1)
    east_max = east_min + (size_y - 1)

    # Lattice in local metres, row 0 = north (image order), col 0 = west.
    north = north_max - np.arange(size_x, dtype=np.float64)
    east = east_min + np.arange(size_y, dtype=np.float64)

    # Outer sampled bilinearly at every lattice vertex.
    o_w, o_n = og["local_northwest_vertex_m"]
    osp = og["grid_spacing_m"]
    rr = (o_n - north) / osp
    cc = (east - o_w) / osp
    R, C = np.meshgrid(rr, cc, indexing="ij")
    big = ndimage.map_coordinates(outer, [R, C], order=1, mode="nearest")

    # Core placed into the lattice.
    r0 = int(round(north_max - c_n))
    c0 = int(round(c_w - east_min))
    core_full = np.full_like(big, np.nan)
    core_full[r0:r0 + rows, c0:c0 + cols] = core
    ext = np.array(Image.open(os.path.join(DATA, "core_extent_mask.png"))) > 127
    inside = np.zeros(big.shape, dtype=bool)
    inside[r0:r0 + rows, c0:c0 + cols] = ext
    dist = ndimage.distance_transform_edt(inside)  # metres to the extent edge (1 m lattice)
    w = np.clip(dist / FEATHER_M, 0.0, 1.0)
    height = np.where(inside, w * np.nan_to_num(core_full) + (1 - w) * big, big)
    # Highway embankments (Data/level_overrides.json): the low neighbourhoods drop below the highway first.
    buildings = json.load(open(os.path.join(road_profile.DATA, "buildings.geojson"), encoding="utf-8"))["features"]
    _, bpts = frontage.building_points(buildings)
    z_emb0 = frontage.bilinear(height, north_max, east_min, bpts[:, 0], bpts[:, 1])
    emb = road_profile.lower_terrain(height, north_max, east_min)
    emb_lowering = z_emb0 - frontage.bilinear(height, north_max, east_min, bpts[:, 0], bpts[:, 1])
    print(f"embankments: {emb}")
    # Flatten under every ground road to the smoothed profile make_meshes/roads_v2 draws (Data/road_profile.json).
    source = json.load(open(os.path.join(road_profile.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    roads = json.loads(json.dumps(source))
    road_profile.apply_profile(roads)  # level overrides + smoothed z, as drawn by roads_v2
    carve = road_profile.carve_terrain(height, north_max, east_min, source)  # needs the source z (fade = change)
    print(f"road carve: {carve}")
    import raised_highway  # raised highways: approach fill side slopes / walls over natural ground
    print(f"raised highway fill: {raised_highway.fill_terrain(height, north_max, east_min, roads)}")
    import make_stairs  # flared island mouths (level_overrides islands[].flare) sit on their own fill
    print(f"island flare fill: {make_stairs.fill_flares(height, north_max, east_min, roads)}")
    road_profile.cut_stairs(height, north_max, east_min, roads)  # embankment stairs: fill never covers the steps
    # Street-level frontages: remove DSM banks between roads and buildings on flat ground; writes Data/frontage_z.json.
    keep = shapely.union_all([road_profile.water_geom(), road_profile.cut_corridors(roads).buffer(6.0)]
                             + [e.hw_lines.buffer(e.hw_half + 3. + e.slope_w) for e in road_profile.embankments()]
                             + [e.keep_lines.buffer(e.hw_half + 3. + e.slope_w) for e in road_profile.embankments()
                                if e.keep_lines is not None]
                             + [r.chain.line.buffer(r.half + r.shoulder + 12.) for r in raised_highway.raised()])
    # (frontage grading must not shave the embankment side slopes down to the lowered neighbourhood)
    # Buildings follow the embankment lowering actually applied to the terrain, plus the frontage grading.
    z_buildings = frontage.bilinear(height, north_max, east_min, bpts[:, 0], bpts[:, 1]) + emb_lowering
    settle = shapely.union_all([e.poly for e in road_profile.embankments()]) if road_profile.embankments() else None
    front = frontage.apply(height, north_max, east_min, roads, buildings, exclude=keep, z_before=z_buildings,
                           settle=settle)
    print(f"frontage: {front}")

    hmin, hmax = float(height.min()), float(height.max())
    src_lo, src_hi = min(core.min(), outer.min()), max(core.max(), outer.max())
    if hmin < src_lo - 50 or hmax > src_hi + 50:  # 16-bit range must stay ~1.5 cm/step
        raise ValueError(f"carved height {hmin:.1f}..{hmax:.1f} m outside source {src_lo:.1f}..{src_hi:.1f} m")
    rng = hmax - hmin
    q = np.round((height - hmin) / rng * 65535.0).clip(0, 65535).astype("<u2")
    # Landscape data index = Y*SizeX + X with X = north (increasing), Y = east: A[east, north].
    a = q[::-1, :].T.copy()
    raw_path = os.path.join(OUT, "butwal_height.r16")
    a.tofile(raw_path)

    zscale = rng * 100.0 * 128.0 / 65535.0
    actor_z = 100.0 * (hmin + 32768.0 * rng / 65535.0)
    meta = {
        "raw": raw_path,
        "size_x_north": size_x,
        "size_y_east": size_y,
        "sections_per_component": SECTIONS,
        "quads_per_section": QUADS_PER_SECTION,
        "location_cm": [north_min * 100.0, east_min * 100.0, actor_z],
        "scale": [100.0, 100.0, zscale],
        "height_min_m": hmin,
        "height_max_m": hmax,
        "local_bounds_m": {"north": [north_min, north_max], "east": [east_min, east_max]},
        "feather_m": FEATHER_M,
        "road_carve": {"profile": road_profile.CACHE, **carve},
        "frontage": {"overrides": frontage.PATH, **front},
        "embankments": emb,
    }
    json.dump(meta, open(os.path.join(OUT, "butwal_height.meta.json"), "w"), indent=1)

    # Self-check: decode two public samples the way UE will and compare with the authoritative NPY.
    def ue_z_m(n_m, e_m):
        i_e, i_n = int(round(e_m - east_min)), int(round(n_m - north_min))
        hval = int(a[i_e, i_n])
        return (actor_z + (hval - 32768) * zscale / 128.0) / 100.0

    def core_z(n_m, e_m):
        return float(core[int(round(c_n - n_m)), int(round(e_m - c_w))])

    for name, n_m, e_m in [("Traffic Chowk", 0, 0), ("Milan Chowk", -1808, -62), ("Fulbari", 447, -927)]:
        print(f"{name}: core {core_z(n_m, e_m):.2f} m, landscape {ue_z_m(n_m, e_m):.2f} m")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
