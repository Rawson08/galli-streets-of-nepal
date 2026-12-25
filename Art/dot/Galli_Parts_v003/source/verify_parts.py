"""Check import contract with independent GLB parsing and Blender roundtrip."""
import sys,json,struct,math
from pathlib import Path
import bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];R=Path(args[0]) if args else Path(__file__).resolve().parents[1];manifest=json.loads((R/'manifest.json').read_text());roles=set(manifest['allowed_material_roles']);rows=[]
for part in manifest['parts']:
 p=R/part['glb'];data=p.read_bytes();magic,version,n=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and n==len(data);off=12;chunks={}
 while off<len(data):
  size,t=struct.unpack_from('<I4s',data,off);off+=8;chunks[t]=data[off:off+size];off+=size
 doc=json.loads(chunks[b'JSON']);assert chunks[b'BIN\0'];assert len(doc['meshes'])==1 and len(doc['nodes'])==1 and doc['nodes'][0].get('mesh')==0,(p.name,'not_single_mesh_node')
 node=doc['nodes'][0];assert node.get('translation',[0,0,0])==[0,0,0] and node.get('scale',[1,1,1])==[1,1,1] and node.get('rotation',[0,0,0,1])==[0,0,0,1]
 names=[m['name'] for m in doc['materials']];assert set(names)<=roles and set(names)==set(part['qa']['material_roles']);tri=0
 for pr in doc['meshes'][0]['primitives']:
  assert pr.get('mode',4)==4 and 'NORMAL' in pr['attributes'] and 'TEXCOORD_0' in pr['attributes'];count=doc['accessors'][pr['indices']]['count'];assert count%3==0;tri+=count//3
 assert tri==part['qa']['triangles'] and tri<=part['triangle_budget']
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p));obs=list(bpy.context.scene.objects);assert len(obs)==1 and obs[0].type=='MESH';o=obs[0];bpy.context.view_layer.update();assert all(abs(s-1)<1e-6 for s in o.scale) and o.location.length<1e-6 and o.rotation_euler.to_matrix().is_identity
 points=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[i] for v in points) for i in range(3)];hi=[max(v[i] for v in points) for i in range(3)];err=max(abs(a-b) for a,b in zip(lo+hi,part['qa']['bounds_min_m']+part['qa']['bounds_max_m']));assert err<1e-5
 assert all(math.isfinite(v) for ve in o.data.vertices for v in ve.co);assert len(o.data.uv_layers)>0
 rows.append({'part_id':part['part_id'],'glb_bytes':len(data),'gltf_meshes':len(doc['meshes']),'gltf_nodes':len(doc['nodes']),'material_primitives':len(doc['meshes'][0]['primitives']),'role_materials':names,'triangles':tri,'budget':part['triangle_budget'],'budget_pass':True,'glb_transform_identity':True,'roundtrip_objects':len(obs),'roundtrip_bounds_max_error_m':err,'normals_present':True,'uv0_present':True,'finite_vertices':True,'pass':True})
bpy.ops.wm.open_mainfile(filepath=str(R/'Galli_Parts_v003.blend'));exports=bpy.data.collections['02_SINGLE_MESH_EXPORTS'];assert len(exports.objects)==len(manifest['parts'])
for o in exports.objects:assert o.type=='MESH' and o.parent is None and o.location.length<1e-6 and tuple(o.scale)==(1.,1.,1.)
report={'producer_validation_blender':bpy.app.version_string,'parts':rows,'single_mesh_budgeted_parts':len(rows),'saved_blend_reopened':True,'unreal_tested':False,'pass':True};(R/'qa'/'glb_roundtrip_qa.json').write_text(json.dumps(report,indent=2));print('PARTS_GLB_CONTRACT_PASS',len(rows))
