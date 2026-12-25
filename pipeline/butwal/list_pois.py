import json, collections, os, sys
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, "out", "poi_raw.json"), encoding="utf-8"))
c = collections.Counter(p["kind"] for p in P)
print(c.most_common(80))
for p in sorted(P, key=lambda p: p["kind"]):
    print(p["osm"], p["kind"], p["rel"] or "", p["name"], "|", p["name_en"] or "", p["lat"], p["lon"], p["ele"] or "", p["lv"] or "")
