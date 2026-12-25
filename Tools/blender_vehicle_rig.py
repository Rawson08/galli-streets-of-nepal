"""Blender (headless): split a normalised vehicle (Tools/blender_normalize.py output: metres, front +X, left +Y, up +Z,
origin bottom-centre) into a drivable kit: body.glb (everything that does not turn) + one glb per road wheel, each wheel
with its origin at its own axle centre, for AGalliVehicle (Source/GalliPoC: Chaos wheeled vehicle with a box chassis
body, visual wheels spun / steered from the Chaos wheel state).

blender -b --factory-startup -P blender_vehicle_rig.py -- <in.glb> <out_dir> <car|bike> <max_body_tris>
    [--wheel NAME=x,y,z,r]...   manual wheel centre/radius (metres, model frame) instead of auto detection

Auto detection: vertices are welded by position (glTF import splits them at UV seams), the mesh is cut into connected
shells, and the shells touching the ground (tyres) are grouped per corner (cars: FL/FR/RL/RR by sign of x/y; bikes: F/R).
A corner's tyre box gives the axle centre and radius. Every shell that lies inside that wheel's cylinder (radius x1.05,
the tyre's width plus a little inboard for hub / brake disc) moves to the wheel. Shells merged with the body (one-piece
scans) cannot be separated: the script then exits 3 and the caller treats the model as parked-only (or passes --wheel).
Prints one GALLI_RIG JSON line.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, kind, max_tris = argv[0], argv[1], argv[2], int(argv[3])
manual = {}
for i, a in enumerate(argv):
    if a == "--wheel":
        nm, _, v = argv[i + 1].partition("=")
        manual[nm] = [float(x) for x in v.split(",")]
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1:
    bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = body.data
nv = len(me.vertices)
co = np.empty(nv * 3, np.float64)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
L = float(co[:, 0].max() - co[:, 0].min())
H = float(co[:, 2].max() - co[:, 2].min())

# --- connected shells (welded by position) ---------------------------------------------------------------------------
npoly = len(me.polygons)
ls = np.empty(npoly, np.int64)
lt = np.empty(npoly, np.int64)
me.polygons.foreach_get("loop_start", ls)
me.polygons.foreach_get("loop_total", lt)
lv = np.empty(len(me.loops), np.int64)
me.loops.foreach_get("vertex_index", lv)
nxt = np.arange(len(lv)) + 1
poly_of_loop = np.repeat(np.arange(npoly), lt)
last = ls + lt - 1
nxt[last] = ls  # close each polygon
ea, eb = lv, lv[nxt]
_, weld = np.unique(np.round(co * 1e5).astype(np.int64), axis=0, return_inverse=True)
weld = weld.ravel()
lab = np.arange(nv)
# vertices at the same position -> same label
first = np.full(weld.max() + 1, nv, np.int64)
np.minimum.at(first, weld, np.arange(nv))
ea = np.concatenate([ea, np.arange(nv)])
eb = np.concatenate([eb, first[weld]])
while True:
    m = np.minimum(lab[ea], lab[eb])
    new = lab.copy()
    np.minimum.at(new, ea, m)
    np.minimum.at(new, eb, m)
    for _ in range(4):
        new = new[new]  # pointer jumping
    if np.array_equal(new, lab):
        break
    lab = new
uniq, comp = np.unique(lab, return_inverse=True)
nc = len(uniq)
cmin = np.full((nc, 3), np.inf)
cmax = np.full((nc, 3), -np.inf)
for k in range(3):
    np.minimum.at(cmin[:, k], comp, co[:, k])
    np.maximum.at(cmax[:, k], comp, co[:, k])
ext = cmax - cmin

# --- wheel centres ---------------------------------------------------------------------------------------------------
names = ["F", "R"] if kind == "bike" else ["FL", "FR", "RL", "RR"]
wheels = {}
if manual:
    for nm, (x, y, z, r) in manual.items():
        wheels[nm] = {"c": [x, y, z], "r": r, "ylo": y - r * 0.45, "yhi": y + r * 0.45}
else:
    ground = (cmin[:, 2] < 0.03 + 0.01 * H) & (ext[:, 0] < 0.45 * L) & (ext[:, 2] < 0.6 * H)
    disc = np.abs(ext[:, 0] - ext[:, 2]) < 0.35 * np.maximum(ext[:, 0], ext[:, 2])
    flat = ext[:, 1] < 0.8 * np.maximum(ext[:, 0], ext[:, 2])
    cand = np.where(ground & disc & flat & (ext[:, 2] > 0.2))[0]
    cc = (cmin + cmax) / 2
    for nm in names:
        if kind == "bike":
            sel = [c for c in cand if (cc[c, 0] > 0) == (nm == "F") and abs(cc[c, 1]) < 0.15]
        else:
            sel = [c for c in cand if (cc[c, 0] > 0) == (nm[0] == "F") and (cc[c, 1] > 0) == (nm[1] == "L")]
        if not sel:
            gnd = np.where(cmin[:, 2] < 0.03 + 0.01 * H)[0]
            print("GALLI_RIG_FAIL " + json.dumps({"src": src, "missing": nm, "candidates": len(cand),
                  "cand": [[round(float(x), 3) for x in list(cmin[c]) + list(cmax[c])] for c in cand][:12],
                  "ground": [[round(float(x), 3) for x in list(cmin[c]) + list(cmax[c])] for c in gnd][:12]}))
            sys.exit(3)
        lo, hi = cmin[sel].min(axis=0), cmax[sel].max(axis=0)
        r = (hi[2] - lo[2]) / 2
        wheels[nm] = {"c": [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2], "r": r,
                      "ylo": lo[1], "yhi": hi[1]}
        if not (0.15 < r < 0.75) or abs((hi[0] - lo[0]) - 2 * r) > 0.4 * r:
            print("GALLI_RIG_FAIL " + json.dumps({"src": src, "bad_wheel": nm, "r": r, "xext": hi[0] - lo[0]}))
            sys.exit(3)

# --- shells inside each wheel's cylinder -----------------------------------------------------------------------------
vwheel = np.full(nv, -1)
for wi, nm in enumerate(names):
    w = wheels[nm]
    cx, cy, cz = w["c"]
    r = w["r"]
    inboard = 0.08
    ylo, yhi = w["ylo"] - 0.02, w["yhi"] + 0.02
    if kind != "bike":
        if cy > 0:
            ylo -= inboard
        else:
            yhi += inboard
    rad = np.hypot(co[:, 0] - cx, co[:, 2] - cz)
    inside = (rad <= r * 1.05) & (co[:, 1] >= ylo) & (co[:, 1] <= yhi)
    # a shell belongs to the wheel only if all its vertices are inside
    allin = np.ones(nc, bool)
    np.logical_and.at(allin, comp, inside)
    vwheel[allin[comp] & (vwheel < 0)] = wi
pwheel = vwheel[lv[ls]]  # polygon -> wheel by its first vertex (shells are whole)
att = me.attributes.new("galli_wheel", "INT", "FACE")
att.data.foreach_set("value", pwheel.astype(np.int32))


def export(obj, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True)


def tris_of(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


out = {"src": src, "kind": kind, "wheels": {}, "length_m": round(L, 3), "height_m": round(H, 3)}
# Yaw error of the wheel layout (front-rear wheel lines should run along X): caller re-normalises with --yaw if large.
pairs = [("F", "R")] if kind == "bike" else [("FL", "RL"), ("FR", "RR")]
yerr = [np.degrees(np.arctan2(wheels[f]["c"][1] - wheels[r]["c"][1], wheels[f]["c"][0] - wheels[r]["c"][0])) for f, r in pairs]
out["yaw_err_deg"] = round(float(np.mean(yerr)), 3)
for wi, nm in enumerate(names):
    mask = pwheel == wi
    if not mask.any():
        continue
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.scene.objects:
        o.select_set(o == body)
    me.polygons.foreach_set("select", mask)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.polygons.foreach_set("select", mask)
    me.update()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    wobj = [o for o in bpy.context.selected_objects if o != body][0]
    wobj.name = f"Wheel_{nm}"
    c = Vector(wheels[nm]["c"])
    for v in wobj.data.vertices:
        v.co -= c
    wobj.data.update()
    export(wobj, os.path.join(out_dir, f"wheel_{nm}.glb"))
    w = wheels[nm]
    out["wheels"][nm] = {"c_m": [round(x, 4) for x in w["c"]], "r_m": round(w["r"], 4),
                         "w_m": round(w["yhi"] - w["ylo"], 4), "tris": tris_of(wobj)}
    bpy.data.objects.remove(wobj, do_unlink=True)
    me = body.data
    pw = np.empty(len(me.polygons), np.int32)
    me.attributes["galli_wheel"].data.foreach_get("value", pw)  # face attribute survives the separation
    pwheel = pw
    if len(out["wheels"]) == len(names):
        break
if len(out["wheels"]) < len(names):
    print("GALLI_RIG_FAIL " + json.dumps({"src": src, "split": list(out["wheels"])}))
    sys.exit(3)

nt = tris_of(body)
if nt > max_tris:
    mod = body.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = max_tris / nt
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=mod.name)
pts = [Vector(v.co) for v in body.data.vertices]
lo = [min(p[k] for p in pts) for k in range(3)]
hi = [max(p[k] for p in pts) for k in range(3)]
body.name = "Body"
export(body, os.path.join(out_dir, "body.glb"))
out["body"] = {"tris": tris_of(body), "tris_before": nt, "lo_m": [round(x, 3) for x in lo], "hi_m": [round(x, 3) for x in hi]}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_glb_texcoord import fix_texcoords  # noqa: E402
for f in os.listdir(out_dir):
    if f.endswith(".glb"):
        fix_texcoords(os.path.join(out_dir, f))
print("GALLI_RIG " + json.dumps(out))
