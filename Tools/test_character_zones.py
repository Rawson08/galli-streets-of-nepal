"""Checks for Tools/character_zones.py (survey CHARACTER zones) and the zone-styled facade specs; reads only.

Assignment checks run in memory (latest READY batch, buildings from make_facade_specs.collect_buildings): every zone
loads (street-list ways all resolved) and gets buildings; overlaps resolve to the highest priority; nearest-type
fallback is disabled (centroid outside every polygon and not on a listed street -> use_fallback); OLDWEST-PROVISIONAL
gets the A3_OLDWEST profile (not the A3 permanent market-block recipe); exception / institution flags suppress props.
Spec checks (when the facade specs in GALLI_FACADES_OUT or Data/facades carry zone keys): survey / correction rows
override zone styling; OLDWEST specs use the muted palette, ~40 % brick, few glass fronts; exception buildings use the
residential palette and are never zone-upgraded to shops; institutions have no shutters unless surveyed as shops.
Run: python -I Tools/test_character_zones.py
"""
import json
import os
import sys

import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_zones as cz  # noqa: E402
import make_facade_specs as mfs  # noqa: E402


def main():
    fails = []

    def check(ok, msg):
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            fails.append(msg)

    batch = cz.find_batch()
    if batch is None:
        print("SKIP: no READY CHARACTER-* batch (generation keeps the use-based fallback)")
        return
    zones = cz.load_zones(batch)
    check(len(zones) >= 11, f"zones loaded: {len(zones)} ({os.path.basename(batch)})")
    missing = {z["zone_id"]: z["missing_ways"] for z in zones if z.get("missing_ways")}
    check(not missing, f"street-list ways without geometry: {missing}")
    print("building geometry ...", flush=True)
    items, precise = mfs.collect_buildings(20000.0)
    rows, summary = cz.assign(items, batch, precise)
    print("per zone:", json.dumps(summary["zones"]))
    print("per type:", json.dumps(summary["types"]), "flags:", json.dumps(summary["flags"]), "use_fallback:", summary["use_fallback"])
    check(all(summary["zones"].get(z["zone_id"], 0) > 0 for z in zones), "every zone has buildings")
    for z in zones:
        want = cz.profile_key(z["zone_id"], z["type_id"])
        got = {rows[b["osm_id"]]["char_type"] for b in items if rows[b["osm_id"]]["zone_id"] == z["zone_id"]}
        check(got <= {want}, f"{z['zone_id']}: profile {sorted(got)} == {want}")

    polys = [z for z in zones if z["kind"] == "polygon"]
    streets = {z["zone_id"] for z in zones if z["kind"] == "roads"}
    pri = {z["zone_id"]: z["priority"] for z in zones}
    bad_pri = bad_fb = 0
    for b in items:
        c = b["poly"].centroid
        r = rows[b["osm_id"]]
        inside = [z for z in polys if z["geom"].contains(c)]
        if inside and (r["zone_id"] is None or pri[r["zone_id"]] < max(z["priority"] for z in inside)):
            bad_pri += 1
        if not inside and r["zone_id"] is not None and r["zone_id"] not in streets:
            bad_fb += 1  # would be a nearest-zone fallback
        if r["zone_id"] is None and r["basis"] != "use_fallback":
            bad_fb += 1
    check(bad_pri == 0, f"overlaps resolved to the highest priority (violations {bad_pri})")
    check(bad_fb == 0 and summary["use_fallback"] > 0, f"nearest-type fallback disabled ({summary['use_fallback']} use_fallback, violations {bad_fb})")

    old = cz.PROFILES["A3_OLDWEST"]
    check(old["glazed"] <= 0.1 and old["brick"] >= 0.3 and not set(old["palette_com"]) & set(cz.A3_PAL)
          and old["shutters"] != cz.PROFILES["A3"]["shutters"], "A3_OLDWEST profile is not the A3 permanent market-block recipe")
    for key in ("in_exception", "institution"):
        # Since the character gate (2026-10-16) unreviewed flags are held instead of being given a profile.
        try:
            cz.profile_of({"char_type": "A3", "zone_flags": [key]})
            held = False
        except cz.PendingResolutionError:
            held = True
        check(held, f"{key}: flag without reviewed provenance is held by the gate")

    spec_dir = os.environ.get("GALLI_FACADES_OUT") or os.path.join(cz.DATA_OUT, "facades")
    specs = {}
    for it in json.load(open(os.path.join(spec_dir, "index.json"))):
        s = json.load(open(it["spec"], encoding="utf-8"))
        specs[s["osm_id"]] = s
    if not any("char_type" in s for s in specs.values()):
        print(f"SKIP spec checks: specs in {spec_dir} carry no zone keys (built without a batch)")
    else:
        survey, manual = mfs.load_overrides()
        bad = []
        for oid, s in specs.items():
            mc, sv = manual.get(oid) or {}, survey.get(oid) or {}
            if mc.get("colour") and s["colour"] != mc["colour"]:
                bad.append((oid, "colour"))
            if "commercial" in mc and bool(s["shutters"]) != (bool(mc["commercial"]) and not mc.get("canopy")):
                bad.append((oid, "commercial"))
            if sv.get("facade_material") and s["material"] != sv["facade_material"]:
                bad.append((oid, "material"))
            if (mc or sv) and s.get("commercial_basis") == "zone_estimate":
                bad.append((oid, "zone shop upgrade on a precise row"))
        check(not bad, f"survey/correction rows override zone styling ({sum(1 for o in specs if o in precise)} precise rows; {bad[:5]})")
        ow = [s for s in specs.values() if s.get("char_type") == "A3_OLDWEST" and s["osm_id"] not in precise and not s.get("zone_flags")]
        brick = sum(s["material"] == "brick" for s in ow) / max(len(ow), 1)
        check(ow and not any(s["colour"] in cz.A3_PAL for s in ow) and 0.3 <= brick <= 0.5 and all(s["glazed_share"] == 0.05 for s in ow),
              f"OLDWEST specs: {len(ow)} buildings, brick {brick:.0%}, no A3 market palette, glazed share 0.05")
        a3 = [s for s in specs.values() if s.get("char_type") == "A3" and s["osm_id"] not in precise and not s.get("zone_flags")]
        check(a3 and all(s["colour"] in cz.A3_PAL for s in a3), f"A3 market specs use the cream/pink/yellow palette ({len(a3)})")
        ex = [s for s in specs.values() if "in_exception" in (s.get("zone_flags") or []) and s["osm_id"] not in precise]
        check(all(s["colour"] in mfs.PAL_RESIDENTIAL and s.get("commercial_basis") != "zone_estimate" for s in ex),
              f"exception buildings: residential palette, no zone shop upgrade ({len(ex)})")
        inst = [s for s in specs.values() if "institution" in (s.get("zone_flags") or []) and s["osm_id"] not in precise]
        check(all(not s["shutters"] and s["material"] == "plaster" for s in inst), f"institution buildings: plain, no shutters ({len(inst)})")
        fb = [s for s in specs.values() if s.get("zone_basis") == "use_fallback"]
        check(all(s["char_type"] is None for s in fb), f"unzoned buildings labelled use_fallback ({len(fb)})")
        up = sum(s.get("commercial_basis") == "zone_estimate" for s in specs.values())
        print(f"zone shop upgrades (illustrative): {up}; shops total {sum(bool(s['shutters']) for s in specs.values())}")
    print("FAILED" if fails else "ALL PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
