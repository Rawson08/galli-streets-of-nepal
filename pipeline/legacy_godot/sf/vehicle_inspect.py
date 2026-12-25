try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted read-only Blender inspection of staged glTF data.
import bpy, json, pathlib
from mathutils import Vector
OUT = pathlib.Path(gp("@ws/_bmad-output/v6/codex_jobs/sf"))
OUT.mkdir(parents=True, exist_ok=True)
IDS = ['027c4f62a76e402c8540e3e7670b583e','06fac75c72ed4780a19034447c81e72c','450785278df149f6be5127fb2f911688','4daaa992332f43419f85783a120cea44','6e723690d42748ad9887ce2d7dfa1acc','704a942b531846bfbbfa067c24d501a5','89ad68e33d884b4bbefec619eae3fb70','940e4bfa9ab14c6cb3a6c5b0199564f1','9c94e65aa7eb494a953e5c506d1287b2','52c926f621ff4d61a2fb66a9160b3c91','b4de261f3ad94b1c8d91070fbdca3d08','d0543f928aea4cf592e31d7cce9d1bd5']
def box(coords):
    lo = [min(p[k] for p in coords) for k in range(3)]
    hi = [max(p[k] for p in coords) for k in range(3)]
    return {'lo':lo,'hi':hi,'size':[hi[k]-lo[k] for k in range(3)],'center':[(hi[k]+lo[k])/2 for k in range(3)]}
results = []
for uid in IDS:
    # Keep earlier imported data in memory; unlink objects only, no file operations.
    for obj in list(bpy.context.scene.objects):
        bpy.context.scene.collection.objects.unlink(obj) if obj.name in bpy.context.scene.collection.objects else None
    old = set(bpy.data.objects)
    p = pathlib.Path(gp("@ws/assets_staging/sketchfab")) / uid
    meta = json.loads((p/'meta.json').read_text(encoding='utf-8'))
    bpy.ops.import_scene.gltf(filepath=str(p/'extracted/scene.gltf'))
    objects = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']
    allpts = []; parts = []
    for obj in objects:
        mesh = obj.data
        coords = [obj.matrix_world @ v.co for v in mesh.vertices]
        allpts.extend(coords)
        # Find connected components by actual edge connectivity.
        adjacent = [[] for _ in mesh.vertices]
        for e in mesh.edges:
            a,b = e.vertices; adjacent[a].append(b); adjacent[b].append(a)
        seen = set(); comps = []
        for v in range(len(mesh.vertices)):
            if v in seen: continue
            q=[v]; seen.add(v); indices=[]
            while q:
                n=q.pop(); indices.append(n)
                for k in adjacent[n]:
                    if k not in seen: seen.add(k);q.append(k)
            if len(indices)>=8:
                comp=box([coords[k] for k in indices]);comp['vertices']=len(indices);comps.append(comp)
        part=box(coords);part['name']=obj.name;part['vertices']=len(coords);part['materials']=[m.name if m else None for m in mesh.materials];part['components']=sorted(comps,key=lambda c:-c['vertices']);parts.append(part)
    result={'uid':uid,'name':meta['name'],'blender_axes':'X,Y horizontal; Z up. glTF axes equal Blender X,Z,-Y.','bounds':box(allpts),'parts':parts}
    results.append(result)
    print('SF',meta['name'],json.dumps(result['bounds']))
(OUT/'vehicle_inspection.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('SF_INSPECTION_DONE',len(results))
