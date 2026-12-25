try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted, data-only inspection. Run with Blender --disable-autoexec.
import bpy, json
from pathlib import Path
from mathutils import Vector
BASE = Path(gp("@ws"))
IDS = {'heli_light':'76cf31c232bf4514ab1794d28a2b0ee1','heli_army':'ab981d28f7124a489cd1b1992b2e467b','atr':'0e34ef43107b4917b1dd0c25a6e56a5c','atr_low':'1e1a7186f7444d288675262fcee44744','twin_otter':'62272b3249514ac79ea73a1748ef694f','trainer':'e104f0a64da5499d9b8b9d60dc896cf8','gyro':'07db4b58036042caae1b2a5a8487d256'}
out = {}
for typ,uid in IDS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(BASE/'assets_staging/sketchfab'/uid/'extracted/scene.gltf'))
    rows=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        lo=[min(p[i] for p in pts) for i in range(3)]
        hi=[max(p[i] for p in pts) for i in range(3)]
        rows.append({'name':o.name,'parent':o.parent.name if o.parent else '', 'min':lo,'max':hi,'origin':list(o.matrix_world.translation),'tris':sum(len(p.vertices)-2 for p in o.data.polygons),'materials':[m.name if m else '' for m in o.data.materials]})
    out[typ]=rows
(BASE/'_bmad-output/v6/codex_jobs/sf').mkdir(parents=True,exist_ok=True)
(BASE/'_bmad-output/v6/codex_jobs/sf/aircraft_source_geometry.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
