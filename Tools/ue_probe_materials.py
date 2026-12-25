"""Probe: print the parameters of the engine/template material instances the world build uses as parents
(Building pack, VehicleTemplate landscape, LevelPrototyping grid).

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_probe_materials.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal

paths = [
    "/Game/Building/Materials/MI_Land", "/Game/Building/Materials/MI_Road", "/Game/Building/Materials/MI_StdOpaque_Concrete_Road",
    "/Game/Building/Materials/MI_StdOpaque_Concrete", "/Game/Building/Materials/MI_StdOpaque_Concrete_Ground",
    "/Game/Building/Materials/MI_Simple_Color", "/Game/Building/Materials/MI_Roof", "/Game/Building/Materials/MI_Water",
    "/Game/Building/Materials/MI_WaterPond", "/Game/Building/Materials/MI_Simple_Glass_Inst",
    "/Game/VehicleTemplate/Materials/M_Landscape", "/Game/VehicleTemplate/Materials/M_Landscape_A",
    "/Game/LevelPrototyping/Materials/MI_PrototypeGrid_Gray",
]
mel = unreal.MaterialEditingLibrary
for p in paths:
    m = unreal.load_asset(p)
    if not m:
        unreal.log_warning(f"PROBE missing {p}")
        continue
    parent = m.get_editor_property("parent").get_path_name() if isinstance(m, unreal.MaterialInstance) else "-"
    vec = mel.get_vector_parameter_names(m)
    sca = mel.get_scalar_parameter_names(m)
    tex = mel.get_texture_parameter_names(m)
    unreal.log(f"PROBE {p} ({m.get_class().get_name()}) parent={parent} vec={list(vec)} scalar={list(sca)} tex={list(tex)}")
for a in unreal.EditorAssetLibrary.list_assets("/Game/LevelPrototyping/Materials", recursive=True):
    unreal.log(f"PROBE LP {a}")
for a in unreal.EditorAssetLibrary.list_assets("/Water/Materials", recursive=False):
    unreal.log(f"PROBE WATER {a}")
