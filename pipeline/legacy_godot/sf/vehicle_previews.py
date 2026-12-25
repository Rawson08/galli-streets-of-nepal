try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted staged model geometry previews, no imported scripts executed.
import bpy, json, pathlib
from mathutils import Vector
OUT=pathlib.Path(gp("@ws/_bmad-output/v6/codex_jobs/sf/vehicle_previews"))
OUT.mkdir(parents=True,exist_ok=True)
IDS=['027c4f62a76e402c8540e3e7670b583e','06fac75c72ed4780a19034447c81e72c','450785278df149f6be5127fb2f911688','4daaa992332f43419f85783a120cea44','6e723690d42748ad9887ce2d7dfa1acc','704a942b531846bfbbfa067c24d501a5','89ad68e33d884b4bbefec619eae3fb70','940e4bfa9ab14c6cb3a6c5b0199564f1','9c94e65aa7eb494a953e5c506d1287b2']
for uid in IDS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=gp("@ws/assets_staging/sketchfab") + "/"+uid+'/extracted/scene.gltf')
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if uid=='704a942b531846bfbbfa067c24d501a5':
        for o in objects:
            if o.name=='Plane_0':o.hide_render=True
        objects=[o for o in objects if not o.hide_render]
    coords=[o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    lo=Vector([min(p[k] for p in coords) for k in range(3)]);hi=Vector([max(p[k] for p in coords) for k in range(3)])
    target=(lo+hi)*.5; span=max(hi-lo)
    bpy.ops.object.camera_add(location=target+Vector((1.1,-1.5,.85))*span)
    cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*1.45
    scene=bpy.context.scene;scene.camera=cam;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=700;scene.render.resolution_y=550;scene.render.resolution_percentage=100
    scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('sf_world');scene.world.color=(.08,.08,.08)
    scene.render.filepath=str(OUT/(uid+'.png'));bpy.ops.render.render(write_still=True)
    print('SF_PREVIEW',uid)
