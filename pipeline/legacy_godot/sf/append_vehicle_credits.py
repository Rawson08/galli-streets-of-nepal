try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: preserve staged attribution lines verbatim and scope original CC0 credits accurately.
import pathlib, shutil
root=pathlib.Path(gp("@ws"))
p=root/'galli-prototype/assets/vehicles/CREDITS.md'
backup=root/'backups/vehicles_CREDITS.md_2026-10-11_pre-sf'
if not backup.exists():shutil.copy2(p,backup)
text=p.read_text(encoding='utf-8')
text=text.replace('All files in this folder are **original work made for Galli: Streets of Nepal**','The original root-level model, atlas and manifest files listed below are **original work made for Galli: Streets of Nepal**')
text=text.replace('No third-party meshes or textures are used. No real manufacturer badges, logos or trademarks are', 'The original root-level models use no third-party meshes or textures. Imported CC BY variants in `sf/` are credited separately below. No real manufacturer badges, logos or trademarks are')
ids=['4daaa992332f43419f85783a120cea44','89ad68e33d884b4bbefec619eae3fb70','06fac75c72ed4780a19034447c81e72c','450785278df149f6be5127fb2f911688']
source=(root/'assets_staging/sketchfab/CREDITS.md').read_text(encoding='utf-8')
blocks=source.split('\n\n')
if '## Sketchfab road variants' not in text:
 text+='\n\n## Sketchfab road variants\n\n# cx-sf\n\nAdapted geometry: normalized metres and +Z forward, extracted wheel/fork components, reduced traffic LODs, and neutral shared swatches replacing source textures, brands and operator markings. Buses retain fixed panels where the staged topology supplies no safe opening-door split. Source geometry remains CC BY 4.0; the adaptations do not change its attribution.\n\n'
 for uid in ids:
  block=next(b for b in blocks if 'UID: '+uid+'.' in b)
  text+=block.strip()+'\n\n'
p.write_text(text,encoding='utf-8')
print('SF_VEHICLE_CREDITS_DONE',len(ids))
