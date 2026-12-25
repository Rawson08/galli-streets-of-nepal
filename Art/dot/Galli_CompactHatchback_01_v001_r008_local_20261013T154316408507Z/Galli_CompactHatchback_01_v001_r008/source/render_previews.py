"""Render the original vehicle, not source imagery. Run on the saved .blend."""
import bpy,sys,argparse
from mathutils import Vector
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--quick',action='store_true');p.add_argument('--denoise',action='store_true');p.add_argument('--shot');p.add_argument('--suffix',default='');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
R=Path(__file__).resolve().parents[1];s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.device='CPU';s.cycles.use_denoising=a.denoise;s.cycles.samples=40 if a.quick else 64;s.render.resolution_x=1000 if a.quick else 1500;s.render.resolution_y=667 if a.quick else 1000;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
# A plane avoids an edge-on black box band in the orthographic side preview.
ground=bpy.data.objects.get('Studio_ground')
if ground: ground.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));floor=bpy.context.object;floor.name='Preview_floor_plane';floor.data.materials.append(bpy.data.materials['Studio_ground'])
shots=[('front_threequarter',(5.2,4.5,2.8),(0,0,.78),55),('rear_threequarter',(-5.1,4.3,2.7),(-.15,0,.78),55),('side_profile',(0,7,1.03),(0,0,.86),50),('front_detail',(3.65,2.45,1.50),(.62,0,.66),65),('cabin_detail',(2.1,-2.4,2.20),(-.23,-.03,1.02),70)]
for name,loc,target,lens in ([v for v in shots if v[0]==a.shot] if a.shot else shots[:2] if a.quick else shots):
 s.camera.data.type='ORTHO' if name=='side_profile' else 'PERSP';s.camera.data.ortho_scale=4.45;s.camera.location=loc;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens;s.render.filepath=str(R/'previews'/(name+a.suffix+'.png'));bpy.ops.render.render(write_still=True)
