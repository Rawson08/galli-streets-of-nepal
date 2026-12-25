"""Poly Haven CC0 PBR sets (from an earlier prototype, see CREDITS.md) -> UE-ready PNGs.

Per set: alb.png (sRGB albedo), nrm.png (normal flipped OpenGL->DirectX green), rough.png (G channel of the ARM map).
Some source ARM maps carry no roughness (gravel_road: G mean 0.001 -> a mirror finish that read as a wet, glossy
strip in UE); those get a matte map from inverted albedo luminance (0.80-0.95) instead.
Optional args: set names to rebuild only those (index.json keeps the others).
Run: python -I Tools/make_pbr.py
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

SRC = gp("@ws/galli-prototype/assets/pbr")
OUT = gp("Data/pbr")
# Real-world tile size (m) from the Poly Haven listings recorded in CREDITS.md.
SIZE_M = {"red_bricks_04": 2.5, "painted_plaster_wall": 2.0, "concrete_floor_worn_001": 3.0, "asphalt_02": 3.0,
          "worn_asphalt": 2.0, "worn_brick_floor": 2.0, "herringbone_brick": 1.8, "interlocking_concrete_pavers": 1.8,
          "sparse_grass": 2.0, "gravel_road": 2.0, "farm_soil": 2.0, "dry_ground_01": 4.0}


SRC2 = gp("Data/pbr_src")  # fetched by Tools/fetch_polyhaven.py (CC0, info.json per set)


def rough_map(arm, alb):
    """Roughness from the ARM G channel, or a matte fallback when the source channel is empty."""
    g = arm[..., 1]
    if g.mean() >= 0.05 * 255:
        return g
    lum = alb.astype(np.float64).mean(axis=2) / 255.0
    lum = (lum - lum.min()) / max(np.ptp(lum), 1e-6)
    return np.round((0.95 - 0.15 * lum) * 255).astype(np.uint8)


def main():
    only = set(sys.argv[1:])
    index_path = os.path.join(OUT, "index.json")
    index = json.load(open(index_path)) if only and os.path.exists(index_path) else {}
    sets = {n: (os.path.join(SRC, n), s) for n, s in SIZE_M.items()}
    for n in (os.listdir(SRC2) if os.path.isdir(SRC2) else []):
        meta = json.load(open(os.path.join(SRC2, n, "info.json")))
        sets[n] = (os.path.join(SRC2, n), meta["info"]["dimensions"][0] / 1000.0)
    for name, (src, size) in sets.items():
        if only and name not in only:
            continue
        dst = os.path.join(OUT, name)
        os.makedirs(dst, exist_ok=True)
        alb = Image.open(os.path.join(src, "alb.jpg")).convert("RGB")
        alb.save(os.path.join(dst, "alb.png"))
        n = np.array(Image.open(os.path.join(src, "nrm.jpg")).convert("RGB"))
        n[..., 1] = 255 - n[..., 1]
        Image.fromarray(n).save(os.path.join(dst, "nrm.png"))
        arm = np.array(Image.open(os.path.join(src, "arm.jpg")).convert("RGB"))
        Image.fromarray(rough_map(arm, np.array(alb))).save(os.path.join(dst, "rough.png"))
        index[name] = {"dir": dst, "size_m": size}
    json.dump(index, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    print(f"{len(index)} PBR sets -> {OUT}")


if __name__ == "__main__":
    main()
