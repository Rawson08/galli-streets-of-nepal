# cx-sketchfab
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for m in data["models"]:
    matches = m["matches"]
    lic = (m.get("license") or {}).get("label", "NONE")
    name = m["name"]
    if sys.argv[2] == "prop":
        keep = any(x["use"] == "prop" for x in matches) and (m["faceCount"] or 0) <= 150000 and re.search("tata|leyland|mahindra|bajaj|hero|honda|tempo|rickshaw|plastic water|lpg|indane", name, re.I)
    else:
        keep = any(x["use"] == "heritage" for x in matches)
    if keep:
        a = m.get("archives", {}).get("gltf", {})
        print(m["uid"], lic, m["faceCount"], f"{a.get('size',0)/1e6:.1f}MB", name, "BY", m["user"]["username"], "DL", m["isDownloadable"])
        if sys.argv[2] != "prop":
            print(" ", m["description"][:600].replace("\n", " "))
