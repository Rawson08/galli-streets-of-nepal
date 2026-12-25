"""Fail-closed character consumer decisions. No generators or filesystem writes.

These decisions govern NEW generated treatment, never deletion/replacement of an
existing asset. A source reference/selector is not asset eligibility approval.
"""
import copy
import hashlib
import json
from pathlib import Path

import shapely
from shapely.geometry import Point, shape
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer

SCHEMA = 'galli.character-resolution.v1'


class PendingResolutionError(RuntimeError):
    pass


def require_resolved(rows, consumer):
    """Preflight the WHOLE operation before any production output/index write."""
    blocked = {oid: r.get('resolution', {}).get('status', 'pending') for oid, r in rows.items()
               if (r.get('resolution', {}).get('allow_new_treatment') is not True
                   or r.get('resolution', {}).get('status') != 'resolved'
                   or r.get('resolution', {}).get('schema') != SCHEMA)}
    if blocked:
        counts = {s: list(blocked.values()).count(s) for s in sorted(set(blocked.values()))}
        raise PendingResolutionError(
            f'{consumer}: held before output: {len(blocked)} unresolved/excluded records '
            f'{counts}. Existing assets/assignments stay intact. Review an output-only '
            'candidate manifest; do not regenerate or substitute generic fallback.')


class ResolutionContext:
    def __init__(self, zones, exceptions, known_profiles, source_hashes=None):
        self.zones = {z['zone_id']: z for z in zones}
        self.exceptions = exceptions
        self.known_profiles = frozenset(known_profiles)
        self.source_hashes = dict(source_hashes or {})
        self.tree = STRtree([e['geom'] for e in exceptions])

    @classmethod
    def from_batch(cls, batch, zones, known_profiles, anchor):
        batch = Path(batch)
        p = batch / 'surface_exceptions.geojson'
        records = []
        hashes = {}
        for name in ['zones.csv', 'types.csv', 'notes.md', 'surface_exceptions.geojson', 'READY.json']:
            q = batch / name
            if q.exists():
                hashes[str(q)] = hashlib.sha256(q.read_bytes()).hexdigest()
        for q in sorted(batch.glob('*_osm_sanitized.json')):
            hashes[str(q)] = hashlib.sha256(q.read_bytes()).hexdigest()
        tr = Transformer.from_crs(4326, 32644, always_xy=True)

        def local(x, y, z=None):
            e, n = tr.transform(x, y)
            # shapely.ops.transform may pass sequences or scalars.
            import numpy as np
            return np.asarray(e) - anchor[0], np.asarray(n) - anchor[1]

        if p.exists():
            for f in json.loads(p.read_text(encoding='utf-8'))['features']:
                records.append(dict(metadata=copy.deepcopy(f['properties']),
                                    geom=shapely.make_valid(transform(local, shape(f['geometry'])))))
        return cls(zones, records, known_profiles, hashes)

    def resolve(self, row, point, precise=False, explicit_exclusions=None):
        """Retain evidence; withhold NEW output if association/approval is unknown.

        Priority orders audit evidence, not permission. Explicit exclusions win
        independently of numeric priority; precise rows are retained, never lifted.
        """
        row = copy.deepcopy(row)
        reasons = []
        exclusions = copy.deepcopy(explicit_exclusions if explicit_exclusions is not None
                                   else row.get('explicit_exclusions', []))
        zone = self.zones.get(row.get('zone_id'))
        zone_meta = {k: copy.deepcopy(v) for k, v in (zone or {}).items() if k != 'geom'}
        matches = []
        for k in self.tree.query(point):
            e = self.exceptions[int(k)]
            if e['geom'].covers(point):
                matches.append(copy.deepcopy(e['metadata']))

        def priority(m):
            n = m.get('priority')
            return float(n) if isinstance(n, (int, float)) and not isinstance(n, bool) else float('-inf')

        matches.sort(key=lambda m: (-priority(m), str(m.get('exception_id', ''))))
        if exclusions:
            reasons.append('explicit_exclusion')
        for m in matches:
            if m.get('automatic_application') is not True:
                reasons.append('exception_not_automatic')
            elif not (isinstance(m.get('approval'), dict)
                      and m['approval'].get('status') == 'approved'
                      and m['approval'].get('reference')):
                reasons.append('exception_approval_missing')
            elif m.get('role') == 'exclude_generic_building_fill':
                exclusions.append(dict(source_id=m.get('exception_id'), role=m['role'],
                                       priority=m.get('priority'), approval=m['approval']))
                reasons.append('approved_exclusion')
            else:
                reasons.append('unsupported_exception_role')
        if len({m.get('exception_kind') for m in matches}) > 1:
            reasons.append('exception_kind_overlap_unresolved')
        flags = row.get('flags') or row.get('zone_flags') or []
        if flags and not matches:
            reasons.append('legacy_exception_flags_without_provenance')
        key = row.get('char_type')
        if zone and zone.get('type_id') == 'D1':
            reasons.append('reference_only_D1')
        if key is not None and key not in self.known_profiles:
            reasons.append('reference_only_D1' if key == 'D1' else 'unsupported_profile')
        if row.get('zone_id') and zone is None:
            reasons.append('zone_not_in_pinned_batch')
        if zone and zone.get('kind') == 'roads':
            proof = row.get('frontage_association') or {}
            approved = (proof.get('status') == 'verified'
                        and proof.get('zone_id') == row['zone_id']
                        and bool(proof.get('reference'))
                        and proof.get('barrier_check') == 'clear'
                        and proof.get('parallel_road_check') == 'clear')
            if not approved:
                reasons.append('pending_frontage_association')
        status = 'excluded' if exclusions else ('pending' if reasons else 'resolved')
        return dict(schema=SCHEMA, status=status, allow_new_treatment=status == 'resolved',
                    subject_point_EN_m=[float(point.x), float(point.y)],
                    reasons=sorted(set(reasons)), source_hashes=self.source_hashes,
                    zone=zone_meta, exceptions=matches, explicit_exclusions=exclusions,
                    legacy_flags_preserved=copy.deepcopy(flags), active_flags=[],
                    frontage_association=copy.deepcopy(row.get('frontage_association')),
                    precise_record_preserved=bool(precise or row.get('precise_row')),
                    precise_precedence='Existing explicit survey/correction fields and eligibility masks remain intact; pending is not permission to replace them.',
                    existing_assets_action='preserve_unchanged',
                    priority_policy='Retained and ordered for review; never grants approval or lifts an exclusion.')
