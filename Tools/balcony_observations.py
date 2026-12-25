"""Lossless balcony observations and explicit geometry adapter (stdlib only)."""
import copy
import hashlib
import json
import re
from pathlib import Path

SCHEMA = 'galli.balcony-observation.v1'


class UnknownBalconyObservation(RuntimeError):
    pass


def normalize_balconies(value):
    """Canonical y/n/None; legacy explicit bool/yes/no supported, never truthiness."""
    if value is True:
        return 'y'
    if value is False:
        return 'n'
    if isinstance(value, str):
        token = value.strip().lower()
        if token in ('y', 'yes', 'true'):
            return 'y'
        if token in ('n', 'no', 'false'):
            return 'n'
    return None


def observation_from_row(row, source=None):
    raw = row.get('balconies')
    value = normalize_balconies(raw)
    notes = row.get('notes') or ''
    def note_field(key):
        found = re.search(r'(?:^|;\s*)' + re.escape(key) + r'=([^;]+)', notes)
        return found.group(1).strip() if found else None
    reason = ('explicit_yes' if value == 'y' else 'explicit_no' if value == 'n'
              else 'legacy_missing_field' if 'balconies' not in row
              else 'unknown_blank' if raw is None or (isinstance(raw,str) and not raw.strip())
              else 'unrecognized_preserved_as_unknown')
    prov = copy.deepcopy(source or {})
    revision_raw = note_field('evidence_revision')
    revision_match = re.match(r'(SURVEY-\d{8}-\d{3})', revision_raw or '')
    prov.update(record_id=note_field('record_id') or ('building:' + str(row.get('osm_id') or 'unknown')),
                source_id=note_field('source_id'), evidence_revision=revision_match.group(1) if revision_match else revision_raw,
                evidence_revision_raw=revision_raw, source_confidence=row.get('confidence') or None,
                sv_capture=row.get('sv_capture') or None, sv_url=row.get('sv_url') or None,
                row_payload_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest(),
                row_hash_format='UTF8 compact sorted-key JSON, no terminal newline')
    return dict(schema=SCHEMA, mode='survey_observation', value=value,
                state='unknown' if value is None else ('legacy_value' if type(raw) is bool else 'observed'), reason=reason,
                raw_value=raw, input_field_present='balconies' in row, provenance=prov)


def facade_balcony_from_override(override):
    """Return effective True/False/None plus retained observation; no guessing."""
    obs = override.get('balcony_observation')
    if obs is None:
        obs = observation_from_row(override)
    else:
        obs = copy.deepcopy(obs)
        if obs.get('schema') != SCHEMA or obs.get('value') not in ('y','n',None):
            raise UnknownBalconyObservation('invalid balcony observation schema/value')
        if 'balconies' in override and normalize_balconies(override['balconies']) != obs['value']:
            raise UnknownBalconyObservation('conflicting ingested balcony values')
    value = obs['value']
    return (True if value == 'y' else False if value == 'n' else None), obs


def estimate_observation(effective):
    if type(effective) is not bool:
        raise UnknownBalconyObservation('model estimate needs an explicit boolean')
    return dict(schema=SCHEMA,mode='model_estimate',value=None,state='unobserved_estimate',
                provenance=dict(basis='existing deterministic building_rules balcony policy'),
                effective_model_value=effective)


def balcony_geometry_enabled(spec):
    """Known observation/model switch -> bool; unknown survey state -> HOLD.

    A legacy bool remains a model switch, never a newly verified observation.
    This adapter does not grant gate eligibility or geometry placement approval.
    """
    obs = spec.get('balcony_observation')
    effective = spec.get('balconies')
    if obs is not None:
        if obs.get('schema') != SCHEMA:
            raise UnknownBalconyObservation('invalid balcony observation schema')
        if obs.get('mode') == 'model_estimate':
            if (type(effective) is not bool or obs.get('effective_model_value') is not effective
                    or obs.get('value') is not None):
                raise UnknownBalconyObservation('inconsistent explicit model estimate')
            return effective
        value = obs.get('value')
        if value not in ('y','n'):
            raise UnknownBalconyObservation('unknown balcony observation: preserve existing geometry; no inferred absence')
        if type(effective) is not bool or effective is not (value == 'y'):
            raise UnknownBalconyObservation('observation/effective balcony state conflict')
        return effective
    value = normalize_balconies(effective)
    if value is None:
        raise UnknownBalconyObservation('legacy balcony state unknown; no automatic geometry decision')
    return value == 'y'


def preflight_balcony_specs(index_path):
    """Check all selected specs BEFORE any output directory or geometry changes."""
    with Path(index_path).open(encoding='utf-8') as fh:
        index = json.load(fh)
    for item in index:
        with Path(item['spec']).open(encoding='utf-8') as fh:
            balcony_geometry_enabled(json.load(fh))
