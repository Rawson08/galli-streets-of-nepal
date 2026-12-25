try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted offline glTF adaptation. Never executes content from staging.
import bpy, pathlib, json, math, sys, shutil
from mathutils import Vector, Matrix
sys.path.insert(0, gp("@ws/galli-prototype/tools/vehicles"))
import vgen
ROOT=pathlib.Path(gp("@ws/galli-prototype"))
LOG=pathlib.Path(gp("@ws/_bmad-output/v6/codex_jobs/sf"))
BACK=pathlib.Path(gp("@ws/backups"))
CONFIGS=[
 {'name':'viking','uid':'4daaa992332f43419f85783a120cea44','kind':'bus','length':11.3,'front':-1,'axis':1,
  'hubs':[(-1.0,-3.222,.334,.50),(1.03,-3.222,.334,.50),(-1.014,3.122,.24,.442),(1.014,3.122,.24,.442)]},
 {'name':'tata_bus','uid':'89ad68e33d884b4bbefec619eae3fb70','kind':'bus','length':8.5,'front':-1,'axis':1,
  'hubs':[(-1.015,-2.225,.336,.382),(1.027,-2.219,.337,.382),(-1.015,1.307,.355,.382),(1.027,1.319,.355,.382)]},
 {'name':'pulsar150','uid':'06fac75c72ed4780a19034447c81e72c','kind':'bike','variant':'commuter150','wb':1.33,'front':-1,'axis':0,
  'hubs':[(1.18,1.53,1.2,1.20),(6.583,1.544,1.192,1.192)]},
 {'name':'cb125r','uid':'450785278df149f6be5127fb2f911688','kind':'bike','variant':'sport','wb':1.36,'front':1,'axis':0,
  'hubs':[(1.660,0,-.503,.726),(-1.686,0,-.451,.778)]},
]
def backup(p):
 if p.exists():
  dest=BACK/(str(p.relative_to(ROOT)).replace('\\','__').replace('/','__')+'_2026-10-11_pre-sf')
  if not dest.exists(): shutil.copy2(p,dest)
def bounds(pts):
 return Vector([min(p[k] for p in pts) for k in range(3)]),Vector([max(p[k] for p in pts) for k in range(3)])
def components(mesh):
 # Weld UV/material split vertices only for component recognition, retaining authored faces.
 parent=list(range(len(mesh.vertices))); coord={}
 def find(i):
  while parent[i]!=i: parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b): parent[find(a)]=find(b)
 for v in mesh.vertices:
  key=tuple(round(a,5) for a in v.co)
  if key in coord: union(v.index,coord[key])
  else: coord[key]=v.index
 for e in mesh.edges:union(*e.vertices)
 groups={}
 for p in mesh.polygons:groups.setdefault(find(p.vertices[0]),[]).append(p)
 return list(groups.values())
def source_color(mat,poly,mesh):
 color=tuple(mat.diffuse_color[:3]) if mat else (.5,.5,.5)
 if mat and mat.use_nodes:
  bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if bs:
   color=tuple(bs.inputs['Base Color'].default_value[:3])
   link=bs.inputs['Base Color'].links
   tex=link[0].from_node if link else None
   if tex and tex.type=='TEX_IMAGE' and tex.image and mesh.uv_layers.active:
    uv=sum((mesh.uv_layers.active.data[i].uv for i in poly.loop_indices),Vector((0,0)))/len(poly.loop_indices)
    image=tex.image;w,h=image.size
    if w and h:
     px=image.pixels;off=(min(h-1,int((uv.y%1)*h))*w+min(w-1,int((uv.x%1)*w)))*4
     color=tuple(px[off:off+3])
 return color
def swatch(mat,poly,mesh,kind,pos,part,model_name):
 name=mat.name.lower() if mat else ''
 c=source_color(mat,poly,mesh);high=max(c);low=min(c)
 if part.startswith('wheel'):
  return 'alu' if high>.24 else 'tyre'
 # cx-sf: the source atlases identify actual lens faces, not a bike-wide brightness threshold.
 if kind=='bike' and mesh.uv_layers.active:
  uv=sum((mesh.uv_layers.active.data[i].uv for i in poly.loop_indices),Vector((0,0)))/len(poly.loop_indices)
  u,v=uv.x,1-uv.y
  if model_name=='cb125r' and name=='texture':
   if .307<u<.638 and .096<v<.418 and pos.z>.40 and .65<pos.y<1.05:return 'headlight'
   if .307<u<.473 and 0<v<.096 and pos.z<-.55 and pos.y>.65:return 'taillight'
  if model_name=='pulsar150' and 'pulsar_150_front' in name:
   if ((u-.49)/.115)**2+((v-.702)/.053)**2<1 and pos.z>.45 and .65<pos.y<1.0:return 'headlight'
 if 'glass' in name or name in ['bus_window','bus_side_window','material.006']:return 'glass_dark'
 if 'pulsar_150_front' in name or ('pulsar_150' in name and not ('speedo' in name or 'cap' in name)):return 'paint'
 if 'speedo' in name:return 'gauge'
 if c[0]>c[1]*2 and c[0]>c[2]*2 and c[0]>.15:return 'taillight' if kind=='bus' and pos.z<0 else 'paint'
 if high-low>.08 and high>.12:return 'paint' if kind=='bike' else 'paint2'
 if high>.68:return 'headlight' if pos.z>2 and pos.y<1.4 else ('paint' if kind=='bus' else 'alu')
 if high>.24:return 'paint' if kind=='bus' else 'gunmetal'
 if high>.07:return 'glass_dark' if kind=='bus' and pos.y>1.5 else 'plastic'
 return 'tyre' if pos.y<.7 else 'black'
def make(name,faces,pivot):
 verts=[];polys=[];cells=[];normals=[]
 for pp,cell,nn in faces:
  off=len(verts);verts.extend([p-pivot for p in pp]);polys.append(tuple(range(off,off+len(pp))));cells.append(cell)
  normals.extend(nn)
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],polys);mesh.update()
 obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj);obj.location=pivot
 uv=mesh.uv_layers.new(name='sf_palette')
 mats={}
 for p,cell in zip(mesh.polygons,cells):
  if cell not in mats:
   mat=bpy.data.materials.new('sf_'+cell);mat.diffuse_color=(*vgen.CELLS[cell][2],1);mesh.materials.append(mat);mats[cell]=len(mesh.materials)-1
  p.material_index=mats[cell];p.use_smooth=True
  for i in p.loop_indices:uv.data[i].uv=vgen.cell_uv(cell)
 mesh.normals_split_custom_set(normals)
 return obj
report=[];manifest={}
# cx-sf: targeted rebuilds avoid reimporting unrelated buses while the test queue runs.
selected=next((a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--models=')),None)
for cfg in CONFIGS:
 if selected and cfg['name'] not in selected:continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 source=pathlib.Path(gp("@ws/assets_staging/sketchfab"))/cfg['uid']
 meta=json.loads((source/'meta.json').read_text(encoding='utf-8'))
 bpy.ops.import_scene.gltf(filepath=str(source/'extracted/scene.gltf'))
 original=[o for o in bpy.context.scene.objects if o.type=='MESH']
 allpts=[o.matrix_world@v.co for o in original for v in o.data.vertices];lo,hi=bounds(allpts)
 axis=cfg['axis'];front=cfg['front'];hubs=[Vector(h[:3]) for h in cfg['hubs']]
 scale=cfg['length']/(hi[axis]-lo[axis]) if cfg['kind']=='bus' else cfg['wb']/abs(hubs[0][axis]-hubs[1][axis])
 if axis==1:
  rot=Matrix.Identity(3) if front==-1 else Matrix(((-1,0,0),(0,-1,0),(0,0,1)))
 else:
  rot=Matrix(((0,-1,0),(1,0,0),(0,0,1))) if front==-1 else Matrix(((0,1,0),(-1,0,0),(0,0,1)))
 center=(lo+hi)/2
 if cfg['kind']=='bike':center[axis]=(hubs[0][axis]+hubs[1][axis])/2;center[1]=sum(p.y for p in hubs)/2
 def norm(p):
  q=rot@(p-center);q*=scale;q.z=(p.z-lo.z)*scale
  if cfg['kind']=='bike':q.y-=.02
  return q
 # Blender destination (x, backward, up); exporter yields Godot x, up, forward.
 nh=[norm(p) for p in hubs];groups={};counts={}
 for obj in original:
  mesh=obj.data;world=[obj.matrix_world@v.co for v in mesh.vertices]
  normal_rot=rot@obj.matrix_world.to_3x3().inverted().transposed()
  for component in components(mesh):
   vi=set(i for p in component for i in p.vertices);pts=[world[i] for i in vi];cl,ch=bounds(pts);part='body'
   for i,hub in enumerate(hubs):
    rad=cfg['hubs'][i][3];radial=[axis,2];other=1-axis
    inside=all(math.hypot(p[axis]-hub[axis],p.z-hub.z)<rad*1.10 for p in pts)
    if inside and ch[other]-cl[other]<rad*1.1 and abs((cl[other]+ch[other])/2-hub[other])<rad*.7:
     part=('wheel_f' if i==0 else 'wheel_r') if cfg['kind']=='bike' else ['wheel_fl','wheel_fr','wheel_rl','wheel_rr'][i];break
   if cfg['kind']=='bike' and part=='body':
    qlo,qhi=bounds([norm(p) for p in pts]);q=(qlo+qhi)/2
    # Whole connected fork/cowl/bar pieces forward of the tank, never cut the main frame.
    if q.y<-.24 and qhi.y-qlo.y<.65 and qhi.z>.45:part='steer'
   # Isolated front bus signs, operator lettering, badges and plates are removed by neutral paint.
   for poly in component:
    pp=[norm(world[i]) for i in poly.vertices];pos=sum(pp,Vector())/len(pp);gamepos=Vector((pos.x,pos.z,-pos.y))
    mat=mesh.materials[poly.material_index] if poly.material_index<len(mesh.materials) else None
    cell=swatch(mat,poly,mesh,cfg['kind'],gamepos,part,cfg['name'])
    nn=[(normal_rot@mesh.corner_normals[i].vector).normalized() for i in poly.loop_indices]
    groups.setdefault(part,[]).append((pp,cell,nn));counts[part]=counts.get(part,0)+len(pp)-2
 exported=[]
 for part,faces in groups.items():
  pivot=Vector()
  if part.startswith('wheel'):
   wi=(0 if part=='wheel_f' else 1) if cfg['kind']=='bike' else ['wheel_fl','wheel_fr','wheel_rl','wheel_rr'].index(part)
   pivot=nh[wi].copy()
   wl,wh=bounds([p for pp,_,_ in faces for p in pp]);radius=(wh.z-wl.z)/2
   delta=-wl.z
   faces=[([p+Vector((0,0,delta)) for p in pp],cell,nn) for pp,cell,nn in faces]
   groups[part]=faces;pivot=Vector(((wl.x+wh.x)/2,(wl.y+wh.y)/2,radius));nh[wi]=pivot
  elif part=='steer':
   rake=.45 if cfg['name']=='pulsar150' else .43;f=nh[0];pivot=f+Vector((0,math.sin(rake)*.7+.04,math.cos(rake)*.7))
  obj=make(part,faces,pivot);exported.append(obj)
  # Limit high detail source to the established deformation budget.
  limit=18000 if part=='body' and cfg['kind']=='bus' else (9500 if part=='body' else 2000 if part.startswith('wheel') else 5000)
  if counts[part]>limit:
   bpy.context.view_layer.objects.active=obj;mod=obj.modifiers.new('sf_budget','DECIMATE');mod.ratio=limit/counts[part];bpy.ops.object.modifier_apply(modifier=mod.name)
 if cfg['kind']=='bus':
  for row in range(8 if cfg['name']=='viking' else 6):
   for side in [-1,1]:
    e=bpy.data.objects.new('seat_%d_%s'%(row,'r' if side<0 else 'l'),None);bpy.context.scene.collection.objects.link(e)
    e.location=(side*.62,(-cfg['length']*.35+row*.85),1.28 if cfg['name']=='viking' else 1.05);exported.append(e)
 # Merged decimated distant representations include wheels, so animated high-detail meshes can hide.
 for ln,target in [('lod1',4000 if cfg['kind']=='bus' else 2400),('lod2',800 if cfg['kind']=='bus' else 600)]:
  lod=make(ln,[f for fs in groups.values() for f in fs],Vector());exported.append(lod)
  bpy.context.view_layer.objects.active=lod;mod=lod.modifiers.new('sf_lod','DECIMATE');mod.ratio=min(1,target/sum(counts.values()));bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.ops.object.select_all(action='DESELECT')
 for o in exported:o.select_set(True)
 out=ROOT/'assets/vehicles/sf'/cfg['name']/'model.glb';out.parent.mkdir(parents=True,exist_ok=True);backup(out)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_animations=False)
 nlo,nhi=bounds([norm(p) for p in allpts]);dim=nhi-nlo
 entry={'uid':cfg['uid'],'name':meta['name'],'path':str(out.relative_to(ROOT)),'counts_before_lod':counts,'dimensions_xyz':[dim.x,dim.z,dim.y],'wheel_hubs_game':[[p.x,p.z,-p.y] for p in nh],'wheel_radius':[h[3]*scale for h in cfg['hubs']],'scale':scale,'limitations':'Doors are fixed; no safe independently authored door panels. Neutral shared swatches replace original textures and signs.'}
 report.append(entry)
 if cfg['kind']=='bus':manifest['sf_'+cfg['name']]={'w':2.5 if cfg['name']=='viking' else 2.4,'l':cfg['length'],'cls':'bus','file':'sf/'+cfg['name']+'/model.glb','paint2':'#e4e2db','sf':True}
 print('SF_PREPARED',cfg['name'],json.dumps(entry))
LOG.mkdir(parents=True,exist_ok=True)
if selected:
 report_path=LOG/'vehicle_prepared.json'
 if report_path.exists():
  previous=json.loads(report_path.read_text(encoding='utf-8'));report=[r for r in previous if pathlib.Path(r['path']).parent.name not in selected]+report
(LOG/'vehicle_prepared.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if not selected:(LOG/'vehicle_manifest_entries.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
