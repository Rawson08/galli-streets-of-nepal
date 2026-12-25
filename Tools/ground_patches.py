"""Hand-maintained draped ground patches (Data/ground_patches.json) for make_meshes, plus their vegetation mask.

A patch is a polygon ("polygon_local_m": [[east, north], ...]) or a circle ("circle": {"east", "north", "radius_m"})
with a material slot from make_meshes.SLOTS. It is triangulated on the roads_v2 terrain-refined 2 m grid and draped
lift_m (default 3 cm) over the landscape, like the riverbed drape: below road tops (+6 cm), so a road polygon always
wins and patches are cut away under roads/footpaths anyway. No terrain or road z is changed. "no_vegetation"
(default true) keeps make_vegetation trees off it. Remove a patch from the JSON to revert it.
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

OUT = gp("Data")
PATH = os.path.join(OUT, "ground_patches.json")
DEFAULT_LIFT_M = 0.03


def geometry(patch):
    if patch.get("polygon_local_m"):
        return shapely.make_valid(shapely.Polygon(patch["polygon_local_m"]))
    c = patch["circle"]
    return shapely.Point(c["east"], c["north"]).buffer(float(c["radius_m"]))


def load(path=PATH):
    """[(patch dict, shapely geometry)]; empty if the file is absent."""
    if not os.path.exists(path):
        return []
    return [(p, geometry(p)) for p in json.load(open(path, encoding="utf-8")).get("patches", [])]


def vegetation_mask(path=PATH):
    """Union of patches that must stay clear of trees (empty geometry if none)."""
    return shapely.union_all([g for p, g in load(path) if p.get("no_vegetation", True)] or [shapely.Polygon()])


def emit(host, ter, exclude=None, path=PATH):
    """Drape every patch into host.tiles. exclude: geometry (road/footpath surfaces) cut out of the patches."""
    import roads_v2
    total = {}
    for patch, geom in load(path):
        slot = patch["slot"]
        if slot not in host.SLOT:
            raise ValueError(f"ground patch {patch['id']}: unknown slot {slot}")
        if exclude is not None and not exclude.is_empty:
            geom = geom.difference(exclude)
        count = 0
        lift = float(patch.get("lift_m", DEFAULT_LIFT_M))
        for poly in roads_v2._polygons(geom):
            for tris in roads_v2._triangulate(poly, ter=ter):
                xy, inverse = np.unique(tris.reshape(-1, 2), axis=0, return_inverse=True)
                z = ter.z(xy[:, 0], xy[:, 1]) + lift
                inv = inverse.reshape(-1, 3)
                for a, b, c in inv.tolist():
                    centre = (xy[a] + xy[b] + xy[c]) / 3
                    tile = host.tiles[host.tile_of(*centre)]
                    v = [tile.vert((float(xy[i, 0]), float(xy[i, 1]), float(z[i])), (0, 0, 1),
                                   (float(xy[i, 0]) / 4, float(xy[i, 1]) / 4)) for i in (a, b, c)]
                    tile.add_tri(*v, slot)
                    count += 1
        total[patch["id"]] = count
        print(f"ground patch {patch['id']}: {slot}, {count} triangles, {geom.area:.0f} m2", flush=True)
    return total
