"""Ground-floor-use observation transport only; never grants geometry eligibility."""
import copy
import hashlib
import json
import re

SCHEMA = 'galli.ground-use-observation.v1'
CATEGORIES = frozenset(('residential', 'shop', 'office', 'hotel', 'school',
                        'temple', 'vacant', 'other'))


class InvalidGroundUseObservation(ValueError):
    pass


def normalize_ground_use(raw):
    if isinstance(raw, str):
        value = raw.strip().lower()
        if value in CATEGORIES:
            return value
    return None


def observation_from_row(row, source=None):
    raw = row.get('ground_floor_use')
    value = normalize_ground_use(raw)
    notes = row.get('notes') or ''
    def note_field(key):
        match = re.search(r'(?:^|;\s*)' + re.escape(key) + r'=([^;]+)', notes)
        return match.group(1).strip() if match else None
    revision = note_field('evidence_revision')
    match = re.match(r'(SURVEY-\d{8}-\d{3})', revision or '')
    provenance = copy.deepcopy(source or {})
    provenance.update(
        record_id=note_field('record_id') or 'building:' + str(row.get('osm_id') or 'unknown'),
        source_id=note_field('source_id'),
        evidence_revision=match.group(1) if match else revision,
        evidence_revision_raw=revision,
        source_confidence=row.get('confidence') or None,
        sv_capture=row.get('sv_capture') or None, sv_url=row.get('sv_url') or None,
        row_payload_sha256=hashlib.sha256(json.dumps(
            row, sort_keys=True, ensure_ascii=False, separators=(',', ':')
        ).encode('utf-8')).hexdigest(),
        row_hash_format='UTF8 compact sorted-key JSON, no terminal newline')
    reason = ('explicit_category' if value is not None else
              'legacy_missing_field' if 'ground_floor_use' not in row else
              'unknown_blank' if raw is None or (isinstance(raw, str) and not raw.strip()) else
              'unrecognized_preserved_as_unknown')
    return dict(schema=SCHEMA, mode='survey_observation', value=value,
                state='observed' if value is not None else 'unknown', reason=reason,
                raw_value=copy.deepcopy(raw), input_field_present='ground_floor_use' in row,
                provenance=provenance)


def ground_use_spec_fields(override):
    """Lossless observation payload, independent of existing commercial/model switches.

    Legacy missing fields remain unknown. No use/style/shop-name fallback, shutter
    inference, per-field precedence change, or binding/eligibility approval here.
    """
    override = {} if override is None else override
    obs = override.get('ground_use_observation')
    if obs is None:
        obs = observation_from_row(override)
    else:
        obs = copy.deepcopy(obs)
        value = obs.get('value')
        if (obs.get('schema') != SCHEMA or 'value' not in obs or
                (value is not None and (not isinstance(value, str) or value not in CATEGORIES)) or
                obs.get('mode') != 'survey_observation' or
                obs.get('state') != ('unknown' if value is None else 'observed') or
                not isinstance(obs.get('provenance'), dict)):
            raise InvalidGroundUseObservation('invalid ground-use observation payload')
        if ('ground_floor_use' in override and
                normalize_ground_use(override['ground_floor_use']) != value):
            raise InvalidGroundUseObservation('conflicting ground-floor-use observation')
    return dict(ground_floor_use=obs['value'], ground_use_observation=obs)
