try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: exact attribution copied from the staging credit registry.
import pathlib, shutil
root=pathlib.Path(gp("@ws"))
p=root/'galli-prototype/assets/vehicles/CREDITS.md'
backup=root/'backups/assets__vehicles__CREDITS.md_2026-10-11_pre-sf'
# Existing original is preserved by vehicle agent; do not overwrite it.
if not backup.exists():shutil.copy2(p,backup)
source=(root/'assets_staging/sketchfab/CREDITS.md').read_text(encoding='utf-8')
text=p.read_text(encoding='utf-8')
text+='\n## Sketchfab rooftop and shop-front props\n\n# cx-sf\n\nAdapted with ground origins, metre scale and neutral materials removing source branding.\nRooftop tanks retain existing world placements and colliders; LPG retains dynamic-prop behavior.\n\n'
for uid in ['b4de261f3ad94b1c8d91070fbdca3d08','52c926f621ff4d61a2fb66a9160b3c91','d0543f928aea4cf592e31d7cce9d1bd5']:
    block=next(b for b in source.split('\n\n') if uid in b)
    assert uid not in text
    text+=block+'\n\n'
p.write_text(text,encoding='utf-8',newline='\n')
