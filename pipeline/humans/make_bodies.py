"""v6-humans: headless Blender + MPFB2 body generator.

Run (via tools/humans/make_bodies.bat or):
  set BLENDER_USER_RESOURCES=pipeline/humans/blender_user
  blender.exe -b --python make_bodies.py -- [body names...]

For every body in bodies.json it builds a MakeHuman character (CC0 base mesh + macro targets) with the
MPFB "game_engine" rig (UE-style bone names = the Quaternius UAL rig's names), equips eyes, brows,
lashes, teeth and the hair proxies listed, and bakes:
  * race shapes: the head region moved to an asian / caucasian / african face (one-hot macros minus the
    body's own mix), so one body covers every community's faces;
  * facial shapes: ARKit face units (CC0, Mika Suominen) for blink / jaw / smile / frown / brows and the
    Meta-style visemes (CC0) for lip-sync.
Everything is written raw (float32 / int32 blobs + a JSON header) to tools/humans/out/<name>.{json,bin};
the Godot converter (tests/v6_humans/convert_bodies.gd) turns that into game meshes on the shared rig.
Coordinates stay Blender's (Z up, -Y forward); the converter maps them to Godot.
"""
import bpy, sys, os, json, struct, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.clothesservice import ClothesService
from bl_ext.user_default.mpfb.services.assetservice import AssetService
from bl_ext.user_default.mpfb.entities.objectproperties import HumanObjectProperties

DATA = os.path.join(HERE, "blender_user", "extensions", ".user", "user_default", "mpfb", "data")
SPECS = json.load(open(os.path.join(HERE, "bodies.json"), encoding="utf-8"))

# our shape name -> list of (target file, weight). Face units / visemes are CC0 (makehumancommunity
# functional packs faceunits01 / visemes02).
FU = os.path.join(DATA, "targets", "faceunits")
VI = os.path.join(DATA, "targets", "visemes")
EXPR = {
    "blink_l": [("eyeBlinkLeft", 1.0)], "blink_r": [("eyeBlinkRight", 1.0)],
    "jaw": [("jawOpen", 1.0)],
    "smile": [("mouthSmileLeft", 1.0), ("mouthSmileRight", 1.0)],
    "frown": [("mouthFrownLeft", 1.0), ("mouthFrownRight", 1.0)],
    "brow_down": [("browDownLeft", 1.0), ("browDownRight", 1.0)],
    "brow_up": [("browInnerUp", 1.0)],
    "eye_wide": [("eyeWideLeft", 1.0), ("eyeWideRight", 1.0)],
    "squint": [("eyeSquintLeft", 1.0), ("eyeSquintRight", 1.0), ("cheekSquintLeft", 0.6), ("cheekSquintRight", 0.6)],
    "sneer": [("noseSneerLeft", 1.0), ("noseSneerRight", 1.0)],
    "pucker": [("mouthPucker", 1.0)],
}
for v in ["aa", "E", "I", "O", "U", "PP", "FF", "TH", "DD", "kk", "CH", "SS", "nn", "RR"]:
    EXPR["v_" + v] = [("@viseme_" + v, 1.0)]

RACES = ["asian", "caucasian", "african"]


def tpath(t):
    if t.startswith("@"):
        return os.path.join(VI, t[1:] + ".target")
    return os.path.join(FU, t + ".target")


def mix_coords(obj):
    """Vertex positions of obj with all shape keys mixed in (n, 3)."""
    n = len(obj.data.vertices)
    out = np.zeros(n * 3, dtype=np.float32)
    if obj.data.shape_keys is None:
        obj.data.vertices.foreach_get("co", out)
        return out.reshape(n, 3)
    k = obj.shape_key_add(name="__mix", from_mix=True)
    k.data.foreach_get("co", out)
    obj.shape_key_remove(k)
    return out.reshape(n, 3)


def find_asset(sub, name):
    p = AssetService.find_asset_absolute_path(name, asset_subdir=sub)
    if p is None:
        # direct folder lookup: data/<sub>/<name>/<name>.mhclo
        cand = os.path.join(DATA, sub, name, name + ".mhclo")
        if os.path.exists(cand):
            return cand
        raise IOError("asset not found " + sub + "/" + name)
    return p


def read_mhmat(path):
    d = {}
    base = os.path.dirname(path)
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            k, v = parts
            if k.endswith("Texture") or k.endswith("Map"):
                cand = os.path.join(base, v)
                if not os.path.exists(cand):
                    cand = os.path.join(base, os.path.basename(v))
                v = cand
            d[k] = v
    return d


def mhclo_material(mhclo_path):
    """The .mhmat that goes with a proxy (material line in the .mhclo, or the first .mhmat beside it)."""
    base = os.path.dirname(mhclo_path)
    for line in open(mhclo_path, encoding="utf-8", errors="ignore"):
        if line.startswith("material "):
            p = os.path.join(base, line.split(None, 1)[1].strip())
            if os.path.exists(p):
                return read_mhmat(p)
    for f in sorted(os.listdir(base)):
        if f.endswith(".mhmat"):
            return read_mhmat(os.path.join(base, f))
    return {}


def build(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
    macros = TargetService.get_default_macro_info_dict()
    for k, v in spec["macros"].items():
        if k == "race":
            macros["race"] = dict(v)
        else:
            macros[k] = v
    h = HumanService.create_human(scale=0.1, macro_detail_dict=macros, feet_on_ground=True)
    for m in list(h.modifiers):
        if m.type == 'MASK':
            h.modifiers.remove(m)
    HumanService.add_builtin_rig(h, spec.get("rig", "game_engine"))
    rig = h.parent
    assert rig is not None and rig.type == 'ARMATURE', "no rig"
    parts = []   # [kind, object, mhclo path]
    for kind, name in [("eyes", spec.get("eyes", "high-poly")), ("eyebrows", spec.get("eyebrows", "eyebrow001")),
                       ("eyelashes", spec.get("eyelashes", "eyelashes01")), ("teeth", spec.get("teeth", "teeth_base")),
                       ("tongue", spec.get("tongue", "tongue01"))] + [("hair", x) for x in spec.get("hair", [])] \
            + [("clothes", x) for x in spec.get("shoes", [])]:
        if not name:
            continue
        p = find_asset(kind, name)
        o = HumanService.add_mhclo_asset(p, h, asset_type=kind, subdiv_levels=0, material_type="MAKESKIN")
        for m in list(o.modifiers):
            if m.type == 'SUBSURF':
                o.modifiers.remove(m)
        parts.append([{"hair": "hair:" + name, "clothes": "shoes:" + name}.get(kind, kind), o, p])

    def refit():
        for _, o, p in parts:
            ClothesService.fit_clothes_to_human(o, h, set_parent=False)

    base_h = mix_coords(h)
    base_p = [np.array([v.co[:] for v in o.data.vertices], dtype=np.float32) for _, o, _ in parts]
    shapes = {}   # name -> [delta basemesh, [delta part]]
    # --- race shapes (macro race one-hot minus the body's own mix)
    if spec.get("race_shapes", True):
        own = dict(macros["race"])
        for r in RACES:
            for rr in RACES:
                HumanObjectProperties.set_value(rr, 1.0 if rr == r else 0.0, entity_reference=h)
            TargetService.reapply_macro_details(h)
            refit()
            shapes["race_" + r] = [mix_coords(h) - base_h, [np.array([v.co[:] for v in o.data.vertices], dtype=np.float32) - bp for (_, o, _), bp in zip(parts, base_p)]]
        for rr in RACES:
            HumanObjectProperties.set_value(rr, own[rr], entity_reference=h)
        TargetService.reapply_macro_details(h)
        refit()
    # --- expressions
    keys = {}
    for nm, lst in EXPR.items():
        for t, w in lst:
            if t not in keys:
                keys[t] = TargetService.load_target(h, tpath(t), weight=0.0, name="x_" + t.strip("@"))
    for nm, lst in EXPR.items():
        for t, w in lst:
            keys[t].value = w
        refit()
        shapes[nm] = [mix_coords(h) - base_h, [np.array([v.co[:] for v in o.data.vertices], dtype=np.float32) - bp for (_, o, _), bp in zip(parts, base_p)]]
        for t, w in lst:
            keys[t].value = 0.0
    refit()
    # --- write
    bones = {b.name: {"head": list(b.head_local), "tail": list(b.tail_local), "parent": b.parent.name if b.parent else "",
                      "roll_z": list(b.matrix_local.col[2][:3]), "roll_x": list(b.matrix_local.col[0][:3])} for b in rig.data.bones}
    blob = bytearray()
    objs = []

    def put(arr, dt):
        a = np.ascontiguousarray(arr, dtype=dt)
        off = len(blob)
        blob.extend(a.tobytes())
        return [off, int(a.size)]

    body_group = h.vertex_groups.get("body")
    for kind, o, src_vals, sh_index in [["body", h, base_h, -1]] + [[k, o, base_p[i], i] for i, (k, o, _) in enumerate(parts)]:
        me = o.data
        nv = len(me.vertices)
        keep = np.ones(nv, dtype=bool)
        if kind == "body" and body_group is not None:
            keep[:] = False
            gi = body_group.index
            for v in me.vertices:
                for g in v.groups:
                    if g.group == gi and g.weight > 0.5:
                        keep[v.index] = True
        uvl = me.uv_layers.active
        vmap = {}
        pos_i = []
        uvs = []
        tris = []
        for poly in me.polygons:
            vs = list(poly.vertices)
            if not all(keep[v] for v in vs):
                continue
            ids = []
            for li, v in zip(poly.loop_indices, vs):
                uv = tuple(round(c, 6) for c in uvl.data[li].uv) if uvl else (0.0, 0.0)
                key = (v, uv)
                if key not in vmap:
                    vmap[key] = len(pos_i)
                    pos_i.append(v)
                    uvs.append(uv)
                ids.append(vmap[key])
            for j in range(1, len(ids) - 1):
                tris += [ids[0], ids[j], ids[j + 1]]
        pos_i = np.array(pos_i, dtype=np.int64)
        # bone weights (top 4 of the vertex groups that are bones)
        bnames = list(bones.keys())
        gname = {g.index: g.name for g in o.vertex_groups}
        bw_i = np.zeros((nv, 4), dtype=np.int32)
        bw_w = np.zeros((nv, 4), dtype=np.float32)
        hb = bnames.index("head") if "head" in bnames else 0
        for v in me.vertices:
            lst = sorted([(g.weight, bnames.index(gname[g.group])) for g in v.groups if gname.get(g.group) in bones and g.weight > 1e-4], reverse=True)[:4]
            s = sum(w for w, _ in lst)
            if s <= 0:
                lst = [(1.0, hb)]
                s = 1.0
            for j, (w, b) in enumerate(lst):
                bw_i[v.index, j] = b
                bw_w[v.index, j] = w / s
        # smooth normals from the basis
        o.data.update()
        nrm = np.zeros(nv * 3, dtype=np.float32)
        me.vertices.foreach_get("normal", nrm)
        nrm = nrm.reshape(nv, 3)
        if kind == "body":
            # normals of the shaped mesh (vertex positions in the mesh are pre-target)
            tmp = me.copy()
            tmp.vertices.foreach_set("co", base_h.reshape(-1))
            tmp.update()
            tmp.vertices.foreach_get("normal", nrm.reshape(-1))
            bpy.data.meshes.remove(tmp)
        ent = {"kind": kind, "nv": int(len(pos_i)), "ntri": len(tris) // 3,
               "pos": put(src_vals[pos_i], np.float32), "nrm": put(nrm[pos_i], np.float32),
               "uv": put(np.array(uvs, dtype=np.float32), np.float32), "idx": put(np.array(tris, dtype=np.int32), np.int32),
               "bi": put(bw_i[pos_i], np.int32), "bw": put(bw_w[pos_i], np.float32), "shapes": {}}
        for sn, (dh, dps) in shapes.items():
            d = dh if sh_index < 0 else dps[sh_index]
            d = d[pos_i]
            if np.abs(d).max() < 1e-5:
                continue
            ent["shapes"][sn] = put(d, np.float32)
        # material
        if kind == "body":
            ent["mat"] = read_mhmat(os.path.join(DATA, "skins", spec.get("skin", "young_asian_male"), spec.get("skin", "young_asian_male") + ".mhmat")) if spec.get("skin") else {}
        else:
            src = [p for k, oo, p in parts if oo == o][0]
            ent["mat"] = mhclo_material(src)
            ent["src"] = os.path.relpath(src, DATA)
        objs.append(ent)
    hdr = {"name": spec["name"], "spec": spec, "bones": bones, "objects": objs}
    with open(os.path.join(OUT, spec["name"] + ".bin"), "wb") as f:
        f.write(bytes(blob))
    with open(os.path.join(OUT, spec["name"] + ".json"), "w", encoding="utf-8") as f:
        json.dump(hdr, f, indent=1)
    print("BODY", spec["name"], [(e["kind"], e["nv"], e["ntri"], len(e["shapes"])) for e in objs])


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for s in SPECS["bodies"]:
    if argv and s["name"] not in argv:
        continue
    try:
        build(s)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("FAILED", s["name"], e)
print("ALL DONE")
