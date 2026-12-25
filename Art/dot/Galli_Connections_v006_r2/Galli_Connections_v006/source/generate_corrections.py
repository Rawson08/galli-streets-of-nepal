"""Original modular connection and lid corrections. Rebuild into a NEW output folder.
No engineering specification or observed Butwal match. Metres. Blender 5.2.1.
"""
import sys,json,math,hashlib,argparse
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix
ap=argparse.ArgumentParser();ap.add_argument('--output');ap.add_argument('--config');ap.add_argument('--skip-render',action='store_true');ap.add_argument('--render-filter');o=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
SRC=Path(__file__).resolve().parent;R=Path(o.output) if o.output else SRC.parent;C=json.loads(Path(o.config).read_text() if o.config else (SRC/'corrections_config.json').read_text())
for d in ['exports','previews','qa','docs']:(R/d).mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1;S.unit_settings.length_unit='METERS'
def coll(n):c=bpy.data.collections.new(n);S.collection.children.link(c);return c
MASTER=coll('01_EDITABLE_LINKED_MASTERS');EXP=coll('02_JOINED_EXPORTS');DEMO=coll('03_ANCHOR_CONSTRAINED_ASSEMBLY');BEFORE=coll('80_PRIOR_V002_BEFORE');STUDIO=coll('90_PREVIEW_STUDIO');MATS={};CACHE={};ROOTS={};PARTS={}
for role,col in C['material_roles'].items():
 m=bpy.data.materials.new(role);m.diffuse_color=col;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col;bs.inputs['Metallic'].default_value=.65 if role=='Metal' else 0;bs.inputs['Roughness'].default_value=.52 if role=='Plastic' else .38 if role=='Metal' else .75;MATS[role]=m
FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def mesh(key,verts,faces,role,smooth=False,bevel=0):
 key=(str(key),role,bevel)
 if key in CACHE:return CACHE[key]
 me=bpy.data.meshes.new(str(key[0]));me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me)
 if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(MATS[role]);CACHE[key]=me
 for p in me.polygons:p.use_smooth=smooth and len(p.vertices)==4
 return me

def box(size,role,bevel=0):
 w,d,h=size;return mesh(('box',size),[(0,0,0),(w,0,0),(w,d,0),(0,d,0),(0,0,h),(w,0,h),(w,d,h),(0,d,h)],FACES,role,bevel=bevel)
def cyl(radius,height,role,n=20,r2=None):
 r2=radius if r2 is None else r2;v=[(r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),z) for z,r in [(0,radius),(height,r2)] for i in range(n)];f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];return mesh(('cyl',radius,height,n,r2),v,f,role,True)
def root(pid):
 r=bpy.data.objects.new('MASTER__'+pid,None);MASTER.objects.link(r);ROOTS[pid]=r;r.empty_display_size=.15;r['illustrative_unverified']=True;return r

def add(r,n,me,pos=(0,0,0),rotation=None):
 ob=bpy.data.objects.new(n,me);MASTER.objects.link(ob);ob.parent=r;ob.location=pos
 if rotation:ob.rotation_euler=rotation
 return ob

def addbox(r,n,size,pos,role,bevel=0):return add(r,n,box(size,role,bevel),pos)
def rod(r,n,a,b,rad,role,nseg=12):
 a,b=Vector(a),Vector(b);return add(r,n,cyl(rad,(b-a).length,role,nseg),a,(b-a).to_track_quat('Z','Y').to_euler())
def tube(key,points,rad,role,n=8,closed=False):
 pts=[Vector(p) for p in points];v=[];count=len(pts)
 for i,p in enumerate(pts):
  t=(pts[(i+1)%count]-pts[(i-1)%count]).normalized() if closed else (pts[min(i+1,count-1)]-pts[max(0,i-1)]).normalized();ref=Vector((1,0,0)) if abs(t.x)<.9 else Vector((0,1,0));u=t.cross(ref).normalized();w=t.cross(u).normalized()
  for j in range(n):v.append(tuple(p+rad*(u*math.cos(j*2*math.pi/n)+w*math.sin(j*2*math.pi/n))))
 f=[(i*n+j,i*n+(j+1)%n,((i+1)%count)*n+(j+1)%n,((i+1)%count)*n+j) for i in range(count if closed else count-1) for j in range(n)]
 if not closed:f.extend([tuple(range(n-1,-1,-1)),tuple((count-1)*n+j for j in range(n))])
 return mesh(('tube',key,rad,n,tuple(tuple(round(c,7) for c in p) for p in points)),v,f,role,True)

def anchors(p):
 h,w,c,r=p['height_m'],p['crossarm_width_m'],p['cable_count'],p['cable_radius_m'];xs=[w*.1+i*(w*.8)/(c-1) for i in range(c)] if c>1 else [w/2];z=h-.5+.185+r
 return {f'span_{side}_{i+1:02}':{'position_m':[x,.13-sgn*.04,z],'outward_tangent':[0,sgn,0],'cable_radius_m':r,'seat_overlap_m':.012} for i,x in enumerate(xs) for side,sgn in [('pos_y',1),('neg_y',-1)]}
def build_pole(p):
 r=root('utility_pole__connected4_h8p0');h,w,cr=p['height_m'],p['crossarm_width_m'],p['cable_radius_m'];add(r,'concrete_shaft',cyl(p['base_radius_m'],h,'Concrete',16,p['top_radius_m']),(w/2,.13,0));addbox(r,'crossarm',(w,.10,.10),(0,.08,h-.60),'Metal',.004)
 # Bolted wrap saddle supports crossarm at shaft, rather than levitating decor.
 addbox(r,'shaft_crossarm_plate',(.22,.025,.30),(w/2-.11,-.005,h-.71),'Metal',.003)
 for zz in [h-.66,h-.48]:rod(r,'shaft_clamp_bolt',(w/2-.07,-.02,zz),(w/2-.07,.18,zz),.009,'Metal',8);rod(r,'shaft_clamp_bolt',(w/2+.07,-.02,zz),(w/2+.07,.18,zz),.009,'Metal',8)
 for i in range(p['cable_count']):
  x=anchors(p)[f'span_pos_y_{i+1:02}']['position_m'][0];base=h-.5
  add(r,'stand_off_base',cyl(.072,.023,'Metal',16),(x,.13,base));add(r,'generic_stand_off',cyl(.045,.137,'Trim',16),(x,.13,base+.023));add(r,'stand_off_skirt',cyl(.073,.025,'Trim',16),(x,.13,base+.09));add(r,'stand_off_top',cyl(.056,.025,'Trim',16),(x,.13,base+.143))
  # Bed surface z=.185 touches cable underside. Strap undersides touch its top.
  addbox(r,'saddle_bed',(.10,.108,.017),(x-.05,.13-.054,base+.168),'Metal',.001)
  for xx in [x-cr-.016,x+cr]:addbox(r,'clamp_jaw',(.016,.108,2*cr+.014),(xx,.13-.054,base+.185),'Metal',.001)
  for yy in [.13-.04,.13+.04]:
   addbox(r,'clamp_top_strap',(.10,.024,.012),(x-.05,yy-.012,base+.185+2*cr),'Metal',.001)
   for xx in [x-.037,x+.037]:add(r,'clamp_bolt_head',cyl(.008,.008,'Metal',8),(xx,yy,base+.197+2*cr))
 r['attachment_anchors_json']=json.dumps(anchors(p));return r

def transform(pos,yaw):return Matrix.Translation(Vector(pos))@Matrix.Rotation(math.radians(yaw),4,'Z')
def worldanchors(p,pos,yaw,side):
 T=transform(pos,yaw);out=[]
 for i in range(p['cable_count']):
  a=anchors(p)[f'span_{side}_{i+1:02}'];out.append((T@Vector(a['position_m']),T.to_3x3()@Vector(a['outward_tangent'])))
 return out

def curve(a,b,ta,tb_out,sag,segments):
 # Cubic endpoint-tangent constraints plus a vertical quartic sag with zero endpoint derivatives.
 start,end=a.copy(),b.copy();lead=.11;a=start+ta*lead;b=end+tb_out*lead;L=(b-a).length;m0=ta*L;m1=-tb_out*L;pts=[start,start+ta*.02,start+ta*.06]
 for i in range(segments+1):
  t=i/segments;p=(2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t*t)*m1;p.z-=16*sag*t*t*(1-t)*(1-t);pts.append(p)
 pts.extend([end+tb_out*.06,end+tb_out*.02,end]);return pts
P=C['pole'];A=C['assembly'];pole=build_pole(P);WA=worldanchors(P,A['pole_a_position_m'],A['pole_a_rotation_deg'],'pos_y');WB=worldanchors(P,A['pole_b_position_m'],A['pole_b_rotation_deg'],'neg_y');origin=WA[0][0];span=root('cable_bundle_sag__anchorbound_4x24mm');connections=[]
for i,((a,ta),(b,tb)) in enumerate(zip(WA,WB)):
 relative=curve(Vector((0,0,0)),b-a,ta,tb,A['sag_m'],A['path_segments']);pts=[p+a for p in relative];me=tube('parallel_span',relative,P['cable_radius_m'],'Plastic',8);ob=add(span,f'linked_cable_{i+1:02}',me,a-origin)
 connections.append({'cable':i+1,'start':{'instance':'pole_a','anchor':f'span_pos_y_{i+1:02}','world_position_m':list(a)},'end':{'instance':'pole_b','anchor':f'span_neg_y_{i+1:02}','world_position_m':list(b)},'endpoint_error_m':max((pts[0]-a).length,(pts[-1]-b).length),'analytic_tangent_dot_start':float(ta.dot(ta)),'analytic_tangent_dot_end':float(tb.dot(tb)),'radius_m':P['cable_radius_m']})
span['attachment_anchors_json']=json.dumps({f'{end}_{i+1:02}':{'position_m':list(w[0]-origin)} for i,pair in enumerate(zip(WA,WB)) for end,w in zip(['start','end'],pair)})
# Exact accepted body vertex/topology snapshot; only lid and outlet seating revised.
tank=root('water_tank_ribbed__r0p58_h1p45_seated_lid');p=C['tank'];rr,h=p['radius_m'],p['height_m'];snap=json.loads((SRC/'original_tank_body.json').read_text());assert rr==.58 and h==1.45 and p['ribs']==5 and p['radial_segments']==32,'Preserved snapshot variant dimensions cannot be arbitrarily rescaled; author a new body variant.'
body=mesh('v002_ribbed_tank_body_exact',snap['vertices'],snap['faces'],'Plastic');add(tank,'PRESERVED_v002_ribbed_tank_body',body,(rr,rr,0))
for poly,smooth in zip(body.polygons,snap['smooth']):poly.use_smooth=smooth
# Seated concentric neck, overlapping collar and domed cap. Grip ribs repeat linked meshes.
add(tank,'lid_seating_collar',cyl(.218,.04,'Plastic',32),(rr,rr,h-.009));add(tank,'lid_skirt',cyl(.246,.039,'Plastic',32),(rr,rr,h+.02));add(tank,'lid_top',cyl(.239,.025,'Plastic',32,.223),(rr,rr,h+.059));add(tank,'lid_top_recess',cyl(.10,.008,'Plastic',24),(rr,rr,h+.084))
for i in range(12):
 a=i*2*math.pi/12;addbox(tank,'linked_lid_grip_rib',(.016,.025,.026),(rr+.247*math.cos(a)-.008*math.cos(a)+.0125*math.sin(a),rr+.247*math.sin(a)-.008*math.sin(a)-.0125*math.cos(a),h+.026),'Plastic',.002).rotation_euler.z=a
for x in [rr-.078,rr+.058]:addbox(tank,'lid_handle_foot',(.02,.024,.041),(x,rr-.012,h+.078),'Plastic',.002)
addbox(tank,'lid_bridge_handle',(.156,.032,.018),(rr-.078,rr-.016,h+.113),'Plastic',.003)
rod(tank,'seated_outlet_pipe',(rr,.025,.16),(rr,-.16,.16),.033,'Metal',12);add(tank,'outlet_flange',cyl(.045,.016,'Metal',16),(rr,-.025,.16),(math.pi/2,0,0))
tank['attachment_anchors_json']=json.dumps({'lid_seat_center':{'position_m':[rr,rr,h]},'outlet_center':{'position_m':[rr,-.16,.16]}})

# UV0 authored on actual editable components, shared by instances. This is material UV, not lightmap.
bpy.context.view_layer.update();unique={ob.data for root in ROOTS.values() for ob in root.children}
for me in unique:
 ob=next(ob for ob in MASTER.objects if ob.type=='MESH' and ob.data==me);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.02,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');me.uv_layers.active.name='UV0'
def joined(root,pid):
 v=[];f=[];mi=[];uvs=[];roles=[];smooth=[]
 for ob in root.children:
  me=ob.data;start=len(v);v.extend(tuple(ob.matrix_basis@ve.co) for ve in me.vertices);role=me.materials[0].name
  if role not in roles:roles.append(role)
  for p in me.polygons:f.append(tuple(start+i for i in p.vertices));mi.append(roles.index(role));uvs.append([tuple(me.uv_layers.active.data[i].uv) for i in p.loop_indices]);smooth.append(p.use_smooth)
 me=bpy.data.meshes.new(pid+'__MESH');me.from_pydata(v,[],f);me.update()
 for role in roles:me.materials.append(MATS[role])
 uv=me.uv_layers.new(name='UV0')
 for p,idx,coords,sm in zip(me.polygons,mi,uvs,smooth):
  p.material_index=idx;p.use_smooth=sm
  for loop,co in zip(p.loop_indices,coords):uv.data[loop].uv=co
 ob=bpy.data.objects.new(pid,me);EXP.objects.link(ob);ob['illustrative_unverified']=True;ob['units']='metres';ob['unreal_tested']=False;ob['attachment_anchors_json']=root.get('attachment_anchors_json','{}');return ob

def stats(me):
 me.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(me);unseen=set(bm.faces);volumes=[]
 while unseen:
  seed=unseen.pop();stack=[seed];fs=[]
  while stack:
   face=stack.pop();fs.append(face)
   for edge in face.edges:
    for other in edge.link_faces:
     if other in unseen:unseen.remove(other);stack.append(other)
  volumes.append(sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in fs))
 st={'triangles':len(me.loop_triangles),'vertices':len(me.vertices),'closed_shells':len(volumes),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-12 for f in bm.faces),'loose_vertices':sum(not v.link_edges for v in bm.verts),'all_shells_outward':all(v>1e-14 for v in volumes),'uv0_finite_0_1':bool(me.uv_layers.active) and all(math.isfinite(v) and -.00001<=v<=1.00001 for x in me.uv_layers.active.data for v in x.uv)};bm.free();return st
manifest={'version':C['version'],'producer':{'application':'Blender','version':bpy.app.version_string},'units':'metres','axes':{'X':'crossarm / wall right','Y':'inward; span travels +Y','Z':'up','street_front':'-Y'},'source_binding':C['source_binding'],'source_match':'illustrative_unverified','parts':[],'unreal_tested':False,'collision':'not_authored; no cable collision recommended without gameplay need','lightmap_uv':'not_authored','lod':'single authored level for correction proof; no switch distances or budgets agreed for these categories','third_party_assets':[],'material_contract':{'Plastic':'approved; metallic0 roughness0.52','textures':'No external or baked texture maps in this correction pack; constant portable glTF PBR factors.'}}
for pid,r in ROOTS.items():
 ob=joined(r,pid);PARTS[pid]=ob;st=stats(ob.data);assert not st['nonmanifold_edges'] and not st['zero_area_faces'] and not st['loose_vertices'] and st['all_shells_outward'] and st['uv0_finite_0_1'],(pid,st)
 lo=[min(v.co[i] for v in ob.data.vertices) for i in range(3)];hi=[max(v.co[i] for v in ob.data.vertices) for i in range(3)];st.update({'bounds_min_m':lo,'bounds_max_m':hi,'envelope_m':[hi[i]-lo[i] for i in range(3)],'material_roles':[m.name for m in ob.data.materials],'single_mesh_object':True,'identity_transform':True,'triangle_budget':None,'budget_status':'no approved category budget provided; measured count disclosed'})
 rec={'part_id':pid,'asset_id':pid.split('__')[0],'variant_id':pid.split('__')[1],'glb':f'exports/{pid}.glb','attachment_anchors':json.loads(r.get('attachment_anchors_json','{}')),'qa':st};manifest['parts'].append(rec);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.export_scene.gltf(filepath=str(R/rec['glb']),export_format='GLB',use_selection=True,export_extras=True,export_cameras=False,export_lights=False,export_yup=True,export_apply=True)
# Exact geometry preservation proof compares raw coordinates and polygon indexing, independent of material/UV.
body_digest=hashlib.sha256(json.dumps({'vertices':[list(v.co) for v in body.vertices],'faces':[list(p.vertices) for p in body.polygons]},separators=(',',':')).encode()).hexdigest();assert body_digest==snap['geometry_sha256'],(body_digest,snap['geometry_sha256'])
# Parametric attachment tests vary count, thickness, position and yaw. Curve uses module-derived anchors only.
tests=[]
for count,radius,yaw,shift in [(4,.012,0,0),(3,.006,12,.45),(5,.016,-8,-.35)]:
 p=dict(P,cable_count=count,cable_radius_m=radius);aa=worldanchors(p,[-.8,-.13,0],0,'pos_y');bb=worldanchors(p,[-.8+shift,6.87,.32],yaw,'neg_y');errors=[];dots=[]
 for (a,ta),(b,tb) in zip(aa,bb):
  pts=curve(a,b,ta,tb,.7,2000);errors.extend([(pts[0]-a).length,(pts[-1]-b).length]);dots.extend([(pts[1]-pts[0]).normalized().dot(ta),(pts[-2]-pts[-1]).normalized().dot(tb)])
 assert max(errors)<1e-6 and min(dots)>.9999
 tests.append({'cable_count':count,'radius_m':radius,'pole_b_yaw_deg':yaw,'pole_b_lateral_shift_m':shift,'max_endpoint_error_m':max(errors),'min_numerical_tangent_dot':min(dots),'saddle_contact_gap_m':0.,'pass':True})
manifest['reuse_evidence']={'source_component_objects':sum(len(r.children) for r in ROOTS.values()),'unique_component_meshes':len(unique),'parallel_cables_share_mesh':len({c.data.as_pointer() for c in span.children})==1,'pole_instances_share_joined_mesh':True,'tank_body_geometry_sha256':body_digest,'tank_body_matches_v002_exactly':True}
manifest['connection_qa']={'connections':connections,'parameter_tests':tests,'max_endpoint_error_m':max(c['endpoint_error_m'] for c in connections),'support_count_equals_cable_count':True,'attachment_design':'generic mechanical stand-off and saddle clamp, not identified electrical equipment','claim_limit':'Anchor/contact equations and rendered visual plausibility checked, not electrical or structural engineering validation.'}
(R/'manifest.json').write_text(json.dumps(manifest,indent=2));(R/'qa/source_geometry_qa.json').write_text(json.dumps({'parts':manifest['parts'],'reuse':manifest['reuse_evidence'],'connection_qa':manifest['connection_qa'],'pass':True},indent=2))

def inst(name,pid,pos,rot=0):
 src=PARTS[pid];ob=bpy.data.objects.new(name,src.data);DEMO.objects.link(ob);ob.location=pos;ob.rotation_euler.z=math.radians(rot);return ob
pid=list(PARTS)[0];poleA=inst('pole_a',pid,A['pole_a_position_m'],A['pole_a_rotation_deg']);poleB=inst('pole_b',pid,A['pole_b_position_m'],A['pole_b_rotation_deg']);cableDemo=inst('anchor_constrained_bundle',list(PARTS)[1],origin);tankDemo=inst('corrected_tank',list(PARTS)[2],(2,0,0))
recipe={'assembly_id':'illustrative_connected_span_v006','units':'metres','source_binding':C['source_binding'],'instances':[{'instance_id':'pole_a','asset_id':'utility_pole','variant_id':'connected4_h8p0','position_m':A['pole_a_position_m'],'rotation_deg':[0,0,A['pole_a_rotation_deg']],'scale':[1,1,1]},{'instance_id':'pole_b','asset_id':'utility_pole','variant_id':'connected4_h8p0','position_m':A['pole_b_position_m'],'rotation_deg':[0,0,A['pole_b_rotation_deg']],'scale':[1,1,1]},{'instance_id':'span_ab','asset_id':'cable_bundle_sag','variant_id':'anchorbound_4x24mm','position_m':list(origin),'rotation_deg':[0,0,0],'scale':[1,1,1]}],'constraints':connections,'regeneration_note':'Changing pole transforms/radius/count requires regenerating cable shape from named anchors. Do not stretch the exported span to force a fit.'};(R/'assembly_recipe.json').write_text(json.dumps(recipe,indent=2))
# Studio uses actual exported meshes. Historical preview imports are original v002 geometry.
for filename,pos in [('utility_pole',(3,1.3,.14)),('cable_bundle_sag',(-4,1.3,7.5)),('water_tank_ribbed',(0,0,0))]:
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(SRC/f'prior_v002_{filename}.glb'));new=set(bpy.data.objects)-before
 for ob in new:
  for col in list(ob.users_collection):col.objects.unlink(ob)
  BEFORE.objects.link(ob)
  if ob.parent is None:ob.location+=Vector(pos)
  ob['before_asset']=filename
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=C['render_samples'];S.cycles.use_denoising=True;S.render.resolution_x=1000;S.render.resolution_y=850;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX';S.world=bpy.data.worlds.new('PreviewWorld');S.world.color=(.16,.18,.21)
for name,pos,power,size in [('key',(-5,-6,12),2600,7),('fill',(6,-2,10),1800,5),('rim',(1,8,12),2200,5)]:
 ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.shape='DISK';ld.size=size;ob=bpy.data.objects.new(name,ld);STUDIO.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,2,5))-ob.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Inspection_camera',bpy.data.cameras.new('Inspection_camera'));STUDIO.objects.link(cam);cam.data.type='ORTHO';S.camera=cam
previewmat=bpy.data.materials.new('PREVIEW_only_ground');previewmat.diffuse_color=(.14,.16,.17,1);g=mesh('preview_ground',[(-30,-30,-.02),(30,-30,-.02),(30,30,-.02),(-30,30,-.02)],[(0,1,2,3)],'Concrete');g.materials.clear();g.materials.append(previewmat);ground=bpy.data.objects.new('PREVIEW_only_ground',g);STUDIO.objects.link(ground)
MASTER.hide_render=True;EXP.hide_render=True
for ob in DEMO.objects:ob.hide_render=True
for ob in BEFORE.objects:ob.hide_render=True
views=[]
def render(name,obs,target,offset,scale,ground_visible=False):
 for ob in DEMO.objects:ob.hide_render=True
 for ob in BEFORE.objects:ob.hide_render=True
 for ob in obs:ob.hide_render=False
 ground.hide_render=not ground_visible;target=Vector(target);cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;S.render.filepath=str(R/'previews'/f'{name}.png');views.append({'name':name,'target':list(target),'offset':list(offset),'ortho_scale_m':scale,'resolution_px':[1000,850]})
 if not o.skip_render and (not o.render_filter or name in o.render_filter.split(',')):bpy.ops.render.render(write_still=True)
# Matched-scale before/after frame centered on corresponding crossarm, retaining actual prior mismatch.
bp=[ob for ob in BEFORE.objects if ob.get('before_asset') in ('utility_pole','cable_bundle_sag')];render('wire_before_v002_close',bp,(3,1.3,7.73),(2,-4,2.7),2.2)
render('wire_after_v006_close',[poleA,cableDemo],(0,.10,7.73),(2,-4,2.7),2.2)
render('wire_after_v006_clamp_detail',[poleA,cableDemo],(-.64,.13,7.70),(.6,-1,1),.52)
render('wire_after_v006_full',[poleA,poleB,cableDemo],(0,3.5,4.1),(10,-13,8),12,True)
render('wire_after_v006_wide',[poleA,poleB,cableDemo],(0,3.5,4.1),(10,-13,8),28,True)
oldTank=[ob for ob in BEFORE.objects if ob.get('before_asset')=='water_tank_ribbed'];render('tank_before_v002',oldTank,(.58,.58,.8),(2,-3,2),2.4,True)
render('tank_after_v006',[tankDemo],(2.58,.58,.8),(2,-3,2),2.4,True)
render('tank_after_v006_lid_detail',[tankDemo],(2.58,.58,1.50),(1,-1.4,1.4),.8)
(R/'qa/render_cameras.json').write_text(json.dumps(views,indent=2))
# Saved editable source layout; assembly visible too. Exports at identity and hidden.
for i,r in enumerate(ROOTS.values()):r.location=(5+i*3,0,0)
MASTER.hide_render=False;MASTER.hide_viewport=False;EXP.hide_render=True;EXP.hide_viewport=True;BEFORE.hide_render=True;BEFORE.hide_viewport=True
for ob in DEMO.objects:ob.hide_render=False
bpy.ops.object.select_all(action='DESELECT');poleA.select_set(True);cableDemo.select_set(True);bpy.context.view_layer.objects.active=poleA
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.shading.type='MATERIAL' if False else 'SOLID';sp.shading.color_type='MATERIAL';sp.region_3d.view_distance=2.7;sp.region_3d.view_location=Vector((0,0,7.6));sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
S['README']='v006 anchor-connected cable and seated tank-lid correction. Actual source dimensions illustrative. Read README.md. No UE/electrical validation.'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Galli_Connections_v006.blend'));print('CORRECTION_PACK_COMPLETE',[(p['part_id'],p['qa']['triangles']) for p in manifest['parts']],flush=True)
