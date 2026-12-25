"""Probe: material parent chains of the instanced street / prop assets and their base material's usage flags
(ISM instances need bUsedWithInstancedStaticMeshes or -game draws the default material). Lines start with "PROBE".
Run: UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=Tools/ue_probe_usage.py
     -abslog=Saved/Logs/probe_usage.log -unattended -nop4 -nosplash
"""
import unreal

eal = unreal.EditorAssetLibrary
seen = {}
for root in ["/Game/Butwal/Street", "/Game/Butwal/Props", "/Game/HighPoly_Tree_Model", "/Game/Butwal/Materials"]:
    if not eal.does_directory_exist(root):
        continue
    for a in eal.list_assets(root, recursive=True):
        o = unreal.load_asset(a)
        if not isinstance(o, (unreal.MaterialInstanceConstant, unreal.Material)):
            continue
        chain = []
        m = o
        while isinstance(m, unreal.MaterialInstance):
            m = m.get_editor_property("parent")
            if m:
                chain.append(m.get_path_name().split(".")[0])
        key = " -> ".join(chain)
        seen.setdefault(key, []).append(o.get_name())
        if isinstance(m, unreal.Material) and m.get_path_name() not in seen:
            seen[m.get_path_name()] = None
            unreal.log(f"PROBE BASE {m.get_path_name()} ism={m.get_editor_property('used_with_instanced_static_meshes')} "
                       f"nanite={m.get_editor_property('used_with_nanite')} blend={m.get_editor_property('blend_mode')}")
for k, v in seen.items():
    if v:
        unreal.log(f"PROBE CHAIN [{len(v)}] {k}  e.g. {v[:3]}")
