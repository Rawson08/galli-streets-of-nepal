try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: inspect connected geometry only; no downloaded scripts are executed.
import bpy, bmesh, json
from pathlib import Path
from mathutils import Vector
BASE=Path(gp("@ws"))
out={}
for typ,uid in {'gyro':'07db4b58036042caae1b2a5a8487d256','twin_otter':'62272b3249514ac79ea73a1748ef694f'}.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(BASE/'assets_staging/sketchfab'/uid/'extracted/scene.gltf'))
    rows=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.00001)
        seen=set()
        for v in bm.verts:
            if v in seen:continue
            stack=[v];seen.add(v); comp=[]
            while stack:
                a=stack.pop();comp.append(a)
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b not in seen:seen.add(b);stack.append(b)
            if len(comp)<6:continue
            lo=[min(v.co[i] for v in comp) for i in range(3)];hi=[max(v.co[i] for v in comp) for i in range(3)]
            rows.append({'object':o.name,'vertices':len(comp),'min':lo,'max':hi})
        bm.free()
    out[typ]=rows
(BASE/'_bmad-output/v6/codex_jobs/sf/aircraft_components.json').write_text(json.dumps(out,indent=2))
