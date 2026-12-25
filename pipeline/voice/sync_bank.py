"""Copy the generated voice bank (manifest + new/changed .ogg) into a game copy's res://assets/voice/.
usage: python -I sync_bank.py <game dir>   (e.g. <workspace>/agents_work/v6_voice)
Never deletes anything; adds a .gdignore so Godot does not import 11k clips (they are read raw at runtime)."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import os
import shutil
import sys

SRC = gp("@ws/_bmad-output/v6/voice/bank")
dst = os.path.join(sys.argv[1], "assets", "voice")
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, ".gdignore"), "w").close()
n = b = 0
for root, _dirs, files in os.walk(SRC):
    for f in files:
        if not (f.endswith(".ogg") or f == "manifest.json") or f.endswith(".tmp.ogg"):
            continue
        s = os.path.join(root, f)
        d = os.path.join(dst, os.path.relpath(s, SRC))
        if os.path.exists(d) and os.path.getsize(d) == os.path.getsize(s) and f != "manifest.json":
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)
        n += 1
        b += os.path.getsize(s)
for f in ("CREDITS.md",):
    s = os.path.join(os.path.dirname(os.path.abspath(__file__)), f)
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(dst, f))
print(f"copied {n} files, {b / 1e6:.1f} MB -> {dst}")
