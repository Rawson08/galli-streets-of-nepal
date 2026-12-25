import bpy,bmesh,json,math,struct,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];reg=json.loads((ROOT/'timber_window_registry.json').read_text());checks=[]
for lod in reg['lods']:
 file=ROOT/lod['file'];raw=file.read_bytes();magic,ver,length=struct.unpack_from('<III',raw);assert magic==0x46546c67 and ver==2 and length==len(raw);p=12;doc=None;binary=None
 while p<len(raw):
  n,t=struct.unpack_from('<II',raw,p);data=raw[p+8:p+8+n];p+=n+8
  if t==0x4e4f534a:doc=json.loads(data)
  elif t==0x004e4942:binary=data
 assert len(doc['nodes'])==len(doc['meshes'])==1 and not doc.get('images') and not doc.get('animations')
 node=doc['nodes'][0]
 for key,default in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]:assert all(abs(a-b)<1e-7 for a,b in zip(node.get(key,default),default))
 def acc(i):
  a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];fmt,size={5126:('f',4),5123:('H',2),5125:('I',4)}[a['componentType']];c={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];return [struct.unpack_from('<'+fmt*c,binary,v.get('byteOffset',0)+a.get('byteOffset',0)+j*v.get('byteStride',c*size)) for j in range(a['count'])]
 tris=0
 for prim in doc['meshes'][0]['primitives']:
  pos=acc(prim['attributes']['POSITION']);norm=acc(prim['attributes']['NORMAL']);uv=acc(prim['attributes']['TEXCOORD_0']);ids=[v[0] for v in acc(prim['indices'])];tris+=len(ids)//3
  assert all(math.isfinite(x) for data in (pos,norm,uv) for v in data for x in v);assert all(abs(Vector(v).length-1)<1e-4 for v in norm);assert all(-1e-5<=x<=1.00001 for v in uv for x in v)
  for a,b,c in zip(ids[::3],ids[1::3],ids[2::3]):
   p0,p1,p2=map(Vector,(pos[a],pos[b],pos[c]));cross=(p1-p0).cross(p2-p0);assert cross.length>1e-12;assert cross.normalized().dot(sum((Vector(norm[k]) for k in (a,b,c)),Vector()).normalized())>.05
 assert tris==lod['triangles']
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file));obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==1;ob=obs[0];assert all(abs(ob.matrix_world[i][j]-(1 if i==j else 0))<1e-6 for i in range(4) for j in range(4))
 for i in range(3):assert abs(min(v.co[i] for v in ob.data.vertices)-lod['bounds_min_m'][i])<1e-5 and abs(max(v.co[i] for v in ob.data.vertices)-lod['bounds_max_m'][i])<1e-5
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);assert all(e.is_manifold for e in bm.edges);assert all(f.calc_area()>1e-12 for f in bm.faces);assert all(v.link_faces for v in bm.verts)
 unseen=set(bm.faces);volumes=[]
 while unseen:
  seed=unseen.pop();stack=[seed];group=[]
  while stack:
   f=stack.pop();group.append(f)
   for edge in f.edges:
    for other in edge.link_faces:
     if other in unseen:unseen.remove(other);stack.append(other)
  v=sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in group);assert v>1e-13;volumes.append(v)
 bm.free();checks.append({'file':lod['file'],'triangles':tris,'closed_outward_shells':len(volumes),'identity_single_mesh':True,'finite_normals_uv0_winding':'PASS','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
assert reg['lods'][1]['triangles']<reg['lods'][0]['triangles']
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Timber_Window_v002.blend'));assert len(bpy.context.scene.objects)==2
report={'status':'PASS','checks':checks,'saved_blend_reopened':True,'limits':'No collision, lightmap UV or Unreal import/runtime check. Overlapping closed component solids, not CSG union.'}
(ROOT/'qa/window_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('WINDOW_VALIDATION_PASS')
