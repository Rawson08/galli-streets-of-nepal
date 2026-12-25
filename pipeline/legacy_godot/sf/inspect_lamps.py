try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted lamp geometry / source UV evidence, glTF data only.
import bpy,json,pathlib
from mathutils import Vector,Matrix
cfgs=[('pulsar150','06fac75c72ed4780a19034447c81e72c',-1,1.33,(1.18,1.53,1.2),(6.583,1.544,1.192)),('cb125r','450785278df149f6be5127fb2f911688',1,1.36,(1.660,0,-.503),(-1.686,0,-.451))]
out=[]
for name,uid,forward,wb,front,rear in cfgs:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=gp("@ws/assets_staging/sketchfab") + "/"+uid+'/extracted/scene.gltf')
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];pp=[o.matrix_world@v.co for o in objs for v in o.data.vertices];zlo=min(p.z for p in pp)
 center=Vector(((front[0]+rear[0])/2,(front[1]+rear[1])/2,0));scale=wb/abs(front[0]-rear[0]);rot=Matrix(((0,-1,0),(1,0,0),(0,0,1))) if forward==-1 else Matrix(((0,1,0),(-1,0,0),(0,0,1)))
 records=[]
 for obj in objs:
  mesh=obj.data
  for poly in mesh.polygons:
   if not mesh.uv_layers.active:continue
   uv=sum((mesh.uv_layers.active.data[i].uv for i in poly.loop_indices),Vector((0,0)))/len(poly.loop_indices)
   pos=sum((obj.matrix_world@mesh.vertices[i].co for i in poly.vertices),Vector())/len(poly.vertices)
   p=rot@(pos-center)*scale;p.z=(pos.z-zlo)*scale;game=Vector((p.x,p.z,-p.y+.02));mat=mesh.materials[poly.material_index].name
   if (game.z>.40 and .65<game.y<1.05) or (game.z<-.55 and game.y>.65):
    records.append({'object':obj.name,'material':mat,'pos':[round(a,4) for a in game],'uv_top':[round(uv.x,4),round(1-uv.y,4)],'area':round(poly.area*scale*scale,6)})
 out.append({'name':name,'faces':records})
pathlib.Path(gp("@ws/_bmad-output/v6/codex_jobs/sf/lamp_source_faces.json")).write_text(json.dumps(out,indent=2))
print('LAMP_INSPECT_DONE',[(x['name'],len(x['faces'])) for x in out])
