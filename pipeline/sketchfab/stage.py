# cx-sketchfab
"""Stage selected, permissively licensed glTF archives; never execute asset content."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import argparse
import hashlib
import json
import posixpath
import re
import runpy
import shutil
import stat
import struct
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

API = runpy.run_path(str(Path(__file__).with_name("search.py")))["API"]
ALLOWED = {"CC0 Public Domain", "CC Attribution", "CC Attribution-ShareAlike"}
SAFE_EXT = {".gltf", ".glb", ".bin", ".png", ".jpg", ".jpeg", ".webp", ".ktx", ".ktx2", ".dds", ".tga", ".bmp", ".hdr", ".exr", ".txt", ".md", ".json"}
RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"{p}{n}" for p in ("COM", "LPT") for n in range(1, 10)}


class PublicRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        if parsed.scheme != "https" or parsed.username or parsed.password:
            raise ValueError("Unsafe asset redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def size_tree(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def safe_member(name):
    if "\\" in name or "\x00" in name or ":" in name:
        raise ValueError("Unsafe archive member")
    path = PurePosixPath(name)
    if path.is_absolute() or not path.parts or any(x in (".", "..") for x in path.parts):
        raise ValueError("Unsafe archive path")
    for part in path.parts:
        if part.rstrip(" .") != part or part.split(".")[0].upper() in RESERVED or re.search(r'[<>"|?*\x00-\x1f]', part):
            raise ValueError("Unsafe Windows filename")
    return path


def extract(archive, output, room):
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        if len(infos) > 10000:
            raise ValueError("Archive has too many members")
        total = 0
        names = {}
        path_map = {}
        for info in infos:
            p = safe_member(info.filename)
            key = str(p).casefold()
            if key in names:
                other = names[key]
                # Distinct case-sensitive texture names occur in converted glTF.
                # Preserve both payloads under unique names and rewrite exact URI matches.
                if info.filename == other.filename or info.is_dir() or other.is_dir() or p.suffix.lower() not in SAFE_EXT - {".gltf", ".glb", ".bin", ".txt", ".md", ".json"}:
                    raise ValueError("Duplicate archive path")
                for item in (other, info):
                    original = safe_member(item.filename)
                    suffix = hashlib.sha256(item.filename.encode()).hexdigest()[:10]
                    path_map[item.filename] = str(original.with_name(original.stem + "__case_" + suffix + original.suffix))
            else:
                names[key] = info
            if stat.S_ISLNK(info.external_attr >> 16) or (info.flag_bits & 1):
                raise ValueError("Symlink/encrypted member")
            if not info.is_dir() and p.suffix.lower() not in SAFE_EXT and p.name.lower() not in ("license", "licence", "readme"):
                raise ValueError("Unexpected file type in glTF archive")
            total += info.file_size
            if info.file_size > 750_000_000 or (info.file_size > 10_000_000 and info.file_size / max(1, info.compress_size) > 1000):
                raise ValueError("Unsafe expansion")
        if total > room:
            raise ValueError("Expanded archive exceeds remaining disk budget")
        targets = [path_map.get(i.filename, i.filename).casefold() for i in infos]
        if len(set(targets)) != len(targets):
            raise ValueError("Duplicate renamed archive path")
        output.mkdir(exist_ok=False)
        for info in infos:
            target = output.joinpath(*safe_member(path_map.get(info.filename, info.filename)).parts)
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as source, target.open("xb") as dest:
                    shutil.copyfileobj(source, dest, length=1024 * 1024)
        if path_map:
            for scene in output.rglob("*.gltf"):
                doc = json.loads(scene.read_text(encoding="utf-8-sig"))
                scene_dir = str(PurePosixPath(scene.relative_to(output).as_posix()).parent)
                for item in doc.get("images", []) + doc.get("buffers", []):
                    uri = item.get("uri", "")
                    if uri and not uri.startswith("data:"):
                        original = posixpath.normpath(posixpath.join(scene_dir, urllib.parse.unquote(uri)))
                        if original in path_map:
                            item["uri"] = posixpath.relpath(path_map[original], scene_dir)
                scene.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
            (output / "case_collision_map.json").write_text(json.dumps({"marker": "# cx-sketchfab", "original_to_extracted": path_map}, indent=2), encoding="utf-8")
    return size_tree(output)


def inspect_gltf(root):
    files = sorted(root.rglob("*.gltf")) + sorted(root.rglob("*.glb"))
    if not files:
        raise ValueError("No glTF/glb scene")
    scenes = []
    all_textures = []
    for path in files:
        if path.suffix == ".glb":
            with path.open("rb") as f:
                magic, version, length = struct.unpack("<4sII", f.read(12))
                if magic != b"glTF" or version != 2 or length != path.stat().st_size:
                    raise ValueError("Invalid GLB header")
                n, kind = struct.unpack("<II", f.read(8))
                if kind != 0x4E4F534A or n > 32_000_000:
                    raise ValueError("Invalid GLB JSON chunk")
                doc = json.loads(f.read(n))
        else:
            if path.stat().st_size > 32_000_000:
                raise ValueError("Oversized glTF JSON")
            doc = json.loads(path.read_text(encoding="utf-8-sig"))
        if doc.get("asset", {}).get("version") != "2.0":
            raise ValueError("Not glTF 2.0")
        for item in doc.get("buffers", []) + doc.get("images", []):
            uri = item.get("uri")
            if uri and not uri.startswith("data:"):
                decoded = urllib.parse.unquote(uri)
                if urllib.parse.urlsplit(decoded).scheme or "?" in decoded or "#" in decoded:
                    raise ValueError("External glTF resource")
                relative = safe_member(decoded)
                resolved = path.parent.joinpath(*relative.parts).resolve()
                if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
                    raise ValueError("Missing/escaped glTF resource")
        triangles = 0
        vertices = 0
        for mesh in doc.get("meshes", []):
            for primitive in mesh.get("primitives", []):
                accessors = doc.get("accessors", [])
                position = primitive.get("attributes", {}).get("POSITION")
                count = accessors[position]["count"] if position is not None else 0
                vertices += count
                count = accessors[primitive["indices"]]["count"] if "indices" in primitive else count
                mode = primitive.get("mode", 4)
                triangles += count // 3 if mode == 4 else max(0, count - 2) if mode in (5, 6) else 0
        textures = []
        for i, item in enumerate(doc.get("images", [])):
            uri = item.get("uri")
            textures.append({"index": i, "name": item.get("name"), "uri": uri if uri and not uri.startswith("data:") else None,
                             "embedded": "bufferView" in item or bool(uri and uri.startswith("data:")), "mime_type": item.get("mimeType")})
        all_textures.extend(textures)
        scenes.append({"path": str(path.relative_to(root)), "triangles": triangles, "vertices": vertices,
                       "node_names": [n.get("name", "") for n in doc.get("nodes", [])], "mesh_count": len(doc.get("meshes", [])),
                       "animation_count": len(doc.get("animations", [])), "extensions": doc.get("extensionsUsed", [])})
    return scenes, all_textures


def main():
    p = argparse.ArgumentParser()
    for name in ("token", "search", "plan", "root", "state", "credits"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--max-bytes", type=int, default=2_850_000_000)
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    evidence = json.loads(Path(args.search).read_text(encoding="utf-8"))
    licence_map = {l["uri"].rsplit("/", 1)[-1]: l for l in evidence["licenses"]["results"]}
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))["models"]
    if len(plan) > 40 or len({m["uid"] for m in plan}) != len(plan):
        raise ValueError("Plan must contain at most 40 unique models")
    api = API(args.token)
    root = Path(args.root).resolve()
    expected = Path(gp("@ws/assets_staging/sketchfab")).resolve()
    if root != expected:
        raise ValueError("Unexpected staging root")
    root.mkdir(parents=True, exist_ok=True)
    (root / ".gdignore").write_text("# cx-sketchfab\nUntrusted assets: staging only.\n", encoding="utf-8")
    states = []
    credits = Path(args.credits)
    if credits.resolve() != root / "CREDITS.md":
        raise ValueError("Unexpected credits path")
    if not credits.exists():
        credits.write_text("# Sketchfab staged asset credits\n\n<!-- cx-sketchfab -->\n", encoding="utf-8")
    for choice in plan:
        uid = choice["uid"]
        status = {"uid": uid, "name": choice.get("name"), "status": "skipped"}
        destination = root / uid
        try:
            if choice.get("rejected"):
                raise ValueError(choice.get("rejection_reason", "Plan candidate rejected"))
            if not re.fullmatch("[0-9a-f]{32}", uid):
                raise ValueError("Invalid UID")
            if destination.exists():
                if (destination / "meta.json").exists():
                    status.update(status="existing", meta=json.loads((destination / "meta.json").read_text(encoding="utf-8")))
                    states.append(status)
                    continue
                raise ValueError("Destination already exists and is incomplete")
            model = api.get("models/" + uid)
            lic = model.get("license") or {}
            licence = licence_map.get(lic.get("uid"), lic)
            if licence.get("label") not in ALLOWED:
                raise ValueError("Licence is not CC0/CC-BY/CC-BY-SA")
            if not model.get("isDownloadable"):
                raise ValueError("Not downloadable")
            if re.search(r"\bripp(?:ed|ing)\b|\bextract(?:ed|ion) from (?:the )?(?:game|squad|gta|far cry)", model.get("description", ""), re.I):
                raise ValueError("Author admits a third-party game rip")
            download = api.get("models/" + uid + "/download")
            fmt = next((k for k in ("gltf", "glb") if download.get(k, {}).get("url")), None)
            if fmt is None:
                raise ValueError("No glTF/glb download")
            item = download[fmt]
            advertised = int(item["size"])
            used = size_tree(root)
            if advertised > 500_000_000 or used + advertised * 2 > args.max_bytes:
                raise ValueError("Archive estimate exceeds size budget")
            url = item["url"]
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme != "https" or parsed.username or parsed.password:
                raise ValueError("Unsafe asset URL")
            destination.mkdir(exist_ok=False)
            archive = destination / ("download.zip" if fmt == "gltf" else "download.glb")
            sha = hashlib.sha256()
            count = 0
            # Separate opener: Authorization is never forwarded to storage/CDN hosts.
            req = urllib.request.Request(url, headers={"User-Agent": "NepalAssetStager/1.0"})
            with urllib.request.build_opener(PublicRedirect()).open(req, timeout=90) as response, archive.open("xb") as output:
                while chunk := response.read(1024 * 1024):
                    count += len(chunk)
                    if count > advertised + 1_048_576 or used + count > args.max_bytes:
                        raise ValueError("Download exceeds size budget")
                    sha.update(chunk)
                    output.write(chunk)
            if count != advertised:
                raise ValueError("Download length does not match API")
            extracted = destination / "extracted"
            if zipfile.is_zipfile(archive):
                expanded = extract(archive, extracted, args.max_bytes - used - count - 1_000_000)
            elif fmt == "glb":
                extracted.mkdir(exist_ok=False)
                shutil.copyfile(archive, extracted / "scene.glb")
                expanded = count
            else:
                raise ValueError("glTF download is not a ZIP")
            scenes, textures = inspect_gltf(extracted)
            user = model["user"]
            meta = {"marker": "# cx-sketchfab", "uid": uid, "name": model["name"], "author": user.get("displayName") or user["username"],
                    "author_username": user["username"], "author_url": user["profileUrl"],
                    "licence": licence["label"], "licence_url": licence.get("url"), "licence_api_uid": lic.get("uid") or lic.get("uri", "").rsplit("/", 1)[-1],
                    "source_url": model["viewerUrl"], "triangle_count": scenes[0]["triangles"], "vertex_count": scenes[0]["vertices"],
                    "api_face_count": model.get("faceCount"), "api_vertex_count": model.get("vertexCount"),
                    "file_size": count, "archive_size_bytes": count, "extracted_size_bytes": expanded, "archive_sha256": sha.hexdigest(),
                    "archive_format": fmt, "textures": textures, "texture_files": [{"path": str(f.relative_to(destination)), "size_bytes": f.stat().st_size}
                    for f in extracted.rglob("*") if f.is_file() and f.suffix.lower() in SAFE_EXT - {".gltf", ".glb", ".bin", ".txt", ".md", ".json"}],
                    "use": choice["use"], "use_note": choice["note"], "slot": choice.get("slot"), "quality_note": choice.get("quality_note", "Preview and metadata screened; Godot rendering not tested."),
                    "scenes": scenes, "retrieved_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "validation": "Safe paths; ZIP CRC read; glTF 2.0; local buffer/image references exist; asset content never executed."}
            (destination / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            label = {"CC Attribution": "CC BY 4.0", "CC0 Public Domain": "CC0 1.0", "CC Attribution-ShareAlike": "CC BY-SA 4.0"}[licence["label"]]
            line = f'"{meta["name"]}" by {meta["author"]} ({meta["author_url"]}), licensed under {label}.\n'
            with credits.open("a", encoding="utf-8") as output:
                output.write(line)
                output.write(f'  Source: {meta["source_url"]}; Licence: {meta["licence_url"]}; UID: {uid}.\n\n')
            status.update(status="downloaded", meta=meta)
            print("STAGED", uid, json.dumps(meta["name"], ensure_ascii=False), count, licence["label"], flush=True)
        except Exception as exc:
            # Do not log transport exception strings, signed URLs or credentials.
            reason = str(exc) if isinstance(exc, ValueError) else str(exc) if isinstance(exc, RuntimeError) and str(exc).startswith("HTTP ") else type(exc).__name__
            status["reason"] = reason
            if destination.exists() and not (destination / "meta.json").exists():
                retired = Path(gp(".trash/sketchfab"))
                retired.mkdir(parents=True, exist_ok=True)
                shutil.move(str(destination), str(retired / (uid + "-" + str(time.time_ns()))))
            print("SKIPPED", uid, reason, flush=True)
        states.append(status)
        Path(args.state).write_text(json.dumps({"marker": "# cx-sketchfab", "models": states, "total_staging_bytes": size_tree(root)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("COMPLETE", sum(s["status"] in ("downloaded", "existing") for s in states), "models", size_tree(root), "staging bytes")


if __name__ == "__main__":
    main()
