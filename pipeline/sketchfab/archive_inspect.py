try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sketchfab
import collections
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
archive = Path(sys.argv[1]).resolve()
assert archive.is_relative_to(Path(gp(".trash/sketchfab")).resolve())
with zipfile.ZipFile(archive) as z:
    groups = collections.defaultdict(list)
    for info in z.infolist():
        groups[info.filename.casefold()].append(info)
    for path, infos in groups.items():
        if len(infos) > 1:
            print(repr(path), [(i.filename, i.is_dir(), i.file_size, i.CRC) for i in infos])
