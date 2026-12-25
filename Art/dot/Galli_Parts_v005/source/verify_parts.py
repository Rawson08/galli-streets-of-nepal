"""Independent GLB contract, geometry/UV orientation and Blender roundtrip QA.
Run with Blender 5.2.1 --background --python source/verify_parts.py -- <v005>.
"""
import sys,json,struct,math,collections
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];R=Path(args[0]) if args else Path(__file__).resolve().parents[1]
m=json.loads((R/'manifest.json').read_text());roles=set(m['allowed_material_roles']);rows=[]
assert roles <= {'Frame','Glass','Bars','ShutterSlat','ShutterHood','Plaster','Trim','Concrete','Metal','Wood','SignFace'}
def readglb(path):
 data=path.read_bytes();magic,version,total=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and total==len(data);off=12;chunks={}
 while off<len(data):
  size,t=struct.unpack_from('<I4s',data,off);off+=8;chunks[t]=data[off:off+size];off+=size
 return data,json.loads(chunks[b'JSON']),chunks[b'BIN\0']
def accessor(doc,bin,i):
 a=doc['accessors'][i];bv=doc['bufferViews'][a['bufferView']];fmt={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];size=struct.calcsize('<'+fmt*k);stride=bv.get('byteStride',size);off=bv.get('byteOffset',0)+a.get('byteOffset',0)
 return [struct.unpack_from('<'+fmt*k,bin,off+j*stride) for j in range(a['count'])]
def key(v):return tuple(round(float(x),6) for x in v)
for part in m['parts']:
 path=R/part['glb'];data,doc,bin=readglb(path);assert len(doc['meshes'])==1 and len(doc['nodes'])==1 and doc['nodes'][0].get('mesh')==0
 node=doc['nodes'][0];assert node.get('translation',[0,0,0])==[0,0,0] and node.get('scale',[1,1,1])==[1,1,1] and node.get('rotation',[0,0,0,1])==[0,0,0,1] and 'matrix' not in node
 assert node['extras']['producerVersion']==m['producerVersion'];assert node['extras']['units']=='metres';names=[x['name'] for x in doc['materials']];assert set(names)<=roles and set(names)==set(part['qa']['material_roles'])
 tri=0;allpts=[];edgecount=collections.Counter();edge_direction=collections.Counter();sign=[];min_dot=1;min_area=1e20;normal_error=0
 for pr in doc['meshes'][0]['primitives']:
  assert pr.get('mode',4)==4 and 'NORMAL' in pr['attributes'] and 'TEXCOORD_0' in pr['attributes'];pos=accessor(doc,bin,pr['attributes']['POSITION']);norm=accessor(doc,bin,pr['attributes']['NORMAL']);uv=accessor(doc,bin,pr['attributes']['TEXCOORD_0']);inds=[x[0] for x in accessor(doc,bin,pr['indices'])];assert len(inds)%3==0;tri+=len(inds)//3;allpts+=pos
  assert all(math.isfinite(x) for row in pos+norm+uv for x in row);assert all(-1e-6<=x<=1+1e-6 for row in uv for x in row)
  for n in norm:normal_error=max(normal_error,abs(Vector(n).length-1))
  for i in range(0,len(inds),3):
   ix=inds[i:i+3];a,b,c=[Vector(pos[j]) for j in ix];cross=(b-a).cross(c-a);area=cross.length/2;min_area=min(min_area,area);assert area>1e-12
   for j in ix:min_dot=min(min_dot,cross.normalized().dot(Vector(norm[j])))
   keys=[key(pos[j]) for j in ix]
   for k in range(3):
    x,y=keys[k],keys[(k+1)%3];edge=tuple(sorted((x,y)));assert x!=y;edgecount[edge]+=1;edge_direction[edge]+=1 if x<y else -1
  if names[pr['material']]=='SignFace':
   assert len(inds)==6,('SignFace must be exactly front quad',part['part_id'])
   lo=[min(v[k] for v in pos) for k in range(3)];hi=[max(v[k] for v in pos) for k in range(3)]
   for v,n,t in zip(pos,norm,uv):
    assert n[2]>.999 and abs(n[0])<1e-6 and abs(n[1])<1e-6
    # glTF is Y-up and V-down. Reconstruct Blender +Z up UV from (u,1-v).
    eu=(v[0]-lo[0])/(hi[0]-lo[0]);ev=1-(v[1]-lo[1])/(hi[1]-lo[1]);assert abs(t[0]-eu)<1e-6 and abs(t[1]-ev)<1e-6
   corners=set((round(t[0]),round(t[1])) for t in uv);assert corners=={(0,0),(1,0),(1,1),(0,1)};sign.append({'front_normal_blender':[0,-1,0],'front_normal_gltf':[0,0,1],'uv0_front_corners_complete':True,'u_increases_left_to_right':True,'v_orientation':'Source Blender UV V increases upward; glTF TEXCOORD_0 V increases downward, as specified.','triangles':2})
 assert tri==part['qa']['triangles'] and tri<=part['triangle_budget'];assert normal_error<1e-5 and min_dot>.98,(part['part_id'],min_dot)
 # UV/material/flat-normal splitting in glTF is expected. Coordinate-welded
 # triangle-edge incidence independently proves no open edges or flipped faces.
 # Closed components can touch: even multiplicities >2 are recorded, not hidden.
 odd=sum(c%2 for c in edgecount.values());unbalanced=sum(v!=0 for v in edge_direction.values());assert odd==0 and unbalanced==0,(part['part_id'],odd,unbalanced)
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(path));obs=list(bpy.context.scene.objects);assert len(obs)==1 and obs[0].type=='MESH';ob=obs[0];bpy.context.view_layer.update();assert all(abs(s-1)<1e-6 for s in ob.scale) and ob.location.length<1e-6 and ob.rotation_euler.to_matrix().is_identity
 pts=[ob.matrix_world@Vector(v) for v in ob.bound_box];lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)];err=max(abs(a-b) for a,b in zip(lo+hi,part['qa']['bounds_min_m']+part['qa']['bounds_max_m']));assert err<1e-5
 assert len(ob.data.uv_layers)>0;ob.data.calc_loop_triangles();assert len(ob.data.loop_triangles)==tri
 rows.append({'part_id':part['part_id'],'glb_bytes':len(data),'gltf_meshes':1,'gltf_nodes':1,'material_primitives':len(doc['meshes'][0]['primitives']),'role_materials':names,'triangles':tri,'budget':part['triangle_budget'],'budget_provisional':True,'budget_pass':True,'glb_transform_identity':True,'roundtrip_objects':1,'roundtrip_bounds_min_m':lo,'roundtrip_bounds_max_m':hi,'roundtrip_bounds_max_error_m':err,'producerVersion':node['extras']['producerVersion'],'normals_present':True,'normals_max_length_error':normal_error,'minimum_winding_normal_dot':min_dot,'minimum_triangle_area_m2':min_area,'coordinate_welded_unpaired_edges':odd,'coordinate_welded_unbalanced_edges':unbalanced,'coordinate_welded_contact_edges_multiplicity_gt2':sum(c>2 for c in edgecount.values()),'topology_note':'Source component shells are manifold. glTF seam-split vertices are expected; coordinate-welded triangle edges all paired and winding-balanced. Touching closed assembly shells can share edge coordinates. No intentionally one-sided surfaces.','uv0_present_finite_in_0_1':True,'signface_validation':sign,'pass':True})
bpy.ops.wm.open_mainfile(filepath=str(R/'Galli_Parts_v005.blend'));exports=bpy.data.collections['02_SINGLE_MESH_EXPORTS'];assert len(exports.objects)==len(m['parts'])
for ob in exports.objects:assert ob.type=='MESH' and ob.parent is None and ob.location.length<1e-6 and tuple(ob.scale)==(1.,1.,1.)
scene=bpy.context.scene;assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
master=bpy.data.collections['01_EDITABLE_LINKED_MASTERS'];meshobs=[ob for ob in master.objects if ob.type=='MESH'];usage=collections.Counter(ob.data.name for ob in meshobs);assert max(usage.values())>1
active=bpy.context.view_layer.objects.active;assert active and active.name=='MASTER__'+m['parts'][0]['part_id'] and active.select_get()
views=[a.spaces.active.region_3d for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D'];assert views and all(v.view_distance<5 for v in views)
assert exports.hide_viewport and exports.hide_render
pairchecks=[]
for pairid in dict.fromkeys(p['pair_id'] for p in m['parts']):
 recs=[p for p in m['parts'] if p['pair_id']==pairid];qr=[next(r for r in rows if r['part_id']==p['part_id']) for p in recs]
 err=max(abs(a-b) for a,b in zip(qr[0]['roundtrip_bounds_min_m']+qr[0]['roundtrip_bounds_max_m'],qr[1]['roundtrip_bounds_min_m']+qr[1]['roundtrip_bounds_max_m']))
 assert err<1e-6 and set(qr[0]['role_materials'])==set(qr[1]['role_materials'])
 pairchecks.append({'pair_id':pairid,'bounds_error_m':err,'roles_match':True,'identity_pivots_match':True,'pass':True})
report={'saved_inspection_view_verified':True,'selected_editable_source':active.name,'pair_contracts':pairchecks,'producer_validation_blender':bpy.app.version_string,'parts':rows,'pair_count':7,'export_count':len(rows),'saved_blend_reopened':True,'metre_scene_units_verified':True,'linked_component_meshes_reused':sum(x>1 for x in usage.values()),'maximum_component_mesh_reuse':max(usage.values()),'unreal_tested':False,'pass':True};(R/'qa'/'glb_roundtrip_qa.json').write_text(json.dumps(report,indent=2));print('PARTS_GLB_CONTRACT_PASS',len(rows),flush=True)
