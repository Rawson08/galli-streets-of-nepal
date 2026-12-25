"""Galli Parts v003: linked editable masters + single-mesh budgeted GLB parts.
Blender 4.3.2. No external assets, no engine use. Config dimensions illustrative.
"""
import sys,json,math,argparse
from pathlib import Path
from collections import Counter
import bpy,bmesh
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p=argparse.ArgumentParser();p.add_argument('--output',default=str(Path(__file__).resolve().parents[1]));p.add_argument('--config',default=str(Path(__file__).with_name('parts_config.json')));p.add_argument('--skip-render',action='store_true');opt=p.parse_args(args);R=Path(opt.output);C=json.loads(Path(opt.config).read_text());SP=C['structural_parameters']
for d in ('exports','previews','qa','docs'): (R/d).mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1;S.unit_settings.length_unit='METERS'
def collection(n):c=bpy.data.collections.new(n);S.collection.children.link(c);return c
MASTER=collection('01_EDITABLE_LINKED_MASTERS');EXPORT=collection('02_SINGLE_MESH_EXPORTS');STUDIO=collection('90_RENDER_STUDIO');MATS={};CACHE={};MASTERS={};JOINED={}
for n,c in C['material_roles'].items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=c;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.34 if n in ('Glass','Frame','Bars','ShutterSlat','ShutterHood','Metal') else .8;bs.inputs['Metallic'].default_value=.55 if n in ('Frame','Bars','ShutterSlat','ShutterHood','Metal') else 0;MATS[n]=m
FACES=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def mesh(name,v,f,role,bevel=0):
 key=(name,role,bevel)
 if key in CACHE:return CACHE[key]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me)
 if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(MATS[role]);CACHE[key]=me;return me

def cube(size,role,bevel=0):
 w,d,h=size;v=[(0,0,0),(w,0,0),(w,d,0),(0,d,0),(0,0,h),(w,0,h),(w,d,h),(0,d,h)];return mesh('box_'+str(tuple(round(x,6) for x in size)),v,FACES,role,bevel)
def root(part):
 r=bpy.data.objects.new('MASTER__'+part['part_id'],None);MASTER.objects.link(r);r.empty_display_type='PLAIN_AXES';r.empty_display_size=.18
 for key in ('part_id','asset_id','variant_id'):r[key]=part[key]
 r['parameters_json']=json.dumps(part,sort_keys=True);r['illustrative_unverified']=True;r['pivot']='bottom-left nominal opening, wall plane Y=0';return r

def add(r,name,size,pos,role,bevel=0):
 ob=bpy.data.objects.new(name,cube(size,role,bevel));MASTER.objects.link(ob);ob.parent=r;ob.location=pos;return ob

def addmesh(r,name,me,pos):
 ob=bpy.data.objects.new(name,me);MASTER.objects.link(ob);ob.parent=r;ob.location=pos;return ob

for part in C['parts']:
 aid=part['asset_id'];w,h=part['width'],part['height'];r=root(part);MASTERS[part['part_id']]=r
 if aid=='rolling_shutter':
  f=.06;add(r,'guide',(f,.12,h-.20),(0,-.06,0),'Frame');add(r,'guide',(f,.12,h-.20),(w-f,-.06,0),'Frame');add(r,'hood',(w,.20,.20),(0,-.15,h-.20),'ShutterHood')
  ih=h-.24;n=math.ceil(ih/SP['shutter_slat_pitch']);pitch=ih/n;sw=w-2*f;sh=pitch-.002
  cross=[(-.045,0),(-.067,sh*.40),(-.045,sh),(-.025,sh),(-.047,sh*.40),(-.025,0)];N=len(cross);v=[(x,y,z) for x in (0,sw) for y,z in cross];faces=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)];me=mesh('corrugated_slat_'+str((round(sw,6),round(sh,6))),v,faces,'ShutterSlat')
  for i in range(n):addmesh(r,'repeated_corrugated_slat',me,(f,0,.04+i*pitch))
  add(r,'bottom_rail',(sw,.06,.04),(f,-.06,0),'Frame');add(r,'pull_handle',(.16,.025,.025),(w/2-.08,-.09,.23),'Metal')
 elif aid=='window_grill':
  f=.055;d=.105
  for x in (0,w-f):add(r,'frame_side',(f,d,h),(x,-.045,0),'Frame')
  for z in (0,h-f):add(r,'frame_cross',(w-2*f,d,f),(f,-.045,z),'Frame')
  add(r,'frame_mullion',(.035,d,h-2*f),(w/2-.0175,-.045,f),'Frame');add(r,'dark_glazing',(w-2*f,.014,h-2*f),(f,.038,f),'Glass');add(r,'sill',(w+.08,.17,.04),(-.04,-.08,-.04),'Trim')
  b=SP['window_bar_section'];n=math.ceil((w-2*f)/SP['window_bar_spacing'])
  for i in range(1,n):add(r,'grill_vertical',(b,b,h-2*f),(f+(w-2*f)*i/n-b/2,-.08,f),'Bars')
  for z in (h*.32,h*.68):add(r,'grill_crossbar',(w-2*f,b,b),(f,-.083,z-b/2),'Bars')
 elif aid=='metal_gate':
  f=.045;gap=.012;half=w/2;b=SP['gate_bar_section']
  for leaf in range(2):
   x=leaf*half+gap/2;lw=half-gap
   for xx in (x,x+lw-f):add(r,'gate_upright',(f,.075,h),(xx,-.04,0),'Frame')
   for z in (0,h-f,h*.43):add(r,'gate_crossrail',(lw-2*f,.075,f),(x+f,-.04,z),'Frame')
   add(r,'gate_lower_panel',(lw-2*f,.022,h*.43-f),(x+f,-.012,f),'Metal');n=math.ceil((lw-2*f)/SP['gate_bar_spacing'])
   for i in range(1,n):add(r,'gate_bar',(b,b,h*.57-2*f),(x+f+i*(lw-2*f)/n-b/2,-.013,h*.43+f),'Bars')
   add(r,'gate_pull',(.023,.027,.20),(x+lw-f-.075 if leaf==0 else x+f+.052,-.067,h*.46),'Metal')
   for z in (.25,h-.4):add(r,'gate_hinge',(.06,.055,.13),(x if leaf==0 else x+lw-.06,-.095,z),'Metal')
 elif aid=='balcony_rail':
  d=part['depth'];post=.04;b=SP['balcony_bar_section']
  for x in (0,w-post):
   for y in (-d,-post):add(r,'balcony_post',(post,post,h),(x,y,0),'Frame')
  for z in (.14,h-.04):add(r,'front_rail',(w-2*post,.04,.04),(post,-d,z),'Frame')
  n=math.ceil((w-2*post)/SP['balcony_bar_spacing'])
  for i in range(1,n):add(r,'balcony_bar',(b,b,h-.18),(post+(w-2*post)*i/n-b/2,-d+.008,.14),'Bars')
  for x in (0,w-.04):
   for z in (.14,h-.04):add(r,'return_rail',(.04,d-2*post,.04),(x,-d+post,z),'Frame')
   n=math.ceil((d-2*post)/SP['balcony_bar_spacing'])
   for i in range(1,n):add(r,'return_bar',(b,b,h-.18),(x+.008,-d+post+(d-2*post)*i/n,.14),'Bars')
 elif aid=='parapet':
  d=part['depth'];add(r,'parapet_wall',(w,d,h),(0,0,0),'Plaster');add(r,'parapet_cap',(w+.04,d+.07,.055),(-.02,-.035,h),'Concrete')
 elif aid in ('wall_pillar','floor_beam'):add(r,aid,(w,part['depth'],h),(0,0,0),'Concrete',.008)

# UV0 source components remain linked. Per-part material-role UVs are transferable;
# SignFace is reserved for a later sign-board delivery, not falsely claimed here.
done=set()
for r in MASTERS.values():
 for ob in r.children:
  if ob.data in done:continue
  done.add(ob.data);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.025,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');ob.data.uv_layers.active.name='UV0'

def join_part(part,r):
 # Join by baking local component transforms into vertices, retaining role indices.
 # One object, one Mesh datablock, many closed shells and material primitives.
 vertices=[];faces=[];roles=[];face_roles=[];face_uv=[]
 for ob in r.children:
  me=ob.data;T=ob.matrix_basis;vstart=len(vertices);vertices.extend(tuple(T@v.co) for v in me.vertices);role=me.materials[0].name
  if role not in roles:roles.append(role)
  for poly in me.polygons:
   faces.append(tuple(vstart+i for i in poly.vertices));face_roles.append(roles.index(role));face_uv.append([tuple(me.uv_layers.active.data[i].uv) for i in poly.loop_indices])
 me=bpy.data.meshes.new(part['part_id']+'__MESH');me.from_pydata(vertices,[],faces);me.update()
 for role in roles:me.materials.append(MATS[role])
 uv=me.uv_layers.new(name='UV0')
 for poly,mi,coords in zip(me.polygons,face_roles,face_uv):
  poly.material_index=mi
  for loop,co in zip(poly.loop_indices,coords):uv.data[loop].uv=co
 ob=bpy.data.objects.new(part['part_id'],me);EXPORT.objects.link(ob)
 for key in ('part_id','asset_id','variant_id'):ob[key]=part[key]
 ob['illustrative_unverified']=True;ob['pivot']='bottom-left nominal opening on Y=0 wall plane';ob['units']='metres';ob['unreal_tested']=False;ob['source_id']='';ob['osm_id']=''
 return ob
bpy.context.view_layer.update()
for part in C['parts']:JOINED[part['part_id']]=join_part(part,MASTERS[part['part_id']])

def stats(me):
 me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me);unseen=set(bm.faces);volumes=[]
 while unseen:
  first=next(iter(unseen));unseen.remove(first);stack=[first];fset=[]
  while stack:
   face=stack.pop();fset.append(face)
   for edge in face.edges:
    for other in edge.link_faces:
     if other in unseen:unseen.remove(other);stack.append(other)
  volumes.append(sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in fset))
 result={'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'closed_shells':len(volumes),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-12 for f in bm.faces),'loose_vertices':sum(not v.link_edges for v in bm.verts),'all_shells_outward':all(v>1e-14 for v in volumes),'uv0_finite_0_1':bool(me.uv_layers.active) and all(math.isfinite(v) and -.00001<=v<=1.00001 for x in me.uv_layers.active.data for v in x.uv)};bm.free();return result
manifest={'producer':{'application':'Blender','version':bpy.app.version_string},'version':C['version'],'delivery_type':'joined_budgeted_whole_parts','units':'metres','axes':{'X':'along wall left-to-right','Y':'inward','Z':'up','street_front':'-Y'},'pivot':'bottom-left nominal opening/part on wall plane Y=0; documented sill/cap overhangs can extend below/left/front of pivot','allowed_material_roles':list(MATS),'unreal_tested':False,'source_match':'illustrative_unverified; no observed building identity or survey binding','original_procedural_geometry':True,'third_party_assets':[],'parts':[]}
for part in C['parts']:
 ob=JOINED[part['part_id']];st=stats(ob.data);assert st['triangles']<=part['triangle_budget'] and not st['nonmanifold_edges'] and not st['zero_area_faces'] and not st['loose_vertices'] and st['all_shells_outward'] and st['uv0_finite_0_1'],(part['part_id'],st)
 assert tuple(ob.location)==(0.,0.,0.) and tuple(ob.rotation_euler)==(0.,0.,0.) and tuple(ob.scale)==(1.,1.,1.) and not ob.parent
 assert not ob.data.validate(verbose=False,clean_customdata=False)
 lo=[min(v.co[i] for v in ob.data.vertices) for i in range(3)];hi=[max(v.co[i] for v in ob.data.vertices) for i in range(3)]
 st.update({'single_mesh_object':True,'single_mesh_datablock':True,'identity_transform':True,'budget':part['triangle_budget'],'budget_pass':True,'material_roles':[m.name for m in ob.data.materials],'bounds_min_m':lo,'bounds_max_m':hi,'envelope_m':[hi[i]-lo[i] for i in range(3)],'collision':'not_authored_in_this_export; engine-side assignment pending','lightmap_uv':'not_authored','LOD1':'not_in_first_priority_pack','normals':'outward closed solid shells; source face normals checked'})
 rec=dict(part);rec.update({'glb':'exports/'+part['part_id']+'.glb','preview':'previews/'+part['part_id']+'.png','source_master':'MASTER__'+part['part_id'],'export_object':part['part_id'],'qa':st});manifest['parts'].append(rec)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.export_scene.gltf(filepath=str(R/rec['glb']),export_format='GLB',use_selection=True,export_extras=True,export_cameras=False,export_lights=False,export_yup=True,export_apply=True)
manifest['reuse_evidence']={'editable_component_objects':sum(len(r.children) for r in MASTERS.values()),'unique_component_meshes':len(done),'whole_part_export_objects':len(JOINED),'workflow':'Edit linked source components, rebuild one joined export per dimension variant, instance the whole exported part in the engine.'}
(R/'manifest.json').write_text(json.dumps(manifest,indent=2));(R/'qa'/'source_geometry_qa.json').write_text(json.dumps({'parts':{x['part_id']:x['qa'] for x in manifest['parts']},'pass':True},indent=2));print('JOINED_EXPORTS_READY',[(x['part_id'],x['qa']['triangles']) for x in manifest['parts']],flush=True)

# Studio preview uses the actual joined exports, not a higher-detail substitute.
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=32;S.cycles.use_denoising=False;S.render.resolution_x=700;S.render.resolution_y=650;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.world.color=(.25,.25,.25);S.view_settings.view_transform='AgX';MASTER.hide_render=True
m=bpy.data.materials.new('PREVIEW_GROUND');m.diffuse_color=(.10,.115,.12,1)
gme=bpy.data.meshes.new('PREVIEW_ground');gme.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);gme.materials.append(m);ground=bpy.data.objects.new('PREVIEW_ground',gme);STUDIO.objects.link(ground)
for name,pos,power,size in [('key',(-5,-7,10),2000,7),('fill',(6,-3,7),1200,6),('rim',(0,5,8),1500,5)]:
 ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.shape='DISK';ld.size=size;lo=bpy.data.objects.new(name,ld);STUDIO.objects.link(lo);lo.location=pos;lo.rotation_euler=(Vector((0,0,1.5))-lo.location).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Preview_camera');cam=bpy.data.objects.new('Preview_camera',cd);STUDIO.objects.link(cam);S.camera=cam;cd.type='ORTHO'
for ob in JOINED.values():ob.hide_render=True
for part in manifest['parts']:
 ob=JOINED[part['part_id']];ob.hide_render=False;lo=Vector(part['qa']['bounds_min_m']);hi=Vector(part['qa']['bounds_max_m']);target=(lo+hi)/2;cam.location=target+Vector((.85,-2,1))*max(hi-lo)*2;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();inv=cam.rotation_euler.to_matrix().transposed();vs=[inv@(Vector((x,y,z))-target) for x in (lo.x,hi.x) for y in (lo.y,hi.y) for z in (lo.z,hi.z)];cd.ortho_scale=max(max(v.x for v in vs)-min(v.x for v in vs),(max(v.y for v in vs)-min(v.y for v in vs))*700/650)*1.2;ground.location.z=lo.z-.006;S.render.filepath=str(R/part['preview'])
 if not opt.skip_render:bpy.ops.render.render(write_still=True)
 ob.hide_render=True
for i,(pid,r) in enumerate(MASTERS.items()):r.location=((i%3)*4.5,12+(i//3)*4,0)
for i,(pid,ob) in enumerate(JOINED.items()):ob.location=((i%3)*4.5,(i//3)*4,0);ob.hide_render=False
# Export objects have already been verified/exported at identity. For saved master,
# keep export transforms identity too; arrange only editable masters and hide exports.
for ob in JOINED.values():ob.location=(0,0,0)
EXPORT.hide_viewport=True;EXPORT.hide_render=True;MASTER.hide_render=False
S['README']='See README.md. Import-spec joined parts at origin in 02_SINGLE_MESH_EXPORTS. Editable linked sources laid out separately. All illustrative; Unreal not tested.'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Galli_Parts_v003.blend'));print('GALLI_PARTS_V003_COMPLETE',flush=True)
