"""Diagnostic: import Data/axis_test.glb into /Game/Butwal/Test and log its bounding box, to verify the
glTF -> UE axis/scale convention (X = north, Y = east, cm).

Run headless (from the repo root, PowerShell):
  & "$env:GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PWD/GalliPoC.uproject" -run=pythonscript -script="$PWD/Tools/ue_axis_test.py"
Output: lines starting with "PROBE" in the log.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import unreal
t = unreal.AssetImportTask(); t.filename = gp("Data/axis_test.glb"); t.destination_path = "/Game/Butwal/Test"; t.automated = True; t.replace_existing = True; t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
for a in unreal.EditorAssetLibrary.list_assets("/Game/Butwal/Test", recursive=True):
    m = unreal.load_asset(a)
    if isinstance(m, unreal.StaticMesh):
        b = m.get_bounding_box()
        unreal.log(f"PROBE {m.get_name()} min ({b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f}) max ({b.max.x:.0f},{b.max.y:.0f},{b.max.z:.0f})")
