r"""Maintainers only: build the Galli_DataPack_part*.zip files that are attached to a GitHub Release.

The pack holds everything the build needs that is git-ignored because it is big or generated, but
that we ARE allowed to redistribute:
  * generated Data/ (mesh tiles, facade specs/GLBs, clutter, markings, parts instances, heightmap,
    index files) - derived from OpenStreetMap (ODbL) + JAXA AW3D30 / FABDEM terrain;
  * map_data/ terrain grids (*.npy), roads_graph.json and the FABDEM vector package;
  * CC0 textures (Poly Haven), CC0/CC BY audio (freesound), CC BY models (Sketchfab) and their
    normalised/derived versions, the project's own models.
It never includes: Data/private/, Data/sketchfab_personal/ and anything derived from
the NonCommercial "personal use" vehicles, Fab assets, Unreal template content, secrets.

    python scripts/make_data_pack.py [--extra-map-data DIR] [--out DIR] [--max-gb 1.9]

--extra-map-data: a folder laid out like map_data/ holding the big files that are not in this
checkout (e.g. the original butwal_data with *.npy and terrain_fabdem/package).
"""
import argparse
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from galli_paths import ROOT, WORKSPACE  # noqa: E402

NEVER = ["Data/private/*", "Data/sketchfab_personal/*", "*.pyc", "*/__pycache__/*", "Data/.galli_root.json",
         "secrets/*", "*llm_config.json", "*sketchfab_token*", "*home_place*", "*house_joined*",
         "Data/roads_v2_check/*", "Data/road_profile_check/*", "Data/footpaths_auto.json"]  # QA output / cache
# Uploaded as CC BY 4.0, but parts of these models seem to come from elsewhere (other people's work or web photos).
# They and everything made from them are never redistributed. Pulsar150 shares pictures with TVS_Apache.
WITHHELD = ("IndianBus", "WagonR", "Swift", "Maruti800", "Scorpio", "TVS_Apache", "Pulsar150")
WITHHELD_UIDS = ("67b7998f0f3341a8a96655f96adc1a77", "71112627f42342099ff95b59e7532663", "0c95b53e58f348b4b6f13735707c611e",
                 "9defdb3fe2d04bb18d4fbe1a940ca8f7", "027c4f62a76e402c8540e3e7670b583e", "916198718ea84dd5932b324a1dc5fb61",
                 "06fac75c72ed4780a19034447c81e72c")
PACK_WORKSPACE = "C:/galli_workspace"
PACK_ROOT = "C:/galli-streets-of-nepal"  # replaces this machine's folder inside index files; relocate_paths.py maps it back
STAMP = (2026, 1, 1, 0, 0, 0)            # fixed file times: reproducible zips, and no hint about which files were edited last
LICENCE_NOTE = """Galli: Streets of Nepal - data pack
=====================================
Unpack into the root of a checkout of the repo (scripts/setup_content.py datapack does this for you),
then run scripts/relocate_paths.py.

Licences of the contents (details and per-asset attribution: CREDITS.md in the repo):
- Map-derived data (Data/gmesh, Data/facades, Data/clutter, Data/markings, Data/parts, map_data/...):
  derived from OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0 - attribution + share-alike for the
  database. Terrain: ALOS AW3D30 (c) JAXA; FABDEM V1-2 (Hawker et al. 2022) CC BY-NC-SA 4.0 ->
  everything under map_data/terrain_fabdem and the heightmap/meshes built from it are NON-COMMERCIAL.
- Data/pbr, Data/pbr_src: Poly Haven, CC0 1.0.
- Data/audio: freesound.org, CC0 1.0 except one CC BY 4.0 source (LukeIRL, see Data/audio/CREDITS_real_audio.md).
- Data/sketchfab, Data/assets_norm, Data/vehicles, Data/props: Sketchfab models under CC BY 4.0 (attribution in
  CREDITS.md), Quaternius CC0, and the project's own models (MIT/CC BY 4.0 as stated in Art/README.md).
- Seven vehicle models of doubtful origin are left out (WITHHELD in scripts/make_data_pack.py).
- No NonCommercial "personal use" vehicles, no Fab content, no Unreal Engine template content.
"""


def git_ignored_files():
    out = subprocess.run(["git", "ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", "Data", "map_data"],
                         cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    return [p for p in out.split("\0") if p]


def personal_names():
    """Names of vehicles/props derived from NonCommercial sources (excluded)."""
    names = set()
    for f in ("Data/assets_norm/index.json", "Data/vehicles_catalog.json", "Data/vehicles_drivable.json"):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        j = json.load(open(p, encoding="utf-8"))
        items = j.items() if isinstance(j, dict) else enumerate(j)
        for k, v in items:
            if isinstance(v, dict) and (v.get("personal_use") or "NonCommercial" in str(v.get("licence", ""))
                                        or "NC" in str(v.get("licence_slug", "")).upper()):
                names.add(str(v.get("name", k)))
    personal_uids = {os.path.basename(os.path.dirname(f))
                     for f in glob.glob(os.path.join(ROOT, "Data", "sketchfab_personal", "*", "info.json"))}
    j = os.path.join(ROOT, "Data/assets_norm/index.json")
    if os.path.exists(j):
        for k, v in json.load(open(j, encoding="utf-8")).items():
            if isinstance(v, dict) and v.get("uid") in personal_uids:
                names.add(k)
    return names


def payload(src, rel):
    """File content for the pack; absolute paths in JSON index files get the neutral PACK_ROOT."""
    with open(src, "rb") as fh:
        raw = fh.read()
    if not rel.endswith(".json"):
        return raw
    text = raw.decode("utf-8-sig")
    for here, neutral in ((ROOT, PACK_ROOT), (WORKSPACE, PACK_WORKSPACE)):
        pat = re.escape(here.replace("\\", "/")).replace("/", r"(?:\\\\|/)")
        text = re.sub(pat, neutral, text, flags=re.I)
    left = re.search(r'"[A-Za-z]:(?:\\\\|/)(?!galli-streets-of-nepal|galli_workspace)[^"]*', text)
    if left:
        raise SystemExit(f"{rel} still holds a path from this machine: {left.group()[:120]}\nRun scripts/relocate_paths.py first.")
    return text.encode("utf-8")


def excluded(rel, personal):
    if any(fnmatch.fnmatch(rel, pat) for pat in NEVER):
        return True
    parts = rel.split("/")
    stem = os.path.splitext(parts[-1])[0]
    if any(u in parts for u in WITHHELD_UIDS):
        return True
    if rel.startswith(("Data/assets_norm/", "Data/vehicles/")) and any(
            n == w or n.startswith(w + "_") for n in (stem, parts[2]) for w in WITHHELD):
        return True
    if rel.startswith("Data/assets_norm/") and os.path.splitext(parts[-1])[0] in personal:
        return True
    if rel.startswith("Data/vehicles/") and len(parts) > 2 and parts[2] in personal:
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra-map-data", help="folder like map_data/ with the big files (npy, package/)")
    ap.add_argument("--out", default=os.path.join(ROOT, ".downloads", "pack_out"))
    ap.add_argument("--max-gb", type=float, default=1.9)
    a = ap.parse_args()
    personal = personal_names()
    print("excluding NonCommercial-derived assets:", ", ".join(sorted(personal)) or "-")
    files = []  # (absolute source, archive name)
    for rel in git_ignored_files():
        rel = rel.replace("\\", "/")
        if not excluded(rel, personal):
            files.append((os.path.join(ROOT, rel), rel))
    if a.extra_map_data:
        have = {r for _, r in files}
        for src in glob.glob(os.path.join(a.extra_map_data, "**", "*"), recursive=True):
            if os.path.isfile(src):
                rel = "map_data/" + os.path.relpath(src, a.extra_map_data).replace(os.sep, "/")
                tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode == 0
                if rel not in have and not tracked and not excluded(rel, personal):
                    files.append((src, rel))
    files.sort(key=lambda x: x[1])
    os.makedirs(a.out, exist_ok=True)
    limit = int(a.max_gb * 2**30)
    part, size, z, manifest = 0, 0, None, []
    for src, rel in files:
        data = payload(src, rel)
        n = len(data)
        if z is None or size + n > limit:
            if z:
                z.close()
            part += 1
            size = 0
            z = zipfile.ZipFile(os.path.join(a.out, f"Galli_DataPack_part{part}.zip"), "w", zipfile.ZIP_DEFLATED, compresslevel=6)
            z.writestr(zipfile.ZipInfo("DATAPACK_LICENCES.txt", STAMP), LICENCE_NOTE)
        info = zipfile.ZipInfo(rel, STAMP)
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data, compresslevel=6)
        size += n
        manifest.append({"path": rel, "bytes": n, "part": part})
    if z:
        z.close()
    with open(os.path.join(a.out, "Galli_DataPack_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump({"files": len(manifest), "parts": part, "items": manifest}, fh, indent=1)
    for f in sorted(glob.glob(os.path.join(a.out, "Galli_DataPack_part*.zip"))):
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        print(f"{os.path.basename(f)}  {os.path.getsize(f) / 2**20:,.0f} MB  sha256 {h.hexdigest()}")
    print(f"{len(manifest)} files in {part} part(s) -> {a.out}")


if __name__ == "__main__":
    main()
