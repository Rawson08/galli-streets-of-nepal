"""Probe: for every generated facade mesh under /Game/Butwal/Facades log triangles, Nanite flag, material slot count
and size - a quick sanity check after a world build.

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_probe_facade.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal
for a in unreal.EditorAssetLibrary.list_assets("/Game/Butwal/Facades", recursive=True):
    o = unreal.load_asset(a)
    if isinstance(o, unreal.StaticMesh):
        ns = o.get_editor_property("nanite_settings")
        b = o.get_bounding_box()
        unreal.log(f"PROBE {o.get_name()} tris={o.get_num_triangles(0)} nanite={ns.enabled} slots={len(o.get_editor_property('static_materials'))} size=({b.max.x-b.min.x:.0f},{b.max.y-b.min.y:.0f},{b.max.z-b.min.z:.0f})")
