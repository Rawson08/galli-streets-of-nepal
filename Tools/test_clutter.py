"""Self-check of the street clutter pass outputs (Tools/make_clutter.py -> Data/clutter/); run with the scoped Butwal
python.exe -I after make_clutter. Reads only; prints counts and exits non-zero on a failed check.
Checks: counts present and plausible; wire tiles hold only the Cable slot; no wire vertex lower than 4.5 m over any
road surface; no sign/awning/goods vertex inside a carriageway; every parked two-wheeler is off the carriageway
(or kerbside: within 1.4 m of its edge and >= 2.6 m from a centreline) and outside the no-go zones (medians,
underpass cut, junction centres/islands, bus-park yard, the private 30 m zone); sign atlas present.
Run: python -I Tools/test_clutter.py
"""
import json
import os
import struct
import sys

import numpy as np
import shapely
from shapely.geometry import Point

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_clutter as mc  # noqa: E402

CLEAR_M = 4.5


def read_gmesh(path):
    """-> (slot names, world e/n/z vertex array (m), per-triangle slot index, triangles)."""
    b = open(path, "rb").read()
    assert b[:4] == b"GMSH", path
    ver, nv, nt, ns = struct.unpack_from("<IIII", b, 4)
    px, py, pz = struct.unpack_from("<ddd", b, 20)  # UE cm: X = north, Y = east
    off = 44
    slots = []
    for _ in range(ns):
        (L,) = struct.unpack_from("<H", b, off)
        slots.append(b[off + 2:off + 2 + L].decode("utf-8"))
        off += 2 + L
    v = np.frombuffer(b, dtype=[("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("c", "u1", 4)], count=nv, offset=off)
    off += v.nbytes
    tri = np.frombuffer(b, "<u4", nt * 3, off).reshape(-1, 3)
    mat = np.frombuffer(b, "<u2", nt, off + tri.nbytes)
    p = v["p"].astype(np.float64)
    enz = np.stack([(p[:, 1] + py) / 100.0, (p[:, 0] + px) / 100.0, (p[:, 2] + pz) / 100.0], 1)
    return slots, enz, mat, tri


def main():
    idx = json.load(open(os.path.join(mc.CL, "index.json")))
    c = idx["counts"]
    fails = []

    def check(ok, msg):
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            fails.append(msg)

    check(c.get("spans", 0) > 1000 and c.get("cables_main", 0) > 3 * c.get("spans", 0) * 0.9, f"spans {c.get('spans')}, main cables {c.get('cables_main')}")
    check(c.get("bundle_spans", 0) > 0 and c.get("service_drops", 0) > 0, f"bundle spans {c.get('bundle_spans')}, service drops {c.get('service_drops')}")
    check(c.get("signs", 0) > 1000 and c.get("bikes", 0) > 1000, f"signs {c.get('signs')}, bikes {c.get('bikes')}")
    check(os.path.exists(idx["sign_atlas"]), "sign atlas present")
    check(c.get("wire_tris", 0) < 4_000_000, f"wire triangles {c.get('wire_tris'):,} < 4M")

    print("loading roads / zones ...", flush=True)
    try:
        cl = mc.Clutter()
    except mc.character_zones.PendingResolutionError as e:
        print(f"SKIP geometry checks: held by the character gate ({str(e)[:110]}...). See docs/GETTING_CONTENT.md")
        sys.exit(1 if fails else 0)
    roads = cl.roads
    low, n_over = 99.0, 0
    for t in idx["wire_tiles"]:
        slots, v, _, _ = read_gmesh(t["path"])
        if slots != ["Cable"]:
            check(False, f"{t['name']} slots {slots}")
        inside = shapely.contains_xy(roads.carr, v[:, 0], v[:, 1])
        for e, n, z in v[inside]:
            s = roads.surface_z(e, n)
            if s is not None:
                n_over += 1
                low = min(low, z - s)
    check(low >= CLEAR_M - 0.02, f"lowest wire vertex over a road: {low:.2f} m ({n_over:,} vertices over roads)")

    bad = 0
    for t in idx["prop_tiles"]:
        slots, v, _, _ = read_gmesh(t["path"])
        bad += int(np.count_nonzero(shapely.contains_xy(roads.carr, v[:, 0], v[:, 1])))
    check(bad == 0, f"sign/awning/goods vertices inside a carriageway: {bad}")

    a = np.fromfile(idx["bikes"]["ginst"], "<f4", offset=12).reshape(-1, 6)
    e, n = a[:, 1] / 100.0, a[:, 0] / 100.0
    in_carr = shapely.contains_xy(roads.carr, e, n)
    zone = shapely.contains_xy(cl.no_go, e, n)
    kerb_bad = 0
    for x, y in zip(e[in_carr], n[in_carr]):
        if roads.centre_dist(x, y) < 2.6 or roads.carr_edge.distance(Point(x, y)) > 1.4:
            kerb_bad += 1
    check(int(zone.sum()) == 0, f"bikes in no-go zones: {int(zone.sum())}")
    check(kerb_bad == 0, f"bikes on a carriageway away from the kerb: {kerb_bad} (kerbside {int(in_carr.sum())} of {len(a)})")
    order = idx["bikes"]["meshes"]
    used = {order[int(k)] for k in np.unique(a[:, 5])}
    bike_names = {"Bicycle"} | {n for v in mc.BIKE_VARIANTS.values() for n in v}  # stock + paint variants
    import vehicle_mix as vm  # vehicle pack two-wheelers (Tools/make_vehicles.py) + rare bikes
    bike_names |= {n for n, _ in vm.TWO_WHEELERS} | set(vm.RARE_BIKES)
    import make_market  # open-air market (Data/markets.json): parked two- and three-wheelers by the stalls
    bike_names |= {n for n, _ in make_market.VEHICLES}
    check(used <= bike_names, f"bike meshes {sorted(used)}")

    # survey CHARACTER zones (character_zones.py): flagged buildings get no generated shop props; exceptions no bikes either.
    placed = idx.get("placed_by_building")
    zoned = [s for s in cl.specs if "char_type" in s]
    if zoned and placed is not None:
        props, bikes = set(placed.get("props", [])), set(placed.get("bikes", []))
        exc = {s["osm_id"] for s in zoned if "in_exception" in (s.get("zone_flags") or [])}
        inst = {s["osm_id"] for s in zoned if "institution" in (s.get("zone_flags") or [])}
        check(not (props & (exc | inst)), f"signs/awnings/goods on exception/institution buildings: {len(props & (exc | inst))} "
              f"({len(exc)} exception, {len(inst)} institution buildings)")
        check(not (bikes & exc), f"bikes at surface-exception buildings: {len(bikes & exc)}")
        per = {}
        for s in zoned:
            k = s.get("char_type") or "use_fallback"
            d = per.setdefault(k, [0, 0, 0])
            d[0] += 1
            d[1] += s["osm_id"] in props
            d[2] += s["osm_id"] in bikes
        print("zone type: buildings / with shop props / with bikes:", json.dumps(per))
    elif placed is None:
        print("SKIP zone checks: index.json has no placed_by_building (older make_clutter output)")
    else:
        print("SKIP zone checks: specs carry no character zones (no READY CHARACTER batch)")
    print("FAILED" if fails else "ALL PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
