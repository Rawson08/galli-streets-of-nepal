try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted asset conversion; imported downloads are data, never Python.
import bpy, json, pathlib, shutil
from mathutils import Vector, Matrix
ROOT = pathlib.Path(gp("@ws"))
items = [('tank', 'b4de261f3ad94b1c8d91070fbdca3d08', 1.3, (.025,.025,.028,1)),
         ('tank_500', '52c926f621ff4d61a2fb66a9160b3c91', 1.3, (.025,.025,.028,1)),
         ('lpg', 'd0543f928aea4cf592e31d7cce9d1bd5', 0.6, (.55,.025,.015,1))]
report=[]
for name, uid, height, color in items:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source=ROOT/'assets_staging/sketchfab'/uid
    meta=json.loads((source/'meta.json').read_text(encoding='utf-8'))
    assert meta['licence']=='CC Attribution'
    bpy.ops.import_scene.gltf(filepath=str(source/'extracted/scene.gltf'))
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    coords=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
    lo=Vector([min(p[k] for p in coords) for k in range(3)])
    hi=Vector([max(p[k] for p in coords) for k in range(3)])
    scale=height/(hi.z-lo.z)
    origin=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    mat=bpy.data.materials.new('neutral_unbranded'); mat.diffuse_color=color
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=color
    bsdf.inputs['Roughness'].default_value=.65 if name=='lpg' else .48
    bsdf.inputs['Metallic'].default_value=.25 if name=='lpg' else 0
    for o in objs:
        xf=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix.Identity(4)
        for v in o.data.vertices: v.co=(xf@v.co-origin)*scale
        o.data.materials.clear(); o.data.materials.append(mat)
        for f in o.data.polygons: f.material_index=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join(); obj=bpy.context.object;obj.name=name
    out=ROOT/'galli-prototype/assets/vehicles/sf'/name
    out.mkdir(parents=True,exist_ok=True)
    dest=out/'model.glb'
    if dest.exists():
        backup=ROOT/'backups'/f'{name}_model.glb_2026-10-11_pre-sf'
        if not backup.exists(): shutil.copy2(dest,backup)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True)
    report.append({'name':name,'uid':uid,'height':height,'size':[float(x*scale) for x in hi-lo], 'change':'uniform scale, ground origin, neutral material removes branding'})
out=ROOT/'_bmad-output/v6/codex_jobs/sf/props_preparation.json'
out.write_text(json.dumps(report,indent=2),encoding='utf-8')
print('SF_PROPS_DONE',json.dumps(report))
