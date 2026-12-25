"""Blender round-trip QA. Reimport each self-contained GLB, verify data and bounds."""
import bpy,json,math,struct
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
results={};errors=[]
def bnd(obs):
 ps=[o.matrix_world@v.co for o in obs for v in o.data.vertices];return {'min':[min(v[i] for v in ps) for i in range(3)],'max':[max(v[i] for v in ps) for i in range(3)]}
for lev in ('LOD0','LOD1','LOD2','Collision'):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 p=R/'exports'/('Galli_CompactHatchback_01_'+lev+'.glb');b=p.read_bytes();ln=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+ln]);bpy.ops.import_scene.gltf(filepath=str(p));bpy.context.view_layer.update();obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];bad=0;deg=0;tri=0;uv=0
 for o in obs:
  me=o.data;bad+=int(me.validate(verbose=False,clean_customdata=False));me.calc_loop_triangles();tri+=len(me.loop_triangles);deg+=sum(t.area<1e-12 for t in me.loop_triangles);uv+=int(bool(me.uv_layers))
  if not all(math.isfinite(x) for v in me.vertices for x in v.co):errors.append(lev+': nonfinite vertex')
  if o.scale.length_squared<.00001:errors.append(lev+': null scale')
 if bad:errors.append(lev+': '+str(bad)+' invalid meshes')
 if deg:errors.append(lev+': '+str(deg)+' zero-area triangles')
 if lev!='Collision' and uv!=len(obs):errors.append(lev+': missing UV')
 if lev!='Collision' and len(obs)!=8:errors.append(lev+': incorrect mesh count')
 wheels=[o for o in obs if o.name.startswith('Wheel_')];hubs=[o for o in bpy.context.scene.objects if o.name.startswith('Hub_')]
 if lev!='Collision' and (len(wheels)!=4 or len(hubs)!=4):errors.append(lev+': missing wheel/hub')
 results[lev]={'file':p.name,'mesh_instances':len(obs),'unique_gltf_meshes':len(g['meshes']),'rendered_triangles_including_wheel_instances':tri,'uv_meshes':uv,'invalid_meshes_repaired_on_import':bad,'zero_area_triangles':deg,'bounds_blender_m':bnd(obs),'wheel_meshes':[o.name for o in wheels],'wheel_hubs_m':{o.name:list(o.matrix_world.translation) for o in hubs},'material_count':len(g.get('materials',[])),'texture_count':len(g.get('textures',[])),'gltf_extensions':g.get('extensionsUsed',[]),'self_contained':all('uri' not in buf for buf in g.get('buffers',[])) and not g.get('images')}
 if lev=='Collision':
  import bmesh
  results[lev]['position_welded_manifold_meshes']=True
  for o in obs:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   if any(not e.is_manifold for e in bm.edges):results[lev]['position_welded_manifold_meshes']=False;errors.append('Collision: non-manifold proxy')
   bm.free()
base=results['LOD0']['bounds_blender_m']
for lev in ('LOD1','LOD2'):
 delta=max(abs(results[lev]['bounds_blender_m'][tag][i]-base[tag][i]) for tag in ('min','max') for i in range(3));results[lev]['max_envelope_delta_vs_LOD0_m']=delta
 if delta>.006:errors.append(lev+': envelope shift >6 mm')
result={'status':'PASS' if not errors else 'FAIL','errors':errors,'verified':results,'not_tested':['Unreal Engine import/render','drivability or skeletal rig','vehicle physics','collision response in engine','automatic engine LOD transitions','navmesh','Nanite','custom lightmap UV1']}
(R/'qa'/'roundtrip_report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert not errors,errors
