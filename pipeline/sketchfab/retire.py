# cx-sketchfab
"""Quarantine a discovered game rip without deleting anything or touching the game."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import argparse
import json
import re
import shutil
import time
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--root", required=True)
p.add_argument("--uid", required=True)
p.add_argument("--record", required=True)
p.add_argument("--reason", default="Author explicitly says model ripped from Squad; CC-BY upload label does not establish permission for the original game asset.")
args = p.parse_args()
root = Path(args.root).resolve()
assert root == Path(gp("@ws/assets_staging/sketchfab")).resolve()
assert re.fullmatch("[0-9a-f]{32}", args.uid)
target = (root / args.uid).resolve()
assert target.parent == root and target.is_dir()
retired_root = Path(gp(".trash/sketchfab")).resolve()
assert retired_root.is_relative_to(Path(gp(".trash")).resolve())
retired_root.mkdir(parents=True, exist_ok=True)
destination = retired_root / (args.uid + "-game-rip-" + str(time.time_ns()))
shutil.move(str(target), str(destination))
record = {"marker": "# cx-sketchfab", "uid": args.uid, "status": "rejected_quarantined", "reason": args.reason, "quarantine_path": str(destination)}
Path(args.record).write_text(json.dumps(record, indent=2), encoding="utf-8")
print("Quarantined", args.uid, "without deletion")
