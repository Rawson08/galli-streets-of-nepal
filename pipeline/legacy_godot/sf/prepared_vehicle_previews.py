try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted visual checks of exported, neutralized moving-part assets.
import bpy,pathlib
from mathutils import Vector
out=pathlib.Path(gp("@ws/_bmad-output/v6/codex_jobs/sf/prepared_vehicle_previews"));out.mkdir(parents=True,exist_ok=True)
for name in ['viking','tata_bus','pulsar150','cb125r']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=gp("@ws/galli-prototype/assets/vehicles/sf") + "/"+name+'/model.glb')
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in ['lod1','lod2']]
 for obj in bpy.context.scene.objects:
  if obj.name in ['lod1','lod2']:obj.hide_render=True
 pp=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
 lo=Vector([min(p[k] for p in pp) for k in range(3)]);hi=Vector([max(p[k] for p in pp) for k in range(3)])
 target=(lo+hi)/2;span=max(hi-lo)
 bpy.ops.object.camera_add(location=target+Vector((1.0,-1.2,.6))*span)
 cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*1.35
 sc=bpy.context.scene;sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1000;sc.render.resolution_y=700;sc.render.resolution_percentage=100
 sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('sf_world');sc.world.color=(.08,.08,.08)
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('SF_PREPARED_PREVIEW',name)
