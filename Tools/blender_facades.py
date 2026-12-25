"""Blender (headless): build detailed Butwal buildings from Data/facades/*.json specs (Tools/make_facade_specs.py).

blender -b --factory-startup -P blender_facades.py -- <index.json> <out_dir> [tile_m]

Per building: extruded walls (real footprint), window frames + dark glass on every storey (more on street sides),
ground-floor rolling shutters on street sides of shops, balconies with railings on street sides, roof parapet, stair head,
water tank, and a signboard (texture rendered separately via Edge for correct Devanagari shaping).
Buildings are joined per tile into ONE mesh and exported as glb with the tile's pivot at the origin.
Axes: Blender x = north, y = west (-east), z = up  ->  glTF -> UE X = north, Y = east, Z = up (axis test 2026-10-12).
Material slot names carry the meaning for UE: Wall_<hex>, Brick, Trim_<hex>, Glass, Frame, Shutter_<hex>, Slab, Rail,
Roof, Tank, SignBoard, Sign_<osm_id>; kit Facade_Gapfill_v002 (2026-10-15): BrickRunning (pbr running_bond_brick),
ACP_<hex> (pbr painted_acp_panels, neutral grey, tinted) and Sign_dot_<phrase>_v<k> (Data/facades/signs/dot_*.png,
one board per shop bay from spec dot_signs). Every face carries UV0 in metres / slot UV unit (UV_UNIT below).
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from balcony_observations import balcony_geometry_enabled, preflight_balcony_specs

import bmesh
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
INDEX, OUTDIR = argv[0], argv[1]
TILE = float(argv[2]) if len(argv) > 2 and not argv[2].startswith("--") else 250.0
PARTS_MODE = "--parts" in argv  # the survey's instanced parts (Tools/make_parts.py) supply windows/shutters/rails/parapets/beams


def mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    return m


def to_b(e, n, z):
    """local (east, north, z) -> Blender (north, west, up)"""
    return (n, -e, z)


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.slots = {}

    def slot(self, name):
        if name not in self.slots:
            self.slots[name] = len(self.slots)
        return self.slots[name]

    def quad(self, pts, slot):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.slot(slot)
        return f

    def box(self, c_en, along_en, half_len, half_dep, z0, z1, slot, origin):
        """Box centred at c (east,north) with long axis `along`, in local metres relative to `origin`."""
        ux, uy = along_en
        nx, ny = uy, -ux  # right-hand normal (outward for CCW rings)
        cx, cy = c_en[0] - origin[0], c_en[1] - origin[1]
        corners = []
        for sa, sd in ((-1, -1), (-1, 1), (1, 1), (1, -1)):  # CCW in (east, north) so faces point outward
            corners.append((cx + ux * half_len * sa + nx * half_dep * sd, cy + uy * half_len * sa + ny * half_dep * sd))
        bot = [to_b(x, y, z0) for x, y in corners]
        top = [to_b(x, y, z1) for x, y in corners]
        vb = [self.bm.verts.new(p) for p in bot]
        vt = [self.bm.verts.new(p) for p in top]
        s = self.slot(slot)
        faces = [vt, vb[::-1]] + [[vb[i], vb[(i + 1) % 4], vt[(i + 1) % 4], vt[i]] for i in range(4)]
        for fv in faces:
            try:
                f = self.bm.faces.new(fv)
                f.material_index = s
            except ValueError:
                pass

    def prism(self, ring_en, z0, z1, wall_slot, top_slot, origin):
        """wall_slot: one slot name or a list (one per ring edge); top_slot None = no cap face."""
        n = len(ring_en)
        lo = [self.bm.verts.new(to_b(x - origin[0], y - origin[1], z0)) for x, y in ring_en]
        hi = [self.bm.verts.new(to_b(x - origin[0], y - origin[1], z1)) for x, y in ring_en]
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
            f.material_index = self.slot(wall_slot if isinstance(wall_slot, str) else wall_slot[i])
        if top_slot is None:
            return
        try:
            f = self.bm.faces.new(hi)
            f.material_index = self.slot(top_slot)
        except ValueError:
            pass

    def metre_uvs(self):
        """UV0 in metres / (UV unit of the slot), the units ue_build_world's pbr_mi() assumes per facade slot (walls,
        trims, brick, ACP 3 m; glass/frame/slab/rail/tank/signboard 4 m; roof 5 m; corrugated Shutter_ 1 m).
        Vertical faces: u along the face from its own left end, v = height; horizontal faces: planar from the face's
        min corner (small values keep 16-bit UVs exact). Sign_ faces keep their 0..1 artwork UVs."""
        names = {i: nm for nm, i in self.slots.items()}
        uvl = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            nm = names[f.material_index]
            if nm.startswith("Sign_"):
                continue
            unit = UV_UNIT.get(nm, UV_UNIT.get(nm.split("_")[0] + "_", 3.0))
            nrm = f.normal
            if abs(nrm.z) > 0.7:
                x0 = min(lp.vert.co.x for lp in f.loops)
                y0 = min(lp.vert.co.y for lp in f.loops)
                for lp in f.loops:
                    lp[uvl].uv = ((lp.vert.co.x - x0) / unit, (lp.vert.co.y - y0) / unit)
                continue
            tx, ty = -nrm.y, nrm.x
            tl = math.hypot(tx, ty) or 1.0
            tx, ty = tx / tl, ty / tl
            s0 = min(lp.vert.co.x * tx + lp.vert.co.y * ty for lp in f.loops)
            for lp in f.loops:
                lp[uvl].uv = ((lp.vert.co.x * tx + lp.vert.co.y * ty - s0) / unit, lp.vert.co.z / unit)

    def cylinder(self, c_en, r, z0, z1, slot, origin, seg=12):
        ring = [(c_en[0] + r * math.cos(2 * math.pi * k / seg), c_en[1] + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        self.prism(ring, z0, z1, slot, slot, origin)


UV_UNIT = {"Glass": 4.0, "Frame": 4.0, "Slab": 4.0, "Rail": 4.0, "Tank": 4.0, "SignBoard": 4.0, "Roof": 5.0,
           "Shutter_": 1.0, "Wall_": 3.0, "Trim_": 3.0, "ACP_": 3.0, "Brick": 3.0, "BrickRunning": 3.0}
DOT_ASPECT = 2048.0 / 336.0  # kit Facade_Gapfill_v002 sign artwork (2.93 x 0.48 m visible face); never stretched


def dot_sign(B, origin, a, u, out, x0, bw, art, floor_z):
    """survey sample-shop board over one shutter bay (make_parts bay x0..x0+bw on edge a->u): dark frame + artwork face
    (slot Sign_<art>, texture Data/facades/signs/<art>.png from Tools/render_signs.py) at the artwork's 2048:336 aspect,
    0.27-0.33 m out from the wall like the clutter boards, under the floor beam (beam from floor + 3.28 m), two brackets."""
    fh = 0.45
    fw = min(bw - 0.18, fh * DOT_ASPECT)
    fh = fw / DOT_ASPECT
    zc = floor_z + 3.27 - (fh + 0.06) / 2
    cx = x0 + bw / 2
    c = (a[0] + u[0] * cx + out[0] * 0.30, a[1] + u[1] * cx + out[1] * 0.30)
    B.box(c, u, fw / 2 + 0.04, 0.03, zc - fh / 2 - 0.03, zc + fh / 2 + 0.03, "SignBoard", origin)
    for s in (-fw / 2 + 0.25, fw / 2 - 0.25):
        cb = (a[0] + u[0] * (cx + s) + out[0] * 0.135, a[1] + u[1] * (cx + s) + out[1] * 0.135)
        B.box(cb, u, 0.02, 0.135, zc + fh / 2 - 0.08, zc + fh / 2 - 0.03, "Rail", origin)
    fc = (c[0] + out[0] * 0.032, c[1] + out[1] * 0.032)
    h0, h1 = zc - fh / 2, zc + fh / 2
    p = [(fc[0] - u[0] * fw / 2, fc[1] - u[1] * fw / 2), (fc[0] + u[0] * fw / 2, fc[1] + u[1] * fw / 2)]
    f = B.quad([to_b(p[0][0] - origin[0], p[0][1] - origin[1], h0), to_b(p[1][0] - origin[0], p[1][1] - origin[1], h0),
                to_b(p[1][0] - origin[0], p[1][1] - origin[1], h1), to_b(p[0][0] - origin[0], p[0][1] - origin[1], h1)],
               "Sign_" + art)
    uvl = B.bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uvl].uv = uv


def build(spec, B, origin):
    cx, cy = spec["centroid"]
    ring = [(cx + x, cy + y) for x, y in spec["footprint"]]
    n = len(ring)
    base = min(spec["ground_z"], spec["floor_z"]) - 0.3
    gh, sh, st = spec["ground_h"], spec["storey_h"], spec["storeys"]
    top = spec["floor_z"] + gh + (st - 1) * sh
    if spec.get("canopy"):  # open-sided canopy (survey Rajmarg B8): posts + corrugated sheet roof, no walls
        h = spec["floor_z"] + (spec.get("canopy_h") or 4.5)
        roof = "Shutter_" + (spec.get("roof_colour") or "#5a3a2a").lstrip("#")
        for x, y in ring:
            B.box((x, y), (1.0, 0.0), 0.06, 0.06, base, h, "Rail", origin)
        B.prism(ring, h, h + 0.08, roof, roof, origin)
        return
    if spec["material"] == "brick":  # building_rules.json brick_type: red_bricks_04 ("Brick") / survey running bond
        wall = "BrickRunning" if spec.get("brick_type") == "running" else "Brick"
    else:
        wall = "Wall_" + spec["colour"].lstrip("#")
    # wall bands: unfinished_top = bare brick infill on the top storey (plastered walls only); front_clad acp = survey painted
    # ACP panels on the street faces above the ground storey (glass_acp_commercial recipe, building_rules.json front_clad)
    unf = spec.get("unfinished_top") and st >= 2 and wall.startswith("Wall_")
    clad = spec.get("front_clad") == "acp" and st >= 2
    zc = spec["floor_z"] + gh - 0.12
    cuts = sorted({base, top} | ({zc} if clad else set()) | ({top - sh} if unf else set()))
    for k in range(len(cuts) - 1):
        z0, z1 = cuts[k], cuts[k + 1]
        if unf and z0 >= top - sh - 1e-6:
            slots = "Brick"
        elif clad and z0 >= zc - 1e-6:
            slots = ["ACP_" + spec["clad_colour"].lstrip("#") if spec["frontage"][i] else wall for i in range(n)]
        else:
            slots = wall
        B.prism(ring, z0, z1, slots, "Roof" if k == len(cuts) - 2 else None, origin)
    if spec.get("open_top"):  # open railed band under a sheet roof (survey TC-B2)
        for x, y in ring:
            B.box((x, y), (1.0, 0.0), 0.07, 0.07, top, top + 2.6, "Rail", origin)
        B.prism(ring, top + 2.6, top + 2.68, "Shutter_7a7e80", "Shutter_7a7e80", origin)
    trim = "Trim_" + spec["trim"].lstrip("#")
    seed = spec["seed"]
    sign_done = False
    edges = sorted(range(n), key=lambda i: -math.dist(ring[i], ring[(i + 1) % n]))
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        L = math.dist(a, b)
        if L < 1.2:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        out = (u[1], -u[0])
        front = spec["frontage"][i]
        if PARTS_MODE:
            # balcony slabs only (rails are survey parts); walls/roof/stairhead/tank/sign stay procedural
            if front and balcony_geometry_enabled(spec) and L >= 3.2:
                mid0 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for k in range(1, st):
                    z = spec["floor_z"] + gh + (k - 1) * sh
                    cb = (mid0[0] + out[0] * 0.5, mid0[1] + out[1] * 0.5)
                    B.box(cb, u, 1.35, 0.5, z - 0.14, z, "Slab", origin)
            if front and spec["shutters"]:
                for e_i, x0, bw, art in spec.get("dot_signs") or []:
                    if e_i == i:
                        dot_sign(B, origin, a, u, out, x0, bw, art, spec["floor_z"])
            if (front and spec["shutters"] and not sign_done and spec.get("sign") and spec.get("sign_source") != "dot_sample_art"
                    and i in edges[:2]):
                sl = min(L * 0.85, 7.0)
                mid = ((a[0] + b[0]) / 2 + out[0] * 0.2, (a[1] + b[1]) / 2 + out[1] * 0.2)
                B.box(mid, u, sl / 2, 0.06, spec["floor_z"] + 2.85, spec["floor_z"] + 3.4, "SignBoard", origin)
                fc = (mid[0] + out[0] * 0.065, mid[1] + out[1] * 0.065)
                h0, h1 = spec["floor_z"] + 2.89, spec["floor_z"] + 3.36
                p = [(fc[0] - u[0] * sl / 2 * 0.97, fc[1] - u[1] * sl / 2 * 0.97), (fc[0] + u[0] * sl / 2 * 0.97, fc[1] + u[1] * sl / 2 * 0.97)]
                fq = B.quad([to_b(p[0][0] - origin[0], p[0][1] - origin[1], h0), to_b(p[1][0] - origin[0], p[1][1] - origin[1], h0),
                             to_b(p[1][0] - origin[0], p[1][1] - origin[1], h1), to_b(p[0][0] - origin[0], p[0][1] - origin[1], h1)],
                            "Sign_" + spec["osm_id"])
                uvl = B.bm.loops.layers.uv.verify()
                for loop, uv in zip(fq.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    loop[uvl].uv = uv
                sign_done = True
            continue
        # floor band (trim) between storeys on street sides
        for k in range(1, st):
            z = spec["floor_z"] + gh + (k - 1) * sh
            if front:
                mid = ((a[0] + b[0]) / 2 + out[0] * 0.06, (a[1] + b[1]) / 2 + out[1] * 0.06)
                B.box(mid, u, L / 2, 0.06, z - 0.12, z + 0.05, trim, origin)
        # windows
        step = 2.2 if front else 3.2
        nwin = int((L - 0.8) // step)
        if nwin < 1:
            continue
        off0 = (L - nwin * step) / 2 + step / 2
        for k in range(st):
            if k == 0 and spec["shutters"] and front:
                continue
            z0 = spec["floor_z"] + (gh if k > 0 else 0) + max(k - 1, 0) * sh + 0.95
            if k == 0:
                z0 = spec["floor_z"] + 0.95
            for w in range(nwin):
                s = off0 + w * step
                c = (a[0] + u[0] * s + out[0] * 0.04, a[1] + u[1] * s + out[1] * 0.04)
                B.box(c, u, 0.62, 0.04, z0 - 0.05, z0 + 1.35, "Frame", origin)
                c2 = (a[0] + u[0] * s + out[0] * 0.07, a[1] + u[1] * s + out[1] * 0.07)
                B.box(c2, u, 0.52, 0.02, z0 + 0.03, z0 + 1.27, "Glass", origin)
        # ground-floor shutters on shop frontage
        if front and spec["shutters"]:
            ns = max(int(L // 3.0), 1)
            o = (L - ns * 3.0) / 2 + 1.5
            for k in range(ns):
                s = o + k * 3.0
                c = (a[0] + u[0] * s + out[0] * 0.05, a[1] + u[1] * s + out[1] * 0.05)
                B.box(c, u, 1.35, 0.05, spec["floor_z"], spec["floor_z"] + 2.7, "Shutter_" + spec["shutter_colour"].lstrip("#"), origin)
            # signboard over the shutters on the longest street edge
            if not sign_done and spec.get("sign") and spec.get("sign_source") != "dot_sample_art" and i in edges[:2]:
                sl = min(L * 0.85, 7.0)
                mid = ((a[0] + b[0]) / 2 + out[0] * 0.12, (a[1] + b[1]) / 2 + out[1] * 0.12)
                B.box(mid, u, sl / 2, 0.06, spec["floor_z"] + 2.8, spec["floor_z"] + 3.35, "SignBoard", origin)
                fc = (mid[0] + out[0] * 0.065, mid[1] + out[1] * 0.065)
                # textured face (UV 0..1), facing out
                h0, h1 = spec["floor_z"] + 2.84, spec["floor_z"] + 3.31
                p = [(fc[0] - u[0] * sl / 2 * 0.97, fc[1] - u[1] * sl / 2 * 0.97), (fc[0] + u[0] * sl / 2 * 0.97, fc[1] + u[1] * sl / 2 * 0.97)]
                f = B.quad([to_b(p[0][0] - origin[0], p[0][1] - origin[1], h0), to_b(p[1][0] - origin[0], p[1][1] - origin[1], h0),
                            to_b(p[1][0] - origin[0], p[1][1] - origin[1], h1), to_b(p[0][0] - origin[0], p[0][1] - origin[1], h1)],
                           "Sign_" + spec["osm_id"])
                uvl = B.bm.loops.layers.uv.verify()
                for loop, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    loop[uvl].uv = uv
                sign_done = True
        # balconies on street sides, upper storeys
        if front and balcony_geometry_enabled(spec) and L > 3.0:
            bl = min(L * 0.6, 6.0) / 2
            mid0 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for k in range(1, st):
                z = spec["floor_z"] + gh + (k - 1) * sh
                cb = (mid0[0] + out[0] * 0.55, mid0[1] + out[1] * 0.55)
                B.box(cb, u, bl, 0.55, z - 0.12, z, "Slab", origin)
                cr = (mid0[0] + out[0] * 1.07, mid0[1] + out[1] * 1.07)
                B.box(cr, u, bl, 0.025, z + 0.95, z + 1.0, "Rail", origin)
                for t in range(int(bl * 2 / 0.12) + 1):
                    s = -bl + t * 0.12
                    cp = (cr[0] + u[0] * s, cr[1] + u[1] * s)
                    B.box(cp, u, 0.012, 0.012, z, z + 0.95, "Rail", origin)
        # parapet
        mid = ((a[0] + b[0]) / 2 - out[0] * 0.08, (a[1] + b[1]) / 2 - out[1] * 0.08)
        B.box(mid, u, L / 2, 0.08, top, top + 0.9, wall, origin)
    # stair head and water tank on the roof (parts mode: the survey's stairhead/tank instances, Tools/make_parts.py)
    if PARTS_MODE:
        return
    if spec["stair_head"]:
        e = edges[0]
        a, b = ring[e], ring[(e + 1) % n]
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        inn = (-u[1], u[0])
        c = (a[0] + u[0] * min(2.0, L / 2) + inn[0] * 1.8, a[1] + u[1] * min(2.0, L / 2) + inn[1] * 1.8)
        B.box(c, u, 1.3, 1.5, top, top + 2.4, wall, origin)
        B.box(c, u, 1.45, 1.65, top + 2.4, top + 2.55, "Roof", origin)
        if spec["rooftop_tank"]:
            B.cylinder(c, 0.58, top + 2.55, top + 3.85, "Tank", origin)
    elif spec["rooftop_tank"]:
        B.cylinder((cx, cy), 0.58, top, top + 1.3, "Tank", origin)


def main():
    # A legacy spec/index must not bypass the shared resolution gate.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from character_output_guard import require_saved_assignment
    require_saved_assignment("blender_facades.py")
    from character_output_guard import require_spec_index
    require_spec_index(INDEX, "blender_facades.py specs")
    preflight_balcony_specs(INDEX)
    os.makedirs(OUTDIR, exist_ok=True)
    index = json.load(open(INDEX))
    specs = [json.load(open(it["spec"], encoding="utf-8")) for it in index]
    tiles = {}
    for s in specs:
        key = (math.floor(s["centroid"][0] / TILE), math.floor(s["centroid"][1] / TILE))
        tiles.setdefault(key, []).append(s)
    manifest = []
    for (tx, ty), group in tiles.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        origin = ((tx + 0.5) * TILE, (ty + 0.5) * TILE)
        z0 = min(s["ground_z"] for s in group)
        B = Builder()
        for s in group:
            build(s, B, (origin[0], origin[1]))
        for v in B.bm.verts:
            v.co.z -= z0
        B.bm.normal_update()
        B.metre_uvs()
        me =bpy.data.meshes.new(f"F_{tx}_{ty}")
        B.bm.to_mesh(me)
        B.bm.free()
        for name, idx in sorted(B.slots.items(), key=lambda kv: kv[1]):
            me.materials.append(mat(name))
        me.validate()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for o in bpy.context.scene.objects:
            o.select_set(o == ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.shade_flat()
        out = os.path.join(OUTDIR, f"F_{tx + 100:03d}_{ty + 100:03d}.glb")
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True, export_materials="EXPORT")
        manifest.append({"glb": out, "pivot_east": origin[0], "pivot_north": origin[1], "pivot_z": z0,
                         "buildings": [s["osm_id"] for s in group], "slots": list(B.slots.keys())})
        print(f"GALLI_FACADE tile {tx},{ty}: {len(group)} buildings, {len(me.polygons)} faces")
    json.dump(manifest, open(os.path.join(OUTDIR, "manifest.json"), "w"), indent=1)


main()
