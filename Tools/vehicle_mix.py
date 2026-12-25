"""Parked-vehicle mix shared by make_street.py (cars, autos, trucks, buses) and make_clutter.py (two-wheelers).

Mesh names are Data/assets_norm assets (Tools/make_vehicles.py, Tools/make_paint_variants.py). Shares are illustrative
(project brief 2026-10-13, Butwal street look, not surveyed): small hatchbacks dominate (WagonR / Alto-class / Swift /
Maruti 800), some SUVs (Scorpio, Bolero, Innova, Land Cruiser, Seltos, Creta), autos near markets and the bus park,
trucks and buses mostly on the highway (trunk) roads, two-wheelers everywhere with the RX100 well represented, and the
muscle / sports extras (Cuda, both MX-5s, the survey's roadster, the Perkoz bike) only a handful each city-wide.
Personal-use (NonCommercial) models take part only when Data/vehicles_config.json "include_personal" is true
(default true: personal build; set false for any public build and re-run make_street.py + make_clutter.py).
All new vehicle meshes face +X (not make_street.LONG_Y).
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os

DATA = gp("Data")
_CFG = os.path.join(DATA, "vehicles_config.json")
INCLUDE_PERSONAL = json.load(open(_CFG, encoding="utf-8")).get("include_personal", False) if os.path.exists(_CFG) else False
_CAT = os.path.join(DATA, "vehicles_catalog.json")
CATALOG = json.load(open(_CAT, encoding="utf-8"))["vehicles"] if os.path.exists(_CAT) else {}
PERSONAL = {n for n, r in CATALOG.items() if r.get("personal_use")} | {"Cuda", "MX5_2019", "Perkoz", "Creta", "i10"}

# category -> [(mesh, weight)]
POOLS = {
    "small": [("WagonR", 20), ("Swift", 18), ("Maruti800", 18), ("BSI_Hatchback_01", 4), ("BSI_Hatchback_02", 6),
              ("BSI_Hatchback_03", 6), ("BSI_Hatchback_04", 6), ("i10", 6)],
    "sedan": [("BSI_Luxury_01", 1), ("BSI_Luxury_02", 1), ("BSI_Luxury_03", 1), ("BSI_Luxury_04", 1)],
    "suv": [("Scorpio", 22), ("Innova", 16), ("LandCruiser", 8), ("Seltos", 10), ("Creta", 10), ("BSI_SUV_01", 6),
            ("BSI_SUV_02", 6), ("BSI_SUV_03", 6), ("BSI_SUV_04", 6)],
    "van": [("BSI_EV_01", 1), ("BSI_EV_02", 1)],
    "auto": [("TukTuk", 50), ("BSI_Rickshaw_01", 25), ("BSI_Rickshaw_02", 25)],
    "goods3w": [("BSI_Rickshaw_03", 1), ("BSI_Rickshaw_04", 1)],
    "truck": [("Tata2515", 40), ("BSI_Truck_01", 20), ("BSI_Truck_02", 20), ("BSI_Truck_03", 20)],
    "bus": [("VikingBus", 40), ("BSI_Bus_01", 20), ("BSI_Bus_02", 20), ("BSI_Bus_03", 20)],
    "emergency": [("BSI_Emergency_01", 50), ("BSI_Emergency_02", 40), ("BSI_Emergency_03", 10)],
}
# half-width (m) used to keep a parked vehicle inside the carriageway edge, half-length for the no-go end checks
HALF_W = {"small": 0.85, "sedan": 0.95, "suv": 1.0, "van": 0.95, "auto": 0.7, "goods3w": 0.7, "truck": 1.25,
          "bus": 1.3, "emergency": 1.1}
HALF_L = {"small": 1.9, "sedan": 2.4, "suv": 2.3, "van": 2.1, "auto": 1.6, "goods3w": 1.6, "truck": 4.3, "bus": 5.1,
          "emergency": 2.5}
# rare extras: exact count city-wide, swapped in for small cars / sedans after placement
RARE_CARS = {"Cuda": 4, "MX5_2016": 4, "MX5_2019": 4, "Roadster": 4}
RARE_BIKES = {"Perkoz": 4}
# two-wheeler pool for make_clutter.py (Pulsar135 / TVS_Apache go through make_paint_variants.pick_bike)
TWO_WHEELERS = [("Pulsar135", 0.15), ("TVS_Apache", 0.13), ("RX100", 0.16), ("Pulsar150", 0.11), ("FZ16", 0.09),
                ("Vino", 0.08), ("BSI_Motorbike_01", 0.05), ("BSI_Motorbike_02", 0.05), ("BSI_Motorbike_03", 0.04),
                ("BSI_Motorbike_04", 0.04), ("Bicycle", 0.10)]
# auto-rickshaw hot spots (landmark ids, Data/landmarks.json): x3 auto weight within AUTO_SPOT_M
AUTO_SPOTS = ["bus_park", "traffic_chowk", "hatbazar", "milan_chowk", "amarpath"]
AUTO_SPOT_M = 350.0


def allowed(name):
    return INCLUDE_PERSONAL or name not in PERSONAL


def pick(cat, rng):
    items = [(n, w) for n, w in POOLS[cat] if allowed(n)]
    tot = float(sum(w for _, w in items))
    return items[int(rng.choice(len(items), p=[w / tot for _, w in items]))][0]


def rare_cars():
    return {n: k for n, k in RARE_CARS.items() if allowed(n)}


def rare_bikes():
    return {n: k for n, k in RARE_BIKES.items() if allowed(n)}
