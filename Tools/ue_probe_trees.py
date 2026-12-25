"""Probe: check which engine-plugin tree meshes exist (PCGBiomeSample, ProceduralVegetationEditor samples) and
log their size, Nanite flag and triangle count.

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_probe_trees.py"
Output: lines starting with "PROBE" in the log.
"""
import unreal
for p in ["/PCGBiomeSample/Meshes/PCG_Tree_01", "/PCGBiomeSample/Meshes/PCG_Tree_02",
          "/ProceduralVegetationEditor/SampleAssets/StarterContent/DeciduousTree_01/PVE_Sample_Deciduous_Tree_01",
          "/ProceduralVegetationEditor/SampleAssets/StarterContent/DeciduousTree_01/PVE_Deciduous_Tree_01",
          "/ProceduralVegetationEditor/SampleAssets/StarterContent/Deciduous_Shrub_01/PVE_Sample_Deciduous_Shrub_01",
          "/ProceduralVegetationEditor/SampleAssets/StarterContent/Plant_01/PVE_Sample_Plant_01"]:
    a = unreal.load_asset(p)
    if not a:
        unreal.log(f"PROBE missing {p}"); continue
    info = a.get_class().get_name()
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounding_box()
        info += f" size_cm={b.max - b.min} nanite={a.get_editor_property('nanite_settings').enabled} tris={a.get_num_triangles(0)}"
    unreal.log(f"PROBE {p}: {info}")
for p in unreal.EditorAssetLibrary.list_assets("/PCGBiomeSample/Meshes", recursive=True):
    unreal.log(f"PROBE MESHDIR {p}")
