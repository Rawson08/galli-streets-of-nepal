"""Transient CPU previews using actual existing exports. No facade meshes/blends exported."""
import bpy,json,math,re,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];refs=json.loads((ROOT/'existing_refs.json').read_text());local=json.loads((ROOT/'local_registry_fragment.json').read_text());surfaces=json.loads((ROOT/'surface_materials.json').read_text())['surfaces'];assign=json.loads((ROOT/'recipes/material_assignments.json').read_text())['recipes'];signs=json.loads((ROOT/'signs/sign_definitions.json').read_text())
def key(r):return tuple(r[k] for k in ('package_id','asset_id','variant_id','lod','material_preset'))
resources={key(r['ref']):Path(r['file']) for r in refs};resources.update({key(r['ref']):ROOT/r['file'] for r in local['entries']})
only=set(sys.argv[sys.argv.index('--only')+1].split(',')) if '--only' in sys.argv else None
def import_at(file,pos=(0,0,0)):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(file));obs=[o for o in set(bpy.data.objects)-before if o.type=='MESH']
 for ob in obs:ob.location+=Vector(pos)
 return obs
def mat(name,color=(.4,.4,.4,1)):
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=color;s.inputs['Roughness'].default_value=.6;return m
def surface_mat(id,use_normal=False):
 s=next(x for x in surfaces if x['id']==id);m=mat(id);n=m.node_tree.nodes;l=m.node_tree.links;shader=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0]);combine=n.new('ShaderNodeCombineXYZ')
 for source,dest,scale in [('X','X',s['repeat_m'][0]),('Z','Y',s['repeat_m'][1])]:
  div=n.new('ShaderNodeMath');div.operation='DIVIDE';div.inputs[1].default_value=scale;l.new(sep.outputs[source],div.inputs[0]);l.new(div.outputs[0],combine.inputs[dest])
 def texture(file,noncolor=False):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(ROOT/file));t.extension='REPEAT';t.image.colorspace_settings.name='Non-Color' if noncolor else 'sRGB';l.new(combine.outputs[0],t.inputs['Vector']);return t
 base=texture(s['files']['base_color']);l.new(base.outputs['Color'],shader.inputs['Base Color']);orm=texture(s['files']['orm'],True);channels=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],channels.inputs[0]);l.new(channels.outputs['Green'],shader.inputs['Roughness']);l.new(channels.outputs['Blue'],shader.inputs['Metallic'])
 if use_normal:
  t=texture(s['files']['normal_dx'],True);flip=n.new('ShaderNodeVectorMath');flip.operation='MULTIPLY_ADD';flip.inputs[1].default_value=(1,-1,1);flip.inputs[2].default_value=(0,1,0);l.new(t.outputs[0],flip.inputs[0]);normal=n.new('ShaderNodeNormalMap');l.new(flip.outputs[0],normal.inputs['Color']);l.new(normal.outputs[0],shader.inputs['Normal'])
 return m
def sign_mat(id):
 s=next(s for s in signs if s['id']==id);m=mat(id);n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(ROOT/s['files']['artwork']));m.node_tree.links.new(t.outputs['Color'],n['Principled BSDF'].inputs['Base Color']);return m
def override(obs,role,m):
 count=0
 for ob in obs:
  for i,old in enumerate(ob.data.materials):
   if re.sub(r'\.\d{3}$','',old.name)==role:ob.data.materials[i]=m;count+=1
 assert count,(role,'missing material slot')
def render(name,obs):
 output=ROOT/'previews'/(name+'.png');assert not output.exists();scene=bpy.context.scene;points=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices];lo=Vector([min(v[i] for v in points) for i in range(3)]);hi=Vector([max(v[i] for v in points) for i in range(3)]);center=(lo+hi)/2;extent=max(hi-lo)
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=True;scene.render.resolution_x=768;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(output)
 scene.world=bpy.data.worlds.new('Preview world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.36,.41,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.6
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,lo.z-.02));bpy.context.object.data.materials.append(mat('Preview only ground',(.22,.24,.26,1)))
 bpy.ops.object.camera_add(location=center+Vector((extent*.45,-extent*2.4,extent*.45)));cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=extent*1.65;scene.camera=cam
 bpy.ops.object.light_add(type='AREA',location=center+Vector((-extent,-extent,extent*2)));li=bpy.context.object;li.data.energy=450*extent**2;li.data.size=extent*2;li.rotation_euler=(center-li.location).to_track_quat('-Z','Y').to_euler();scene.view_settings.view_transform='AgX';bpy.ops.render.render(write_still=True);print('PREVIEW_PASS',name,flush=True)
for recipe_info in assign:
 if only and 'recipe__'+recipe_info['id'] not in only:continue
 bpy.ops.wm.read_factory_settings(use_empty=True);recipe=json.loads((ROOT/'recipes'/(recipe_info['id']+'.recipe.json')).read_text());obs=[];placed={}
 for p in recipe['placements']:
  placed[p['placement_id']]=import_at(resources[key(p['asset_ref'])],p['position_m']);obs+=placed[p['placement_id']]
 for instruction in recipe_info['overrides']:
  if 'surface' in instruction:m=surface_mat(instruction['surface'])
  elif 'sign' in instruction:m=sign_mat(instruction['sign'])
  else:m=mat('Pastel plaster',tuple(instruction['constant_base_color_srgb'])+(1,));m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=instruction['roughness']
  override(placed[instruction['placement_id']],instruction['role'],m)
 bpy.context.view_layer.update();render('recipe__'+recipe_info['id'],obs)
for item in local['entries']:
 if only and 'timber_window__'+item['ref']['lod'] not in only:continue
 bpy.ops.wm.read_factory_settings(use_empty=True);render('timber_window__'+item['ref']['lod'],import_at(ROOT/item['file']))
for s in surfaces:
 if only and 'surface__'+s['id'] not in only:continue
 bpy.ops.wm.read_factory_settings(use_empty=True);w,h=s['repeat_m'];bpy.ops.mesh.primitive_plane_add(size=2,rotation=(math.pi/2,0,0),location=(w/2,0,h/2));ob=bpy.context.object;ob.scale=(w/2,h/2,1);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
 # Bake scene position into vertices so object coordinates are the intended metre grid.
 bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);ob.data.materials.append(surface_mat(s['id'],True));render('surface__'+s['id'],[ob])
print('CPU_EXAMPLES_PASS')
