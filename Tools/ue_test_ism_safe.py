"""Check ue_build_world.ism_safe() on a few imported street meshes without building the world: applies it (same as a
build would: /Game/Butwal/Street/_Masters copies + reparented MIs, saved) and prints each slot's parent chain + flags.
Run: UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=Tools/ue_test_ism_safe.py
     -abslog=Saved/Logs/test_ism_safe.log -unattended -nop4 -nosplash
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import unreal

src = open(gp("Tools/ue_build_world.py"), encoding="utf-8").read()
assert src.rstrip().endswith("main()")
g = {"__name__": "ue_build_world_defs"}
exec(compile(src.rstrip()[:-len("main()")], "ue_build_world.py", "exec"), g)  # definitions only, no build

for name in ["Pulsar135_Red", "Hatchback_BrickRed", "TVS_Apache"]:
    root = f"/Game/Butwal/Street/{name}"
    meshes = [unreal.load_asset(a) for a in unreal.EditorAssetLibrary.list_assets(root, recursive=True)]
    mesh = max((m for m in meshes if isinstance(m, unreal.StaticMesh)), key=lambda m: m.get_num_triangles(0))
    g["ism_safe_mesh"](mesh)
    for sm in mesh.get_editor_property("static_materials"):
        chain, m = [], sm.material_interface
        while isinstance(m, unreal.MaterialInstance):
            chain.append(m.get_path_name().split(".")[0])
            m = m.get_editor_property("parent")
        flags = (m.get_editor_property("used_with_instanced_static_meshes"), m.get_editor_property("used_with_nanite")) if m else None
        unreal.log(f"PROBE {name} {sm.material_slot_name}: {' -> '.join(chain)} -> {m.get_path_name() if m else None} ism/nanite={flags}")
