"""Only new geometry: an original 1.6 x 1.4 m timber window, two authored LODs."""
import bpy,bmesh,json,math,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];assert not (ROOT/'Timber_Window_v002.blend').exists()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
mats={}
for name,color,rough,metal in [('Wood',(.19,.075,.028,1),.68,0),('Glass',(.025,.055,.065,1),.28,0),('Metal',(.13,.14,.12,1),.4,.7)]:
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=color;s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal;mats[name]=m
def make(lod):
 vertices=[];faces=[];roles=[]
 def box(lo,size,role='Wood'):
  x,y,z=lo;a,b,c=size;n=len(vertices);vertices.extend([(x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z),(x,y,z+c),(x+a,y,z+c),(x+a,y+b,z+c),(x,y+b,z+c)]);faces.extend(tuple(n+i for i in p) for p in [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]);roles.extend([role]*6)
 for x in (0,1.515):box((x,0,0),(.085,.13,1.4))
 for z in (0,1.315):box((.0852,0,z),(1.4296,.13,.085))
 box((-.05,-.08,-.045),(1.7,.22,.07));box((.779,-.005,.07),(.042,.105,1.26))
 for x0 in (.095,.815):
  w=.69;z0=.095;h=1.21;t=.05
  for x in (x0,x0+w-t):box((x,.005,z0),(t,.09,h))
  for z in (z0,z0+h-t):box((x0+t+.0002,.005,z),(w-2*t-.0004,.09,t))
  box((x0+w/2-.011,.012,z0+.025),(.022,.075,h-.05))
  for left,width in [(x0+t+.0002,w/2-t-.011-.0004),(x0+w/2+.011+.0002,w/2-t-.011-.0004)]:box((left,.012,z0+h/2-.011),(width,.075,.022))
  pw=(w-2*t-.022)/2;ph=(h-2*t-.022)/2
  for col in (0,1):
   for row in (0,1):
    x=x0+t+col*(pw+.022);z=z0+t+row*(ph+.022);box((x,.065,z),(pw,.012,ph),'Glass')
    if lod==0:
     for bx in (x-.003,x+pw-.009):box((bx,.025,z-.003),(.012,.018,ph+.006))
     for bz in (z-.003,z+ph-.009):box((x+.0092,.025,bz),(pw-.0184,.018,.012))
  if lod==0:
   for z in (.32,1.08):box((x0+.008,-.018,z),(.022,.028,.065),'Metal')
 box((.785,-.035,.675),(.03,.025,.07),'Metal')
 me=bpy.data.meshes.new(f'timber_window_LOD{lod}');me.from_pydata(vertices,[],faces);me.update()
 for role in ('Wood','Glass','Metal'):me.materials.append(mats[role])
 for f,r in zip(me.polygons,roles):f.material_index=('Wood','Glass','Metal').index(r)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(f'timber_window_w1p60_h1p40__LOD{lod}',me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 if lod==0:
  bevel=ob.modifiers.new('Near-view original edge bevels','BEVEL');bevel.width=.002;bevel.segments=2;bpy.ops.object.modifier_apply(modifier=bevel.name)
 me=ob.data;uv=me.uv_layers.new(name='UV0')
 for f in me.polygons:
  axis=max(range(3),key=lambda k:abs(f.normal[k]));axes=[k for k in range(3) if k!=axis];coords=[me.vertices[me.loops[i].vertex_index].co for i in f.loop_indices];lo=[min(v[k] for v in coords) for k in axes];hi=[max(v[k] for v in coords) for k in axes]
  for i,v in zip(f.loop_indices,coords):uv.data[i].uv=tuple((v[k]-lo[j])/max(1e-8,hi[j]-lo[j]) for j,k in enumerate(axes))
 ob['units']='metres';ob['illustrative_unverified']=True;ob['pivot']='bottom-left nominal opening at Y=0; front -Y; sill overhangs intentional';ob['lod']=lod;me.calc_loop_triangles();lo=[min(v.co[i] for v in me.vertices) for i in range(3)];hi=[max(v.co[i] for v in me.vertices) for i in range(3)]
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;file=f'exports/{ob.name}.glb';assert not (ROOT/file).exists();bpy.ops.export_scene.gltf(filepath=str(ROOT/file),export_format='GLB',use_selection=True,export_yup=True,export_cameras=False,export_lights=False,export_animations=False,export_extras=True)
 return ob,{'level':f'LOD{lod}','file':file,'triangles':len(me.loop_triangles),'bounds_min_m':lo,'bounds_max_m':hi,'envelope_m':[b-a for a,b in zip(lo,hi)],'material_roles':['Wood','Glass','Metal'],'identity_transform':True,'uv0':'per-face planar; finite; overlapping; not lightmap'}
ob0,a=make(0);ob0.select_set(False);ob1,b=make(1)
assert b['triangles']<a['triangles'];assert max(abs(x-y) for k in ('bounds_min_m','bounds_max_m') for x,y in zip(a[k],b[k]))<1e-6
ob1.hide_set(True);ob1.hide_render=True;ob1.select_set(False);ob0.select_set(True);bpy.context.view_layer.objects.active=ob0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Timber_Window_v002.blend'))
reg={'package_id':'galli_world_v002','asset_id':'timber_window','variant_id':'w1p60_h1p40','nominal_opening_m':[1.6,1.4],'pivot':ob0['pivot'],'source_binding':None,'illustrative_unverified':True,'lods':[a,b],'provenance':'Original new coordinate geometry; no suitable timber window found in the four delivered model registries or r4 index; not a traditional-style reconstruction','limits':'Static eight-pane two-leaf appearance; opaque glazing; no operable rig/interior, collision or lightmap UVs; no UE test'}
(ROOT/'timber_window_registry.json').write_text(json.dumps(reg,indent=2),encoding='utf-8');print('TIMBER_WINDOW_PAIR_PASS',a['triangles'],b['triangles'])
