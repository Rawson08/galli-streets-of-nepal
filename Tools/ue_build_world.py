"""Builds /Game/Butwal/L_Butwal from Data/ (make_terrain.py + make_meshes.py outputs). Run headless:
UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=Tools/ue_build_world.py
Uses engine/template materials (Building pack, VehicleTemplate, Datasmith water) as parents; only tints them.
Never deletes: an existing level or tile is moved to /Game/_todelete first.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import shutil
import time

import unreal

DATA = gp("Data")
CONTENT = gp("Content")
TODELETE = gp(".trash/galli_ue")
ASSET_ROOT = os.environ.get("GALLI_ASSET_ROOT", "/Game/Butwal")
LEVEL = os.environ.get("GALLI_LEVEL", f"{ASSET_ROOT}/L_Butwal")
MAT_DIR = f"{ASSET_ROOT}/Materials"
TILE_DIR = f"{ASSET_ROOT}/Tiles"

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lvl = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
stamp = time.strftime("%Y%m%d_%H%M%S")


def log(msg):
    unreal.log(f"GALLI {msg}")


def park(path):
    """Move an existing asset aside instead of deleting it (project rule)."""
    if eal.does_asset_exist(path):
        name = path.rsplit("/", 1)[1]
        eal.rename_asset(path, f"/Game/_todelete/{stamp}/{name}")


def mi(name, parent_path, vectors=None, scalars=None, textures=None):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
    else:
        m = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, unreal.load_asset(parent_path))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v))
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(m, k, v)
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(m, k, v)
    mel.update_material_instance(m)
    eal.save_loaded_asset(m)
    return m


PBR_DIR = f"{ASSET_ROOT}/PBR"
PBR_CACHE = None


def import_pbr():
    """Poly Haven CC0 sets prepared by Tools/make_pbr.py -> textures under /Game/Butwal/PBR/<set>/."""
    index = json.load(open(f"{DATA}/pbr/index.json"))
    out = {}
    for name, info in index.items():
        dest = f"{PBR_DIR}/{name}"
        tex = {}
        for kind in ("alb", "nrm", "rough"):
            task = unreal.AssetImportTask()
            task.filename = os.path.join(info["dir"], f"{kind}.png")
            task.destination_path = dest
            task.destination_name = f"T_{name}_{kind}"
            task.automated = True
            task.replace_existing = True
            task.save = False
            tools.import_asset_tasks([task])
            t = unreal.load_asset(f"{dest}/T_{name}_{kind}")
            if kind == "nrm":
                t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                t.set_editor_property("srgb", False)
            elif kind == "rough":
                t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
                t.set_editor_property("srgb", False)
            eal.save_loaded_asset(t)
            tex[kind] = t
        out[name] = (tex, info["size_m"])
    # Plain white tint mask: M_StdOpaque only applies TintColor where TintColorMask is white.
    task = unreal.AssetImportTask()
    task.filename = os.path.join(DATA, "pbr", "white_mask.png")
    task.destination_path = PBR_DIR
    task.destination_name = "T_WhiteMask"
    task.automated = True
    task.replace_existing = True
    tools.import_asset_tasks([task])
    mask = unreal.load_asset(f"{PBR_DIR}/T_WhiteMask")
    mask.set_editor_property("srgb", False)
    eal.save_loaded_asset(mask)
    out["_mask"] = mask
    return out


MASTER = f"{ASSET_ROOT}/Materials/M_GalliPBR"


def make_master(pbr):
    """Minimal PBR master: BaseColor = Albedo * Tint, Normal, Roughness * RoughnessScale, UV = TexCoord0 * UVScale.
    (The Datasmith M_StdOpaque tint path did not darken mesh albedo predictably, so we use our own 10-node master.)"""
    if eal.does_asset_exist(MASTER):
        park(MASTER)
    m = tools.create_asset("M_GalliPBR", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    E = unreal.MaterialEditingLibrary
    uv = E.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    sc = E.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 120)
    sc.set_editor_property("parameter_name", "UVScale")
    sc.set_editor_property("default_value", 1.0)
    mul_uv = E.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, 40)
    E.connect_material_expressions(uv, "", mul_uv, "A")
    E.connect_material_expressions(sc, "", mul_uv, "B")
    any_set = next(v for k, v in pbr.items() if k != "_mask")[0]

    def tex(name, y, texture, sampler):
        t = E.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -450, y)
        t.set_editor_property("parameter_name", name)
        t.set_editor_property("texture", texture)
        t.set_editor_property("sampler_type", sampler)
        E.connect_material_expressions(mul_uv, "", t, "UVs")
        return t

    alb = tex("Albedo", -300, any_set["alb"], unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    nrm = tex("Normal", 0, any_set["nrm"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    rgh = tex("Roughness", 300, any_set["rough"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    tint = E.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -450, -500)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul_c = E.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, -350)
    E.connect_material_expressions(alb, "RGB", mul_c, "A")
    E.connect_material_expressions(tint, "", mul_c, "B")
    rs = E.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -450, 520)
    rs.set_editor_property("parameter_name", "RoughnessScale")
    rs.set_editor_property("default_value", 1.0)
    mul_r = E.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 350)
    E.connect_material_expressions(rgh, "R", mul_r, "A")
    E.connect_material_expressions(rs, "", mul_r, "B")
    E.connect_material_property(mul_c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    E.connect_material_property(nrm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    E.connect_material_property(mul_r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_static_lighting", False)
    m.set_editor_property("used_with_instanced_static_meshes", True)  # parts / clutter are ISM: else -game draws the default material
    E.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def pbr_mi(name, pbr, set_name, uv_unit_m, tint=(1, 1, 1), rough=1.0):
    """Instance of M_GalliPBR with a Poly Haven set at true scale.
    uv_unit_m = metres per UV unit on the target geometry (make_meshes: roads 4, walls 3, roofs 5; landscape 1)."""
    tex, size_m = pbr[set_name]
    return mi(name, MASTER, {"Tint": (*tint, 1)}, {"UVScale": uv_unit_m / size_m, "RoughnessScale": rough},
              {"Albedo": tex["alb"], "Normal": tex["nrm"], "Roughness": tex["rough"]})

def make_materials():
    B = "/Game/Building/Materials"
    pbr = import_pbr()
    global PBR_CACHE
    PBR_CACHE = pbr
    make_master(pbr)
    mats = {
        # Playtest 2026-10-15 "find same kind of texture for the road": survey (Street View 2024) main roads are medium-grey
        # fine-aggregate asphalt, not heavily cracked; lanes older/patched. CC0 Poly Haven sets (Data/pbr/NEW_TEXTURES_20261015.md).
        "Road": pbr_mi("MI_Galli_Asphalt", pbr, "asphalt_04", 4, tint=(0.22, 0.22, 0.225)),
        "RoadMinor": pbr_mi("MI_Galli_AsphaltPatched", pbr, "asphalt_pit_lane", 4, tint=(0.80, 0.82, 0.86)),
        "Track": pbr_mi("MI_Galli_GravelRoad", pbr, "gravel_road", 4, tint=(0.80, 0.79, 0.76)),  # grey gravel (local knowledge: brown dirt looked wrong for gravel roads)
        "RiverBed": pbr_mi("MI_Galli_RiverPebbles", pbr, "ganges_river_pebbles", 4, tint=(0.62, 0.62, 0.60)),
        "Footpath": pbr_mi("MI_Galli_Pavers", pbr, "concrete_pavers", 4, tint=(0.95, 0.95, 0.95)),  # grey I-shaped pavers (survey core footways)
        "BridgeSide": pbr_mi("MI_Galli_BridgeConcrete", pbr, "concrete_floor_worn_001", 4, tint=(0.60, 0.58, 0.55)),
        "Wall_OldBrick": pbr_mi("MI_Galli_WallBrick", pbr, "red_bricks_04", 3, tint=(0.80, 0.78, 0.76)),
        "Wall_Bazaar": pbr_mi("MI_Galli_WallBazaar", pbr, "painted_plaster_wall", 3, tint=(0.33, 0.38, 0.44)),
        "Roof": pbr_mi("MI_Galli_Roof", pbr, "concrete_floor_worn_001", 5, tint=(0.40, 0.39, 0.37)),
        "Water": mi("MI_Galli_Water", f"{B}/MI_WaterPond", {"WaterColor": (0.18, 0.28, 0.24, 1)}, {"FlowSpeed": 0.6, "Turbidity": 0.7}),
    }
    mats["BridgeDeck"] = mats["Road"]
    mats["Kerb"] = pbr_mi("MI_Galli_Kerb", pbr, "brushed_concrete_2", 4, tint=(0.62, 0.62, 0.62))  # footpath kerb faces (cast concrete)
    mats["ConcretePale"] = pbr_mi("MI_Galli_ConcretePale", pbr, "concrete_floor_worn_001", 4, tint=(0.78, 0.77, 0.72))
    mats["MetalDark"] = pbr_mi("MI_Galli_MetalDark", pbr, "concrete_floor_worn_001", 4, tint=(0.04, 0.04, 0.045), rough=0.45)
    mats["MetalGrey"] = pbr_mi("MI_Galli_MetalGrey", pbr, "concrete_floor_worn_001", 4, tint=(0.30, 0.31, 0.32), rough=0.5)
    mats["IslandGrass"] = pbr_mi("MI_Galli_IslandGrass", pbr, "sparse_grass", 4, tint=(0.55, 0.75, 0.40))
    mats["Bronze"] = pbr_mi("MI_Galli_Bronze", pbr, "concrete_floor_worn_001", 4, tint=(0.30, 0.20, 0.10), rough=0.35)
    mats["PedestalOchre"] = pbr_mi("MI_Galli_PedestalOchre", pbr, "painted_plaster_wall", 2, tint=(0.78, 0.55, 0.16))
    mats["StoneDark"] = pbr_mi("MI_Galli_StoneDark", pbr, "concrete_floor_worn_001", 2, tint=(0.16, 0.15, 0.14))
    mats["StatueGrey"] = pbr_mi("MI_Galli_StatueGrey", pbr, "concrete_floor_worn_001", 2, tint=(0.36, 0.40, 0.44), rough=0.5)
    mats["Garland"] = pbr_mi("MI_Galli_Garland", pbr, "sparse_grass", 1, tint=(1.0, 0.45, 0.05))
    plain = lambda nm, c, r=0.8: pbr_mi(nm, pbr, "concrete_floor_worn_001", 4, tint=c, rough=r)
    mats["KerbYellow"] = plain("MI_Galli_KerbYellow", (0.85, 0.65, 0.05))
    mats["LampHead"] = plain("MI_Galli_LampHead", (0.9, 0.9, 0.85), 0.3)
    mats["BandRed"] = plain("MI_Galli_BandRed", (0.55, 0.05, 0.04))
    mats["BandWhite"] = plain("MI_Galli_BandWhite", (0.85, 0.85, 0.82))
    mats["BandBlue"] = plain("MI_Galli_BandBlue", (0.04, 0.08, 0.30))
    mats["AdBox"] = plain("MI_Galli_AdBox", (0.75, 0.75, 0.70), 0.4)
    mats["PoliceBlue"] = pbr_mi("MI_Galli_PoliceBlue", pbr, "painted_plaster_wall", 3, tint=(0.12, 0.30, 0.62))
    mats["SignWhite"] = plain("MI_Galli_SignWhite", (0.9, 0.9, 0.9), 0.5)
    mats["RoofTin"] = pbr_mi("MI_Galli_RoofTin", pbr, "corrugated_iron", 2, tint=(0.55, 0.56, 0.58), rough=0.5)
    mats["BenchBrown"] = plain("MI_Galli_BenchBrown", (0.25, 0.12, 0.05))
    mats["SeatTeal"] = plain("MI_Galli_SeatTeal", (0.05, 0.40, 0.40), 0.4)
    mats["ConeOrange"] = plain("MI_Galli_ConeOrange", (0.95, 0.25, 0.02), 0.5)
    mats["GateGreen"] = plain("MI_Galli_GateGreen", (0.04, 0.30, 0.10))
    mats["MapPanel"] = plain("MI_Galli_MapPanel", (0.80, 0.82, 0.70), 0.6)
    mats["SolarPanel"] = pbr_mi("MI_Galli_SolarPanel", pbr, "concrete_floor_worn_001", 4, tint=(0.03, 0.05, 0.10), rough=0.15)
    # Painted cement plaster in the pastel range seen on Butwal streets (tint multiplies the albedo).
    pastels = [(0.95, 0.79, 0.30), (0.95, 0.55, 0.61), (0.50, 0.72, 0.90), (0.56, 0.83, 0.69), (0.96, 0.66, 0.42), (0.96, 0.95, 0.92)]
    for i, c in enumerate(pastels):
        mats[f"Wall_Pastel{i}"] = pbr_mi(f"MI_Galli_WallPastel{i}", pbr, "painted_plaster_wall", 3, tint=tuple(0.9 * v for v in c))
    ground = pbr_mi("MI_Galli_Ground", pbr, "sparse_grass", 1, tint=(0.50, 0.82, 0.36), rough=1.0)  # greener (local knowledge: brown where grass expected)
    return mats, ground

FOLIAGE = {"MangoTree", "BodhiTree", "BambooSet", "MedianBush", "MedianPlant", "MedianFern"}  # Median*: CC0 Quaternius (make_medians plants)
MASK_PARENT = "/InterchangeAssets/gltf/MaterialInstances/MI_Default_Mask_DS"
ISM_SAFE_DIR = f"{ASSET_ROOT}/Street/_Masters"
_ism_safe = {}


def ism_safe(m):
    """Material usable on (H)ISM instances in -game. Interchange glTF masters (/InterchangeAssets/gltf/M_Default,
    M_ClearCoat, M_Transmission) and some /Game imports lack bUsedWithInstancedStaticMeshes; the editor sets it on demand
    but plugin content cannot be saved, so -game logs "missing usage flag InstancedStaticMeshes! Default Material will be
    used" and every glTF street vehicle renders flat grey (tours 20261013_130442 / _143435). Plugin/engine materials and
    material instances are duplicated into ISM_SAFE_DIR (flags set there); /Game ones are fixed in place; instances are
    reparented onto the safe chain. Idempotent across rebuilds. Returns the material to use."""
    if m is None:
        return None
    key = m.get_path_name()
    if key in _ism_safe:
        return _ism_safe[key]
    out = m
    in_game = key.startswith(ASSET_ROOT + "/")
    if isinstance(m, unreal.Material):
        if not in_game:
            dst = f"{ISM_SAFE_DIR}/{m.get_name()}"
            out = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(key.split(".")[0], dst)
        if not (out.get_editor_property("used_with_instanced_static_meshes") and out.get_editor_property("used_with_nanite")):
            out.set_editor_property("used_with_instanced_static_meshes", True)
            out.set_editor_property("used_with_nanite", True)
            mel.recompile_material(out)
            eal.save_loaded_asset(out)
            log(f"ism usage flag set on {out.get_path_name()}")
    elif isinstance(m, unreal.MaterialInstanceConstant):
        parent = m.get_editor_property("parent")
        safe_parent = ism_safe(parent)
        if not in_game:
            dst = f"{ISM_SAFE_DIR}/{m.get_name()}"
            out = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(key.split(".")[0], dst)
        if safe_parent is not None and out.get_editor_property("parent") != safe_parent:
            mel.set_material_instance_parent(out, safe_parent)
            mel.update_material_instance(out)
            eal.save_loaded_asset(out)
    # A duplicate with already-correct usage flags still needs its own package saved.
    if out is not m:
        eal.save_loaded_asset(out)
    _ism_safe[key] = out
    return out


def ism_safe_mesh(mesh):
    """ism_safe() on every slot material of an instanced mesh (slots re-pointed only when a copy replaces a material)."""
    if not mesh:
        return
    cur = {str(sm.material_slot_name): sm.material_interface for sm in mesh.get_editor_property("static_materials")}
    new = {k: ism_safe(v) for k, v in cur.items()}
    if any(new[k] is not cur[k] for k in cur):
        set_slots(mesh, lambda slot: new[slot] if new[slot] is not cur[slot] else None)
        eal.save_loaded_asset(mesh)


def import_street_assets():
    """Normalised CC-BY models from Data/assets_norm (Tools/blender_normalize.py) -> /Game/Butwal/Street/<name>."""
    out = {}
    idx = json.load(open(f"{DATA}/assets_norm/index.json", encoding="utf-8-sig"))
    cfg = f"{DATA}/vehicles_config.json"  # Tools/make_vehicles.py: NonCommercial vehicles only in the personal build
    personal = json.load(open(cfg, encoding="utf-8")).get("include_personal", False) if os.path.exists(cfg) else False
    # Bounded review build (Playtest 2026-10-14, GALLI_BOUNDED=1): no new traffic population, so import only the vehicle
    # meshes the current street.ginst / bikes.ginst actually use; the new vehicle pack waits for its own approved pass.
    bounded = os.environ.get("GALLI_BOUNDED") == "1"
    used = set(json.load(open(f"{DATA}/street_meshes.json"))) if bounded else None
    for name, v in idx.items():
        if bounded and v.get("vehicle") and name not in used:
            continue
        if v.get("personal_use") and not personal:
            log(f"asset {name}: personal-use only, skipped (vehicles_config include_personal false)")
            continue
        if bounded and v.get("vehicle") and ASSET_ROOT != "/Game/Butwal":
            # The existing runtime identifies parked vehicles by their original
            # Street package. Reuse these unchanged meshes in isolated reviews.
            existing = [unreal.load_asset(a) for a in eal.list_assets(f"/Game/Butwal/Street/{name}", recursive=True)]
            meshes = [m for m in existing if isinstance(m, unreal.StaticMesh)]
            if meshes:
                out[name] = meshes[0]
                log(f"asset {name}: existing parked-vehicle mesh reused")
                continue
        dest = f"{ASSET_ROOT}/Street/{name}"
        task = unreal.AssetImportTask()
        task.filename = v["glb"]
        task.destination_path = dest
        task.automated = True
        task.replace_existing = True
        task.save = True
        tools.import_asset_tasks([task])
        assets = [unreal.load_asset(a) for a in eal.list_assets(dest, recursive=True)]
        if name in FOLIAGE:
            # Re-imports keep existing materials (opaque): force the masked double-sided glTF master so leaf cards cut out.
            for m in assets:
                if isinstance(m, unreal.MaterialInstanceConstant):
                    mel.set_material_instance_parent(m, unreal.load_asset(MASK_PARENT))
                    mel.update_material_instance(m)
                    eal.save_loaded_asset(m)
        meshes = [m for m in assets if isinstance(m, unreal.StaticMesh)]
        if meshes:
            out[name] = max(meshes, key=lambda m: m.get_num_triangles(0))
            ism_safe_mesh(out[name])  # spawned as ISM (street.ginst, bikes.ginst, vegetation)
            if name not in FOLIAGE:
                # Playtest 2026-10-13: poles collided ~5x their radius. Interchange's auto simple collision wrapped the whole
                # mesh (cross-arms included); use the exact triangles for these static props instead.
                bs = out[name].get_editor_property("body_setup")
                if bs:
                    try_set(bs, "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                    eal.save_loaded_asset(out[name])
            b = out[name].get_bounding_box()
            log(f"asset {name}: {len(meshes)} mesh(es), size cm {round(b.max.x - b.min.x)} x {round(b.max.y - b.min.y)} x {round(b.max.z - b.min.z)}")
    return out


AUDIO_DIR = f"{ASSET_ROOT}/Audio"


def import_audio():
    """WAVs prepared from an earlier prototype (real Nepal field recordings CC0/CC BY, credited; engine loops our own synth)."""
    out = {}
    for fn in sorted(os.listdir(f"{DATA}/audio")):
        if not fn.endswith(".wav"):
            continue
        name = fn[:-4]
        task = unreal.AssetImportTask()
        task.filename = f"{DATA}/audio/{fn}"
        task.destination_path = AUDIO_DIR
        task.automated = True
        task.replace_existing = True
        task.save = False
        tools.import_asset_tasks([task])
        w = unreal.load_asset(f"{AUDIO_DIR}/{name}")
        if w:
            try_set(w, "looping", not name.startswith("horn"))
            eal.save_loaded_asset(w)
            out[name] = w
    return out


def place_ambience(audio, teleports):
    """2D town bed everywhere + spatial beds at junctions / bazaar / river (radius = inner, falloff = fade distance, m)."""
    def amb(name, loc_cm, vol, inner_m=None, falloff_m=None, label=None):
        w = audio.get(name)
        if not w:
            return
        a = spawn(unreal.AmbientSound, loc_cm, label=label or f"Amb_{name}")
        a.set_folder_path("Butwal/Audio")
        comp = a.get_editor_property("audio_component")
        comp.set_sound(w)
        comp.set_editor_property("volume_multiplier", vol)
        if inner_m is None:
            try_set(comp, "allow_spatialization", False)
        else:
            att = unreal.SoundAttenuationSettings()
            att.set_editor_property("attenuation_shape", unreal.AttenuationShape.SPHERE)
            att.set_editor_property("attenuation_shape_extents", unreal.Vector(inner_m * 100.0, 0, 0))
            att.set_editor_property("falloff_distance", falloff_m * 100.0)
            try_set(comp, "override_attenuation", True)
            try_set(comp, "attenuation_overrides", att)
    by = {t["id"]: t["ue_cm"] for t in teleports}
    amb("amb_morning", (0, 0, 20000), 0.25, label="Amb_TownBed_2D")
    for tid in ("traffic_chowk", "milan_chowk", "milan_chowk_sv", "mahendra_chowk", "golpark", "horizon_chowk", "shanti_chowk"):
        if tid in by:
            x, y, z = by[tid]
            amb("amb_traffic", (x, y, (z or 17000) + 300), 1.0, 40, 220, f"Amb_traffic_{tid}")
    for tid in ("bus_park",):
        if tid in by:
            x, y, z = by[tid]
            amb("amb_jam", (x, y, z + 300), 1.0, 50, 250, f"Amb_jam_{tid}")
    for tid in ("hatbazar", "amarpath"):
        if tid in by:
            x, y, z = by[tid]
            amb("amb_bazaar", (x, y, z + 300), 0.9, 35, 160, f"Amb_bazaar_{tid}")
    for tid in ("tinau_bridge_mahendra", "devinagar_tinau_bridge", "tinau_bridge_deck"):
        if tid in by:
            x, y, z = by[tid]
            amb("amb_river", (x, y, (z or 17000) - 300), 1.0, 60, 260, f"Amb_river_{tid}")
    log("ambience placed")


def place_home():
    """Optional private custom building (Data/private/home_place.json, not in the repo). Logs no coordinates; no-op when absent."""
    p = f"{DATA}/private/home_place.json"
    if not os.path.exists(p):
        return
    h = json.load(open(p))
    dest = f"{ASSET_ROOT}/Private/House"
    task = unreal.AssetImportTask()
    task.filename = h["glb"]
    task.destination_path = dest
    task.automated = True
    task.replace_existing = True
    task.save = True
    tools.import_asset_tasks([task])
    meshes = [unreal.load_asset(a) for a in eal.list_assets(dest, recursive=True)]
    meshes = [m for m in meshes if isinstance(m, unreal.StaticMesh)]
    if not meshes:
        unreal.log_error("GALLI private model: import produced no mesh")
        return
    mesh = max(meshes, key=lambda m: m.get_num_triangles(0))
    bs = mesh.get_editor_property("body_setup")
    if bs:
        try_set(bs, "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(mesh)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(h["north"] * 100.0, h["east"] * 100.0, h["ground_z"] * 100.0),
                                      unreal.Rotator(0, 0, h["ue_yaw_deg"]))
    a.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    a.static_mesh_component.set_static_mesh(mesh)
    a.set_actor_label("Ghar")
    a.set_folder_path("Butwal/Private")
    log(f"private model placed ({mesh.get_num_triangles(0)} tris)")


def place_facades(pbr):
    """Detailed Blender buildings (Tools/blender_facades.py): one mesh per tile; slot names map to materials."""
    man = f"{DATA}/facades/glb/manifest.json"
    if not os.path.exists(man):
        return
    tex_sign = {}
    cache = {}

    def hexcol(h):
        return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def slot_mat(name):
        if name in cache:
            return cache[name]
        m = None
        if name.startswith("Wall_"):
            c = hexcol(name[5:])
            m = pbr_mi(f"MI_F_{name}", pbr, "painted_plaster_wall", 3, tint=tuple(0.92 * v for v in c))  # vivid Butwal paint (local knowledge: washed out at 0.62)
        elif name.startswith("ACP_"):
            m = pbr_mi(f"MI_F_{name}", pbr, "painted_acp_panels", 3, tint=hexcol(name[4:]))
        elif name.startswith("Trim_"):
            m = pbr_mi(f"MI_F_{name}", pbr, "painted_plaster_wall", 3, tint=tuple(0.55 * v for v in hexcol(name[5:])))
        elif name.startswith("Shutter_"):
            m = pbr_mi(f"MI_F_{name}", pbr, "corrugated_iron", 1, tint=tuple(0.8 * v for v in hexcol(name[8:])), rough=0.5)
        elif name.startswith("Sign_"):
            oid = name[5:]
            png = f"{DATA}/facades/signs/{oid}.png"
            if os.path.exists(png):
                task = unreal.AssetImportTask()
                task.filename = png
                task.destination_path = f"{ASSET_ROOT}/Facades/Signs"
                task.destination_name = f"T_Sign_{oid}"
                task.automated = True
                task.replace_existing = True
                task.save = True  # Persist sign textures before saving dependent materials.
                tools.import_asset_tasks([task])
                tx = unreal.load_asset(f"{ASSET_ROOT}/Facades/Signs/T_Sign_{oid}")
                m = mi(f"MI_F_Sign_{oid}", MASTER, {"Tint": (1, 1, 1, 1)}, {"UVScale": 1.0, "RoughnessScale": 0.6},
                       {"Albedo": tx, "Normal": pbr["painted_plaster_wall"][0]["nrm"], "Roughness": pbr["painted_plaster_wall"][0]["rough"]})
        else:
            fixed = {"BrickRunning": ("running_bond_brick", 3, (1., 1., 1.), 1.0),
                     "Brick": ("red_bricks_04", 3, (1.15, 1.05, 1.0), 1.0), "Glass": ("concrete_floor_worn_001", 4, (0.05, 0.07, 0.09), 0.08),
                     "Frame": ("concrete_floor_worn_001", 4, (0.85, 0.85, 0.82), 0.6), "Slab": ("concrete_floor_worn_001", 4, (0.6, 0.58, 0.55), 1.0),
                     "Rail": ("concrete_floor_worn_001", 4, (0.04, 0.04, 0.045), 0.45), "Roof": ("concrete_floor_worn_001", 5, (0.4, 0.39, 0.37), 1.0),
                     "Tank": ("concrete_floor_worn_001", 4, (0.02, 0.02, 0.025), 0.35), "SignBoard": ("concrete_floor_worn_001", 4, (0.08, 0.08, 0.09), 0.5)}
            if name in fixed:
                s, uv, tint, r = fixed[name]
                m = pbr_mi(f"MI_F_{name}", pbr, s, uv, tint=tint, rough=r)
        cache[name] = m
        return m

    n = 0
    for tile in json.load(open(man)):
        name = os.path.basename(tile["glb"])[:-4]
        dest = f"{ASSET_ROOT}/Facades/{name}"
        task = unreal.AssetImportTask()
        task.filename = tile["glb"]
        task.destination_path = dest
        task.automated = True
        task.replace_existing = True
        task.save = True
        tools.import_asset_tasks([task])
        meshes = [unreal.load_asset(a) for a in eal.list_assets(dest, recursive=True)]
        meshes = [x for x in meshes if isinstance(x, unreal.StaticMesh)]
        if not meshes:
            unreal.log_error(f"GALLI facade import failed {name}")
            continue
        mesh = meshes[0]
        ns = mesh.get_editor_property("nanite_settings")
        if ns.enabled:  # thin window/rail boxes get crushed by Nanite simplification; keep exact geometry
            ns.enabled = False
            mesh.set_editor_property("nanite_settings", ns)
        set_slots(mesh, slot_mat)
        bs = mesh.get_editor_property("body_setup")
        if bs:
            try_set(bs, "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        eal.save_loaded_asset(mesh)
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(tile["pivot_north"] * 100.0, tile["pivot_east"] * 100.0, tile["pivot_z"] * 100.0), unreal.Rotator(0, 0, 0))
        a.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_label(name)
        a.set_folder_path("Butwal/Facades")
        # Thin balcony slabs/parapets in a 250 m tile get far too coarse a mesh distance field: black DF-shadow/AO blobs
        # around balconies (tour 20261013_053406). Facades rely on shadow maps + Lumen screen traces instead.
        try_set(a.static_mesh_component, "affect_distance_field_lighting", False)
        n += len(tile["buildings"])
    log(f"facades: {n} detailed buildings")


def place_parts(pbr):
    """the kit's Galli_Parts_v003 (approved split): imported once, instanced per part with a cull distance."""
    idx_path = f"{DATA}/parts/index.json"
    if not os.path.exists(idx_path):
        return
    role = {  # role slot -> (pbr set, uv metres, tint, roughness)
        "Frame": ("concrete_floor_worn_001", 2, (0.80, 0.80, 0.77), 0.6), "Glass": ("concrete_floor_worn_001", 4, (0.04, 0.06, 0.08), 0.08),
        "Bars": ("concrete_floor_worn_001", 2, (0.05, 0.12, 0.10), 0.45), "Trim": ("painted_plaster_wall", 2, (0.75, 0.74, 0.70), 0.8),
        "ShutterSlat": ("corrugated_iron", 1, (0.55, 0.57, 0.58), 0.5), "ShutterHood": ("concrete_floor_worn_001", 2, (0.35, 0.36, 0.37), 0.5),
        "Metal": ("concrete_floor_worn_001", 2, (0.12, 0.13, 0.14), 0.4), "Concrete": ("concrete_floor_worn_001", 3, (0.70, 0.69, 0.66), 0.9),
        "Plaster": ("painted_plaster_wall", 3, (0.78, 0.76, 0.70), 0.9), "Wood": ("concrete_floor_worn_001", 2, (0.30, 0.18, 0.09), 0.7),
        "Plastic": ("concrete_floor_worn_001", 2, (0.03, 0.03, 0.035), 0.5),
        # kit Rooftop_Assets_v001 roles (tints from its manifest)
        "Rebar": ("concrete_floor_worn_001", 1, (0.29, 0.14, 0.075), 0.6),
        "Plastic_Blue": ("concrete_floor_worn_001", 2, (0.025, 0.19, 0.48), 0.45),
        "Plastic_White": ("concrete_floor_worn_001", 2, (0.85, 0.87, 0.84), 0.45),
        "Cord": ("concrete_floor_worn_001", 1, (0.025, 0.03, 0.035), 0.7),
        "FrameDark": ("concrete_floor_worn_001", 2, (0.07, 0.07, 0.075), 0.5),
        "CeramicTile": ("ceramic_tiled_band", 1, (1., 1., 1.), 1.0),
        "PaintedACP": ("painted_acp_panels", 1, (0.62, 0.64, 0.66), 1.0),
    }
    dark_frame = {"solar", "roof_canopy", "dish", "clothes_line"}  # their "Frame" slot is dark metal, not window trim
    mats = {}
    total = 0
    for name, it in json.load(open(idx_path)).items():
        if not it["count"]:
            continue
        dest = f"{ASSET_ROOT}/Parts/{name}"
        task = unreal.AssetImportTask()
        task.filename = it["glb"]
        task.destination_path = dest
        task.automated = True
        task.replace_existing = True
        task.save = True
        tools.import_asset_tasks([task])
        meshes = [unreal.load_asset(a) for a in eal.list_assets(dest, recursive=True)]
        meshes = [x for x in meshes if isinstance(x, unreal.StaticMesh)]
        if not meshes:
            unreal.log_error(f"GALLI part import failed {name}")
            continue
        mesh = meshes[0]

        def role_mat(r, _name=name):
            if r == "Frame" and _name in dark_frame:
                r = "FrameDark"
            if r in role and r not in mats:
                s_, uv, tint, rough = role[r]
                mats[r] = pbr_mi(f"MI_Part_{r}", pbr, s_, uv, tint=tint, rough=rough)
            return mats.get(r)
        set_slots(mesh, role_mat)
        if it.get("lod1"):  # the kit's LOD1 for the 25-80 m band (provisional thresholds)
            try:
                sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                k = sme.import_lod(mesh, 1, it["lod1"])
                log(f"part {name}: LOD1 import -> {k}, lods {sme.get_lod_count(mesh)}")
            except Exception as e:
                unreal.log_warning(f"GALLI LOD1 import skipped for {name}: {e}")
        eal.save_loaded_asset(mesh)
        b = mesh.get_bounding_box()
        n = unreal.GalliEditorLibrary.spawn_instances_from_file(it["ginst"], [mesh], f"Butwal/Parts/{name}", it["cull_cm"],
                                                                False)  # decorative: walls carry the collision
        total += n
        log(f"part {name}: {n} instances, mesh size cm ({b.max.x - b.min.x:.0f},{b.max.y - b.min.y:.0f},{b.max.z - b.min.z:.0f})")
    log(f"parts total: {total}")
    # Thin parts (rails, grills, beams) get coarse mesh distance fields that cast large black DF-shadow/AO smudges on the
    # walls behind them (tour 20261013_050506). Keep them out of distance-field lighting; Lumen screen traces still see them.
    n_off = 0
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()).startswith("Butwal/Parts"):
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                try_set(c, "affect_distance_field_lighting", False)
                n_off += 1
    log(f"parts: distance-field lighting off on {n_off} components")


def place_clutter(pbr, street):
    """Street clutter pass (Tools/make_clutter.py -> Data/clutter): overhead-wire tiles (own cull distance), shop sign /
    awning / goods tiles (slot names below) and parked two-wheelers instanced from the street assets."""
    idx_path = f"{DATA}/clutter/index.json"
    if not os.path.exists(idx_path):
        return
    idx = json.load(open(idx_path))
    plain = lambda nm, c, r=0.8: pbr_mi(nm, pbr, "concrete_floor_worn_001", 4, tint=c, rough=r)
    tin = lambda nm, c: pbr_mi(nm, pbr, "corrugated_iron", 1, tint=c, rough=0.5)
    mats = {"Cable": plain("MI_Galli_Cable", (0.012, 0.012, 0.013), 0.85),  # near-black rough insulation
            "SignFrame": plain("MI_Galli_SignFrame", (0.10, 0.10, 0.11), 0.5),
            "AwningTin": tin("MI_Galli_AwningTin", (0.55, 0.56, 0.58)), "AwningBlue": tin("MI_Galli_AwningBlue", (0.10, 0.25, 0.55)),
            "AwningGreen": tin("MI_Galli_AwningGreen", (0.12, 0.40, 0.20)), "AwningRed": tin("MI_Galli_AwningRed", (0.55, 0.10, 0.08)),
            "CrateRed": plain("MI_Galli_CrateRed", (0.60, 0.08, 0.06), 0.6), "CrateBlue": plain("MI_Galli_CrateBlue", (0.08, 0.22, 0.55), 0.6),
            "CrateYellow": plain("MI_Galli_CrateYellow", (0.85, 0.65, 0.08), 0.6), "CrateGreen": plain("MI_Galli_CrateGreen", (0.10, 0.42, 0.18), 0.6),
            "Sack": pbr_mi("MI_Galli_Sack", pbr, "painted_plaster_wall", 1, tint=(0.75, 0.66, 0.48), rough=1.0)}
    task = unreal.AssetImportTask()  # 4096^2 atlas of 64 generic boards (Tools/render_shop_signs.py)
    task.filename = idx["sign_atlas"]
    task.destination_path = f"{ASSET_ROOT}/Clutter"
    task.destination_name = "T_SignAtlas"
    task.automated = True
    task.replace_existing = True
    tools.import_asset_tasks([task])
    tx = unreal.load_asset(f"{ASSET_ROOT}/Clutter/T_SignAtlas")
    if tx:
        eal.save_loaded_asset(tx)
        mats["SignAtlas"] = mi("MI_Galli_SignAtlas", MASTER, {"Tint": (1, 1, 1, 1)}, {"UVScale": 1.0, "RoughnessScale": 0.6},
                               {"Albedo": tx, "Normal": pbr["painted_plaster_wall"][0]["nrm"], "Roughness": pbr["painted_plaster_wall"][0]["rough"]})
    slot_mats = {unreal.Name(k): v for k, v in mats.items()}
    n = {"wires": 0, "props": 0}
    for kind, tiles in (("wires", idx["wire_tiles"]), ("props", idx["prop_tiles"])):
        for t in tiles:
            path = f"{ASSET_ROOT}/Clutter/Tiles/{t['name']}"
            park(path)
            mesh, pivot = unreal.GalliEditorLibrary.create_static_mesh_from_g_mesh(t["path"], path, slot_mats, mats["SignFrame"], kind == "props")
            if not mesh:
                unreal.log_error(f"GALLI clutter tile {t['name']} failed")
                continue
            a = actors.spawn_actor_from_class(unreal.StaticMeshActor, pivot, unreal.Rotator(0, 0, 0))
            c = a.static_mesh_component
            c.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
            c.set_static_mesh(mesh)
            a.set_actor_label(t["name"])
            a.set_folder_path(f"Butwal/Clutter/{kind.title()}")
            try_set(c, "ld_max_draw_distance", t["cull_cm"])  # distance from the tile's bounds centre (tile_m in index.json)
            try_set(c, "affect_distance_field_lighting", False)  # thin geometry: coarse DF casts black smudges (see place_parts)
            if kind == "wires":
                try:
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                except Exception as e:
                    unreal.log_warning(f"GALLI skip wire collision off: {e}")
            n[kind] += 1
    b = idx["bikes"]
    nb = unreal.GalliEditorLibrary.spawn_instances_from_file(b["ginst"], [street.get(k) for k in b["meshes"]], "Butwal/Clutter/Bikes", b["cull_cm"])
    log(f"clutter: {n['wires']} wire tiles, {n['props']} sign/awning/goods tiles, {nb} parked two-wheelers")


def set_slots(mesh, pick):
    """Assign all slot materials in one property write (per-slot set_material rebuilt distance fields once per slot)."""
    sms = list(mesh.get_editor_property("static_materials"))
    changed = False
    for sm in sms:
        mm = pick(str(sm.material_slot_name))
        if mm:
            sm.set_editor_property("material_interface", mm)
            changed = True
    if changed:
        mesh.set_editor_property("static_materials", sms)


def try_set(obj, prop, value):
    """Cosmetic settings must not stop the build if a property name differs between engine versions."""
    try:
        obj.set_editor_property(prop, value)
    except Exception as e:
        unreal.log_warning(f"GALLI skip {prop}: {e}")


def spawn(cls, loc, rot=(0, 0, 0), label=None):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(*rot))
    if label:
        a.set_actor_label(label)
    return a


def place_markings(pbr):
    """Road markings layer (Tools/make_markings.py -> Data/markings): painted lines, arrows, zebras, kerb paint as thin
    tiles just above the road ribbons; no collision, no shadows, own cull distance."""
    idx_path = f"{DATA}/markings/index.json"
    if not os.path.exists(idx_path):
        return
    idx = json.load(open(idx_path))
    paint = lambda nm, c, r: pbr_mi(nm, pbr, "concrete_floor_worn_001", 4, tint=c, rough=r)
    mats = {"MarkWhite": paint("MI_Galli_PaintWhite", (0.80, 0.80, 0.77), 0.55),
            "MarkYellow": paint("MI_Galli_PaintYellow", (0.85, 0.62, 0.06), 0.55),
            "MarkBlack": paint("MI_Galli_PaintBlack", (0.03, 0.03, 0.03), 0.6),
            "SignBlue": paint("MI_Galli_SignBlue", (0.03, 0.12, 0.45), 0.45),
            "SignWhite": paint("MI_Galli_SignBoardWhite", (0.85, 0.85, 0.82), 0.45),
            "SignRed": paint("MI_Galli_SignRed", (0.55, 0.04, 0.03), 0.45),
            "Pole": paint("MI_Galli_SignPole", (0.30, 0.31, 0.32), 0.5),
            # road wear (make_markings.road_wear): tan dusty margins, darker asphalt repair patches
            "RoadDust": pbr_mi("MI_Galli_RoadDust", pbr, "dry_ground_01", 4, tint=(0.62, 0.55, 0.44), rough=1.0),
            "RoadPatch": pbr_mi("MI_Galli_RoadPatch", pbr, "asphalt_04", 4, tint=(0.13, 0.13, 0.135), rough=0.9)}
    board = f"{DATA}/markings/sign_lakshmi_path.png"  # S03 board: survey-verified label artwork composited here
    if os.path.exists(board):
        task = unreal.AssetImportTask()
        task.filename = board
        task.destination_path = f"{ASSET_ROOT}/Markings"
        task.destination_name = "T_SignLakshmiPath"
        task.automated = True
        task.replace_existing = True
        tools.import_asset_tasks([task])
        tx = unreal.load_asset(f"{ASSET_ROOT}/Markings/T_SignLakshmiPath")
        if tx:
            eal.save_loaded_asset(tx)
            mats["SignLakshmi"] = mi("MI_Galli_SignLakshmiPath", MASTER, {"Tint": (1, 1, 1, 1)}, {"UVScale": 1.0, "RoughnessScale": 0.5},
                                     {"Albedo": tx, "Normal": pbr["painted_plaster_wall"][0]["nrm"], "Roughness": pbr["painted_plaster_wall"][0]["rough"]})
    slot_mats = {unreal.Name(k): v for k, v in mats.items()}
    n = 0
    for t in idx["tiles"]:
        path = f"{ASSET_ROOT}/Markings/{t['name']}"
        park(path)
        mesh, pivot = unreal.GalliEditorLibrary.create_static_mesh_from_g_mesh(t["path"], path, slot_mats, mats["MarkWhite"], False)
        if not mesh:
            unreal.log_error(f"GALLI markings tile {t['name']} failed")
            continue
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, pivot, unreal.Rotator(0, 0, 0))
        c = a.static_mesh_component
        c.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        c.set_static_mesh(mesh)
        a.set_actor_label(t["name"])
        a.set_folder_path("Butwal/Markings")
        try_set(c, "ld_max_draw_distance", t["cull_cm"])
        try_set(c, "cast_shadow", False)
        try_set(c, "affect_distance_field_lighting", False)
        try:
            c.set_collision_profile_name("NoCollision")  # Persist the intended cosmetic-layer profile.
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        except Exception as e:
            unreal.log_warning(f"GALLI skip markings collision off: {e}")
        n += 1
    log(f"markings: {n} tiles {idx.get('counts')}")


def validate_mainabagar_join_inputs():
    # Removable local connector; never silently reuse stale geographic/model inputs.
    import hashlib
    source = os.path.join(DATA, "mainabagar_join.json")
    if not os.path.exists(source):
        return None
    info = json.load(open(source))
    roads_hash = hashlib.sha256(open(os.path.join(DATA, "road_centrelines.json"), "rb").read()).hexdigest()
    tile_hash = hashlib.sha256(open(os.path.join(DATA, "gmesh/T_098_100.gmesh"), "rb").read()).hexdigest()
    if roads_hash != info["roads_sha256"] or tile_hash != info.get("seated_tile_sha256"):
        raise RuntimeError("Mainabagar connector input changed: regenerate and review local join before rebuilding")
    return info


def place_mainabagar_join(slot_mats, fallback):
    info = validate_mainabagar_join_inputs()
    if info is None:
        return
    path = f"{ASSET_ROOT}/Junctions/{info['name']}"
    mesh = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if mesh is None:
        mesh, pivot = unreal.GalliEditorLibrary.create_static_mesh_from_g_mesh(info["path"], path, slot_mats, fallback, True)
    else:
        import struct
        with open(info["path"], "rb") as stream:
            stream.seek(20)
            pivot = unreal.Vector(*struct.unpack("<ddd", stream.read(24)))
    if not mesh:
        raise RuntimeError("Mainabagar join mesh missing")
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, pivot, unreal.Rotator(0, 0, 0))
    actor.static_mesh_component.set_static_mesh(mesh)
    actor.set_actor_label("Dot_MainabagarJoin")
    actor.set_folder_path("Butwal/JunctionCorrections")


def main():
    validate_mainabagar_join_inputs()  # Fail before creating any level or asset.
    # Renaming an existing generated asset leaves a redirector at its old path.
    # A fresh world namespace avoids replacing user assets or deleting redirectors.
    if not LEVEL.startswith(ASSET_ROOT + "/"):
        raise RuntimeError("GALLI_LEVEL must be inside its GALLI_ASSET_ROOT")
    if eal.does_directory_exist(ASSET_ROOT) and eal.list_assets(ASSET_ROOT, recursive=True):
        raise RuntimeError("World output already exists: select a fresh GALLI_ASSET_ROOT/GALLI_LEVEL or use a targeted update")
    t0 = time.time()
    meta = json.load(open(f"{DATA}/butwal_height.meta.json"))
    index = json.load(open(f"{DATA}/gmesh_index.json"))
    teleports = json.load(open(f"{DATA}/teleports.json", encoding="utf-8"))

    # Tools/run_build.ps1 moves any previous L_Butwal.umap to .trash before the editor starts.
    if not lvl.new_level(LEVEL, False):
        raise RuntimeError("new_level failed")
    log("level created")

    mats, ground = make_materials()
    log("materials ready")

    loc = meta["location_cm"]
    sc = meta["scale"]
    land = unreal.GalliEditorLibrary.create_landscape_from_raw(
        meta["raw"], meta["size_x_north"], meta["size_y_east"], meta["sections_per_component"], meta["quads_per_section"],
        unreal.Vector(*loc), unreal.Vector(*sc), ground)
    if not land:
        raise RuntimeError("landscape failed")
    log(f"landscape done ({time.time() - t0:.0f}s)")

    # Sky and light: engine defaults (UE 5.8 basic outdoor setup).
    sun = spawn(unreal.DirectionalLight, (0, 0, 100000), (0, -35, 120), "Sun")
    try_set(sun.light_component, "atmosphere_sun_light", True)
    try_set(sun.light_component, "mobility", unreal.ComponentMobility.MOVABLE)
    # Butwal pre-monsoon summer (playtest): warm, dusty Terai haze; the Chure hills fade into it. Values are art-directed.
    try_set(sun.light_component, "intensity", 9.0)
    try_set(sun.light_component, "light_color", unreal.Color(255, 244, 226, 255))
    atmo = spawn(unreal.SkyAtmosphere, (0, 0, 0), label="SkyAtmosphere")
    try_set(atmo.get_component_by_class(unreal.SkyAtmosphereComponent), "mie_scattering_scale", 0.012)  # dust haze
    try_set(atmo.get_component_by_class(unreal.SkyAtmosphereComponent), "mie_anisotropy", 0.85)
    sky = spawn(unreal.SkyLight, (0, 0, 30000), label="SkyLight")
    try_set(sky.light_component, "real_time_capture", True)
    try_set(sky.light_component, "mobility", unreal.ComponentMobility.MOVABLE)
    spawn(unreal.VolumetricCloud, (0, 0, 0), label="Clouds")
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, 16000), label="HeightFog")
    try_set(fog.component, "fog_density", 0.018)
    try_set(fog.component, "fog_height_falloff", 0.12)
    try_set(fog.component, "fog_inscattering_luminance", unreal.LinearColor(0.62, 0.55, 0.45, 1.0))  # warm dust
    try_set(fog.component, "start_distance", 150.0 * 100.0)  # keep the street itself crisp; haze builds with distance
    try_set(fog.component, "enable_volumetric_fog", True)
    pp = spawn(unreal.PostProcessVolume, (0, 0, 0), label="GlobalPostProcess")
    try_set(pp, "unbound", True)
    try:
        ps = pp.get_editor_property("settings")
        grade = {"auto_exposure_bias": -0.4,  # default exposure washed walls and asphalt out
                 "white_temp": 6100.0,  # slightly warm
                 "color_saturation": unreal.Vector4(1.08, 1.06, 1.0, 1.0),
                 "color_contrast": unreal.Vector4(1.06, 1.06, 1.06, 1.0),
                 "color_gain_highlights": unreal.Vector4(1.03, 1.0, 0.95, 1.0),
                 "color_gamma_shadows": unreal.Vector4(1.0, 0.98, 0.95, 1.0),
                 "vignette_intensity": 0.3, "bloom_intensity": 0.45}
        for k, v in grade.items():
            try:
                ps.set_editor_property(f"override_{k}", True)
                ps.set_editor_property(k, v)
            except Exception as e:
                unreal.log_warning(f"GALLI skip grade {k}: {e}")
        pp.set_editor_property("settings", ps)
    except Exception as e:
        unreal.log_warning(f"GALLI skip post-process: {e}")
    log("sky ready")

    slot_mats = {unreal.Name(k): v for k, v in mats.items()}
    fallback = mats["Footpath"]
    for i, t in enumerate(index):
        path = f"{TILE_DIR}/{t['name']}"
        park(path)
        mesh, pivot = unreal.GalliEditorLibrary.create_static_mesh_from_g_mesh(t["path"], path, slot_mats, fallback, True)
        if not mesh:
            unreal.log_error(f"GALLI tile {t['name']} failed")
            continue
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, pivot, unreal.Rotator(0, 0, 0))
        if not a:
            unreal.log_error(f"GALLI could not spawn actor for {t['name']}")
            continue
        a.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_label(t["name"])
        a.set_folder_path("Butwal/Tiles")
        if i % 20 == 0:
            log(f"tiles {i + 1}/{len(index)} ({time.time() - t0:.0f}s)")

    place_mainabagar_join(slot_mats, fallback)
    street = import_street_assets()
    if os.environ.get("GALLI_BOUNDED") == "1":
        log("bounded review: existing drivable catalog retained")
    else:
        try:  # drivable vehicle kits -> /Game/Butwal/Vehicles + vehicles_drivable.json
            import sys
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else gp("Tools"))
            import ue_import_vehicles
            ue_import_vehicles.run()
        except Exception as e:
            unreal.log_error(f"GALLI drivable vehicle import failed: {e}")
    audio = import_audio()
    task = unreal.AssetImportTask()  # minimap for AGalliHUD (Tools/make_minimap.py)
    task.filename = f"{DATA}/minimap.png"
    task.destination_path = f"{ASSET_ROOT}/UI"
    task.destination_name = "T_Minimap"
    task.automated = True
    task.replace_existing = True
    tools.import_asset_tasks([task])
    mm_tex = unreal.load_asset(f"{ASSET_ROOT}/UI/T_Minimap")
    if mm_tex:
        try_set(mm_tex, "lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        try_set(mm_tex, "mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        try_set(mm_tex, "never_stream", True)
        eal.save_loaded_asset(mm_tex)
    hp = unreal.load_asset("/Game/HighPoly_Tree_Model/Meshes/SM_HP_Tree")  # "HighPoly Tree Model" by Next Spring, CC BY 4.0, AI use: Yes
    if hp:
        if ASSET_ROOT != "/Game/Butwal":
            # Review imports must not mutate shared meshes/materials used by r7.
            hp = eal.duplicate_asset(hp.get_path_name().split(".")[0], f"{ASSET_ROOT}/Shared/SM_HighPolyTree")
        ns = hp.get_editor_property("nanite_settings")
        if not ns.enabled:
            ns.enabled = True
            hp.set_editor_property("nanite_settings", ns)
            eal.save_loaded_asset(hp)
        ism_safe_mesh(hp)  # vegetation ISM
        b = hp.get_bounding_box()
        log(f"HighPoly tree: {hp.get_num_triangles(0)} tris, size cm {round(b.max.x - b.min.x)} x {round(b.max.y - b.min.y)} x {round(b.max.z - b.min.z)}")
    veg_path = f"{DATA}/vegetation.ginst"
    if os.path.exists(veg_path):
        trees = [unreal.load_asset("/PCGBiomeSample/Meshes/PCG_Tree_01"), unreal.load_asset("/PCGBiomeSample/Meshes/PCG_Tree_02"),
                 hp or street.get("MangoTree"), hp or street.get("BodhiTree")]  # broken Sketchfab trees replaced
        n = unreal.GalliEditorLibrary.spawn_instances_from_file(veg_path, trees, "Butwal/Vegetation", 0.0)
        log(f"vegetation: {n} trees ({time.time() - t0:.0f}s)")

    tank_path = f"{DATA}/props_tanks.ginst"
    if os.path.exists(tank_path):
        task = unreal.AssetImportTask()
        task.filename = f"{DATA}/props/tank_500/tank_500.glb"  # Maggadog, CC BY 4.0 (see CREDITS.md)
        task.destination_path = f"{ASSET_ROOT}/Props/Tank500"
        task.automated = True
        task.replace_existing = True
        task.save = True
        tools.import_asset_tasks([task])
        meshes = [unreal.load_asset(a) for a in eal.list_assets(f"{ASSET_ROOT}/Props/Tank500", recursive=True)]
        meshes = [m for m in meshes if isinstance(m, unreal.StaticMesh)]
        if meshes:
            ism_safe_mesh(meshes[0])
            n = unreal.GalliEditorLibrary.spawn_instances_from_file(tank_path, [meshes[0]], "Butwal/Props", 60000.0, False)
            b = meshes[0].get_bounding_box()
            log(f"rooftop tanks: {n} ({meshes[0].get_name()}, size {b.max - b.min}) ({time.time() - t0:.0f}s)")
        else:
            unreal.log_error("GALLI tank import produced no static mesh")

    street_path = f"{DATA}/street.ginst"
    if os.path.exists(street_path):
        order = json.load(open(f"{DATA}/street_meshes.json"))
        n = unreal.GalliEditorLibrary.spawn_instances_from_file(street_path, [street.get(k) for k in order], "Butwal/Street", 40000.0)
        log(f"street props: {n} ({time.time() - t0:.0f}s)")

    mp_path = f"{DATA}/median_plants.json"  # shrubs on the road medians (Tools/make_medians.py, CC0 Quaternius meshes)
    if os.path.exists(mp_path):
        mp = json.load(open(mp_path))
        plants = [street.get(k) for k in mp["meshes"]]
        if mp["count"] and all(plants):
            n = unreal.GalliEditorLibrary.spawn_instances_from_file(f"{DATA}/median_plants.ginst", plants, "Butwal/MedianPlants",
                                                                    mp["cull_cm"], False)  # decorative: the median fences collide
            log(f"median plants: {n} ({time.time() - t0:.0f}s)")
        elif mp["count"]:
            unreal.log_error(f"GALLI median plant meshes missing: {[k for k in mp['meshes'] if not street.get(k)]}")

    place_ambience(audio, teleports)
    place_home()
    place_facades(PBR_CACHE)
    place_parts(PBR_CACHE)
    place_clutter(PBR_CACHE, street)
    place_markings(PBR_CACHE)

    tc = teleports[0]["ue_cm"]
    spawn(unreal.PlayerStart, (tc[0] - 800, tc[1], tc[2] + 300), (0, 0, 0), "Start_TrafficChowk")
    car_cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar")
    if car_cls:
        spawn(car_cls, (tc[0] - 800, tc[1] + 400, tc[2] + 120), (0, 0, 0), "Car_TrafficChowk")  # beside the start, off the teleport point

    ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
    ws.set_editor_property("default_game_mode", unreal.load_class(None, "/Script/GalliPoC.GalliGameMode"))
    lvl.save_current_level()
    log(f"DONE in {time.time() - t0:.0f}s")


main()
