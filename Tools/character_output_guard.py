"""Non-writing standard-library guards; scoped output never releases pending IDs."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import hashlib
import json
from pathlib import Path

ASSIGNMENT = gp("Data/character_assign.json")
CHARACTER_ROOT = Path(gp("@ws/dot_work/survey/out/character"))
PROJECT_ROOT = Path(gp(""))


def pinned_sources():
    batches = sorted((p for p in CHARACTER_ROOT.glob('CHARACTER-*')
                      if (p/'READY.json').is_file() and (p/'zones.csv').is_file()), reverse=True)
    if not batches:
        raise RuntimeError('character gate: no current READY batch')
    batch = batches[0].resolve()
    names = ['zones.csv', 'types.csv', 'notes.md', 'surface_exceptions.geojson', 'READY.json']
    paths = [batch/n for n in names] + sorted(batch.glob('*_osm_sanitized.json'))
    hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    return batch.name, hashes


def require_current_provenance(rows, consumer, batch=None):
    current, hashes = pinned_sources()
    if batch is not None and batch != current:
        raise RuntimeError(f'{consumer}: assignment batch is not current; held')
    if not rows:
        raise RuntimeError(f'{consumer}: empty scope cannot authorize replacement')
    for row in rows.values():
        r = row.get('resolution') or {}
        if (r.get('schema') != 'galli.character-resolution.v1'
                or r.get('status') != 'resolved' or r.get('allow_new_treatment') is not True):
            raise RuntimeError(f'{consumer}: legacy/pending/excluded resolution; held before output')
        if r.get('source_hashes') != hashes:
            raise RuntimeError(f'{consumer}: incomplete/stale source provenance; held before output')
    return rows


def require_saved_assignment(consumer, path=None, scope_ids=None):
    obj = json.loads(Path(path or ASSIGNMENT).read_text(encoding='utf-8'))
    rows = obj.get('buildings', {})
    if scope_ids is not None:
        ids = set(scope_ids)
        if not ids or not ids.issubset(rows):
            raise RuntimeError(f'{consumer}: empty/missing scoped IDs; held')
        rows = {oid: rows[oid] for oid in sorted(ids)}
    return require_current_provenance(rows, consumer, obj.get('batch'))


def require_spec_index(index_path, consumer, assignment_path=None, scoped=False):
    items = json.loads(Path(index_path).read_text(encoding='utf-8'))
    ids = [i['osm_id'] for i in items]
    if not ids or len(ids) != len(set(ids)):
        raise RuntimeError(f'{consumer}: empty/duplicate spec scope; held')
    rows = require_saved_assignment(consumer, assignment_path, ids if scoped else None)
    for item in items:
        spec = json.loads(Path(item['spec']).read_text(encoding='utf-8'))
        row = rows.get(item['osm_id'])
        if (not row or spec.get('osm_id') != item['osm_id']
                or spec.get('zone_id') != row.get('zone_id')
                or spec.get('char_type') != row.get('char_type')
                or spec.get('resolution') != row.get('resolution')):
            raise RuntimeError(f'{consumer}: stale/unresolved spec; preserve existing assets')
        point = spec.get('resolution', {}).get('subject_point_EN_m')
        centre = spec.get('centroid')
        if (not isinstance(point, list) or not isinstance(centre, list)
                or len(point) != 2 or len(centre) != 2
                or any(abs(a-b) > 1e-6 for a, b in zip(point, centre))):
            raise RuntimeError(f'{consumer}: resolution/spec centroid mismatch; held')
    return rows


def require_fresh_scope_output(path):
    target = Path(path).resolve()
    if target == PROJECT_ROOT.resolve() or PROJECT_ROOT.resolve() in target.parents:
        raise RuntimeError('bounded output must be outside the production project')
    if target.exists():
        raise RuntimeError('bounded output must be fresh; existing output is preserved')
    return target
