"""CPU-only Cycles renders of actual GLB exports, paired camera per asset; no scene saved."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];manifest=json.loads((ROOT/'manifest.json').read_text())
for asset in manifest['assets']:
 if '--asset' in sys.argv and asset['id']!=sys.argv[sys.argv.index('--asset')+1]:continue
 lo=Vector(asset['lods'][0]['bounds']['min_m']);hi=Vector(asset['lods'][0]['bounds']['max_m']);center=(lo+hi)/2;extent=max(hi-lo)
 for lod in asset['lods']:
  output=ROOT/'previews'/(asset['id']+f"__LOD{lod['level']}.png");assert not output.exists(),output
  bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;bpy.ops.import_scene.gltf(filepath=str(ROOT/lod['file']))
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.resolution_x=512;scene.render.resolution_y=448;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(output);scene.render.threads_mode='FIXED';scene.render.threads=4
  scene.world=bpy.data.worlds.new('Preview world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.40,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
  bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,lo.z-.015));plane=bpy.context.object;mat=bpy.data.materials.new('Preview ground only');mat.diffuse_color=(.25,.28,.31,1);plane.data.materials.append(mat)
  bpy.ops.object.camera_add(location=center+Vector((extent*1.25,-extent*1.8,extent*1.15)));cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=extent*2.05;scene.camera=cam
  bpy.ops.object.light_add(type='AREA',location=center+Vector((extent,-extent,extent*3)));light=bpy.context.object;light.data.energy=450*extent**2;light.data.shape='DISK';light.data.size=extent*2;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
  scene.view_settings.view_transform='AgX';bpy.ops.render.render(write_still=True);print('PREVIEW_PASS',output.name,flush=True)
print('ROOFTOP_CPU_PREVIEWS_PASS')
