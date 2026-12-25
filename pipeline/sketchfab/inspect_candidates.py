# cx-sketchfab
"""Print a compact, licence-ranked selection table from public search evidence."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("LICENSES", json.dumps(data["licenses"], ensure_ascii=False))
for use in (sys.argv[2:] or ("heritage", "prop", "aircraft swap")):
    print("\nUSE", use)
    selected = [m for m in data["models"] if any(x["use"] == use for x in m["matches"]) or (use == "aircraft swap" and m.get("catalog_candidate"))]
    for m in sorted(selected, key=lambda m: ((m.get("license") or {}).get("label", ""), m["faceCount"] or 0)):
        label = (m.get("license") or {}).get("label", "NONE")
        if label not in ("CC Attribution", "CC0 Public Domain", "CC Attribution-ShareAlike"):
            continue
        a = m.get("archives", {}).get("gltf", {})
        print(m["uid"], label, m["faceCount"], f"{a.get('size', 0)/1e6:.1f}MB", m["name"], "BY", m["user"]["username"])
