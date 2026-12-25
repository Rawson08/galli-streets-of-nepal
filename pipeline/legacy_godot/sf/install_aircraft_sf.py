try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: local integration writes are backed up once before any existing file changes.
from pathlib import Path
import shutil,re
BASE=Path(gp("@ws"));MAIN=BASE/'galli-prototype'
def backup(p):
    dest=BASE/'backups'/(str(p.relative_to(BASE)).replace('\\','__').replace('/','__')+'_2026-10-11_pre-sf')
    if not dest.exists():shutil.copy2(p,dest)
p=MAIN/'scripts/aircraft/aircraft.gd';backup(p);s=p.read_text(encoding='utf-8')
s=s.replace('const AT := preload("res://scripts/aircraft/air_types.gd")','const AT := preload("res://scripts/aircraft/air_types.gd")\nconst SfModels := preload("res://scripts/aircraft/sf_models.gd") # cx-sf')
s=s.replace('var ps := scene_for(D.model)\n\tif ps == null:', 'var procedural := scene_for(D.model) # cx-sf: keep the original resource and anchors.\n\tvar ps := SfModels.scene_for(D.model, type)\n\tvar sf_loaded := ps != null\n\tif not sf_loaded:\n\t\tps = procedural\n\tif ps == null:')
s=s.replace('var inst: Node3D = ps.instantiate()\n\tmodel.add_child(inst)', 'var inst: Node3D = ps.instantiate()\n\tif sf_loaded: # cx-sf\n\t\tSfModels.anchors_from(procedural, inst)\n\tmodel.add_child(inst)')
s=s.replace('mi.material_override = mat if mi.name != "glass" else glass_material()', 'if not sf_loaded: # cx-sf: retain prepared neutral PBR materials and cockpit textures.\n\t\t\t\tmi.material_override = mat if mi.name != "glass" else glass_material()')
p.write_text(s,encoding='utf-8')
p=MAIN/'assets/aircraft/CREDITS.md';backup(p);s=p.read_text(encoding='utf-8')
s=s.replace('## 3D models — original work, CC0','## Procedural fallback 3D models — original work, CC0 # cx-sf')
credits=(BASE/'assets_staging/sketchfab/CREDITS.md').read_text(encoding='utf-8')
ids=['76cf31c232bf4514ab1794d28a2b0ee1','ab981d28f7124a489cd1b1992b2e467b','0e34ef43107b4917b1dd0c25a6e56a5c','e104f0a64da5499d9b8b9d60dc896cf8','07db4b58036042caae1b2a5a8487d256']
paragraphs=[p for p in credits.split('\n\n') if any(uid in p for uid in ids)]
s+='\n\n## Integrated Sketchfab airframes # cx-sf\n\n'+ '\n\n'.join(paragraphs)+'\n\nAdaptations: metre-scale geometry, +Z forward, independent rotor/prop and control-surface pivots, neutral exterior paint, blue police variant, shortened mast/deck and army tail to the existing strike envelope, landing gear aligned to existing spring contacts, merged draw calls and decimated distant LOD. The Mi-8-family asset represents the army transport class and is not an exact Mi-17. All flight forces, type constants, masses and collision shapes remain unchanged. Original root-level GLBs remain fallback resources.\n'
p.write_text(s,encoding='utf-8')
print('cx-sf aircraft hook and five exact source credit paragraphs installed')
