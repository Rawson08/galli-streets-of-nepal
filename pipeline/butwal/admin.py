"""List admin boundary relations (Butwal wards etc.) in the Overpass dump with bbox and centroid of outer ways."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, "dl", "overpass", "butwal_all.json"), encoding="utf-8"))["elements"]
out = []
for e in D:
    t = e.get("tags", {})
    if e["type"] == "relation" and t.get("boundary") == "administrative":
        pts = [p for m in e.get("members", []) if m.get("role") == "outer" for p in (m.get("geometry") or []) if p]
        b = e.get("bounds", {})
        cl = (sum(p["lat"] for p in pts) / len(pts), sum(p["lon"] for p in pts) / len(pts)) if pts else (None, None)
        out.append({"id": e["id"], "lvl": t.get("admin_level"), "name": t.get("name"), "name_en": t.get("name:en"),
                    "bbox": [round(b.get("minlat", 0), 4), round(b.get("minlon", 0), 4), round(b.get("maxlat", 0), 4), round(b.get("maxlon", 0), 4)],
                    "c": [round(cl[0], 4) if cl[0] else None, round(cl[1], 4) if cl[1] else None]})
json.dump(out, open(os.path.join(H, "out", "admin.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in sorted(out, key=lambda o: (o["lvl"] or "", o["name"] or "")):
    print(o)
