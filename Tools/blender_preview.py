"""Blender (headless): workbench preview render of a glb, camera looking at it from the south-east at street height.
blender -b --factory-startup -P blender_preview.py -- <in.glb> <out.png>
"""
import math
import sys

import bpy
from mathutils import Vector

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
bpy.context.scene.collection.objects.link(cam)
cam.location = centre + Vector((-25, -25, 18 - (centre.z - lo.z)))
d = centre - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam_d.lens = 24
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.show_backface_culling = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.filepath = dst
for m in bpy.data.materials:
    n = m.name
    if n.startswith("Wall_") or n.startswith("Trim_") or n.startswith("Shutter_"):
        h = n.split("_")[1]
        m.diffuse_color = (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, 1)
    elif n == "Glass":
        m.diffuse_color = (0.05, 0.08, 0.12, 1)
    elif n == "Frame":
        m.diffuse_color = (0.95, 0.95, 0.92, 1)
    elif n in ("Rail", "Tank"):
        m.diffuse_color = (0.05, 0.05, 0.05, 1)
bpy.ops.render.render(write_still=True)
print("GALLI_PREVIEW", dst)
