"""Observation transport regressions; no importer main, city output or geometry."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import ast
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ingest_survey as ingest
import ground_use_observations as g

SOURCE = Path(gp("@ws/dot_work/survey/out/batches/SURVEY-20261013-009/buildings.csv"))
SHOP_IDS = {'w984179680','w984179681','w984179683','w984179696','w984446746',
            'w984464127','w984464134','w984464143','w984464148'}
if not SOURCE.exists():  # the raw survey table (Street View links) is not published
    print("SKIP: needs the raw survey batch SURVEY-20261013-009 (not in the repo)")
    sys.exit(0)


def actual_spec_update(override, spec=None):
    path = Path(__file__).parent/'make_facade_specs.py'
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    update = next(n for n in ast.walk(tree) if isinstance(n, ast.Expr) and
                  ast.unparse(n) == 'spec.update(ground_use_spec_fields(sv))')
    scope = dict(spec={} if spec is None else spec, sv=override,
                 ground_use_spec_fields=g.ground_use_spec_fields)
    exec(compile(ast.Module(body=[update],type_ignores=[]),str(path),'exec'),scope)
    return scope['spec']


class GroundUseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={r['osm_id']:(r,p) for r,p in ingest.source_rows([SOURCE])}

    def test_all_nine_demonstrated_shop_values_reach_actual_spec_update(self):
        self.assertEqual(len(SHOP_IDS),9)
        for oid in sorted(SHOP_IDS):
            with self.subTest(oid=oid):
                row,src=self.rows[oid]
                self.assertEqual(row['ground_floor_use'],'shop')
                rec=ingest.record_from_row(row,src);spec=actual_spec_update(rec)
                self.assertEqual(rec['ground_floor_use'],'shop')
                self.assertEqual(spec['ground_floor_use'],'shop')
                self.assertEqual(spec['ground_use_observation'],rec['ground_use_observation'])

    def test_all_observed_categories_remain_distinct(self):
        for value in ['shop','residential','office','hotel','school','temple','vacant','other']:
            for raw in [value,' '+value.upper()+' ']:
                with self.subTest(raw=raw):
                    row={'osm_id':'FIXTURE','ground_floor_use':raw}
                    obs=actual_spec_update(ingest.record_from_row(row))['ground_use_observation']
                    self.assertEqual(obs['value'],value);self.assertEqual(obs['raw_value'],raw)
                    self.assertEqual(obs['state'],'observed')

    def test_unknown_does_not_become_model_prior_or_boolean(self):
        row,src=self.rows['w984179678']
        self.assertEqual(row['ground_floor_use'],'')
        rec=ingest.record_from_row(row,src)
        spec=actual_spec_update(rec,dict(kind='mixed',shutters=True))
        self.assertIsNone(spec['ground_floor_use']);self.assertEqual(spec['ground_use_observation']['state'],'unknown')
        self.assertEqual(spec['kind'],'mixed');self.assertIs(spec['shutters'],True)

    def test_unknown_blank_and_legacy_missing_remain_distinguishable(self):
        for row in [{},{'ground_floor_use':None},{'ground_floor_use':''},{'ground_floor_use':'  '}]:
            obs=actual_spec_update(ingest.record_from_row(row))['ground_use_observation']
            self.assertIsNone(obs['value']);self.assertEqual(obs['state'],'unknown')
            self.assertEqual(obs['input_field_present'],'ground_floor_use' in row)
            self.assertEqual(obs['reason'],'unknown_blank' if 'ground_floor_use' in row else 'legacy_missing_field')
        self.assertIsNone(actual_spec_update(None)['ground_floor_use'])

    def test_legacy_override_category_supported_without_invented_provenance(self):
        for raw in ['shop','residential','other']:
            spec=actual_spec_update({'ground_floor_use':raw,'sv_capture':'2024-05'})
            self.assertEqual(spec['ground_floor_use'],raw)
            self.assertIsNone(spec['ground_use_observation']['provenance']['sv_url'])
            self.assertNotIn('source_file',spec['ground_use_observation']['provenance'])

    def test_legacy_use_style_names_commercial_are_not_observations(self):
        for row in [{'use':'commercial_residential'},{'style':'glass_ACP_bazaar_RCC'},
                    {'shop_names':'legacy name'},{'commercial':True},{'commercial':False}]:
            obs=actual_spec_update(row)['ground_use_observation']
            self.assertIsNone(obs['value']);self.assertFalse(obs['input_field_present'])

    def test_invalid_categories_and_booleans_retain_raw_as_unknown(self):
        for raw in ['unknown','retail',False,True,0,1,[],{'use':'shop'}]:
            obs=actual_spec_update(ingest.record_from_row({'ground_floor_use':raw}))['ground_use_observation']
            self.assertIsNone(obs['value']);self.assertEqual(obs['raw_value'],raw)
            self.assertEqual(obs['reason'],'unrecognized_preserved_as_unknown')

    def test_exact_source_provenance_and_JSON_roundtrip(self):
        for oid in SHOP_IDS:
            row,src=self.rows[oid];obs=actual_spec_update(ingest.record_from_row(row,src))['ground_use_observation'];p=obs['provenance']
            self.assertEqual(p['source_file'],str(SOURCE.resolve()))
            self.assertEqual(p['source_file_sha256'],hashlib.sha256(SOURCE.read_bytes()).hexdigest())
            self.assertEqual(p['record_id'],'building:'+oid)
            self.assertEqual(p['sv_url'],row['sv_url']);self.assertEqual(p['sv_capture'],row['sv_capture'])
            self.assertTrue(p['source_id'].startswith('sv:'))
            self.assertEqual(p['row_payload_sha256'],hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest())
            self.assertEqual(json.loads(json.dumps(obs)),obs)

    def test_transport_does_not_mutate_input_or_shared_provenance(self):
        row,src=self.rows['w984179683'];before=copy.deepcopy((row,src))
        rec=ingest.record_from_row(row,src);saved=copy.deepcopy(rec);spec=actual_spec_update(rec)
        spec['ground_use_observation']['provenance']['sv_capture']='CHANGED'
        self.assertEqual((row,src),before);self.assertEqual(rec,saved)

    def test_two_residential_disagreements_keep_held_geometry_switches(self):
        for oid in ['w984179683','w984179696']:
            spec=dict(kind='residential',shutters=False,ground_h=3.,resolution=dict(status='pending',allow_new_treatment=False,reasons=['pending_frontage_association']))
            before=copy.deepcopy(spec);actual_spec_update(ingest.record_from_row(*self.rows[oid]),spec)
            self.assertEqual({k:spec[k] for k in before},before)
            self.assertEqual(spec['ground_floor_use'],'shop')

    def test_malformed_or_conflicting_payload_fails_without_partial_update(self):
        obs=g.observation_from_row({'ground_floor_use':'shop'})
        for change in [{'schema':'bad'},{'value':'retail'},{'value':[]},{'value':True},
                       {'state':'unknown'},{'mode':'model_estimate'},{'provenance':None}]:
            altered={**obs,**change};spec={'sentinel':'KEEP'}
            with self.assertRaises(g.InvalidGroundUseObservation):actual_spec_update({'ground_use_observation':altered},spec)
            self.assertEqual(spec,{'sentinel':'KEEP'})
        with self.assertRaises(g.InvalidGroundUseObservation):actual_spec_update({'ground_floor_use':'residential','ground_use_observation':obs})

    def test_actual_transport_is_before_spec_write_and_after_gate(self):
        path=Path(__file__).parent/'make_facade_specs.py';tree=ast.parse(path.read_text(encoding='utf-8-sig'))
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        update=next(n for n in ast.walk(main) if isinstance(n,ast.Expr) and ast.unparse(n)=='spec.update(ground_use_spec_fields(sv))')
        writes=[n.lineno for n in ast.walk(main) if isinstance(n,ast.Call) and ast.unparse(n.func)=='json.dump']
        guard=next(n.lineno for n in ast.walk(main) if isinstance(n,ast.Call) and ast.unparse(n.func)=='cz.require_resolved')
        self.assertLess(guard,update.lineno);self.assertLess(update.lineno,min(writes))


if __name__=='__main__':unittest.main(verbosity=2)
