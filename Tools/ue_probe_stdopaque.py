"""Probe: dump scalar / vector / texture parameters of the pastel wall material and its StdOpaque parent.

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_probe_stdopaque.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal
mel = unreal.MaterialEditingLibrary
for p in ["/Game/Butwal/Materials/MI_Galli_WallPastel0", "/Game/Building/Materials/MI_StdOpaque_Concrete"]:
    m = unreal.load_asset(p)
    for n in mel.get_scalar_parameter_names(m):
        unreal.log(f"PROBE {p.rsplit('/',1)[1]} {n} = {mel.get_material_instance_scalar_parameter_value(m, n)}")
    for n in mel.get_vector_parameter_names(m):
        unreal.log(f"PROBE {p.rsplit('/',1)[1]} {n} = {mel.get_material_instance_vector_parameter_value(m, n)}")
    for n in mel.get_texture_parameter_names(m):
        t = mel.get_material_instance_texture_parameter_value(m, n)
        unreal.log(f"PROBE {p.rsplit('/',1)[1]} tex {n} = {t.get_name() if t else None}")
