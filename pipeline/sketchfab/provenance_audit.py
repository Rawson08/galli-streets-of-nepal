# cx-sketchfab
"""Surface source and material names; do not infer permission from an upload label."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
for f in Path(sys.argv[1]).glob("*/meta.json"):
    m = json.loads(f.read_text(encoding="utf-8"))
    gltf = next((f.parent / "extracted").rglob("*.gltf"))
    doc = json.loads(gltf.read_text(encoding="utf-8"))
    text = json.dumps({"nodes": [n.get("name") for n in doc.get("nodes", [])], "materials": [n.get("name") for n in doc.get("materials", [])], "images": [n.get("uri") for n in doc.get("images", [])]})
    suspicious = re.findall(r'[^"\\]*?(?:bo2_|t5_veh|squad|warthunder|gta[_ -]|farcry|far_cry|cod_)[^"\\]*', text, re.I)
    if suspicious:
        print(m["uid"], m["name"], json.dumps(suspicious[:15]))
