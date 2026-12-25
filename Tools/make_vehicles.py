"""Vehicle pack -> parked street meshes (Data/assets_norm) + drivable kits (Data/vehicles/<Name>) + data files.

For every entry of VEHICLES (append-only: make_street.MESHES appends these names in this order):
1. Tools/blender_normalize.py: optional pack split (--only-under), junk removal (--drop: riders, backdrop cube, shadow
   boxes), yaw fix (--align-pca / --front -> nose +X), real-world length (target_m; 0 = model already in metres),
   bottom-centre pivot, glTF texCoord -1 fix, and a parked LOD (<= PARKED_TRIS triangles, Blender collapse decimate)
   -> Data/assets_norm/<Name>.glb + an entry in Data/assets_norm/index.json (personal_use flag for NonCommercial models).
2. Drivable ones: a full-detail normalised copy and Tools/blender_vehicle_rig.py -> Data/vehicles/<Name>/body.glb +
   wheel_<FL|FR|RL|RR|F|R>.glb (wheels pivoted on their axles).
3. Data/vehicles_catalog.json (size / triangles / category / licence of every vehicle, read by make_street.py and
   make_clutter.py) and Data/vehicles_drivable.json (read by AGalliVehicle / AGalliPlayerController at runtime; mesh
   paths are filled in by Tools/ue_import_vehicles.py after the UE import).
Sizes are checked against published dimensions (REAL, length x width x height in metres; width allows mirrors).
Never deletes: replaced outputs go to .trash/vehicles_<stamp>. Refuses to run while UnrealEditor runs.
Run: python -I Tools/make_vehicles.py [Name ...]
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
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

BLENDER = BLENDER
TOOLS = os.path.dirname(os.path.abspath(__file__))
DATA = gp("Data")
NORM = os.path.join(DATA, "assets_norm")
VEH = os.path.join(DATA, "vehicles")
SF = os.path.join(DATA, "sketchfab")
SFP = os.path.join(DATA, "sketchfab_personal")
DOT_ROADSTER = (gp("Art/dot/Roadster_SoftTop_2019_v005_Game_Exports_local_20261013T231109688700Z") +
                r"\Roadster_SoftTop_2019_v005_Game_Exports\exports")
PARKED_TRIS = 25000  # (two-wheelers: 12000, there are thousands of them)
DRIVE_BODY_TRIS = 150000
PACK = "a0c72a6277bf4301bb3e5db4ccb194b6"  # Bus Simulator India - Traffic Cars (31 vehicles in one scene)
RIDER = r"^traffic_motorbike_0\d_traffic_motorbike_01_component|^Leg"  # riders sitting on the pack's motorbikes


def sk(uid, personal=False):
    return os.path.join(SFP if personal else SF, uid, "model.glb")


def V(name, src, uid, front, target, cat, real=None, licence="CC BY 4.0", personal=False, drop=None, only=None,
      align=False, parked_tris=PARKED_TRIS, drive=None, display=None, extra=()):
    return dict(name=name, src=src, uid=uid, front=front, target=target, cat=cat, real=real, licence=licence,
                personal=personal, drop=drop, only=only, align=align, parked_tris=parked_tris, drive=drive,
                display=display or name, extra=list(extra))


def car(mass, torque, rpm, drive="fwd", src=None):
    return {"type": "car", "mass_kg": mass, "torque_nm": torque, "max_rpm": rpm, "drive": drive, "rig_src": src}


def bike(mass, torque, rpm, src=None):
    return {"type": "bike", "mass_kg": mass, "torque_nm": torque, "max_rpm": rpm, "drive": "rwd", "rig_src": src}


# Front = source axis the nose points along (checked on 3/4 renders, 2026-10-13). Torque is game-tuned (Chaos default
# gearbox), roughly 1.4x the real engine. Order is append-only (street mesh indices).
VEHICLES = [
    V("WagonR", sk("71112627f42342099ff95b59e7532663"), "71112627f42342099ff95b59e7532663", "+Y", 3.599, "small",
      (3.599, 1.495, 1.700), display="Suzuki WagonR", drive=car(890, 130, 6000)),
    V("Swift", sk("0c95b53e58f348b4b6f13735707c611e"), "0c95b53e58f348b4b6f13735707c611e", "-X", 3.850, "small",
      (3.850, 1.695, 1.530), display="Suzuki Swift", drive=car(1000, 160, 6500)),
    V("Scorpio", sk("027c4f62a76e402c8540e3e7670b583e"), "027c4f62a76e402c8540e3e7670b583e", "-X", 4.456, "suv",
      (4.456, 1.820, 1.995), display="Mahindra Scorpio", drive=car(1800, 380, 4500, "awd")),
    V("Maruti800", sk("9defdb3fe2d04bb18d4fbe1a940ca8f7"), "9defdb3fe2d04bb18d4fbe1a940ca8f7", "-Y", 3.335, "small",
      (3.335, 1.440, 1.405), drop="^material_0$", display="Maruti 800", drive=car(650, 90, 6000),
      # the source has one template wheel (node WheelMesh, front-left): add the other three (wheelbase 2.175 m)
      extra=["--copy-node", "WheelMesh=-1.36,0,0,m;0,2.587,0;-1.36,2.587,0,m"]),
    V("Vino", sk("2205f4e69bc64df3aab03c71ab9d7492"), "2205f4e69bc64df3aab03c71ab9d7492", "-Y", 1.660, "scooter",
      (1.660, 0.645, 1.005), display="Yamaha Vino scooter", drive=bike(170, 45, 7500), parked_tris=12000),
    V("FZ16", sk("c522b1bae9c2425db12d435ecb5e8783"), "c522b1bae9c2425db12d435ecb5e8783", "+X", 1.975, "bike",
      (1.975, 0.770, 1.045), drop="^Cube_0$|^Root$", display="Yamaha FZ16", drive=bike(210, 70, 8500),
      parked_tris=12000),
    V("Pulsar150", sk("06fac75c72ed4780a19034447c81e72c"), "06fac75c72ed4780a19034447c81e72c", "-X", 2.035, "bike",
      (2.035, 0.750, 1.115), display="Bajaj Pulsar 150", drive=bike(215, 70, 8500)),
    V("TukTuk", sk("5775d012693741008acff9dad410e92d"), "5775d012693741008acff9dad410e92d", "+Y", 2.635, "auto",
      (2.635, 1.300, 1.700), display="Bajaj RE auto-rickshaw"),
    V("Tata2515", sk("be4e08a68a0441f8a41619c3abd73a3a"), "be4e08a68a0441f8a41619c3abd73a3a", "-X", 8.600, "truck",
      (8.6, 2.5, 3.3), align=True, display="TATA 2515 truck"),
    V("VikingBus", sk("4daaa992332f43419f85783a120cea44"), "4daaa992332f43419f85783a120cea44", "-Y", 10.200, "bus",
      (10.2, 2.6, 3.3), display="Ashok Leyland Viking bus"),
    V("LandCruiser", sk("8c6e399714754b31b2bc5208c926204a"), "8c6e399714754b31b2bc5208c926204a", "-Y", 4.890, "suv",
      (4.890, 1.940, 1.890), display="Toyota Land Cruiser 100", drive=car(2400, 560, 4800, "awd")),
    V("Innova", sk("3069bcbb3ee843a0bd2aa148c7a43130"), "3069bcbb3ee843a0bd2aa148c7a43130", "+Y", 4.585, "suv",
      (4.585, 1.770, 1.750), display="Toyota Innova", drive=car(1600, 260, 5000, "rwd")),
    V("Seltos", sk("9b883d7199f64214999e82146ae28dd4"), "9b883d7199f64214999e82146ae28dd4", "-X", 4.365, "suv",
      (4.365, 1.800, 1.645), display="Kia Seltos", drive=car(1350, 240, 6300),
      extra=["--axis-scale", "1,0.87,0.89"]),  # source is ~20 % too wide / 13 % too tall for its length
    V("RX100", sk("7615fba3db6e4e1ebd0d11eac80a0050"), "7615fba3db6e4e1ebd0d11eac80a0050", "-Y", 1.950, "bike",
      (1.950, 0.755, 1.035), display="Yamaha RX100", drive=bike(180, 60, 8500), parked_tris=12000),
    V("MX5_2016", sk("922ff6fec90340ed8cf5aabe38dd1ad2"), "922ff6fec90340ed8cf5aabe38dd1ad2", "+Y", 3.915, "rare",
      (3.915, 1.735, 1.235), display="Mazda MX-5 (2016)", drive=car(1060, 230, 7000, "rwd")),
    # Personal use only (NonCommercial licences): Data/sketchfab_personal, stripped from public builds
    V("Cuda", sk("6ec34e5a16214b37811611b2ebb1601c", True), "6ec34e5a16214b37811611b2ebb1601c", "-Y", 4.760, "rare",
      (4.760, 1.890, 1.300), "CC BY-NC-SA 4.0", True, display="Plymouth Hemi Cuda 1971", drive=car(1700, 650, 6000, "rwd")),
    V("MX5_2019", sk("a6b5e948430241008f3bee23c2f63624", True), "a6b5e948430241008f3bee23c2f63624", "-Y", 3.915, "rare",
      (3.915, 1.735, 1.235), "CC BY-NC-SA 4.0", True, display="Mazda MX-5 (2019)", drive=car(1060, 230, 7000, "rwd")),
    V("Perkoz", sk("e380f26730f54cf0b0aedd6033647150", True), "e380f26730f54cf0b0aedd6033647150", "+X", 2.040, "rare_bike",
      (2.04, 0.80, 1.10), "CC BY-NC-SA 4.0", True, parked_tris=30000, display="WSK M21W2 Perkoz",
      drive=bike(190, 45, 5500)),
    V("Creta", sk("fa88bbdbe0df406b8eab167b9591d2f2", True), "fa88bbdbe0df406b8eab167b9591d2f2", "-Y", 4.300, "suv",
      (4.300, 1.790, 1.635), "CC BY-NC 4.0", True, display="Hyundai Creta", drive=car(1300, 240, 6300)),
    V("i10", sk("0ff4ce7467b540cbadcb3e17ac78db8a", True), "0ff4ce7467b540cbadcb3e17ac78db8a", "-Y", 3.585, "small",
      (3.585, 1.595, 1.550), "CC BY-NC 4.0", True, display="Hyundai i10 (scan)", extra=["--trim-floor", "0.04"]),
    # the kit's original roof-down roadster (own work): metres, front +X; LOD2 parked, LOD1 drivable
    V("Roadster", os.path.join(DOT_ROADSTER, "Roadster_SoftTop_2019_LOD2.glb"), "dot:Roadster_SoftTop_2019_v005", "+X",
      0, "rare", (3.915, 1.735, 1.236), "own (dot)", display="Roadster (Dot)",
      drive=car(1060, 230, 7000, "rwd", src=os.path.join(DOT_ROADSTER, "Roadster_SoftTop_2019_LOD1.glb"))),
]
# Bus Simulator India - Traffic Cars: 31 low-poly (~0.9-4.5k tris) vehicles laid out in one scene, metres, nose -Y.
_PACK_CATS = {"Hatchback": "small", "Luxury": "sedan", "SUV": "suv", "Bus": "bus", "Truck": "truck", "Rickshaw": "auto",
              "Motorbike": "bike", "Emergency": "emergency", "EV": "van"}
for _kind, _n in [("Hatchback", 4), ("Luxury", 4), ("SUV", 4), ("Bus", 3), ("Truck", 3), ("Rickshaw", 4),
                  ("Motorbike", 3), ("Emergency", 3), ("EV", 2)]:
    for _i in range(1, _n + 1):
        VEHICLES.append(V(f"BSI_{_kind}_{_i:02d}", sk(PACK), PACK, "-Y", 0, _PACK_CATS[_kind], only=f"IN_{_kind}_{_i:02d}",
                          drop=RIDER if _kind == "Motorbike" else None, display=f"Traffic {_kind.lower()} {_i}"))
VEHICLES[[v["name"] for v in VEHICLES].index("BSI_Motorbike_02")]["cat"] = "scooter"  # a step-through scooter
for _n in ("BSI_Rickshaw_03", "BSI_Rickshaw_04"):
    VEHICLES[[v["name"] for v in VEHICLES].index(_n)]["cat"] = "goods3w"  # three-wheel goods carriers
VEHICLES.append(V("BSI_Motorbike_04", sk(PACK), PACK, "-Y", 0, "bike", only="HDR_motorbike_01", display="Traffic motorbike 4"))
NAMES = [v["name"] for v in VEHICLES]

# Plausible size ranges per category (length, width, height in m; width may include mirrors).
CAT_RANGE = {"small": ((3.0, 4.1), (1.35, 2.1), (1.3, 1.9)), "sedan": ((3.9, 5.2), (1.6, 2.2), (1.25, 1.6)),
             "suv": ((3.9, 5.2), (1.6, 2.3), (1.5, 2.1)), "van": ((3.5, 5.3), (1.5, 2.2), (1.6, 2.4)),
             "auto": ((2.4, 3.2), (1.2, 1.6), (1.5, 2.3)), "truck": ((5.0, 11.0), (2.0, 2.9), (2.5, 4.2)),
             "bus": ((7.0, 12.5), (2.2, 2.9), (2.8, 3.9)), "emergency": ((3.5, 8.0), (1.5, 2.6), (1.6, 3.2)),
             "bike": ((1.6, 2.3), (0.55, 1.0), (0.9, 1.45)), "scooter": ((1.5, 2.0), (0.55, 0.9), (0.9, 1.4)),
             "goods3w": ((2.6, 3.4), (1.2, 1.6), (1.6, 2.4)), "rare": ((3.6, 5.0), (1.6, 2.2), (1.0, 1.45)), "rare_bike": ((1.8, 2.3), (0.6, 1.0), (0.9, 1.4))}


def blender(script, args):
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(TOOLS, script), "--", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, r.stderr


def tagged(out, tag):
    for ln in out.splitlines():
        if ln.startswith(tag + " "):
            return json.loads(ln[len(tag) + 1:])
    return None


def norm_args(v, src, dst, decimate):
    a = [src, dst, "length", str(v["target"])]
    if v["only"]:
        a += ["--only-under", v["only"]]
    if v["drop"]:
        a += ["--drop", v["drop"]]
    if v["align"]:
        a += ["--align-pca"]
    a += ["--front", v["front"]]
    if v.get("yaw"):
        a += ["--yaw", f"{v['yaw']:.3f}"]
    if decimate:
        a += ["--decimate", str(decimate)]
    return a + v["extra"]


def size_check(v, m):
    L, W, H = m
    msg = []
    if v["real"]:
        rl, rw, rh = v["real"]
        if abs(W - rw) / rw > 0.25:
            msg.append(f"width {W:.2f} vs real {rw:.2f}")
        if abs(H - rh) / rh > 0.15:
            msg.append(f"height {H:.2f} vs real {rh:.2f}")
    (l0, l1), (w0, w1), (h0, h1) = CAT_RANGE[v["cat"]]
    if not (l0 <= L <= l1 and w0 <= W <= w1 and h0 <= H <= h1):
        msg.append(f"outside {v['cat']} range")
    return "; ".join(msg) or "ok"


def build(v, park):
    """-> catalogue record (and drivable rig result)."""
    name = v["name"]
    dst = os.path.join(NORM, name + ".glb")
    if os.path.exists(dst):
        shutil.move(dst, os.path.join(park, f"{name}_{time.time_ns()}.glb"))
    rc, out, err = blender("blender_normalize.py", norm_args(v, v["src"], dst, v["parked_tris"]))
    n = tagged(out, "GALLI_NORM")
    if rc or not n or not os.path.exists(dst):
        raise RuntimeError(f"{name}: normalise failed\n{out[-1500:]}\n{err[-1500:]}")
    rec = {"name": name, "display": v["display"], "category": v["cat"], "uid": v["uid"], "licence": v["licence"],
           "personal_use": v["personal"], "size_m": n["after_m"], "source_size": n["before_m"], "scale": n["scale"],
           "tris_parked": n["tris"], "size_check": size_check(v, n["after_m"]), "drivable": False,
           "yaw_fix_deg": v.get("yaw", 0.0)}
    d = v["drive"]
    if d:
        kit = os.path.join(VEH, name)
        if os.path.isdir(kit):
            shutil.move(kit, os.path.join(park, f"kit_{name}_{time.time_ns()}"))
        os.makedirs(kit)
        full = os.path.join(kit, "norm.glb")
        rc, out, err = blender("blender_normalize.py", norm_args(v, d["rig_src"] or v["src"], full, 0))
        nf = tagged(out, "GALLI_NORM")
        if rc or not nf:
            raise RuntimeError(f"{name}: full normalise failed\n{out[-1500:]}\n{err[-1500:]}")
        rc, out, err = blender("blender_vehicle_rig.py", [full, kit, d["type"], str(DRIVE_BODY_TRIS)])
        rig = tagged(out, "GALLI_RIG")
        if rig and abs(rig["yaw_err_deg"]) > 0.4 and not v.get("yaw"):
            # source model sits at a small yaw: turn it square and redo both meshes (parked one too)
            return build(dict(v, yaw=-rig["yaw_err_deg"]), park)
        if rig:
            rec["drivable"] = True
            rec["rig"] = rig
            rec["tris_drivable"] = rig["body"]["tris"] + sum(w["tris"] for w in rig["wheels"].values())
        else:
            rec["rig_error"] = (tagged(out, "GALLI_RIG_FAIL") or {"rc": rc, "tail": (out + err)[-600:]})
    return rec


def drivable_entry(v, rec, old):
    """vehicles_drivable.json record. Positions in UE cm, model frame (origin bottom-centre, X front, Y right, Z up):
    Blender (x, y-left, z) -> UE (x, -y, z)."""
    d = v["drive"]
    rig = rec["rig"]

    def ue(p):
        return [round(p[0] * 100, 1), round(-p[1] * 100, 1), round(p[2] * 100, 1)]
    vis = []
    phys = []
    if d["type"] == "bike":
        for i, nm in enumerate(["F", "R"]):
            w = rig["wheels"][nm]
            c = ue(w["c_m"])
            # two hidden stabiliser wheels per real wheel (Chaos needs a stable 4-contact layout)
            for side in (-1, 1):
                phys.append({"pos_cm": [c[0], 30.0 * side, c[2]], "radius_cm": round(w["r_m"] * 100, 1),
                             "width_cm": 8.0, "front": nm == "F"})
            vis.append({"name": nm, "pos_cm": c, "radius_cm": round(w["r_m"] * 100, 1), "phys": 2 * i, "steer": nm == "F"})
    else:
        for i, nm in enumerate(["FL", "FR", "RL", "RR"]):
            w = rig["wheels"][nm]
            c = ue(w["c_m"])
            phys.append({"pos_cm": c, "radius_cm": round(w["r_m"] * 100, 1), "width_cm": round(w["w_m"] * 100, 1),
                         "front": nm[0] == "F"})
            vis.append({"name": nm, "pos_cm": c, "radius_cm": round(w["r_m"] * 100, 1), "phys": i, "steer": nm[0] == "F"})
    lo, hi = rig["body"]["lo_m"], rig["body"]["hi_m"]
    keep = old.get(v["name"], {})
    for w in vis:
        w["mesh"] = keep.get("visual_mesh", {}).get(w["name"], "")
    return {"name": v["name"], "display": v["display"], "type": d["type"], "personal_use": v["personal"],
            "licence": v["licence"], "body_mesh": keep.get("body_mesh", ""), "kit_dir": os.path.join(VEH, v["name"]),
            "ue_folder": f"/Game/Butwal/Vehicles/{v['name']}",
            "body_box_cm": {"min": [round(lo[0] * 100, 1), round(-hi[1] * 100, 1), round(lo[2] * 100, 1)],
                            "max": [round(hi[0] * 100, 1), round(-lo[1] * 100, 1), round(hi[2] * 100, 1)]},
            "mass_kg": d["mass_kg"], "torque_nm": d["torque_nm"], "max_rpm": d["max_rpm"], "drive": d["drive"],
            "physics_wheels": phys, "visual_wheels": vis, "parked_meshes": [v["name"]]}


def main():
    if "unrealeditor" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower():
        sys.exit("BLOCKED: UnrealEditor is running (it may read Data/assets_norm)")
    only = set(sys.argv[1:])
    todo = [v for v in VEHICLES if not only or v["name"] in only]
    park = os.path.join(gp(".trash"), "vehicles_" + time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(park, exist_ok=True)
    os.makedirs(VEH, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {v["name"]: ex.submit(build, v, park) for v in todo}
    recs, errors = {}, {}
    for nm, f in futs.items():
        try:
            recs[nm] = f.result()
        except Exception as e:  # report and keep the others
            errors[nm] = str(e)[:3000]
    # assets_norm index (append / update)
    ipath = os.path.join(NORM, "index.json")
    idx = json.load(open(ipath, encoding="utf-8-sig"))
    shutil.copy2(ipath, os.path.join(park, "index.json"))
    for v in todo:
        r = recs.get(v["name"])
        if not r:
            continue
        idx[v["name"]] = {"target_m": v["target"] or r["size_m"][0], "key": "length", "glb": os.path.join(NORM, v["name"] + ".glb"),
                          "uid": v["uid"], "vehicle": v["cat"], "licence": v["licence"], "personal_use": v["personal"],
                          "size_m": r["size_m"], "tris": r["tris_parked"]}
        if v["name"] == "Roadster":
            idx[v["name"]]["texture_filter"] = "nearest"  # kit palette textures: Nearest + NoMipmaps
    json.dump(idx, open(ipath, "w", encoding="utf-8"), indent=4)
    # catalogue
    cpath = os.path.join(DATA, "vehicles_catalog.json")
    cat = json.load(open(cpath, encoding="utf-8")) if os.path.exists(cpath) else {"vehicles": {}}
    if os.path.exists(cpath):
        shutil.copy2(cpath, os.path.join(park, "vehicles_catalog.json"))
    cat["_source"] = "Tools/make_vehicles.py (order = VEHICLES, append-only)"
    cat["order"] = NAMES
    for nm, r in recs.items():
        cat["vehicles"][nm] = r
    json.dump(cat, open(cpath, "w", encoding="utf-8"), indent=1)
    # drivable list
    dpath = os.path.join(DATA, "vehicles_drivable.json")
    old = {}
    if os.path.exists(dpath):
        shutil.copy2(dpath, os.path.join(park, "vehicles_drivable.json"))
        old = {e["name"]: e for e in json.load(open(dpath, encoding="utf-8"))["vehicles"]}
        for e in old.values():
            e["visual_mesh"] = {w["name"]: w.get("mesh", "") for w in e.get("visual_wheels", [])}
    out = []
    for v in VEHICLES:
        r = cat["vehicles"].get(v["name"])
        if v["drive"] and r and r.get("drivable"):
            out.append(drivable_entry(v, r, old))
    json.dump({"_doc": "Drivable vehicles for AGalliVehicle (Source/GalliPoC). Written by Tools/make_vehicles.py; body_mesh / "
                       "visual_wheels[].mesh filled in by Tools/ue_import_vehicles.py. Positions: UE cm in the model frame "
                       "(origin = bottom centre, X front, Y right, Z up). physics_wheels = Chaos wheels (bikes: 4 hidden "
                       "stabiliser wheels), visual_wheels = rendered wheels spun/steered from physics wheel 'phys'. "
                       "personal_use = NonCommercial source, hidden when Data/vehicles_config.json include_personal is false.",
               "vehicles": out}, open(dpath, "w", encoding="utf-8"), indent=1)
    cfg = os.path.join(DATA, "vehicles_config.json")
    if not os.path.exists(cfg):
        json.dump({"_doc": "include_personal: place / offer the personal-use (NonCommercial: Cuda, MX5_2019, Perkoz, Creta, "
                           "i10) vehicles. false = default and every public build; set true only for your own private build, then "
                           "re-run make_street.py + make_clutter.py and rebuild.", "include_personal": False},
                  open(cfg, "w", encoding="utf-8"), indent=1)
    for nm in [v["name"] for v in todo]:
        r = recs.get(nm)
        if not r:
            print(f"{nm:18s} ERROR {errors.get(nm, '')[:400]}")
            continue
        L, W, H = r["size_m"]
        dv = f"drivable tris {r['tris_drivable']}" if r.get("drivable") else ("rig FAILED " + json.dumps(r["rig_error"])[:200] if "rig_error" in r else "")
        print(f"{nm:18s} {L:6.2f} x {W:5.2f} x {H:5.2f} m  parked tris {r['tris_parked']:7d}  scale {r['scale']:.4g}  "
              f"[{r['size_check']}] {dv}")
    print(f"parked previous outputs in {park}; {len(errors)} error(s)")


if __name__ == "__main__":
    main()
