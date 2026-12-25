"""Import Data/sketchfab/<uid>/model.glb into /Game/Butwal/Assets/<slug>/ and log each mesh's size (cm).
Writes Data/sketchfab/import_report.json for make_* scripts. Run headless like ue_build_world.py."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import re

import unreal

SRC = gp("Data/sketchfab")
DST = "/Game/Butwal/Assets"
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary


def slug(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")[:40]


report = {}
for uid in sorted(os.listdir(SRC)):
    d = os.path.join(SRC, uid)
    info_path = os.path.join(d, "info.json")
    glb = os.path.join(d, "model.glb")
    if not (os.path.isdir(d) and os.path.exists(info_path) and os.path.exists(glb)):
        continue
    info = json.load(open(info_path, encoding="utf-8"))
    dest = f"{DST}/{slug(info['name'])}"
    task = unreal.AssetImportTask()
    task.filename = glb
    task.destination_path = dest
    task.automated = True
    task.replace_existing = True
    task.save = True
    tools.import_asset_tasks([task])
    meshes = []
    for a in eal.list_assets(dest, recursive=True):
        obj = unreal.load_asset(a)
        if isinstance(obj, (unreal.StaticMesh, unreal.SkeletalMesh)):
            b = obj.get_bounding_box() if isinstance(obj, unreal.StaticMesh) else obj.get_bounds().box_extent
            if isinstance(obj, unreal.StaticMesh):
                size = [round(b.max.x - b.min.x), round(b.max.y - b.min.y), round(b.max.z - b.min.z)]
            else:
                size = [round(2 * b.x), round(2 * b.y), round(2 * b.z)]
            meshes.append({"path": obj.get_path_name(), "class": obj.get_class().get_name(), "size_cm": size})
    report[uid] = {"name": info["name"], "author": info["author"], "licence": info["licence"], "dest": dest, "meshes": meshes}
    unreal.log(f"GALLI ASSET {info['name']}: {len(meshes)} mesh(es) " + "; ".join(f"{m['class']} {m['size_cm']}" for m in meshes[:4]))
json.dump(report, open(os.path.join(SRC, "import_report.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
unreal.log("GALLI ASSET import done")
