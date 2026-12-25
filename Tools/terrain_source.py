"""Which terrain grids / Butwal vector package the Tools pipeline reads (default: the ALOS-based butwal_data).

Precedence (each independently for the terrain folder and the vector-data folder):
  1. env GALLI_TERRAIN_DIR  (folder holding core_height_m.npy, core.meta.json, *_water_mask.png, ...)
     env GALLI_DATA_DIR     (folder holding roads.geojson, buildings.geojson, water.geojson, ...)
  2. Data/terrain_source.json  {"dir": <terrain folder>, "data_dir": <vector folder>}  (both optional)
  3. default: map_data (vectors) and <data dir>\\terrain (terrain) -- the current ALOS AW3D30 build.

FABDEM (bare earth, CC BY-NC-SA 4.0; see butwal_data\\terrain_fabdem\\CREDITS.md):
  {"dir": "map_data/terrain_fabdem", "data_dir": "map_data/terrain_fabdem/package"}
Switching only "dir" keeps the ALOS-derived road/building z from butwal_data (roads then float/dig vs the new ground);
switch both for a consistent FABDEM world. Delete/rename terrain_source.json (or unset the env vars) to go back.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

DEFAULT_DATA = gp("map_data")
CONFIG = gp("Data/terrain_source.json")


def _config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            cfg = json.load(f)
        return cfg if isinstance(cfg, dict) else {}
    except (OSError, ValueError):
        return {}


def _cfg_path(key):
    """Config paths may be relative to the repo root (preferred) or absolute."""
    v = _config().get(key)
    return (v if os.path.isabs(v) else gp(v)) if v else None


def _norm(p):
    return os.path.normcase(os.path.normpath(os.path.abspath(p)))


def data_dir():
    """Vector package folder (roads.geojson, buildings.geojson, water.geojson, ...)."""
    return os.environ.get("GALLI_DATA_DIR") or _cfg_path("data_dir") or DEFAULT_DATA


def terrain_dir(data=None):
    """Terrain grid folder. An explicit `data` other than data_dir() (tests, toy packages) means <data>\\terrain."""
    if data is not None and _norm(data) != _norm(data_dir()):
        return os.path.join(data, "terrain")
    return os.environ.get("GALLI_TERRAIN_DIR") or _cfg_path("dir") or os.path.join(data_dir(), "terrain")


def is_default():
    return _norm(data_dir()) == _norm(DEFAULT_DATA) and _norm(terrain_dir()) == _norm(os.path.join(DEFAULT_DATA, "terrain"))


def describe():
    return {"data_dir": data_dir(), "terrain_dir": terrain_dir(), "default": is_default()}


if __name__ == "__main__":
    print(json.dumps(describe(), indent=1))
