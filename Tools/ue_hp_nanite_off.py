"""One-off fix: turn Nanite OFF on the Fab "HighPoly Tree Model" mesh (SM_HP_Tree) and log its materials.
Needs Content/HighPoly_Tree_Model (Fab, see docs/GETTING_CONTENT.md).

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_hp_nanite_off.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal
hp = unreal.load_asset("/Game/HighPoly_Tree_Model/Meshes/SM_HP_Tree")
ns = hp.get_editor_property("nanite_settings")
ns.enabled = False
hp.set_editor_property("nanite_settings", ns)
unreal.EditorAssetLibrary.save_loaded_asset(hp)
mats = [m.material_interface.get_path_name() if m.material_interface else None for m in hp.get_editor_property("static_materials")]
unreal.log(f"PROBE nanite off; materials {mats}")
