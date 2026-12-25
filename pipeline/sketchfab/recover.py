# cx-sketchfab
"""Reprocess a previously quarantined Windows-case-colliding archive, without re-downloading."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import argparse
import hashlib
import json
import re
import runpy
import shutil
from pathlib import Path

p = argparse.ArgumentParser()
for key in ("archive", "uid", "root", "search", "plan", "credits", "state"):
    p.add_argument("--" + key, required=True)
args = p.parse_args()
module = runpy.run_path(str(Path(__file__).with_name("stage.py")))
root = Path(args.root).resolve()
assert root == Path(gp("@ws/assets_staging/sketchfab")).resolve()
assert re.fullmatch("[0-9a-f]{32}", args.uid)
source = Path(args.archive).resolve()
assert source.is_relative_to(Path(gp(".trash/sketchfab")).resolve())
dest = root / args.uid
assert not dest.exists()
dest.mkdir()
archive = dest / "download.zip"
shutil.copyfile(source, archive)
expanded = module["extract"](archive, dest / "extracted", 2_850_000_000 - module["size_tree"](root))
scenes, textures = module["inspect_gltf"](dest / "extracted")
data = json.loads(Path(args.search).read_text(encoding="utf-8"))
m = next(m for m in data["models"] if m["uid"] == args.uid)
choice = next(m for m in json.loads(Path(args.plan).read_text(encoding="utf-8"))["models"] if m["uid"] == args.uid)
assert m["isDownloadable"] and m["license"]["label"] == "CC Attribution"
lic = next(l for l in data["licenses"]["results"] if l["label"] == m["license"]["label"])
count = archive.stat().st_size
assert count == m["archives"]["gltf"]["size"]
user = m["user"]
meta = {"marker": "# cx-sketchfab", "uid": args.uid, "name": m["name"], "author": user["displayName"] or user["username"], "author_username": user["username"], "author_url": user["profileUrl"],
        "licence": lic["label"], "licence_url": lic["url"], "licence_api_uid": lic["uri"].rsplit("/", 1)[-1], "source_url": m["source_url"],
        "triangle_count": scenes[0]["triangles"], "vertex_count": scenes[0]["vertices"], "api_face_count": m["faceCount"], "api_vertex_count": m["vertexCount"],
        "file_size": count, "archive_size_bytes": count, "extracted_size_bytes": expanded, "archive_sha256": hashlib.file_digest(archive.open("rb"), "sha256").hexdigest(),
        "archive_format": "gltf", "textures": textures, "texture_files": [{"path": str(f.relative_to(dest)), "size_bytes": f.stat().st_size} for f in (dest / "extracted").rglob("*") if f.is_file() and f.suffix.lower() in module["SAFE_EXT"] - {".gltf", ".glb", ".bin", ".txt", ".md", ".json"}],
        "use": choice["use"], "use_note": choice["note"] + " Author identifies Indonesian variant; adapt passenger geometry to Nepal context.", "quality_note": choice["quality_note"], "scenes": scenes,
        "validation": "Windows-case-colliding texture names safely renamed, both payloads retained, exact-case glTF references rewritten; safe paths and ZIP CRCs checked. See extracted/case_collision_map.json."}
(dest / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
credits = Path(args.credits)
assert credits.resolve() == root / "CREDITS.md"
with credits.open("a", encoding="utf-8") as output:
    output.write(f'"{meta["name"]}" by {meta["author"]} ({meta["author_url"]}), licensed under CC BY 4.0.\n  Source: {meta["source_url"]}; Licence: {meta["licence_url"]}; UID: {args.uid}.\n\n')
state_path = Path(args.state)
state = json.loads(state_path.read_text(encoding="utf-8"))
entry = next(s for s in state["models"] if s["uid"] == args.uid)
entry.update(status="downloaded", meta=meta)
entry.pop("reason", None)
state["total_staging_bytes"] = module["size_tree"](root)
state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
print("Recovered", args.uid, "with exact-case texture URI remapping", expanded, "extracted bytes")
