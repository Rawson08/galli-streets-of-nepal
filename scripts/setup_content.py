r"""Fetch / rebuild everything that is NOT in git, and put it where the project expects it.

The Unreal Content/ folder of the original machine is ~66 GB. It cannot live in git: much of it is
generated (and can be regenerated) and some of it is third-party content whose licence forbids
re-hosting. This script rebuilds it step by step from legal sources.

    python scripts/setup_content.py check            # what is present / missing (safe, read-only)
    python scripts/setup_content.py all              # every automatic step below, in order
    python scripts/setup_content.py <step> [<step>...]

Steps (in order):
    datapack   Download Galli_DataPack*.zip from the GitHub Release (generated Data/ + map_data/ grids +
               redistributable CC0 / CC BY assets) and unpack it into the repo.        [no account needed]
    templates  Copy the Unreal Engine 5.8 template content (Third Person, Vehicle, level prototyping)
               from your engine install into Content/.                                  [needs UE 5.8]
    polyhaven  Re-download the Poly Haven CC0 textures into Data/pbr_src and rebuild Data/pbr.
               Only needed if you skipped `datapack`.                                   [no account]
    sketchfab  Re-download the CC BY Sketchfab models into Data/sketchfab (licence re-checked per model).
               Only needed if you skipped `datapack`.                  [needs secrets/sketchfab_token.txt]
               Seven vehicles of doubtful origin are left out; the project needs replacements for them.
    fab        Print the checklist of Fab assets you must add yourself through the Epic Games Launcher,
               and report which are already in Content/.                                [needs Epic login]
    generate   Run the Python generators (terrain, roads, buildings, facades, street dressing, clutter).
               Only needed if you changed Data/ rules or skipped `datapack`.      [needs Blender 5.x]
    compile    Build the C++ modules (GalliPoC + GalliEditor).                     [needs Visual Studio]
    build      Import assets and build /Game/Butwal/L_Butwal headlessly in Unreal. [needs UE 5.8]

Options:
    --release-url URL   where to download the data pack (default: latest release of the official repo)
    --personal          also fetch the NonCommercial (CC BY-NC / NC-SA) Sketchfab vehicles; you must then keep
                        your build non-commercial and credit them (see CREDITS.md)
    --dry-run           print what would happen, change nothing

Nothing is ever deleted: anything that would be overwritten is MOVED into .trash/<timestamp>/ first.
Environment: GALLI_UE_DIR, GALLI_PYTHON, GALLI_BLENDER (see secrets/.env.example).
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from galli_paths import ROOT, DATA, TOOLS, TRASH, UPROJECT, PYTHON, BLENDER, gp  # noqa: E402
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from make_data_pack import WITHHELD, WITHHELD_UIDS  # noqa: E402  (vehicle models of doubtful origin)

REPO = "Rawson08/galli-streets-of-nepal"
DEFAULT_RELEASE = f"https://github.com/{REPO}/releases/latest/download"
PACK_NAMES = ["Galli_DataPack_part1.zip", "Galli_DataPack_part2.zip"]
CONTENT = os.path.join(ROOT, "Content")
STAMP = time.strftime("%Y%m%d_%H%M%S")
DRY = False

# ---------------------------------------------------------------------------------------------
# Unreal template content: (Content/<folder>, list of candidate source folders under <UE>/Templates)
UE_TEMPLATE_FOLDERS = [
    ("Characters", ["TemplateResources/High/Characters", "TP_ThirdPersonBP/Content/Characters"]),
    ("ThirdPerson", ["TP_ThirdPersonBP/Content/ThirdPerson"]),
    ("Input", ["TP_ThirdPersonBP/Content/Input", "TemplateResources/High/Input"]),
    ("LevelPrototyping", ["TemplateResources/High/LevelPrototyping", "TP_ThirdPersonBP/Content/LevelPrototyping"]),
    ("VehicleTemplate", ["TP_VehicleAdvBP/Content/VehicleTemplate"]),
    ("Vehicles", ["TP_VehicleAdvBP/Content/Vehicles", "TemplateResources/High/Vehicles"]),
    ("Building", ["TemplateResources/High/Building", "TemplateResources/Standard/Building"]),
]

# Fab assets: added by each contributor through their own Epic account (cannot be scripted / re-hosted)
FAB_ASSETS = [
    {"name": "HighPoly Tree Model (Next Spring)", "content": "HighPoly_Tree_Model",
     "url": "https://www.fab.com/search?q=HighPoly%20Tree%20Model%20Next%20Spring",
     "used_for": "park trees (SM_HP_Tree)", "licence": "CC BY 4.0 (Fab listing)", "required": True},
    {"name": "Megaplant library (as added by hand from Fab/Quixel)", "content": "Megaplant_Library",
     "url": "https://www.fab.com/search?q=megaplant",
     "used_for": "a few hero plants; the build falls back to engine PCG trees when missing",
     "licence": "Fab Standard licence", "required": False},
]
# Engine plugin content used directly (ships with UE, nothing to download):
ENGINE_PLUGINS = ["PCGBiomeSample (trees PCG_Tree_01/02)", "Water", "SunPosition", "ChaosVehiclesPlugin"]


# ---------------------------------------------------------------------------------------------
def log(msg):
    print(msg, flush=True)


def ue_dir():
    d = os.environ.get("GALLI_UE_DIR") or r"C:\Program Files\Epic Games\UE_5.8"
    return d


def move_aside(path):
    """Never delete: move an existing file/folder into .trash/<stamp>/ keeping its repo-relative path."""
    if not os.path.exists(path):
        return
    rel = os.path.relpath(path, ROOT)
    dest = os.path.join(TRASH, STAMP, rel)
    log(f"  moving existing {rel} -> .trash/{STAMP}/{rel}")
    if not DRY:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(path, dest)


def run(cmd, env=None, cwd=None):
    log("  $ " + " ".join(f'"{c}"' if " " in str(c) else str(c) for c in cmd))
    if DRY:
        return 0
    e = dict(os.environ, GALLI_ROOT=ROOT, **(env or {}))
    r = subprocess.run([str(c) for c in cmd], env=e, cwd=cwd or ROOT)
    if r.returncode:
        log(f"  !! exit code {r.returncode}")
    return r.returncode


def py(script, *args, env=None):
    return run([PYTHON, "-I", os.path.join(TOOLS, script), *args], env=env)


# ---------------------------------------------------------------------------------------------
def step_check(_a):
    ok = True

    def row(state, what, hint=""):
        nonlocal ok
        ok &= state
        log(f"  [{'x' if state else ' '}] {what}" + (f"   -> {hint}" if hint and not state else ""))

    log("Tools")
    ued = ue_dir()
    row(os.path.exists(os.path.join(ued, "Engine", "Binaries", "Win64", "UnrealEditor.exe")),
        f"Unreal Engine 5.8 at {ued}", "install UE 5.8 via the Epic Games Launcher and/or set GALLI_UE_DIR")
    row(shutil.which(BLENDER) is not None or os.path.exists(BLENDER), f"Blender ({BLENDER})",
        "only needed for `generate`; install Blender 5.x and/or set GALLI_BLENDER")
    try:
        import numpy, shapely  # noqa: F401
        row(True, "Python packages (numpy, shapely, ...)")
    except ImportError:
        row(False, "Python packages", "pip install -r requirements.txt")
    log("Data (git-ignored, from the data pack or the generators)")
    for rel, what in [("Data/gmesh_index.json", "road/building mesh tiles index"), ("Data/gmesh", "mesh tiles"),
                      ("Data/facades/index.json", "facade specs"), ("Data/butwal_height.r16", "landscape heightmap"),
                      ("Data/pbr", "PBR textures"), ("Data/assets_norm/index.json", "street props/vehicles"),
                      ("Data/audio/amb_bazaar.wav", "ambience audio"),
                      ("map_data/terrain/core_height_m.npy", "1 m terrain grid"), ("map_data/roads_graph.json", "road graph")]:
        p = gp(rel)
        row(os.path.exists(p) and (os.path.isfile(p) or bool(os.listdir(p))), f"{rel}  ({what})",
            "python scripts/setup_content.py datapack")
    log("Unreal Content/")
    for folder, _ in UE_TEMPLATE_FOLDERS:
        row(os.path.isdir(os.path.join(CONTENT, folder)), f"Content/{folder}  (UE template)",
            "python scripts/setup_content.py templates")
    for f in FAB_ASSETS:
        state = os.path.isdir(os.path.join(CONTENT, f["content"]))
        if f["required"]:
            row(state, f"Content/{f['content']}  (Fab: {f['name']})", "python scripts/setup_content.py fab")
        else:
            log(f"  [{'x' if state else '-'}] Content/{f['content']}  (optional Fab: {f['name']})")
    row(os.path.exists(os.path.join(CONTENT, "Butwal", "L_Butwal.umap")), "Content/Butwal/L_Butwal.umap  (the city level)",
        "python scripts/setup_content.py build")
    log("\nAll set - open GalliPoC.uproject or run Play_Butwal.bat" if ok else
        "\nSome items are missing (see hints). Players: just download the zip from GitHub Releases instead.")
    return 0 if ok else 1


def step_datapack(a):
    base = a.release_url.rstrip("/")
    dl = os.path.join(ROOT, ".downloads")
    os.makedirs(dl, exist_ok=True)
    names = PACK_NAMES
    try:  # the manifest says how many parts this release has
        with urllib.request.urlopen(f"{base}/Galli_DataPack_manifest.json") as r:
            parts = int(json.load(r).get("parts", 0))
        if parts:
            names = [f"Galli_DataPack_part{i}.zip" for i in range(1, parts + 1)]
    except Exception as e:  # noqa: BLE001
        log(f"  (no manifest found: {e}; trying {', '.join(names)})")
    for name in names:
        url = f"{base}/{name}"
        dest = os.path.join(dl, name)
        if not os.path.exists(dest):
            log(f"  downloading {url}")
            if not DRY:
                try:
                    with urllib.request.urlopen(url) as r, open(dest + ".part", "wb") as fh:
                        total = int(r.headers.get("Content-Length") or 0)
                        got = 0
                        while True:
                            chunk = r.read(1 << 20)
                            if not chunk:
                                break
                            fh.write(chunk)
                            got += len(chunk)
                            if total and (got >> 20) % 100 == 0:  # a line every 100 MB
                                log(f"    {got / 2**20:,.0f} / {total / 2**20:,.0f} MB")
                    os.replace(dest + ".part", dest)
                except Exception as e:  # noqa: BLE001
                    log(f"  !! could not download {name}: {e}\n     (check the release page: https://github.com/{REPO}/releases)")
                    return 1
        log(f"  unpacking {name}")
        if DRY:
            continue
        with zipfile.ZipFile(dest) as z:
            for m in z.infolist():
                target = os.path.normpath(os.path.join(ROOT, m.filename))
                if not target.startswith(ROOT + os.sep):  # zip-slip guard
                    raise RuntimeError(f"unsafe path in pack: {m.filename}")
                if m.is_dir():
                    continue
                if m.filename == "DATAPACK_LICENCES.txt":  # keep the licence note next to the zips, not in the repo root
                    target = os.path.join(dl, m.filename)
                if os.path.exists(target):
                    move_aside(target)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with z.open(m) as src, open(target, "wb") as out:
                    shutil.copyfileobj(src, out)
    log("  data pack installed (downloaded zips kept in .downloads/; delete them yourself to save space)")
    return relocate()


def relocate():
    return run([PYTHON, "-I", os.path.join(ROOT, "scripts", "relocate_paths.py")])


def step_templates(_a):
    tdir = os.path.join(ue_dir(), "Templates")
    if not os.path.isdir(tdir):
        log(f"  !! UE templates not found at {tdir}. Install UE 5.8 (with 'Templates and Feature Packs') and set GALLI_UE_DIR.")
        return 1
    rc = 0
    for folder, cands in UE_TEMPLATE_FOLDERS:
        dest = os.path.join(CONTENT, folder)
        if os.path.isdir(dest):
            log(f"  Content/{folder} already present - skipped")
            continue
        src = next((os.path.join(tdir, c) for c in cands if os.path.isdir(os.path.join(tdir, c))), None)
        if src is None:  # search by name as a fallback (template layout changes between engine versions)
            hits = [p for p in glob.glob(os.path.join(tdir, "**", folder), recursive=True) if os.path.isdir(p)]
            src = hits[0] if hits else None
        if src is None:
            log(f"  !! no '{folder}' folder found under {tdir}; create a project from the matching template in the "
                f"Unreal launcher once, or use 'Add Feature or Content Pack' in the editor")
            rc = 1
            continue
        log(f"  copying {os.path.relpath(src, tdir)} -> Content/{folder}")
        if not DRY:
            shutil.copytree(src, dest)
    return rc


def _info_files(sub):
    for f in sorted(glob.glob(os.path.join(DATA, sub, "*", "info.json"))):
        with open(f, encoding="utf-8") as fh:
            yield json.load(fh)


def step_polyhaven(_a):
    ids = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(DATA, "pbr_src", "*", "info.json"))]
    if not ids:
        log("  !! Data/pbr_src/*/info.json missing")
        return 1
    rc = py("fetch_polyhaven.py", *ids)
    return rc or py("make_pbr.py")


def step_sketchfab(a):
    uids = [j["uid"] for j in _info_files("sketchfab") if j["uid"] not in WITHHELD_UIDS]
    log("  not fetched, origin doubtful (see CREDITS.md): " + ", ".join(WITHHELD) + "; the vehicle builder will report them as missing")
    rc = py("fetch_sketchfab.py", *uids) if uids else 0
    if a.personal:
        puids = [j["uid"] for j in _info_files("sketchfab_personal") if j["uid"] not in WITHHELD_UIDS]
        log("  --personal: fetching NonCommercial vehicles; keep your build non-commercial and credit them")
        rc = rc or py("fetch_sketchfab.py", "--personal", *puids)
    if rc == 0:
        rc = py("make_vehicles.py") or py("make_paint_variants.py")
    return rc


def step_fab(_a):
    log("  Fab assets cannot be downloaded by a script (Epic account + Fab licence). For each one:")
    log("   1. open the link, sign in, 'Add to My Library' (free)")
    log("   2. Epic Games Launcher > Library > Fab Library > the asset > 'Add to project' > GalliPoC")
    log("      (or: Unreal Editor > Window > Fab > My Library > Add to project)")
    log("   3. make sure it lands in Content/<folder> shown below (move it there in the editor if not)\n")
    for f in FAB_ASSETS:
        here = os.path.isdir(os.path.join(CONTENT, f["content"]))
        log(f"  [{'x' if here else ' '}] {f['name']}  ->  Content/{f['content']}  ({'required' if f['required'] else 'optional'})")
        log(f"      {f['url']}\n      used for: {f['used_for']}; licence: {f['licence']}")
    log("\n  Engine plugin content (already in UE 5.8, nothing to do): " + ", ".join(ENGINE_PLUGINS))
    return 0


def step_generate(_a):
    sh = shutil.which("sh") or shutil.which("bash")
    order = ["road_profile.py", "make_terrain.py", "make_meshes.py", "make_street.py", "make_vegetation.py",
             "make_props.py", "make_minimap.py", "ingest_survey.py", ("make_facade_specs.py", "20000"),
             "render_signs.py", "BLENDER_FACADES", "make_parts.py", "render_shop_signs.py", "make_clutter.py",
             "make_markings.py", "make_road_lines.py", "test_clutter.py"]
    for s in order:
        if s == "BLENDER_FACADES":
            os.makedirs(gp("Saved/Logs"), exist_ok=True)
            rc = run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(TOOLS, "blender_facades.py"), "--",
                      gp("Data/facades/index.json"), gp("Data/facades/glb"), "--parts"])
        elif isinstance(s, tuple):
            rc = py(*s)
        else:
            rc = py(s)
        if rc:
            log(f"  !! {s} failed - fix it and re-run `generate` (see Tools/README.md)")
            return rc
    _ = sh
    return 0


def step_compile(_a):
    bat = os.path.join(ue_dir(), "Engine", "Build", "BatchFiles", "Build.bat")
    return run([bat, "GalliPoCEditor", "Win64", "Development", f"-Project={UPROJECT}", "-WaitMutex"])


def step_build(_a):
    cmd = os.path.join(ue_dir(), "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe")
    logs = gp("Saved/Logs")
    os.makedirs(logs, exist_ok=True)
    if relocate():
        return 1
    for script in ("ue_import_assets.py", "ue_import_vehicles.py", "ue_build_world.py"):
        if script == "ue_build_world.py":
            move_aside(os.path.join(CONTENT, "Butwal", "L_Butwal.umap"))
        rc = run([cmd, UPROJECT, "-run=pythonscript", "-script=" + os.path.join(TOOLS, script).replace("\\", "/"),
                  "-abslog=" + os.path.join(logs, script.replace(".py", ".log")).replace("\\", "/"),
                  "-unattended", "-nop4", "-nosplash"])
        if rc:
            log(f"  !! {script} failed, see Saved/Logs/{script.replace('.py', '.log')}")
            return rc
    return 0


STEPS = {"check": step_check, "datapack": step_datapack, "templates": step_templates, "polyhaven": step_polyhaven,
         "sketchfab": step_sketchfab, "fab": step_fab, "generate": step_generate, "compile": step_compile,
         "build": step_build}
ALL = ["datapack", "templates", "fab", "compile", "build", "check"]


def main():
    global DRY
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="+", choices=list(STEPS) + ["all"])
    ap.add_argument("--release-url", default=DEFAULT_RELEASE)
    ap.add_argument("--personal", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    DRY = a.dry_run
    steps = ALL if "all" in a.steps else a.steps
    for s in steps:
        log(f"\n=== {s} ===")
        rc = STEPS[s](a)
        if rc and s != "check":
            log(f"\nStopped at step '{s}'. Fix the problem above and re-run: python scripts/setup_content.py {s}")
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
