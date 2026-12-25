"""Original rooftop templates. Blender 5.2; local geometry only; never reads a UE project.
Run: blender --background --factory-startup --threads 4 --python source/generate_rooftops.py
Existing original Galli tank source is a read-only rebuild dependency (see provenance).
"""
import bpy, bmesh, math, json, hashlib, sys
from pathlib import Path
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[1]
OLD=Path(r'Art/dot/Galli_Connections_v006_r2/Galli_Connections_v006')
for p in ('exports','qa','previews'): (ROOT/p).mkdir(exist_ok=True)
assert not (ROOT/'Rooftop_Assets_v001.blend').exists(), 'Refusing existing release'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
COL=bpy.data.collections.new('01_ROOFTOP_EXPORTS_IDENTITY');scene.collection.children.link(COL)
palette={'Concrete':(.43,.42,.39,1),'Metal':(.19,.22,.24,1),'Frame':(.07,.10,.12,1),'Glass':(.018,.07,.10,1),'Rebar':(.29,.14,.075,1),'Plastic_Blue':(.025,.19,.48,1),'Plastic_White':(.85,.87,.84,1),'Cord':(.025,.03,.035,1)}
MATS={}
for name,color in palette.items():
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=.65;bs.inputs['Metallic'].default_value=.65 if name in ('Metal','Frame') else 0;MATS[name]=m
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.roles=[]
 def add(self,v,f,role):
  n=len(self.v);self.v.extend(v);self.f.extend(tuple(n+i for i in face) for face in f);self.roles.extend([role]*len(f))
 def box(self,lo,size,role):
  x,y,z=lo;a,b,c=size
  self.add([(x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z),(x,y,z+c),(x+a,y,z+c),(x+a,y+b,z+c),(x,y+b,z+c)],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],role)
 def rod(self,a,b,r,role,n=12):
  a,b=Vector(a),Vector(b);d=b-a;assert d.length>1e-8
  rot=d.to_track_quat('Z','Y').to_matrix();v=[tuple(a+rot@Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),h))) for h in (0,d.length) for i in range(n)]
  self.add(v,[tuple(range(n-1,-1,-1)),tuple(n+i for i in range(n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],role)
 def object(self,name,lod):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();ob=bpy.data.objects.new(name,me);COL.objects.link(ob)
  roles=sorted(set(self.roles))
  for r in roles:me.materials.append(MATS[r])
  for p,r in zip(me.polygons,self.roles):p.material_index=roles.index(r)
  # Weld only identical source positions; recompute each closed shell outward.
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  if lod==0 and all(len(f)==4 for f in self.f) and len(self.f)==6:
   mod=ob.modifiers.new('Small inward edge bevel','BEVEL');mod.width=.003;mod.segments=1;bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False)
  # Per-face planar UV0; repeated/overlapping by design, not lightmap UVs.
  uv=me.uv_layers.new(name='UV0')
  for face in me.polygons:
   axis=max(range(3),key=lambda k:abs(face.normal[k]));axes=[k for k in range(3) if k!=axis]
   coords=[me.vertices[me.loops[i].vertex_index].co for i in face.loop_indices]
   lo=[min(v[k] for v in coords) for k in axes];hi=[max(v[k] for v in coords) for k in axes]
   for i,v in zip(face.loop_indices,coords):uv.data[i].uv=tuple((v[k]-lo[j])/max(hi[j]-lo[j],1e-8) for j,k in enumerate(axes))
  ob['units']='metres';ob['illustrative_unverified']=True;ob['source_binding']='none';return ob
def tank(lod,color):
 file=OLD/'exports'/'water_tank_ribbed__r0p58_h1p45_seated_lid.glb'
 assert file.is_file(),file
 assert hashlib.sha256(file.read_bytes()).hexdigest()=='c7ebbbbee74ad454a92e66502398d2245f5d5697e7fb2d32d5b051cf7d32a4a6','Reference version changed'
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(file));new=set(bpy.data.objects)-before;m=Mesh()
 for ob in new:
  if ob.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bm.to_mesh(ob.data);bm.free();ob.data.update()
  omitted=set()
  if lod:
   # Remove only the twelve separate fine grip-rib shells from this SAME v006 source.
   unseen=set(range(len(ob.data.polygons)));edge_faces={}
   for face in ob.data.polygons:
    for edge in face.edge_keys:edge_faces.setdefault(tuple(sorted(edge)),[]).append(face.index)
   removed_shells=0
   while unseen:
    seed=unseen.pop();stack=[seed];group=[]
    while stack:
     i=stack.pop();group.append(i)
     for edge in ob.data.polygons[i].edge_keys:
      for other in edge_faces[tuple(sorted(edge))]:
       if other in unseen:unseen.remove(other);stack.append(other)
    zs=[(ob.matrix_world@ob.data.vertices[k].co).z for i in group for k in ob.data.polygons[i].vertices]
    if 1.475<min(zs)<1.478 and 1.500<max(zs)<1.503:omitted.update(group);removed_shells+=1
   assert removed_shells==12,('Expected twelve v006 grip ribs',removed_shells)
  v=[tuple(ob.matrix_world@p.co) for p in ob.data.vertices]
  for face in ob.data.polygons:
   if face.index in omitted:continue
   role=color if 'plastic' in ob.data.materials[face.material_index].name.lower() else 'Metal'
   m.add([v[i] for i in face.vertices],[tuple(range(len(face.vertices)))],role)
 for ob in new:bpy.data.objects.remove(ob,do_unlink=True)
 return m
def build(kind,lod,param):
 m=Mesh();n=16 if lod==0 else 8
 if kind=='column_stub':m.box((0,0,0),(.3,.3,param),'Concrete')
 elif kind=='column_cap':m.box((0,0,0),(.3,.3,.06),'Concrete')
 elif kind=='rebar_cage':
  for x in (.055,.245):
   for y in (.055,.245):m.rod((x,y,0),(x,y,param),.008,'Rebar',n)
  levels=[.045,param-.045] if lod else [.045,param/2,param-.045]
  for z in levels:
   for a,b in [((.048,.048,z),(.252,.048,z)),((.252,.048,z),(.252,.252,z)),((.252,.252,z),(.048,.252,z)),((.048,.252,z),(.048,.048,z))]:m.rod(a,b,.004,'Rebar',8 if not lod else 4)
 elif kind=='solar_heater':
  # 2 x 1 m collector in its tilted plane, no claimed thermal/pressure design.
  angle=math.radians(35);c,s=math.cos(angle),math.sin(angle)
  def p(x,y,z=0):return (x,y*c-z*s,.25+y*s+z*c)
  def panelbox(x,y,z,w,d,h,role):
   unit=Mesh();unit.box((x,y,z),(w,d,h),role);m.add([p(*v) for v in unit.v],unit.f,role)
  panelbox(0,0,0,2,1,.045,'Frame');panelbox(.045,.045,.045,1.91,.91,.008,'Glass')
  if not lod:
   for x in (.5,1,1.5):panelbox(x-.008,.045,.054,.016,.91,.007,'Metal')
  for x in (.08,1.92):
   a=p(x,.08);b=p(x,.92);m.rod((x,.05,0),a,.026,'Frame',n);m.rod((x,.78,0),b,.026,'Frame',n);m.rod((x,.05,.025),(x,1.10,.025),.026,'Frame',n)
   m.rod((x,.78,.04),(x,.95,.80),.022,'Frame',n)
  m.rod((.08,.95,.80),(1.92,.95,.80),.025,'Frame',n)
  m.rod((.3,.95,1.07),(1.7,.95,1.07),.24,'Metal',32 if not lod else 16)
  for x in (.34,1.66):m.rod((x,.95,.80),(x,.95,.83),.06,'Frame',n)
  for x in (.22,1.78):m.rod(p(x,.92,.035),(x,.95,1.02),.018,'Metal',n)
 elif kind=='canopy':
  # Ground pivot at low-edge left corner. Roof low edge y=0, high edge y=3.
  for x in (.04,3.88):
   for y in (.04,2.88):m.box((x,y,0),(.08,.08,2.14+.2*y),'Frame')
  for y in (.04,2.88):m.box((0,y,2.10+.2*y),(4,.08,.08),'Frame')
  for x in (.04,3.88):m.rod((x,.04,1.65),(x,.48,2.17),.022,'Frame',n);m.rod((x,2.88,2.20),(x,2.48,2.66),.022,'Frame',n)
  steps=80 if not lod else 4;v=[]
  for layer in (0,1):
   for y in (0,3):
    for i in range(steps+1):
     x=4*i/steps;wave=.02*math.cos(i*2*math.pi/4) if not lod else .02
     # LOD1 flat volume preserves overall roof envelope.
     z=(2.2+wave+.2*y+layer*.04) if not lod else (2.18+.2*y+layer*.08)
     v.append((x,y,z))
  q=steps+1;f=[]
  for i in range(steps):f.extend([(i,i+q,i+q+1,i+1),(2*q+i,2*q+i+1,3*q+i+1,3*q+i),(i,i+1,2*q+i+1,2*q+i),(q+i,3*q+i,3*q+i+1,q+i+1)])
  f.extend([(0,2*q,3*q,q),(steps,steps+q,steps+3*q,steps+2*q)]);m.add(v,f,'Metal')
  # Actual low roof corner (top surface at x=0,y=0) is the origin; legs extend below it.
  m.v=[(x,y,z-2.26) for x,y,z in m.v]
 elif kind=='dish':
  m.box((0,0,0),(.3,.3,.035),'Metal');m.rod((.15,.15,.035),(.15,.15,.64),.035,'Frame',n)
  rings=6;segments=40 if not lod else 16;v=[];f=[]
  def pos(r,t,back):
   x=r*math.cos(t);z=r*math.sin(t);y=.14*(1-(r/.4)**2)+back
   return (.15+x,.15+y*math.cos(math.pi/6)+z*math.sin(math.pi/6),.78-y*math.sin(math.pi/6)+z*math.cos(math.pi/6))
  # Two closed bowl skins with center fans and a rim thickness.
  for back in (0,.012):
   v.append(pos(0,0,back))
   for j in range(1,rings+1):
    for i in range(segments):v.append(pos(.4*j/rings,2*math.pi*i/segments,back))
  layer=1+rings*segments
  for side in (0,1):
   off=side*layer
   for i in range(segments):f.append((off,off+1+i,off+1+(i+1)%segments))
   for j in range(rings-1):
    for i in range(segments):a=off+1+j*segments+i;b=off+1+j*segments+(i+1)%segments;f.append((a,b,b+segments,a+segments))
  for i in range(segments):a=1+(rings-1)*segments+i;b=1+(rings-1)*segments+(i+1)%segments;f.append((a,a+layer,b+layer,b))
  m.add(v,f,'Metal');m.rod((.15,.15,.40),(.15,-.40,.88),.018,'Frame',n);m.rod((.15,-.40,.88),(.15,-.33,.88),.035,'Plastic_White',n)
 elif kind=='clothes_frame':
  for x in (0,2.94):
   for y in (0,1.44):m.box((x,y,0),(.06,.06,.025),'Metal')
  for x in (.03,2.97):
   m.rod((x,.75,.025),(x,.75,1.8),.025,'Frame',n);m.rod((x,.03,1.8),(x,1.47,1.8),.025,'Frame',n)
   for y in (.03,1.47):m.rod((x,y,.025),(x,.75,1.10),.016,'Frame',n)
  for y in (.15,.45,.75,1.05,1.35):
   steps=12 if not lod else 4
   for i in range(steps):
    def pt(t):return (.03+2.94*t,y,1.8-.10*4*t*(1-t))
    m.rod(pt(i/steps),pt((i+1)/steps),.005,'Cord',6 if not lod else 4)
 else:raise ValueError(kind)
 return m
specs=[]
for h in (.30,.55,.80):
 tag=f'{h:.2f}'.replace('.','p')
 specs.extend([dict(id=f'column_stub_w0p30_d0p30_h{tag}',kind='column_stub',param=h,nominal=[.3,.3,h],pivot='bottom-left-front concrete corner; cage attaches separately at z=stub height'),dict(id=f'rebar_cage_w0p30_d0p30_h{tag}',kind='rebar_cage',param=h,nominal=[.3,.3,h],pivot='nominal 0.3 x 0.3 column footprint corner; rod bottoms at z=0; place at column/cap top')])
specs.extend([dict(id='column_cap_w0p30_d0p30_h0p06',kind='column_cap',param=0,nominal=[.3,.3,.06],pivot='bottom-left-front cap corner'),dict(id='solar_heater_collector2x1_tank150proxy',kind='solar_heater',param=0,nominal=[2,1,None],pivot='collector footprint lower-left/front ground plane; collector tilted 35 degrees'),dict(id='water_tank_blue_existing_dimensions',kind='tank',param='Plastic_Blue',nominal=[1.206,1.343,1.581],pivot='exact v006 seated-lid tank origin preserved; body axis x=.58,y=.58; outlet projects toward -Y'),dict(id='water_tank_white_existing_dimensions',kind='tank',param='Plastic_White',nominal=[1.206,1.343,1.581],pivot='exact v006 seated-lid tank origin preserved; body axis x=.58,y=.58; outlet projects toward -Y'),dict(id='open_monopitch_canopy_w4_d3',kind='canopy',param=0,nominal=[4,3,2.86],pivot='Actual LOW ROOF CORNER at (0,0,0), top surface x0/y0; +X along 4 m low edge, +Y toward high edge; legs extend down to Z=-2.26 m. For ground placement translate Z=+2.26 m.'),dict(id='dish_d0p80',kind='dish',param=0,nominal=[.8,None,None],pivot='base-plate lower-left-front ground corner; bowl projects outside base; faces -Y/up'),dict(id='clothes_line_frame_w3_d1p5',kind='clothes_frame',param=0,nominal=[3,1.5,1.825],pivot='nominal lower-left-front ground corner; lines run +X')])
def bounds(ob):
 v=[ob.matrix_world@p.co for p in ob.data.vertices];lo=[min(p[i] for p in v) for i in range(3)];hi=[max(p[i] for p in v) for i in range(3)];return {'min_m':lo,'max_m':hi,'size_m':[b-a for a,b in zip(lo,hi)]}
def check(ob):
 me=ob.data;me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me)
 assert all(e.is_manifold for e in bm.edges),ob.name+' nonmanifold';assert all(f.calc_area()>1e-12 for f in bm.faces),ob.name+' zero area';assert bm.calc_volume(signed=True)>0,ob.name+' volume';assert all(math.isfinite(x) for v in me.vertices for x in v.co)
 bm.free();return {'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'materials':[m.name for m in me.materials],'bounds':bounds(ob),'source_closed_manifold':True,'source_positive_volume':True,'identity_transform':all(abs(ob.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))}
records=[];objects=[]
for s in specs:
 rec={**s,'illustrative_unverified':True,'lods':[]}
 if s['kind']=='canopy':rec['roof_corner_to_ground_m']=[0,0,-2.26]
 for lod in (0,1):
  mesh=tank(lod,s['param']) if s['kind']=='tank' else build(s['kind'],lod,s['param']);ob=mesh.object(s['id']+f'__LOD{lod}',lod);ob['pivot']=s['pivot'];ob['asset_id']=s['id'];ob['LOD']=lod
  qa=check(ob);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
  file=f"exports/{ob.name}.glb";assert not (ROOT/file).exists();bpy.ops.export_scene.gltf(filepath=str(ROOT/file),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_materials='EXPORT',export_texcoords=True)
  rec['lods'].append({'level':lod,'file':file,**qa});objects.append(ob)
 assert rec['lods'][1]['triangles']<=rec['lods'][0]['triangles']
 assert max(abs(a-b) for key in ('min_m','max_m') for a,b in zip(rec['lods'][0]['bounds'][key],rec['lods'][1]['bounds'][key]))<1e-5,(s['id'],'LOD envelope mismatch')
 records.append(rec)
sources=[]
for file in [OLD/'asset_registry.json',OLD/'source'/'generate_corrections.py',OLD/'exports'/'water_tank_ribbed__r0p58_h1p45_seated_lid.glb']:
 sources.append({'path':str(file),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'use':'read-only original project asset source/dimension reference'})
manifest={'release':'Rooftop_Assets_v001','date_utc':'2026-10-15','blender':bpy.app.version_string,'units':'metres','axes':'Blender +X right, +Y depth, +Z up; standard glTF Y-up export','provenance':'Original new procedural geometry; tank variants recolour the project original Galli study meshes with exact existing origin/envelopes. No third-party content, textures or downloads.','existing_kit_overlap':'Existing tank, tank stand, shed roof, stall frame and stairhead found; no duplicate black tank, separate tank stand, shed sheet-only asset or stairhead created. New canopy is an open assembly.','source_references':sources,'scope':'Illustrative modelling estimates, not survey dimensions, structural design, pressure vessels or installed systems. No geographic/source binding.','solar_volume_note':'150 L class proxy: illustrative inner cylinder r=.2 m,length1.25 m =>157.08 L gross geometric volume; outer visible r=.24,length1.4 includes assumed enclosure. No usable capacity certification.','collision':'not authored','lightmap_uv':'not authored; UV0 overlapping per-face planar islands','lod_selection':'separate LOD0/LOD1 files; no engine thresholds or group assigned','materials':{k:list(v) for k,v in palette.items()},'assets':records}
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
for ob in objects:ob.hide_set(True);ob.hide_render=True
objects[0].hide_set(False);objects[0].hide_render=False;bpy.context.view_layer.objects.active=objects[0];objects[0].select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Rooftop_Assets_v001.blend'))
print('ROOFTOP_GENERATION_PASS',len(records),'variants',len(objects),'GLBs')
