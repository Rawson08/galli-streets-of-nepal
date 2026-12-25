"""Independent glTF binary and Blender roundtrip checks; no Unreal execution."""
import sys,json,struct,math,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path(__file__).resolve().parents[1];manifest=json.loads((R/'manifest.json').read_text());reports=[]
for p in manifest['parts']:
 data=(R/p['glb']).read_bytes();magic,version,length=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and length==len(data);chunks={};offset=12
 while offset<len(data):
  n,t=struct.unpack_from('<I4s',data,offset);offset+=8;chunks[t]=data[offset:offset+n];offset+=n
 doc=json.loads(chunks[b'JSON']);binary=chunks[b'BIN\0'];assert len(doc['meshes'])==1 and len(doc['nodes'])==1
 node=doc['nodes'][0];assert node.get('mesh')==0 and 'matrix' not in node and node.get('translation',[0,0,0])==[0,0,0] and node.get('rotation',[0,0,0,1])==[0,0,0,1] and node.get('scale',[1,1,1])==[1,1,1]
 def accessor(i):
  a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];fmt={5126:'f',5123:'H',5125:'I'}[a['componentType']];size=struct.calcsize('<'+fmt*N);base=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size);return [struct.unpack_from('<'+fmt*N,binary,base+n*stride) for n in range(a['count'])]
 triangles=0;normalerror=0
 for prim in doc['meshes'][0]['primitives']:
  assert 'NORMAL' in prim['attributes'] and 'TEXCOORD_0' in prim['attributes'];idx=accessor(prim['indices']);assert len(idx)%3==0;triangles+=len(idx)//3;pos=accessor(prim['attributes']['POSITION']);norm=accessor(prim['attributes']['NORMAL']);uv=accessor(prim['attributes']['TEXCOORD_0']);assert all(math.isfinite(x) for vals in pos+norm+uv for x in vals);assert max(i[0] for i in idx)<len(pos)
  normalerror=max(normalerror,max(abs(math.sqrt(sum(x*x for x in n))-1) for n in norm));assert normalerror<1e-4
 assert triangles==p['qa']['triangles'];roles=[m['name'] for m in doc['materials']];assert set(roles)==set(p['qa']['material_roles'])
 for mat in doc['materials']:
  if mat['name']=='Plastic':
   factors=mat['pbrMetallicRoughness'];assert factors.get('metallicFactor',1)==0 and .45<=factors['roughnessFactor']<=.6
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(R/p['glb']));objs=list(bpy.context.scene.objects);assert len(objs)==1 and objs[0].type=='MESH';ob=objs[0];bpy.context.view_layer.update();assert ob.location.length<1e-6 and tuple(ob.scale)==(1.,1.,1.);pts=[ob.matrix_world@Vector(c) for c in ob.bound_box];lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)];delta=max(abs(a-b) for a,b in zip(lo+hi,p['qa']['bounds_min_m']+p['qa']['bounds_max_m']));assert delta<1e-5;assert ob.get('attachment_anchors_json')
 reports.append({'part_id':p['part_id'],'file':p['glb'],'triangles':triangles,'single_mesh_single_node':True,'identity_transform':True,'roundtrip_bound_error_m':delta,'normal_max_length_error':normalerror,'finite_positions_normals_uv0':True,'roles':roles,'anchors_extras_roundtrip':True,'pass':True})
bpy.ops.wm.open_mainfile(filepath=str(R/'Galli_Connections_v006.blend'));assert len(bpy.data.collections['02_JOINED_EXPORTS'].objects)==3
for ob in bpy.data.collections['02_JOINED_EXPORTS'].objects:assert ob.type=='MESH' and ob.parent is None and ob.location.length<1e-6 and tuple(ob.scale)==(1.,1.,1.)
a=bpy.data.objects['pole_a'];b=bpy.data.objects['pole_b'];assert a.data==b.data
r=bpy.data.objects['MASTER__cable_bundle_sag__anchorbound_4x24mm'];assert len(r.children)==4 and len({o.data.as_pointer() for o in r.children})==1
body=next(ob.data for ob in bpy.data.collections['01_EDITABLE_LINKED_MASTERS'].objects if ob.name.startswith('PRESERVED_v002_ribbed_tank_body'))
digest=hashlib.sha256(json.dumps({'vertices':[list(v.co) for v in body.vertices],'faces':[list(p.vertices) for p in body.polygons]},separators=(',',':')).encode()).hexdigest();assert digest==manifest['reuse_evidence']['tank_body_geometry_sha256']
report={'producer':bpy.app.version_string,'glb_files':reports,'saved_blend_reopened':True,'repeated_poles_share_mesh':True,'four_parallel_cables_share_mesh':True,'tank_body_geometry_sha256':digest,'tank_body_matches_prior_snapshot':True,'unreal_tested':False,'pass':True};(R/'qa/glb_roundtrip_qa.json').write_text(json.dumps(report,indent=2));print('CORRECTIONS_QA_PASS',len(reports))
