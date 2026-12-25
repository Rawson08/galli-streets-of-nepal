"""Original previews of the simplified LODs, paint options, and RHD interior."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];C=json.loads((R/'source/car_config.json').read_text());s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.use_denoising=False;s.cycles.samples=40;s.cycles.device='CPU';s.render.resolution_x=900;s.render.resolution_y=600;s.render.resolution_percentage=100
cam=s.camera;cam.location=(5.2,4.5,2.8);cam.rotation_euler=(Vector((0,0,.78))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=55
for lev in ('LOD1','LOD2'):
 for k in ('LOD0','LOD1','LOD2'):bpy.data.collections['01_'+k].hide_render=k!=lev
 s.render.filepath=str(R/'previews'/(lev.lower()+'.png'));bpy.ops.render.render(write_still=True)
for k in ('LOD0','LOD1','LOD2'):bpy.data.collections['01_'+k].hide_render=k!='LOD0'
paint=bpy.data.materials['Paint_'+C['paint']];bs=paint.node_tree.nodes.get('Principled BSDF');orig=tuple(bs.inputs['Base Color'].default_value)
s.render.resolution_x=720;s.render.resolution_y=480
for name in ('silver','warm_white','brick_red'):
 bs.inputs['Base Color'].default_value=C['paint_variants'][name];s.render.filepath=str(R/'previews'/('paint_'+name+'.png'));bpy.ops.render.render(write_still=True)
bs.inputs['Base Color'].default_value=orig
for ob in bpy.data.collections['01_LOD0'].objects:
 if ob.type=='MESH':ob.hide_render=not ob.name.startswith('SM_interior')
cam.location=(2.55,-2.75,2.15);cam.rotation_euler=(Vector((-.58,0,.92))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=64;s.render.resolution_x=1000;s.render.resolution_y=667;s.render.filepath=str(R/'previews'/'interior_component_study.png');bpy.ops.render.render(write_still=True)
