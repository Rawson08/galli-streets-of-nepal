"""Galli v005: authored near/distance door, shopfront, sign and stairhead pairs.
Original procedural geometry. No external assets. Dimensions illustrative/unverified.
Uses the v003 linked-component -> joined export contract, regressed on Blender 5.2.1.
"""
import sys,json,math,argparse
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p=argparse.ArgumentParser();p.add_argument('--output',default=str(Path(__file__).resolve().parents[1]));p.add_argument('--config',default=str(Path(__file__).with_name('parts_config.json')));p.add_argument('--skip-render',action='store_true');p.add_argument('--only-render',default='',help='Optional comma-separated exact part_ids to rerender; geometry exports are always fully rebuilt.');o=p.parse_args(args)
R=Path(o.output);C=json.loads(Path(o.config).read_text())
for d in ('exports','previews','qa','docs'):(R/d).mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1;S.unit_settings.length_unit='METERS'
def collection(n):c=bpy.data.collections.new(n);S.collection.children.link(c);return c
MASTER=collection('01_EDITABLE_LINKED_MASTERS');EXPORT=collection('02_SINGLE_MESH_EXPORTS');STUDIO=collection('90_RENDER_STUDIO');MATS={};CACHE={};MASTERS={};JOINED={}
for n,c in C['material_roles'].items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=c;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.27 if n=='Glass' else .34 if n in ('Frame','Metal') else .63;bs.inputs['Metallic'].default_value=.65 if n in ('Frame','Metal') else 0;MATS[n]=m
 # Glass is intentionally opaque role-placeholder, not production glass.
 m['role']=n;m['placeholder_shader']=True
FACES=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def mesh(key,v,f,role,bevel=0):
 key=(key,role,bevel)
 if key in CACHE:return CACHE[key]
 me=bpy.data.meshes.new(str(key));me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me)
 if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(MATS[role]);CACHE[key]=me;return me

def cube(size,role,bevel=0):
 w,d,h=size;v=[(0,0,0),(w,0,0),(w,d,0),(0,d,0),(0,0,h),(w,0,h),(w,d,h),(0,d,h)];return mesh(('box',tuple(round(x,6) for x in size)),v,FACES,role,bevel)
def addmesh(r,name,me,pos):
 ob=bpy.data.objects.new(name,me);MASTER.objects.link(ob);ob.parent=r;ob.location=pos;return ob

def add(r,name,size,pos,role,bevel=0):return addmesh(r,name,cube(size,role,bevel),pos)
def cylinder(r,name,radius,depth,pos,role,segments=12,axis='Z'):
 v=[]
 for t in (0,depth):
  for i in range(segments):
   a=2*math.pi*i/segments;x,z=radius*math.cos(a),radius*math.sin(a);v.append((x,z,t) if axis=='Z' else (x,t,z))
 f=[tuple(range(segments-1,-1,-1)),tuple(range(segments,2*segments))]+[(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
 return addmesh(r,name,mesh(('cyl',radius,depth,segments,axis),v,f,role),pos)
def rectangle(r,name,x,z,w,h,section,depth,y,role,bevel=0):
 for xx in (x,x+w-section):add(r,name+'_upright',(section,depth,h),(xx,y,z),role,bevel)
 for zz in (z,z+h-section):add(r,name+'_rail',(w-2*section,depth,section),(x+section,y,zz),role,bevel)

def build(part,lod):
 near=lod=='LOD0';bev=.0025 if near else 0;w,h=part['width'],part['height'];aid=part['asset_id'];pid=part['part_id']+'__'+lod
 r=bpy.data.objects.new('MASTER__'+pid,None);MASTER.objects.link(r);r.empty_display_type='PLAIN_AXES';r.empty_display_size=.14
 for key in ('part_id','asset_id','variant_id'):r[key]=part[key]
 r['lod']=lod;r['producerVersion']=bpy.app.version_string;r['parameters_json']=json.dumps(part,sort_keys=True);r['illustrative_unverified']=True
 if aid in ('steel_house_door','wood_house_door'):
  wood=aid=='wood_house_door';role='Wood' if wood else 'Frame';leafrole='Wood' if wood else 'Metal';f=.065;gap=.009;lx=f+gap;lw=w-2*lx;zh=.026;lh=h-f-zh-gap
  for x in (0,w-f):add(r,'door_jamb',(f,.14,h),(x,-.055,0),role,bev)
  add(r,'door_head',(w-2*f,.14,f),(f,-.055,h-f),role,bev)
  add(r,'door_threshold',(w-2*f,.15,.018),(f,-.065,0),'Metal',.001 if near else 0)
  add(r,'door_leaf',(lw,.045,lh),(lx,-.027,zh),leafrole,bev)
  # Broad frame/stiles and two recessed-panel zones survive both LODs.
  # LOD0 moulding rails catch light and supply authored close-range detail.
  if wood:
   rectangle(r,'leaf_raised_stile',lx+.016,zh+.018,lw-.032,lh-.036,.05,.016,-.043,'Wood',bev)
   add(r,'mid_rail',(lw-.13,.017,.085),(lx+.065,-.044,1.02),'Wood',bev)
   panelzones=[(lx+.13,.16,lw-.26,.73),(lx+.13,1.22,lw-.26,.73)]
  else:
   panelzones=[(lx+.082,.18,lw-.164,.68),(lx+.082,1.17,lw-.164,.71)]
  for j,(px,pz,pw,ph) in enumerate(panelzones):
   rectangle(r,'panel_border',px,pz,pw,ph,.028 if wood else .021,.01,-.050,leafrole,bev)
   if near:
    inset=.045;rectangle(r,'panel_inner_moulding',px+inset,pz+inset,pw-2*inset,ph-2*inset,.012,.008,-.044,leafrole,.0012)
  # Matching handle, hinge and lock envelope; cylinder facets simplify deliberately.
  hx=lx+lw-.11
  add(r,'handle_backplate',(.037,.016,.19),(hx-.008,-.068,.96),'Metal',bev)
  add(r,'handle_stem',(.020,.042,.018),(hx,-.11,1.07),'Metal',.002 if near else 0)
  add(r,'handle_lever',(.115,.022,.022),(hx-.092,-.132,1.066),'Metal',.003 if near else 0)
  cylinder(r,'lock_escutcheon',.019,.009,(hx+.003,-.077,.998),'Metal',16 if near else 8,'Y')
  for z in (.22,1.05,1.86):cylinder(r,'hinge_barrel',.017,.10,(lx-.007,-.039,z),'Metal',12 if near else 8)
  if near:
   for z in (.22,1.05,1.86):
    for zz in (z+.026,z+.069):cylinder(r,'hinge_collar',.019,.004,(lx-.007,-.039,zz),'Metal',12)
   for z in (.985,1.105):cylinder(r,'handle_screw',.003,.002,(hx+.009,-.085,z),'Metal',8,'Y')
   if not wood:
    add(r,'kickplate',(lw-.085,.006,.15),(lx+.0425,-.036,.065),'Frame',.001)
    for x in (lx+.067,lx+lw-.067):
     for z in (.093,.185):cylinder(r,'kickplate_rivet',.004,.004,(x,-.042,z),'Metal',8,'Y')
 elif aid=='shop_glass_front':
  f=.065;split=1.83;t=2.15
  for x in (0,w-f):add(r,'main_upright',(f,.12,h),(x,-.055,0),'Frame',bev)
  for z in (0,h-f,t):add(r,'main_crossbar',(w-2*f,.12,f),(f,-.055,z),'Frame',bev)
  for z0,z1 in ((f,t),(t+f,h-f)):add(r,'main_mullion',(.055,.12,z1-z0),(split-.0275,-.055,z0),'Frame',bev)
  for x0,x1 in ((f,split-.0275),(split+.0275,w-f)):
   add(r,'transom_glass',(x1-x0,.014,h-f-(t+f)),(x0,.010,t+f),'Glass')
  add(r,'fixed_lower_glass',(split-.0275-f,.014,t-f),(f,.010,f),'Glass')
  dx=split+.036;dw=w-f-dx-.009;dh=t-.018-f
  rectangle(r,'door_leaf_frame',dx,f+.009,dw,dh,.040,.082,-.043,'Frame',bev)
  add(r,'door_glass',(dw-.08,.014,dh-.08),(dx+.04,.010,f+.049),'Glass')
  # 32-triangle hardware envelope remains in distance model.
  for z in (.94,1.29):add(r,'pull_mount',(.025,.060,.025),(dx+.11,-.10,z),'Metal',bev)
  add(r,'door_pull',(.027,.027,.405),(dx+.109,-.127,.923),'Metal',bev)
  if near:
   # Continuous fine glazing beads, detailed sill, small hinge bodies.
   for x,z,bw,bh in ((f+.006,f+.006,split-.0275-f-.012,t-f-.012),(dx+.042,f+.052,dw-.084,dh-.086),(f+.006,t+f+.006,split-.0275-f-.012,h-t-2*f-.012),(split+.034,t+f+.006,w-f-(split+.034)-.006,h-t-2*f-.012)):
    rectangle(r,'glazing_bead',x,z,bw,bh,.011,.014,-.026,'Frame',.001)
   add(r,'sill_ridge',(w-2*f,.025,.011),(f,-.050,.033),'Metal',.001)
   for z in (.28,1.76):add(r,'shopdoor_hinge',(.035,.030,.10),(dx+dw-.035,-.044,z),'Metal',.002)
 elif aid=='signboard_frame':
  s=.035;rectangle(r,'sign_outer_frame',0,0,w,h,s,.12,-.10,'Frame',.003 if near else 0)
  # A closed 18 mm panel: only the -Y front quad receives SignFace.
  pw,ph=w-2*s,h-2*s;me=cube((pw,.018,ph),'Metal').copy();me.name='sign_insert_'+str(w)+'_'+lod;me.materials.append(MATS['SignFace'])
  for poly in me.polygons:poly.material_index=1 if poly.normal.y<-.99 else 0
  me['signface_exact_front_uv']=True;addmesh(r,'blank_sign_insert',me,(s,-.078,s))
  # Struts are shared component mesh instances. They stay at the same back envelope.
  n=max(1,math.ceil(w/1.2))
  for j in range(n):add(r,'rear_mount_strut',(.025,.025,h-2*s),((j+1)*w/(n+1)-.0125,-.005,s),'Metal',bev)
  if near:
   rectangle(r,'sign_inner_lip',s-.009,s-.009,w-2*s+.018,h-2*s+.018,.008,.008,-.091,'Frame',.001)
   for x in (.018,w-.018):
    for z in (.10,h-.10):cylinder(r,'sign_fastener',.004,.003,(x,-.096,z),'Metal',12,'Y')
 elif aid=='roof_stairhead':
  d=part['depth'];t=.14;roof=.13;doorx=.38;doorw=.94;doorh=2.07;bodyh=h-roof
  add(r,'left_shell_wall',(t,d,bodyh),(0,0,0),'Plaster',bev)
  add(r,'right_shell_wall',(t,d,bodyh),(w-t,0,0),'Plaster',bev)
  add(r,'generic_rear_wall',(w-2*t,t,bodyh),(t,d-t,0),'Plaster',bev)
  add(r,'front_left_pier',(doorx-t,t,bodyh),(t,0,0),'Plaster',bev)
  add(r,'front_right_pier',(w-t-doorx-doorw,t,bodyh),(doorx+doorw,0,0),'Plaster',bev)
  add(r,'door_lintel',(doorw,t,bodyh-doorh),(doorx,0,doorh),'Plaster',bev)
  add(r,'roof_slab',(w+.16,d+.20,roof),(-.08,-.10,bodyh),'Concrete',.004 if near else 0)
  # Real opening, no floor infill: this is a shell, not a stair or building rear survey.
  for x in (doorx-.055,doorx+doorw):add(r,'door_surround',(.055,.035,doorh),(x,-.035,0),'Trim',bev)
  add(r,'door_header_trim',(doorw+.11,.035,.07),(doorx-.055,-.035,doorh),'Trim',bev)
  add(r,'threshold',(doorw,.22,.025),(doorx,-.04,0),'Concrete',.002 if near else 0)
  # A generic exterior vent cover, no assertion of an observed vent/location.
  vx=1.71;vz=2.14;vw=.41;vh=.24
  add(r,'vent_backplate',(vw,.018,vh),(vx,-.021,vz),'Metal',bev)
  if near:
   for j in range(5):add(r,'vent_louver',(vw-.035,.025,.018),(vx+.0175,-.04,vz+.027+j*.041),'Metal',.001)
   add(r,'front_fascia',(w+.12,.033,.045),(-.06,-.085,bodyh-.04),'Trim',.002)
   for x in (.016,w-.031):add(r,'corner_render_stop',(.015,d-.02,.024),(x,.01,.16),'Trim',.001)
   for x in (0,w-.065):add(r,'front_plinth',(.065,.019,.13),(x,-.019,0),'Concrete',.001)
 else:raise ValueError(aid)
 MASTERS[pid]=r;return r

for part in C['parts']:
 for lod in ('LOD0','LOD1'):build(part,lod)
# Component UV0. Sign front is mapped semantically left-to-right/upward 0..1.
done=set()
for r in MASTERS.values():
 for ob in r.children:
  me=ob.data
  if me in done:continue
  done.add(me);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.025,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');me.uv_layers.active.name='UV0'
  if me.get('signface_exact_front_uv'):
   width=max(v.co.x for v in me.vertices);height=max(v.co.z for v in me.vertices)
   for poly in me.polygons:
    if me.materials[poly.material_index].name=='SignFace':
     assert poly.normal.y<-.999
     for li in poly.loop_indices:
      v=me.vertices[me.loops[li].vertex_index].co;me.uv_layers.active.data[li].uv=(v.x/width,v.z/height)

def join_part(part,lod,r):
 vertices=[];faces=[];roles=[];face_roles=[];face_uv=[]
 for ob in r.children:
  me=ob.data;T=ob.matrix_basis;start=len(vertices);vertices.extend(tuple(T@v.co) for v in me.vertices)
  for poly in me.polygons:
   role=me.materials[poly.material_index].name
   if role not in roles:roles.append(role)
   faces.append(tuple(start+i for i in poly.vertices));face_roles.append(roles.index(role));face_uv.append([tuple(me.uv_layers.active.data[i].uv) for i in poly.loop_indices])
 pid=part['part_id']+'__'+lod;me=bpy.data.meshes.new(pid+'__MESH');me.from_pydata(vertices,[],faces);me.update()
 for role in roles:me.materials.append(MATS[role])
 uv=me.uv_layers.new(name='UV0')
 for poly,mi,coords in zip(me.polygons,face_roles,face_uv):
  poly.material_index=mi
  for loop,co in zip(poly.loop_indices,coords):uv.data[loop].uv=co
 ob=bpy.data.objects.new(pid,me);EXPORT.objects.link(ob)
 for key in ('part_id','asset_id','variant_id'):ob[key]=part[key]
 for key,val in {'lod':lod,'producerVersion':bpy.app.version_string,'illustrative_unverified':True,'pivot':'bottom-left nominal opening/part on Y=0 wall plane','units':'metres','unreal_tested':False,'source_id':'','osm_id':''}.items():ob[key]=val
 return ob

def stats(me):
 me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me);unseen=set(bm.faces);volumes=[]
 while unseen:
  first=next(iter(unseen));unseen.remove(first);stack=[first];fs=[]
  while stack:
   face=stack.pop();fs.append(face)
   for edge in face.edges:
    for other in edge.link_faces:
     if other in unseen:unseen.remove(other);stack.append(other)
  volumes.append(sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in fs))
 st={'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'closed_shells':len(volumes),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-12 for f in bm.faces),'loose_vertices':sum(not v.link_edges for v in bm.verts),'all_shells_outward':all(v>1e-14 for v in volumes),'uv0_finite_0_1':bool(me.uv_layers.active) and all(math.isfinite(v) and -.00001<=v<=1.00001 for x in me.uv_layers.active.data for v in x.uv),'minimum_shell_volume_m3':min(volumes)};bm.free();return st
bpy.context.view_layer.update()
manifest={'producer':{'application':'Blender','version':bpy.app.version_string},'producerVersion':bpy.app.version_string,'version':C['version'],'delivery_type':'joined_authored_near_distance_pairs','units':'metres','axes':{'X':'along wall left-to-right','Y':'inward','Z':'up','street_front':'-Y'},'gltf_axes':'Standard glTF Y-up export; Blender X/Y/Z becomes glTF X/Z/-Y; importer-dependent Unreal conversion remains untested.','pivot':'bottom-left nominal opening/part at wall plane Y=0; overhangs documented in bounds','allowed_material_roles':list(MATS),'unreal_tested':False,'budget_status':C['budget_status'],'lod_selection':'Two separate files per part; no automatic engine LOD setup or switch distances authored.','source_match':'illustrative_unverified; no observed building identities, surveys or dimensions','original_procedural_geometry':True,'third_party_assets':[],'parts':[]}
for part in C['parts']:
 pair=[]
 for lod in ('LOD0','LOD1'):
  pid=part['part_id']+'__'+lod;ob=join_part(part,lod,MASTERS[pid]);JOINED[pid]=ob;st=stats(ob.data);budget=part['budgets'][lod]
  assert st['triangles']<=budget and not st['nonmanifold_edges'] and not st['zero_area_faces'] and not st['loose_vertices'] and st['all_shells_outward'] and st['uv0_finite_0_1'],(pid,st,budget)
  assert tuple(ob.location)==(0.,0.,0.) and tuple(ob.rotation_euler)==(0.,0.,0.) and tuple(ob.scale)==(1.,1.,1.) and not ob.parent
  assert not ob.data.validate(verbose=False,clean_customdata=False)
  lo=[min(v.co[i] for v in ob.data.vertices) for i in range(3)];hi=[max(v.co[i] for v in ob.data.vertices) for i in range(3)]
  st.update({'single_mesh_object':True,'single_mesh_datablock':True,'identity_transform':True,'budget':budget,'budget_pass':True,'budget_provisional':True,'material_roles':[m.name for m in ob.data.materials],'bounds_min_m':lo,'bounds_max_m':hi,'envelope_m':[hi[i]-lo[i] for i in range(3)],'collision':'not_authored','lightmap_uv':'not_authored','normals':'outward closed solid component shells; touching/intersecting assembly shells intentional'})
  rec=dict(part);rec.update({'part_id':pid,'pair_id':part['part_id'],'lod':lod,'triangle_budget':budget,'glb':'exports/'+pid+'.glb','preview':'previews/'+pid+'.png','source_master':'MASTER__'+pid,'export_object':pid,'qa':st});manifest['parts'].append(rec);pair.append(rec)
  bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
  bpy.ops.export_scene.gltf(filepath=str(R/rec['glb']),export_format='GLB',use_selection=True,export_extras=True,export_cameras=False,export_lights=False,export_yup=True,export_apply=True)
 # Every visible envelope and role set agrees across the pair.
 assert set(pair[0]['qa']['material_roles'])==set(pair[1]['qa']['material_roles'])
 err=max(abs(a-b) for a,b in zip(pair[0]['qa']['bounds_min_m']+pair[0]['qa']['bounds_max_m'],pair[1]['qa']['bounds_min_m']+pair[1]['qa']['bounds_max_m']))
 assert err<1e-6,(part['part_id'],'LOD envelope mismatch',err)
 for rec in pair:rec['qa']['lod_pair_bounds_error_m']=err
manifest['reuse_evidence']={'editable_component_objects':sum(len(r.children) for r in MASTERS.values()),'unique_component_meshes':len(done),'whole_part_export_objects':len(JOINED),'workflow':'Linked repeated source components; one joined output per part per LOD.'}
(R/'manifest.json').write_text(json.dumps(manifest,indent=2));(R/'qa'/'source_geometry_qa.json').write_text(json.dumps({'producerVersion':bpy.app.version_string,'parts':{x['part_id']:x['qa'] for x in manifest['parts']},'pass':True},indent=2));print('JOINED_EXPORTS_READY',[(x['part_id'],x['qa']['triangles']) for x in manifest['parts']],flush=True)
# Same-camera per-pair renders show the actual joined exports, not substitute meshes.
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=40;S.cycles.use_denoising=True;S.render.resolution_x=840;S.render.resolution_y=800;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.world.color=(.20,.20,.20);S.view_settings.view_transform='AgX';MASTER.hide_render=True
m=bpy.data.materials.new('PREVIEW_GROUND');m.diffuse_color=(.115,.135,.14,1)
gme=bpy.data.meshes.new('PREVIEW_ground');gme.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);gme.materials.append(m);ground=bpy.data.objects.new('PREVIEW_ground',gme);STUDIO.objects.link(ground)
for name,pos,power,size in [('key',(-5,-7,9),1700,6),('fill',(6,-3,6),1000,5),('rim',(0,5,7),1300,4)]:
 ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.shape='DISK';ld.size=size;lo=bpy.data.objects.new(name,ld);STUDIO.objects.link(lo);lo.location=pos;lo.rotation_euler=(Vector((0,0,1.5))-lo.location).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Preview_camera');cam=bpy.data.objects.new('Preview_camera',cd);STUDIO.objects.link(cam);S.camera=cam;cd.type='ORTHO'
for ob in JOINED.values():ob.hide_render=True
for part in C['parts']:
 rec=next(p for p in manifest['parts'] if p['pair_id']==part['part_id']);lo=Vector(rec['qa']['bounds_min_m']);hi=Vector(rec['qa']['bounds_max_m']);target=(lo+hi)/2
 offset=Vector((.9,-2.4,1.05)) if part['asset_id']=='roof_stairhead' else Vector((.38,-2.8,.48));cam.location=target+offset*max(hi-lo)*2;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();inv=cam.rotation_euler.to_matrix().transposed();vs=[inv@(Vector((x,y,z))-target) for x in (lo.x,hi.x) for y in (lo.y,hi.y) for z in (lo.z,hi.z)];cd.ortho_scale=max(max(v.x for v in vs)-min(v.x for v in vs),(max(v.y for v in vs)-min(v.y for v in vs))*840/800)*1.15;ground.location.z=lo.z-.006
 for lod in ('LOD0','LOD1'):
  pid=part['part_id']+'__'+lod;ob=JOINED[pid];ob.hide_render=False;S.render.filepath=str(R/'previews'/f'{pid}.png')
  if not o.skip_render and (not o.only_render or part['part_id'] in o.only_render.split(',')):bpy.ops.render.render(write_still=True)
  ob.hide_render=True
# Only the editable master roots are moved into a readable inspection layout.
for i,(pid,r) in enumerate(MASTERS.items()):r.location=((i%2)*5.5,8+(i//2)*4.5,0)
for ob in JOINED.values():ob.location=(0,0,0)
EXPORT.hide_viewport=True;EXPORT.hide_render=True;MASTER.hide_render=False
S['README']='Original illustrative v005 templates. See README.md. Exports at origin in 02_SINGLE_MESH_EXPORTS. Linked editable LOD0/LOD1 sources laid out separately. Unreal not tested.';S['producerVersion']=bpy.app.version_string
# Saved UI opens directly on the first editable source at an inspection scale.
bpy.ops.object.select_all(action='DESELECT');first=next(iter(MASTERS.values()));first.select_set(True);bpy.context.view_layer.objects.active=first
focus=first.location+Vector((.5,0,1.1));viewquat=Vector((-.4,2.8,-.35)).to_track_quat('-Z','Y')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.shading.type='SOLID';space.shading.light='STUDIO';space.shading.color_type='MATERIAL';space.overlay.show_floor=False;space.clip_end=500
   space.region_3d.view_location=focus;space.region_3d.view_distance=3.4;space.region_3d.view_rotation=viewquat;space.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Galli_Parts_v005.blend'));print('GALLI_V005_COMPLETE',flush=True)
