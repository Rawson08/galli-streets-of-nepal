"""Blender (headless): import a glb, apply node transforms, join all meshes into ONE object, keep the file's origin
(no re-centring, no scaling), export glb (+Y up). Used for custom single-mesh buildings (e.g. an optional private placement) so they import as one static mesh.
blender -b --factory-startup -P blender_join_keep_origin.py -- <in.glb> <out.glb>
"""
import sys

import bpy

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in bpy.context.scene.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
obj.name = "House"
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=True, export_yup=True)
print(f"GALLI_JOIN parts={len(meshes)} materials={len(obj.data.materials)} verts={len(obj.data.vertices)}")
