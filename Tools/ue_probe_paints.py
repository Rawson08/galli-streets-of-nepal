"""Probe (run after a world build): per paint-variant street vehicle (Tools/make_paint_variants.py) print each mesh slot's
material, its parent, BaseColorTexture (+ average colour of that texture, exported to Saved/ProbePaints as BMP),
BaseColorFactor and MetallicFactor. Optional GALLI_PROBE_LEVEL=1: also load L_Butwal and count ISM instances per
street mesh (checks that street.ginst / bikes.ginst really spawned the variants). Output lines start with "PROBE".
Run: UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=Tools/ue_probe_paints.py
     -abslog=Saved/Logs/probe_paints.log -unattended -nop4 -nosplash   (then: grep PROBE probe_paints.log)
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import struct
import zlib

import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
DATA = gp("Data")
OUT = gp("Saved/ProbePaints")
BASES = ["Pulsar135", "TVS_Apache"]


def log(msg):
    unreal.log(f"PROBE {msg}")


def avg_bmp(path):
    b = open(path, "rb").read()
    off, = struct.unpack_from("<I", b, 10)
    w, h, _, bpp, comp = struct.unpack_from("<iiHHI", b, 18)
    if comp not in (0, 3) or bpp not in (24, 32):
        return None
    step, row = bpp // 8, ((w * bpp // 8) + 3) & ~3
    s = [0, 0, 0]
    n = 0
    for y in range(0, abs(h), 4):  # every 4th row / column is plenty for a mean
        r = off + y * row
        for x in range(0, w, 4):
            p = r + x * step
            s[0] += b[p + 2]
            s[1] += b[p + 1]
            s[2] += b[p]
            n += 1
    return [round(v / n) for v in s]


def avg_png(path):
    b = open(path, "rb").read()
    pos, idat, w, h, ct, bd = 8, b"", 0, 0, 0, 0
    while pos < len(b):
        ln, typ = struct.unpack_from(">I4s", b, pos)
        d = b[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack_from(">IIBB", d)
        elif typ == b"IDAT":
            idat += d
        pos += 12 + ln
    if bd != 8 or ct not in (2, 6):
        return None
    bpp = 3 if ct == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * bpp
    prev = bytearray(stride)
    s = [0, 0, 0]
    n = 0
    p = 0
    for y in range(h):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            up = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + up) & 255
            elif f == 3:
                line[i] = (line[i] + (a + up) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        prev = line
        if y % 4 == 0:
            for x in range(0, w, 4):
                q = x * bpp
                s[0] += line[q]
                s[1] += line[q + 1]
                s[2] += line[q + 2]
                n += 1
    return [round(v / n) for v in s]


def tex_avg(tex, tag):
    os.makedirs(OUT, exist_ok=True)
    for ext, fn in ((".bmp", avg_bmp), (".png", avg_png)):
        path = f"{OUT}/{tag}_{tex.get_name()}{ext}"
        t = unreal.AssetExportTask()
        t.object = tex
        t.filename = path
        t.automated = True
        t.prompt = False
        t.replace_identical = True
        try:
            if unreal.Exporter.run_asset_export_task(t) and os.path.exists(path):
                return fn(path)
        except Exception as e:  # exporter for this extension missing: try the next one
            log(f"  export {ext} failed for {tex.get_name()}: {e}")
    return None


def probe_mesh(name):
    root = f"/Game/Butwal/Street/{name}"
    meshes = [unreal.load_asset(a) for a in eal.list_assets(root, recursive=True)]
    meshes = [m for m in meshes if isinstance(m, unreal.StaticMesh)]
    if not meshes:
        log(f"{name}: NO STATIC MESH under {root}")
        return
    m = max(meshes, key=lambda x: x.get_num_triangles(0))  # same pick as ue_build_world.import_street_assets
    log(f"{name}: mesh {m.get_path_name()} tris {m.get_num_triangles(0)} lods {m.get_num_lods()}")
    for i, sm in enumerate(m.get_editor_property("static_materials")):
        mi = sm.material_interface
        slot = str(sm.material_slot_name)
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            log(f"  slot{i} {slot} -> {mi.get_path_name() if mi else None}")
            continue
        if not any(k in slot for k in ("Repaint", "plastico_0", "TVS_Apache_RTR_180", "Paint")) or slot.endswith(("_front", "_speedo", "_tank")):
            continue  # body-paint slots only
        parent = mi.get_editor_property("parent")
        bc = mel.get_material_instance_texture_parameter_value(mi, "BaseColorTexture")
        fac = mel.get_material_instance_vector_parameter_value(mi, "BaseColorFactor")
        met = mel.get_material_instance_scalar_parameter_value(mi, "MetallicFactor")
        avg = tex_avg(bc, name) if bc and not bc.get_name().startswith("T_White") else None
        log(f"  slot{i} {slot} -> {mi.get_name()} parent={parent.get_name() if parent else None} "
            f"BaseColorTexture={bc.get_path_name() if bc else None} avg_sRGB={avg} "
            f"factor=({fac.r:.3f},{fac.g:.3f},{fac.b:.3f}) metallic={met:.2f}")


def main():
    idx = json.load(open(f"{DATA}/assets_norm/index.json", encoding="utf-8-sig"))
    names = [n for n in idx if n in BASES or n.startswith(tuple(b + "_" for b in BASES)) or n.startswith("Hatchback_")]
    for n in names:
        probe_mesh(n)
    if os.environ.get("GALLI_PROBE_LEVEL") == "1":
        unreal.EditorLoadingAndSavingUtils.load_map("/Game/Butwal/L_Butwal")
        counts = {}
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                sm = c.get_editor_property("static_mesh")
                if sm and sm.get_path_name().startswith("/Game/Butwal/Street/"):
                    k = sm.get_name()
                    counts[k] = counts.get(k, 0) + c.get_instance_count()
        for k in sorted(counts):
            log(f"level ISM {k}: {counts[k]}")


main()
