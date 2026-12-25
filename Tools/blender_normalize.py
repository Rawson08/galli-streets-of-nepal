"""Blender (headless) normaliser for downloaded glb assets.

blender -b --factory-startup -P blender_normalize.py -- <in.glb> <out.glb> <key: length|width|height> <target_m> [--keep-parts]
    [--alpha-clip] [--repaint MAT=R,G,B[:flat|dark|light]]... [--only-under NODE] [--drop REGEX] [--align-pca]
    [--front +X|-X|+Y|-Y] [--yaw DEG] [--decimate MAX_TRIS] [--copy-node NODE=dx,dy,dz[,m];...]
    [--trim-floor M] [--axis-scale SX,SY,SZ]
Joins all mesh objects (unless --keep-parts), applies transforms, scales uniformly so the key dimension equals target_m
(length = largest horizontal extent, height = Z extent), puts the origin at the bottom centre and exports glb (+Y up).
--repaint (repeatable; paint variants, see Tools/make_paint_variants.py): material MAT (or every material starting with
MAT when it ends in *) gets the linear RGB colour: flat = base colour factor (untextured paint), dark / light = recolour the dark / light low-saturation
texels of the base-colour texture (body paint) keeping decals and the texture's shading.
Vehicles (Tools/make_vehicles.py): --only-under keeps the meshes below one node (split a multi-vehicle pack), --drop removes
mesh objects whose object or material name matches REGEX (riders, backdrop cubes, shadow/collision proxies), --align-pca
turns the model about Z so its longest horizontal axis is X (minimum-area footprint rectangle; models exported at an odd
yaw), --front names the source axis the vehicle's nose points along (after --align-pca) and turns it to +X (Galli
convention: front +X, left +Y, up +Z -> UE front +X), --decimate collapses the joined mesh to at most MAX_TRIS triangles.
Prints one JSON line with before/after sizes (and triangle count).
"""
import math
import re
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, dst, key, target = argv[0], argv[1], argv[2], float(argv[3])
keep_parts = "--keep-parts" in argv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)


def _opt(flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


only_under, drop_re = _opt("--only-under"), _opt("--drop")


def _under(o, name):
    while o is not None:
        if o.name == name:
            return True
        o = o.parent
    return False


for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    if (only_under and not _under(o, only_under)) or (drop_re and (re.search(drop_re, o.name) or any(
            m and re.search(drop_re, m.name) for m in o.data.materials))):
        bpy.data.objects.remove(o, do_unlink=True)
copy_spec = _opt("--copy-node")
if copy_spec:
    # NODE=dx,dy,dz[,m];... : extra copies of the meshes under NODE, moved by (dx,dy,dz) in source world units, m = mirrored
    # across the copy's own X centre plane (the Maruti 800 source ships one template wheel instead of four).
    from mathutils import Matrix
    node, _, offs = copy_spec.partition("=")
    src_objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and _under(o, node)]
    pts = [o.matrix_world @ Vector(c) for o in src_objs for c in o.bound_box]
    cen = sum(pts, Vector()) / len(pts)
    for spec in offs.split(";"):
        f = spec.split(",")
        d = Vector([float(x) for x in f[:3]])
        mir = len(f) > 3 and f[3] == "m"
        M = Matrix.Translation(d)
        if mir:
            M = M @ Matrix.Translation(cen) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Translation(-cen)
        for o in src_objs:
            c = o.copy()
            c.data = o.data.copy()
            c.parent = None
            c.matrix_world = M @ o.matrix_world
            bpy.context.scene.collection.objects.link(c)
    print(f"GALLI_COPY {len(src_objs)} mesh(es) of {node} x {len(offs.split(';'))}")
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in bpy.context.scene.objects:
    o.select_set(False)
# Bake parent transforms into the meshes, then drop empties/armatures.
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.make_single_user(object=True, obdata=True)  # instanced meshes (e.g. 4 wheels sharing one) block transform_apply
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
if not keep_parts and len(meshes) > 1:
    bpy.ops.object.join()
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]


def _turn(objs, ang):
    """Rotate all vertices about the Z axis by ang radians (anticlockwise seen from above)."""
    c, s_ = math.cos(ang), math.sin(ang)
    for o in objs:
        n = len(o.data.vertices)
        co = np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        x, y = co[:, 0].copy(), co[:, 1].copy()
        co[:, 0], co[:, 1] = c * x - s_ * y, s_ * x + c * y
        o.data.vertices.foreach_set("co", co.ravel())
        o.data.update()
    bpy.context.view_layer.update()  # refresh bound_box (bounds() below reads it; stale boxes shifted the origin)


if "--align-pca" in argv:
    xy = np.concatenate([np.array([v.co[:2] for v in o.data.vertices], np.float64) for o in objs])
    best = None
    for deg in np.arange(0.0, 90.0, 0.25):  # minimum-area footprint rectangle
        a = math.radians(deg)
        r = xy @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        ext = r.max(axis=0) - r.min(axis=0)
        area = ext[0] * ext[1]
        if best is None or area < best[0] - 1e-9:
            best = (area, a, ext)
    a = best[1] if best[2][0] >= best[2][1] else best[1] + math.pi / 2  # longest side along X
    _turn(objs, -a)
    print(f"GALLI_ALIGN turned {math.degrees(-a):.2f} deg")
yaw_fix = float(_opt("--yaw", 0) or 0)  # extra turn (deg, anticlockwise from above), e.g. from blender_vehicle_rig's yaw_err
if yaw_fix:
    _turn(objs, math.radians(yaw_fix))
front = _opt("--front")
if front:
    _turn(objs, {"+X": 0.0, "-X": math.pi, "+Y": -math.pi / 2, "-Y": math.pi / 2}[front])
trim = float(_opt("--trim-floor", 0) or 0)
if trim:
    # 3D scans ship a patch of the floor they stood on: drop near-horizontal faces within `trim` m of the lowest point
    import bmesh
    zmin = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bad = [f for f in bm.faces if abs(f.normal.z) > 0.8 and all(v.co.z < zmin + trim for v in f.verts)]
        bmesh.ops.delete(bm, geom=bad, context="FACES")
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    bpy.context.view_layer.update()
    print(f"GALLI_TRIM {len(bad)} floor face(s)")
ntris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
max_tris = int(_opt("--decimate", 0) or 0)
if max_tris and ntris > max_tris:
    for o in objs:
        mod = o.modifiers.new("galli_decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = max_tris / ntris
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
    nt2 = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    print(f"GALLI_DECIMATE {ntris} -> {nt2} tris")
    ntris = nt2


def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


lo, hi = bounds(objs)
size = hi - lo
before = [round(v, 3) for v in size]
cur = {"length": max(size.x, size.y), "width": min(size.x, size.y)}.get(key, size.z)
s = target / cur if (cur > 1e-6 and target > 0) else 1.0  # target 0: keep the source scale
centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
axis_scale = Vector([float(x) for x in _opt("--axis-scale", "1,1,1").split(",")])  # model proportions off (Seltos)
for o in objs:
    for v in o.data.vertices:
        v.co = ((v.co - centre) * s) * axis_scale
    o.location = (0, 0, 0)
    o.data.update()
bpy.context.view_layer.update()
lo, hi = bounds(objs)
if "--alpha-clip" in argv:
    # Foliage: leaf cards shipped as OPAQUE/BLEND render as grey sheets or sort badly. Wire each base-colour image's
    # alpha into the Principled BSDF and export as alpha MASK (UE imports a masked material).
    clipped = 0
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        img = None
        if bsdf and bsdf.inputs["Base Color"].is_linked:
            node = bsdf.inputs["Base Color"].links[0].from_node
            img = node if node.type == "TEX_IMAGE" else None
        if not (bsdf and img and img.image):
            continue
        # Some foliage atlases are RGB on a black background with no usable alpha: derive alpha from brightness.
        im = img.image
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        if px[:, 3].min() > 0.99:
            lum = px[:, :3].max(axis=1)
            px[:, 3] = (lum > 0.06).astype(np.float32)
            if px[:, 3].mean() > 0.97:  # nothing dark to cut away (bark etc.): leave opaque
                continue
            # A fresh RGBA image: editing the packed JPEG in place is ignored by the exporter (it re-uses the source bytes).
            new = bpy.data.images.new(im.name + "_alpha", w, h, alpha=True)
            new.pixels.foreach_set(px.ravel())
            new.file_format = "PNG"
            new.pack()
            new.alpha_mode = "STRAIGHT"
            img.image = new
        # glTF exporter writes alphaMode MASK (cutoff 0.5) when alpha passes through a Math "Round" node.
        for l in list(bsdf.inputs["Alpha"].links):
            links.remove(l)
        rnd = nodes.new("ShaderNodeMath")
        rnd.operation = "ROUND"
        links.new(img.outputs["Alpha"], rnd.inputs[0])
        links.new(rnd.outputs[0], bsdf.inputs["Alpha"])
        mat.blend_method = "CLIP"
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "DITHERED"
        mat.alpha_threshold = 0.4
        clipped += 1
    print(f"GALLI_ALPHA clipped {clipped} material(s)")


def lin2srgb(c):
    c = np.clip(np.asarray(c, np.float32), 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def repaint(mat, rgb, mode):
    """flat: base colour factor; dark/light: recolour the body-paint texels of the base-colour image. Returns texels changed."""
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.use_nodes else None
    if bsdf is None:
        return 0
    inp = bsdf.inputs["Base Color"]
    if mode == "flat":
        inp.default_value = (*rgb, 1.0)
        mat.diffuse_color = (*rgb, 1.0)
        return 1
    node = inp.links[0].from_node if inp.is_linked else None
    while node is not None and node.type != "TEX_IMAGE" and node.inputs and node.inputs[0].is_linked:
        node = node.inputs[0].links[0].from_node  # through a vertex-colour / mix node, if any
    if node is None or node.type != "TEX_IMAGE" or not node.image:
        return 0
    im = node.image
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)  # 8-bit images: sRGB-encoded values
    px = px.reshape(-1, 4)
    v = px[:, :3].max(axis=1)
    sat = (v - px[:, :3].min(axis=1)) / np.maximum(v, 1e-4)

    def ramp(x, a, b):  # 0 at a, 1 at b
        return np.clip((x - a) / (b - a), 0.0, 1.0)
    wsat = 1.0 - ramp(sat, 0.18, 0.32)
    wv = 1.0 - ramp(v, 0.30, 0.42) if mode == "dark" else ramp(v, 0.50, 0.62)
    wt = wsat * wv
    sel = wt > 0.5
    if not sel.any():
        return 0
    ref = float(np.median(v[sel]))
    shade = np.clip(v / max(ref, 1e-3), 0.55, 1.35)[:, None]
    new = np.clip(lin2srgb(rgb)[None, :] * shade, 0.0, 1.0)
    px[:, :3] = px[:, :3] * (1.0 - wt[:, None]) + new * wt[:, None]
    # A fresh image: editing the packed source in place is ignored by the exporter (it re-uses the source bytes).
    out = bpy.data.images.new(im.name + "_repaint", w, h, alpha=True)
    out.pixels.foreach_set(px.ravel())
    out.file_format = "PNG"
    out.pack()
    node.image = out
    return int(sel.sum())


ai = 0
while "--repaint" in argv[ai:]:
    ai = argv.index("--repaint", ai) + 1
    spec, _, mode = argv[ai].partition(":")
    prefix, _, col = spec.partition("=")
    rgb = tuple(float(x) for x in col.split(","))
    for mat in list(bpy.data.materials):
        if mat.name == prefix or (prefix.endswith("*") and mat.name.startswith(prefix[:-1])):
            k = repaint(mat, rgb, mode or "flat")
            print(f"GALLI_REPAINT {mat.name} -> {rgb} ({mode or 'flat'}): {k} texel(s)")
            mat.name = "Repaint_" + mat.name
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=True, export_yup=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_glb_texcoord import fix_texcoords  # noqa: E402
nfix = fix_texcoords(dst)  # exporter writes "texCoord": -1 for unresolved UV maps (TVS_Apache, IndianBus, BigWaterTank)
if nfix:
    print(f"GALLI_TEXCOORD fixed {nfix} texCoord -1 -> 0")
print("GALLI_NORM " + json.dumps({"src": src, "dst": dst, "parts": len(objs), "before_m": before,
                                    "after_m": [round(v, 3) for v in (hi - lo)], "scale": round(s, 5),
                                    "tris": ntris}))
