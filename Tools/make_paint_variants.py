"""Paint variants of street vehicles -> Data/assets_norm/<name>.glb + new entries in Data/assets_norm/index.json.

- Hatchback_<Paint>: the kit's original unbadged compact hatchback (Galli_CompactHatchback_01 v001 r008, Alto K10-inspired,
  _bmad-output/v6/dot_inbox), LOD2 export (7,727 tris) in the kit's five paints (source/car_config.json). Metres, front +X:
  the normaliser keeps both (scale 1.0), so the car is long along UE X like TVS_Apache (not make_street.LONG_Y).
- Pulsar135_<Paint> / TVS_Apache_<Paint>: the CC-BY Sketchfab sources (Data/sketchfab/<uid>/model.glb) normalised
  exactly like the base assets, with the body-paint texels recoloured (Pulsar: 'plastico_0' = tank shroud, side
  panels, tail, front fender, black paint -> dark texels; Apache: 'TVS_Apache_RTR_180' = photo-textured tank/panels,
  silver-white paint -> light texels). Wheels, frame, engine, seat and decals keep their texture.
All via Tools/blender_normalize.py --repaint (headless Blender). Re-running moves replaced glbs to <workspace>/todelete.
make_street.py / make_clutter.py import the tables below (mesh names, deterministic paint mix).
Run: python -I Tools/make_paint_variants.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import subprocess
import sys
import time

BLENDER = BLENDER
TOOLS = os.path.dirname(os.path.abspath(__file__))
NORM = gp("Data/assets_norm")
SKETCHFAB = gp("Data/sketchfab")
DOT_CAR = (gp("Art/dot/Galli_CompactHatchback_01_v001_r008_local_20261013T154316408507Z") +
           r"\Galli_CompactHatchback_01_v001_r008")
CAR_UID = "dot:Galli_CompactHatchback_01_v001_r008"
CAR_LEN_M = 3.588  # LOD2 envelope incl. mirrors (Blender bounds) -> scale 1.0, the kit's metres unchanged

# the kit's paint keys -> asset names; share of parked hatchbacks (white / silver dominate Nepali small cars).
HATCH_PAINTS = [("warm_white", "Hatchback_WarmWhite", 30), ("silver", "Hatchback_Silver", 25),
                ("lake_blue", "Hatchback_LakeBlue", 15), ("brick_red", "Hatchback_BrickRed", 15),
                ("graphite", "Hatchback_Graphite", 15)]
# Bike body paints (linear RGB). The base meshes (Pulsar black, Apache silver) keep ~40 % of each model.
BIKE_PAINTS = [("Red", (0.50, 0.015, 0.015), 18), ("Blue", (0.015, 0.06, 0.40), 16), ("White", (0.78, 0.78, 0.76), 12),
               ("Maroon", (0.17, 0.008, 0.015), 14)]
BIKE_BASE_W = 40
BIKES = {  # base asset -> (sketchfab uid, normalise key, target m, body material, texel mode)
    "Pulsar135": ("36d04d99171e4d59b540c25d8650dbd5", "length", 2.0, "plastico_0", "dark"),
    "TVS_Apache": ("916198718ea84dd5932b324a1dc5fb61", "length", 2.05, "TVS_Apache_RTR_180", "light"),
}
HATCHBACKS = [n for _, n, _ in HATCH_PAINTS]
BIKE_VARIANTS = {b: [b] + [f"{b}_{p}" for p, _, _ in BIKE_PAINTS] for b in BIKES}
VARIANT_NAMES = HATCHBACKS + [n for b in BIKES for n in BIKE_VARIANTS[b][1:]]  # appended to make_street.MESHES


def pick_hatchback(rng):
    w = [x for _, _, x in HATCH_PAINTS]
    return HATCHBACKS[int(rng.choice(len(w), p=[x / sum(w) for x in w]))]


def pick_bike(base, rng):
    """Paint variant of a Pulsar135 / TVS_Apache (any other name is returned unchanged)."""
    if base not in BIKE_VARIANTS:
        return base
    w = [BIKE_BASE_W] + [x for _, _, x in BIKE_PAINTS]
    return BIKE_VARIANTS[base][int(rng.choice(len(w), p=[x / sum(w) for x in w]))]


def jobs():
    car = json.load(open(os.path.join(DOT_CAR, "source", "car_config.json")))["paint_variants"]
    src = os.path.join(DOT_CAR, "exports", "Galli_CompactHatchback_01_LOD2.glb")
    for key, name, _ in HATCH_PAINTS:
        rgb = ",".join(f"{c:g}" for c in car[key][:3])
        yield name, src, "length", CAR_LEN_M, f"Paint_*={rgb}", CAR_UID
    for base, (uid, k, target, mat, mode) in BIKES.items():
        for paint, rgb, _ in BIKE_PAINTS:
            yield (f"{base}_{paint}", os.path.join(SKETCHFAB, uid, "model.glb"), k, target,
                   f"{mat}={','.join(f'{c:g}' for c in rgb)}:{mode}", uid)


def main():
    out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    if "unrealeditor" in out:
        sys.exit("BLOCKED: UnrealEditor is running (it may read Data/assets_norm)")
    ipath = os.path.join(NORM, "index.json")
    idx = json.load(open(ipath, encoding="utf-8-sig"))
    park = os.path.join(gp(".trash"), "assets_norm_" + time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(park, exist_ok=True)
    os.replace(ipath, os.path.join(park, "index.json"))  # never delete: park the previous index
    try:
        for name, src, key, target, paint, uid in jobs():
            dst = os.path.join(NORM, name + ".glb")
            if os.path.exists(dst):
                os.replace(dst, os.path.join(park, name + ".glb"))
            r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(TOOLS, "blender_normalize.py"), "--",
                                src, dst, key, str(target), "--repaint", paint], capture_output=True, text=True)
            log = [ln for ln in r.stdout.splitlines() if ln.startswith(("GALLI_NORM", "GALLI_REPAINT"))]
            if r.returncode or not os.path.exists(dst) or not any("GALLI_REPAINT" in ln and "): 0 " not in ln for ln in log):
                raise RuntimeError(f"{name}: blender failed\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
            norm = json.loads(next(ln for ln in log if ln.startswith("GALLI_NORM"))[len("GALLI_NORM "):])
            idx[name] = {"target_m": target, "key": key, "glb": dst, "uid": uid, "paint": paint}
            print(f"{name}: size m {norm['after_m']} scale {norm['scale']}")
    finally:
        json.dump(idx, open(ipath, "w", encoding="utf-8"), indent=4)
    print(f"assets_norm: {len(idx)} entries; previous index/glbs parked in {park}")


if __name__ == "__main__":
    main()
