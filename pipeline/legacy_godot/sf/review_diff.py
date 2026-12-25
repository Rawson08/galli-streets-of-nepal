try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: reconstruct a read-only review diff from the mandatory original backups.
import pathlib,difflib,json,shutil
r=pathlib.Path(gp("@ws"));p=r/'galli-prototype';b=r/'backups'
existing={
 'scripts/aircraft/aircraft.gd':'galli-prototype__scripts__aircraft__aircraft.gd_2026-10-11_pre-sf',
 'scripts/vehicle_models.gd':'vehicle_models.gd_2026-10-11_pre-sf',
 'scripts/vehicle.gd':'vehicle.gd_2026-10-11_pre-sf',
 'scripts/bike_kit.gd':'bike_kit.gd_2026-10-11_pre-sf',
 'scripts/world.gd':'world.gd_2026-10-11_pre-sf',
 'scripts/sim.gd':'sim.gd_2026-10-11_pre-sf',
 'scripts/world_cache.gd':'world_cache.gd_2026-10-11_pre-sf',
 'assets/vehicles/CREDITS.md':'vehicles_CREDITS.md_2026-10-11_pre-sf',
 'assets/aircraft/CREDITS.md':'galli-prototype__assets__aircraft__CREDITS.md_2026-10-11_pre-sf',
}
new=['scripts/aircraft/sf_models.gd','scripts/sf_bikes.gd','scripts/sf_props.gd']+[str(x.relative_to(p)).replace('\\','/') for x in (p/'tests/sf_shots').glob('*') if x.suffix in ['.gd','.tscn']]
text=''
for rel,bak in existing.items():
    assert (b/bak).exists(),bak
    old=(b/bak).read_text(encoding='utf-8').splitlines(True)
    newtext=(p/rel).read_text(encoding='utf-8').splitlines(True)
    text+=''.join(difflib.unified_diff(old,newtext,fromfile='a/'+rel,tofile='b/'+rel))+'\n'
for rel in new:
    text+=''.join(difflib.unified_diff([], (p/rel).read_text(encoding='utf-8').splitlines(True),fromfile='/dev/null',tofile='b/'+rel))+'\n'
out=r/'_bmad-output/v6/codex_jobs/sf/review_diff.txt'
if out.exists():
    dest=b/'review_diff.txt_2026-10-11_pre-sf'
    if not dest.exists():shutil.copy2(out,dest)
out.write_text(text,encoding='utf-8')
print('diff lines',text.count('\n'))
