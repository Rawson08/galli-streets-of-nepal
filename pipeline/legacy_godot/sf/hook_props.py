try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: localized prop hooks; every edited existing file is backed up first.
import pathlib, shutil
ROOT=pathlib.Path(gp("@ws"));PROJECT=ROOT/'galli-prototype'
def edit(rel, changes):
    p=PROJECT/rel; text=p.read_text(encoding='utf-8')
    backup=ROOT/'backups'/f'{p.name}_2026-10-11_pre-sf'
    if not backup.exists(): shutil.copy2(p,backup)
    for old,new in changes:
        assert old in text,(rel,old)
        text=text.replace(old,new)
    p.write_text(text,encoding='utf-8',newline='\n')
edit('scripts/world.gd',[
 ('var interiors =', 'var sf_props = preload("res://scripts/sf_props.gd").new() # cx-sf\nvar interiors ='),
 ('\t\t\tadd_cyl(p.x, top, p.y, 0.65, 1.3, Color("#1c1c1c") if R() < 0.8 else Color("#2b59c3"))', '\t\t\tvar tank_color := Color("#1c1c1c") if R() < 0.8 else Color("#2b59c3") # cx-sf: preserve RNG draw\n\t\t\tif not sf_props.tank(Vector3(p.x, top, p.y), tank_color): # cx-sf\n\t\t\t\tadd_cyl(p.x, top, p.y, 0.65, 1.3, tank_color)'),
 ('\t\tadd_cyl(p.x, h, p.y, 0.65, 1.3, Color("#1c1c1c") if R() < 0.8 else Color("#2b59c3"))','\t\tvar tank_color := Color("#1c1c1c") if R() < 0.8 else Color("#2b59c3") # cx-sf: preserve RNG draw\n\t\tif not sf_props.tank(Vector3(p.x, h, p.y), tank_color): # cx-sf\n\t\t\tadd_cyl(p.x, h, p.y, 0.65, 1.3, tank_color)'),
 ('\tinteriors.finalize(root)', '\tsf_props.build(root) # cx-sf: independent of batched-world cache\n\tinteriors.finalize(root)')])
edit('scripts/sim.gd', [('\t\t"lpg":\n\t\t\tmb.prim', '\t\t"lpg":\n\t\t\tvar sf_mesh := preload("res://scripts/sf_props.gd").mesh_for("lpg") # cx-sf\n\t\t\tif sf_mesh != null:\n\t\t\t\treturn [sf_mesh, Vector3(0.34, 0.6, 0.34), 0.3, 30.0] # cx-sf: 14kg household cylinder\n\t\t\tmb.prim')])
edit('scripts/world_cache.gd', [('a == "--no-interiors":','a == "--no-interiors" or a == "--no-sf": # cx-sf: fallback tanks change cached geometry')])
p=ROOT/'tools/sf/prepare_props.py';backup=ROOT/'backups/prepare_props.py_2026-10-11_pre-sf'
if not backup.exists():shutil.copy2(p,backup)
p.write_text(p.read_text(encoding='utf-8').replace("'d0543f928aea4cf592e31d7cce9d1bd5', 1.0", "'d0543f928aea4cf592e31d7cce9d1bd5', 0.6"),encoding='utf-8')
