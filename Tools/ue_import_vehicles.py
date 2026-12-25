"""UE (headless) import of the drivable vehicle kits (Tools/make_vehicles.py -> Data/vehicles/<Name>/{body,wheel_*}.glb)
into /Game/Butwal/Vehicles/<Name>/<Body|Wheel_XX>/ and write the resulting static mesh object paths back into
Data/vehicles_drivable.json (body_mesh, visual_wheels[].mesh), which AGalliVehicle loads at runtime.
Also sets Nearest filtering + NoMipmaps on the kit roadster palette textures (street and drivable copies).
Visual meshes only: the pawn's chassis is a box, its body / wheel components have collision disabled, so the meshes keep
the importer's default collision. Nanite stays off (movable, small meshes; translucent glass).
Personal-use (NonCommercial) vehicles are skipped when Data/vehicles_config.json include_personal is false.
Run standalone (no UnrealEditor may be running):
  UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=Tools/ue_import_vehicles.py
or call run() from Tools/ue_build_world.py (it does, after import_street_assets()).
Prints GALLI_VEH lines with each imported mesh's bounds (check: body length / wheel radius in cm, axis X = front).
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

import unreal

DATA = gp("Data")
DEST = "/Game/Butwal/Vehicles"


def _log(msg):
    unreal.log(f"GALLI_VEH {msg}")


def _import(glb, dest):
    t = unreal.AssetImportTask()
    t.filename = glb
    t.destination_path = dest
    t.automated = True
    t.replace_existing = True
    t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    eal = unreal.EditorAssetLibrary
    meshes = [unreal.load_asset(a) for a in eal.list_assets(dest, recursive=True)]
    meshes = [m for m in meshes if isinstance(m, unreal.StaticMesh)]
    if not meshes:
        return None
    m = max(meshes, key=lambda x: x.get_num_triangles(0))
    try:
        ns = m.get_editor_property("nanite_settings")
        if ns.enabled:
            ns.enabled = False
            m.set_editor_property("nanite_settings", ns)
            eal.save_loaded_asset(m)
    except Exception as e:
        unreal.log_warning(f"GALLI_VEH nanite setting skipped: {e}")
    b = m.get_bounding_box()
    _log(f"{dest}: {m.get_num_triangles(0)} tris, min ({b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f}) max ({b.max.x:.0f},{b.max.y:.0f},{b.max.z:.0f}) cm")
    return m.get_path_name()


def nearest_textures(folder):
    """kit palette maps: constant-colour 32 px cells -> Nearest filter, no mips (docs/PALETTE_AND_UE_SETUP.txt)."""
    eal = unreal.EditorAssetLibrary
    n = 0
    for a in eal.list_assets(folder, recursive=True):
        t = unreal.load_asset(a)
        if isinstance(t, unreal.Texture2D):
            t.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            eal.save_loaded_asset(t)
            n += 1
    _log(f"{folder}: {n} palette texture(s) set to Nearest / NoMipmaps")


def run():
    path = f"{DATA}/vehicles_drivable.json"
    if not os.path.exists(path):
        _log("no Data/vehicles_drivable.json - nothing to import")
        return 0
    cfg_path = f"{DATA}/vehicles_config.json"
    personal = json.load(open(cfg_path, encoding="utf-8")).get("include_personal", False) if os.path.exists(cfg_path) else False
    doc = json.load(open(path, encoding="utf-8"))
    n = 0
    for v in doc["vehicles"]:
        if v.get("personal_use") and not personal:
            _log(f"{v['name']}: personal-use, skipped (include_personal false)")
            continue
        kit = v["kit_dir"]
        body = _import(os.path.join(kit, "body.glb"), f"{DEST}/{v['name']}/Body")
        if not body:
            unreal.log_error(f"GALLI_VEH {v['name']}: body import failed")
            continue
        v["body_mesh"] = body
        for w in v["visual_wheels"]:
            w["mesh"] = _import(os.path.join(kit, f"wheel_{w['name']}.glb"), f"{DEST}/{v['name']}/Wheel_{w['name']}") or ""
        if v["name"] == "Roadster":
            nearest_textures(f"{DEST}/Roadster")
        n += 1
    if unreal.EditorAssetLibrary.does_directory_exist("/Game/Butwal/Street/Roadster"):
        nearest_textures("/Game/Butwal/Street/Roadster")
    json.dump(doc, open(path, "w", encoding="utf-8"), indent=1)
    _log(f"imported {n} drivable vehicle kit(s); mesh paths written to Data/vehicles_drivable.json")
    return n


if __name__ == "__main__":
    run()
