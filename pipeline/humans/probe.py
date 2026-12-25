try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# Probe: Quaternius rig vs MPFB game_engine rig (run headless in Blender).
import bpy, sys, os, json
import addon_utils
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService

out = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
bpy.ops.import_scene.gltf(filepath=gp("@ws/agents_work/v6_humans/assets/quaternius/Superhero_Male.glb"))
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        out["q_bones"] = {b.name: [list(b.head_local), list(b.tail_local), b.parent.name if b.parent else ""] for b in o.data.bones}
    if o.type == 'MESH':
        out.setdefault("q_meshes", []).append([o.name, len(o.data.vertices), len(o.data.polygons)])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
h = HumanService.create_human(scale=0.1)
HumanService.add_builtin_rig(h, "game_engine")
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        out["m_bones"] = {b.name: [list(b.head_local), list(b.tail_local), b.parent.name if b.parent else ""] for b in o.data.bones}
        out["m_arm_matrix"] = [list(r) for r in o.matrix_world]
out["m_mesh"] = [len(h.data.vertices), len(h.data.polygons), [g.name for g in h.vertex_groups][:400]]
json.dump(out, open(gp("pipeline/humans/probe_out.json"), "w"), indent=1)
print("PROBE DONE")
