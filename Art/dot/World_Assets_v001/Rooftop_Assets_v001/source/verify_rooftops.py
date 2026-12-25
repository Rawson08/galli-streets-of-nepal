"""Independent GLB byte checks plus Blender roundtrip. No generation module import."""
import bpy,bmesh,json,struct,math,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];manifest=json.loads((ROOT/'manifest.json').read_text());results=[]
def read_glb(file):
 raw=file.read_bytes();magic,version,length=struct.unpack_from('<III',raw);assert magic==0x46546c67 and version==2 and length==len(raw)
 p=12;doc=None;binary=None
 while p<len(raw):
  size,typ=struct.unpack_from('<II',raw,p);data=raw[p+8:p+8+size];p+=size+8
  if typ==0x4e4f534a:doc=json.loads(data)
  elif typ==0x004e4942:binary=data
 assert doc and binary and not doc.get('images') and not doc.get('textures') and not doc.get('animations') and len(doc['buffers'])==1 and not doc['buffers'][0].get('uri')
 def acc(n):
  a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']];fmt,size={5126:('f',4),5125:('I',4),5123:('H',2),5121:('B',1)}[a['componentType']];components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size*components)
  return [struct.unpack_from('<'+fmt*components,binary,start+i*stride) for i in range(a['count'])]
 assert len(doc['nodes'])==1 and len(doc['meshes'])==1
 node=doc['nodes'][0];assert node.get('mesh')==0
 for field,identity in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1]),('matrix',[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1])]:assert all(abs(x-y)<1e-7 for x,y in zip(node.get(field,identity),identity)),field
 positions=[];tris=0;winding=[];triangle_geometry=[]
 for prim in doc['meshes'][0]['primitives']:
  assert prim.get('mode',4)==4;attrs=prim['attributes'];pos=acc(attrs['POSITION']);norm=acc(attrs['NORMAL']);uv=acc(attrs['TEXCOORD_0']);ids=[x[0] for x in acc(prim['indices'])];assert len(ids)%3==0
  assert len(pos)==len(norm)==len(uv);assert all(math.isfinite(x) for arr in (pos,norm,uv) for item in arr for x in item)
  assert all(abs(Vector(n).length-1)<1e-4 for n in norm);assert all(-1e-5<=x<=1.00001 for pair in uv for x in pair)
  for a,b,c in zip(ids[::3],ids[1::3],ids[2::3]):
   p0,p1,p2=[Vector(pos[k]) for k in (a,b,c)];cross=(p1-p0).cross(p2-p0);assert cross.length>1e-12
   triangle_geometry.append(sorted(tuple(round(v,7) for v in pos[k]) for k in (a,b,c)))
   dot=cross.normalized().dot(sum((Vector(norm[k]) for k in (a,b,c)),Vector()).normalized());assert dot>.05,('winding',dot);winding.append(dot)
  positions.extend((x,-z,y) for x,y,z in pos);tris+=len(ids)//3
 lo=[min(p[i] for p in positions) for i in range(3)];hi=[max(p[i] for p in positions) for i in range(3)]
 return {'triangles':tris,'min_m':lo,'max_m':hi,'min_winding_dot':min(winding),'mesh_nodes':1,'mesh_resources':1,'materials':[m['name'] for m in doc['materials']],'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'triangle_geometry_sha256_rounded_1e7':hashlib.sha256(json.dumps(sorted(triangle_geometry),separators=(',',':')).encode()).hexdigest()}
for asset in manifest['assets']:
 for lod in asset['lods']:
  file=ROOT/lod['file'];stats=read_glb(file);assert stats['triangles']==lod['triangles'];assert set(stats['materials'])==set(lod['materials'])
  for key in ('min_m','max_m'):assert max(abs(a-b) for a,b in zip(stats[key],lod['bounds'][key]))<1e-5
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file));obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==1;ob=obs[0]
  assert all(abs(ob.matrix_world[i][j]-(1 if i==j else 0))<1e-6 for i in range(4) for j in range(4))
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
  assert all(e.is_manifold for e in bm.edges);assert all(f.calc_area()>1e-12 for f in bm.faces);assert all(v.link_faces for v in bm.verts)
  unseen=set(bm.faces);volumes=[]
  while unseen:
   seed=unseen.pop();stack=[seed];faces=[]
   while stack:
    f=stack.pop();faces.append(f)
    for e in f.edges:
     for other in e.link_faces:
      if other in unseen:unseen.remove(other);stack.append(other)
   volume=sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in faces);assert volume>1e-13,(file.name,'inward shell',volume);volumes.append(volume)
  bm.free();stats.update({'file':lod['file'],'roundtrip_one_identity_mesh':True,'closed_outward_shells':len(volumes),'finite_uv0':True,'external_resources':False});results.append(stats)
 # LOD pair pivot/envelope/material matching.
 assert asset['lods'][1]['triangles']<asset['lods'][0]['triangles'],asset['id']
 assert asset['lods'][1]['materials']==asset['lods'][0]['materials']
 for key in ('min_m','max_m'):assert max(abs(a-b) for a,b in zip(asset['lods'][0]['bounds'][key],asset['lods'][1]['bounds'][key]))<1e-5
# Exact coordinate envelope for both colour variants and both levels versus chosen v006 reference.
ref=next(s for s in manifest['source_references'] if s['path'].endswith('.glb'));ref_path=Path(ref['path']);assert hashlib.sha256(ref_path.read_bytes()).hexdigest()==ref['sha256'];reference=read_glb(ref_path)
for item in results:
 if 'water_tank_' in item['file']:
  for key in ('min_m','max_m'):assert max(abs(a-b) for a,b in zip(item[key],reference[key]))<1e-5
  if '__LOD0' in item['file']:assert item['triangle_geometry_sha256_rounded_1e7']==reference['triangle_geometry_sha256_rounded_1e7'],'v006 LOD0 triangle geometry changed'
for source in manifest['source_references']:assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest()==source['sha256'],'Read-only source changed'
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Rooftop_Assets_v001.blend'))
source_objects=list(bpy.context.scene.objects);assert len(source_objects)==len(results) and all(o.type=='MESH' for o in source_objects)
for asset in manifest['assets']:
 for lod in asset['lods']:
  ob=bpy.data.objects[asset['id']+f"__LOD{lod['level']}"];assert ob.get('pivot')==asset['pivot']
  assert all(abs(ob.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))
  for key,func in [('min_m',min),('max_m',max)]:assert max(abs(func(v.co[i] for v in ob.data.vertices)-lod['bounds'][key][i]) for i in range(3))<1e-6
assert not any(im.source=='FILE' for im in bpy.data.images)
report={'status':'PASS','assets':len(manifest['assets']),'GLBs':len(results),'saved_blend_identity_meshes_verified':len(source_objects),'read_only_source_hashes_unchanged':len(manifest['source_references']),'checks':'Independent GLB byte parser, one identity mesh node, finite positions/normals/UV0, unit normals, triangle winding, no external resources, Blender reimport, welded closed manifold outward shells, strict LOD reduction and matched envelopes/roles, v006 tank LOD0 triangle fingerprint and both LOD envelopes, saved blend reopen and pivot/bounds checks','tank_reference_version':'v006 r0p58_h1p45_seated_lid; LOD1 removes 12 fine grip-rib shells from same source; no v002 LOD mixed','results':results}
(ROOT/'qa'/'geometry_and_glb_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('ROOFTOP_VALIDATION_PASS',len(results),'GLBs')
