"""Probe: material instances of the imported Mango tree - parent, base-colour texture, alpha and size
(used to debug leaf transparency).

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_probe_tree.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal
mel = unreal.MaterialEditingLibrary
for a in unreal.EditorAssetLibrary.list_assets("/Game/Butwal/Street/MangoTree", recursive=True):
    o = unreal.load_asset(a)
    if isinstance(o, unreal.MaterialInstance):
        t = mel.get_material_instance_texture_parameter_value(o, "BaseColorTexture")
        unreal.log(f"PROBE {o.get_name()} parent={o.get_editor_property('parent').get_name()} tex={t.get_name() if t else None} "
                   f"tex_has_alpha={t.get_editor_property('compression_no_alpha') is False if t else None} size={t.blueprint_get_size_x() if t else None}")

