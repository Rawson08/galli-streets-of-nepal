"""Summarise the cached Overpass dump (dl/overpass/butwal_all.json) for the Butwal dossier.

Writes out/osm_summary.json and out/poi_raw.json; prints a compact digest.
"""
import json, math, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")
os.makedirs(OUTD, exist_ok=True)
D = json.load(open(os.path.join(HERE, "dl", "overpass", "butwal_all.json"), encoding="utf-8"))["elements"]
LAT0 = 27.70
KX = 111320 * math.cos(math.radians(LAT0))
KY = 110950


def length(geom):
    s = 0.0
    for a, b in zip(geom, geom[1:]):
        s += math.hypot((b["lon"] - a["lon"]) * KX, (b["lat"] - a["lat"]) * KY)
    return s


def area(geom):
    s = 0.0
    for a, b in zip(geom, geom[1:]):
        s += (a["lon"] * KX) * (b["lat"] * KY) - (b["lon"] * KX) * (a["lat"] * KY)
    return abs(s) / 2


def centre(e):
    if e["type"] == "node":
        return e["lat"], e["lon"]
    if "bounds" in e:
        b = e["bounds"]
        return (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
    g = e.get("geometry") or []
    g = [p for p in g if p]
    if g:
        return sum(p["lat"] for p in g) / len(g), sum(p["lon"] for p in g) / len(g)
    return None


hw = collections.defaultdict(lambda: [0, 0.0])
hw_tags = collections.defaultdict(collections.Counter)
named_roads = collections.defaultdict(float)
bridges, waterways, bld = [], [], []
landuse = collections.defaultdict(float)
pois = []
POI_KEYS = ("amenity", "shop", "tourism", "historic", "leisure", "office", "healthcare", "place", "religion",
            "man_made", "railway", "aeroway", "public_transport", "building", "craft", "emergency", "natural")
ele_pts = []
for e in D:
    t = e.get("tags", {})
    if not t:
        continue
    if "ele" in t:
        c = centre(e)
        ele_pts.append({"name": t.get("name"), "ele": t["ele"], "ll": c, "kind": t.get("natural") or t.get("place") or t.get("amenity")})
    if e["type"] == "way" and "highway" in t:
        L = length(e.get("geometry", []))
        h = t["highway"]
        hw[h][0] += 1
        hw[h][1] += L
        for k in ("surface", "width", "lanes", "oneway", "lit", "sidewalk", "smoothness", "maxspeed", "bridge", "layer",
                  "embankment", "cutting", "name", "ref", "tracktype"):
            if k in t:
                hw_tags[h][k] += 1
        for k in ("surface",):
            if k in t:
                hw_tags[h]["surface=" + t[k]] += 1
        if "width" in t:
            hw_tags[h]["width=" + t["width"]] += 1
        if "lanes" in t:
            hw_tags[h]["lanes=" + t["lanes"]] += 1
        if "name" in t:
            named_roads[(t["name"], h)] += L
        if t.get("bridge") or t.get("layer") or t.get("embankment") or t.get("cutting"):
            c = centre(e)
            bridges.append({"id": e["id"], "hw": h, "name": t.get("name"), "bridge": t.get("bridge"), "layer": t.get("layer"),
                            "emb": t.get("embankment"), "cut": t.get("cutting"), "len": round(L), "ll": [round(c[0], 5), round(c[1], 5)]})
    if e["type"] == "way" and "waterway" in t:
        L = length(e.get("geometry", []))
        g = e.get("geometry", [])
        waterways.append({"id": e["id"], "ww": t["waterway"], "name": t.get("name"), "int": t.get("intermittent"),
                          "width": t.get("width"), "len": round(L),
                          "a": [round(g[0]["lat"], 5), round(g[0]["lon"], 5)] if g else None,
                          "b": [round(g[-1]["lat"], 5), round(g[-1]["lon"], 5)] if g else None})
    if "building" in t and e["type"] in ("way", "relation"):
        g = e.get("geometry") or []
        c = centre(e)
        bld.append({"id": e["id"], "b": t["building"], "lv": t.get("building:levels"), "h": t.get("height"),
                    "name": t.get("name"), "a": round(area([p for p in g if p])) if g else None,
                    "ll": [round(c[0], 5), round(c[1], 5)] if c else None,
                    "mat": t.get("building:material"), "roof": t.get("roof:shape"), "col": t.get("building:colour")})
    if e["type"] in ("way", "relation") and ("landuse" in t or t.get("natural") in ("wood", "scrub", "water", "sand", "shingle") or t.get("leisure") in ("park", "pitch")):
        g = [p for p in (e.get("geometry") or []) if p]
        k = "landuse=" + t["landuse"] if "landuse" in t else ("natural=" + t["natural"] if "natural" in t else "leisure=" + t["leisure"])
        if g:
            landuse[k] += area(g) if e["type"] == "way" else 0
    if "name" in t or "name:en" in t or "name:ne" in t:
        if any(k in t for k in POI_KEYS) and not ("highway" in t and e["type"] == "way") and "waterway" not in t:
            c = centre(e)
            if c:
                pois.append({"osm": e["type"][0] + str(e["id"]), "name": t.get("name"), "name_en": t.get("name:en"),
                             "name_ne": t.get("name:ne"),
                             "kind": next((k + "=" + t[k] for k in POI_KEYS if k in t), ""),
                             "rel": t.get("religion"), "lat": round(c[0], 6), "lon": round(c[1], 6),
                             "lv": t.get("building:levels"), "ele": t.get("ele")})

summ = {
    "highways": {k: {"n": v[0], "km": round(v[1] / 1000, 2), "tags": dict(hw_tags[k].most_common(25))} for k, v in sorted(hw.items(), key=lambda x: -x[1][1])},
    "named_roads": sorted([[n, h, round(L)] for (n, h), L in named_roads.items()], key=lambda x: -x[2]),
    "bridges": bridges,
    "waterways": sorted(waterways, key=lambda x: -x["len"]),
    "landuse_km2": {k: round(v / 1e6, 3) for k, v in sorted(landuse.items(), key=lambda x: -x[1])},
    "ele_points": ele_pts,
}
json.dump(summ, open(os.path.join(OUTD, "osm_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(pois, open(os.path.join(OUTD, "poi_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(bld, open(os.path.join(OUTD, "buildings.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("elements", len(D), "pois", len(pois), "buildings", len(bld), "bridges/layer ways", len(bridges), "waterways", len(waterways))
for k, v in list(summ["highways"].items()):
    print(k, v["n"], v["km"], v["tags"])
