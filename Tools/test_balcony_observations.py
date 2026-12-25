"""Isolated field conversion/adapter tests. No production ingestion or geometry."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import sys,os,json,csv,io,ast,tempfile,hashlib,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import balcony_observations as b
import ingest_survey as ingest

ROOT=Path(gp(""))
SOURCE=Path(gp("@ws/dot_work/survey/out/batches/SURVEY-20261013-009/buildings.csv"))
IDS=['w984464136','w984464135','w984446785']
if not SOURCE.exists():  # the raw survey table (Street View links) is not published
    print("SKIP: needs the raw survey batch SURVEY-20261013-009 (not in the repo)")
    sys.exit(0)


def actual_facade_branch(override):
    p=Path(__file__).parent/'make_facade_specs.py';tree=ast.parse(p.read_text(encoding='utf-8-sig'))
    node=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and ast.unparse(n.test)=='sv'
              and 'facade_balcony_from_override' in ast.unparse(n))
    scope=dict(sv=override,facade_balcony_from_override=b.facade_balcony_from_override,
               estimate_observation=b.estimate_observation,BR={'mixed':0.},kind='mixed',style='plain',
               RULES={'balconies':{'by_zone':{}}},ctype='A1',st_i=4,roll=lambda *args:.5,oid='SYNTHETIC')
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(p),'exec'),scope)
    return scope['balconies'],scope['balcony_observation']


class BalconyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={r['osm_id']:(r,source) for r,source in ingest.source_rows([SOURCE]) if r['osm_id'] in IDS}
        cls.before=json.loads((ROOT/'Data/survey_overrides.json').read_text(encoding='utf-8'))

    def test_three_canonical_records_keep_y_n_unknown(self):
        for oid,want in zip(IDS,['y','n',None]):
            row,source=self.rows[oid];before=copy.deepcopy(row);rec=ingest.record_from_row(row,source)
            self.assertEqual(rec['balconies'],want);self.assertEqual(rec['balcony_observation']['value'],want);self.assertEqual(row,before)

    def test_canonical_provenance_hash_url_capture_and_ID_survive(self):
        for oid,(row,source) in self.rows.items():
            obs=ingest.record_from_row(row,source)['balcony_observation'];p=obs['provenance']
            self.assertEqual(p['source_file'],str(SOURCE.resolve()));self.assertEqual(p['source_file_sha256'],hashlib.sha256(SOURCE.read_bytes()).hexdigest());self.assertEqual(p['record_id'],'building:'+oid)
            self.assertEqual(p['sv_url'],row['sv_url']);self.assertEqual(p['sv_capture'],'2024-05');self.assertEqual(p['evidence_revision'],'SURVEY-20261013-007')
            self.assertTrue(p['source_id'].startswith('sv:'));self.assertEqual(p['row_payload_sha256'],hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest())

    def test_other_imported_fields_match_existing_three_override_records(self):
        for oid,(row,source) in self.rows.items():
            rec=ingest.record_from_row(row,source)
            self.assertEqual({k:v for k,v in rec.items() if k not in ('balconies','balcony_observation','ground_floor_use','ground_use_observation')},self.before[oid])

    def test_actual_facade_branch_propagates_true_false_null(self):
        for oid,want in zip(IDS,[True,False,None]):
            rec=ingest.record_from_row(*self.rows[oid]);value,obs=actual_facade_branch(rec)
            self.assertIs(value,want);self.assertEqual(obs['provenance']['record_id'],'building:'+oid)

    def test_unknown_is_not_false_or_new_negative_observation(self):
        rec=ingest.record_from_row(*self.rows['w984446785']);value,obs=actual_facade_branch(rec)
        self.assertIsNone(value);self.assertEqual(obs['state'],'unknown');self.assertEqual(obs['raw_value'],'')
        with self.assertRaises(b.UnknownBalconyObservation):b.balcony_geometry_enabled({'balconies':value,'balcony_observation':obs})

    def test_yes_no_conversion_does_not_generate_geometry(self):
        for oid,want in [('w984464136',True),('w984464135',False)]:
            value,obs=actual_facade_branch(ingest.record_from_row(*self.rows[oid]));self.assertIs(b.balcony_geometry_enabled({'balconies':value,'balcony_observation':obs}),want)

    def test_legacy_boolean_and_token_compatibility(self):
        for raw,want in [(True,'y'),(False,'n'),('Y','y'),('n','n'),(' yes ','y'),('NO','n'),('false','n'),('true','y')]:
            self.assertEqual(b.normalize_balconies(raw),want);rec=ingest.record_from_row({'osm_id':'LEGACY','balconies':raw});self.assertEqual(rec['balconies'],want)
            self.assertIs(b.balcony_geometry_enabled({'balconies':raw}),want=='y')
        self.assertEqual(b.observation_from_row({'balconies':False})['state'],'legacy_value')

    def test_legacy_missing_and_blank_stay_unknown(self):
        for row in [{'osm_id':'LEGACY'},{'osm_id':'LEGACY','balconies':None},{'osm_id':'LEGACY','balconies':'  '}]:
            rec=ingest.record_from_row(row);self.assertIsNone(rec['balconies']);value,obs=actual_facade_branch(rec);self.assertIsNone(value);self.assertEqual(obs['state'],'unknown')
        self.assertFalse(ingest.record_from_row({'osm_id':'LEGACY'})['balcony_observation']['input_field_present'])

    def test_invalid_tokens_preserve_raw_unknown(self):
        for token in ['unknown','?',0,1,[],{'bad':'value'}]:
            obs=b.observation_from_row({'balconies':token});self.assertIsNone(obs['value']);self.assertEqual(obs['raw_value'],token)

    def test_json_roundtrip_preserves_null_and_raw_provenance(self):
        rec=ingest.record_from_row(*self.rows['w984446785']);self.assertEqual(json.loads(json.dumps(rec,ensure_ascii=False)),rec);self.assertIn('"balconies": null',json.dumps(rec))

    def test_nominal_height_and_nonbuilding_legacy_behavior_unchanged(self):
        rec=ingest.record_from_row({'osm_id':'L','structure_type':'parking','storeys':'','est_height_m':'','keep_name':'yes'});self.assertTrue(rec['no_box']);self.assertTrue(rec['keep_name']);self.assertIsNone(rec['storeys'])
        self.assertNotIn('height_m',ingest.record_from_row({'storeys':'3','est_height_m':'9'}))
        self.assertEqual(ingest.record_from_row({'storeys':'3','est_height_m':'10.5'})['height_m'],10.5)

    def test_estimate_is_separate_from_observed_unknown(self):
        value,obs=actual_facade_branch(None);self.assertIsInstance(value,bool);self.assertIsNone(obs['value']);self.assertEqual(obs['mode'],'model_estimate');self.assertEqual(b.balcony_geometry_enabled({'balconies':value,'balcony_observation':obs}),value)

    def test_conflicting_or_malformed_observation_holds(self):
        obs=b.observation_from_row({'balconies':'y'})
        with self.assertRaises(b.UnknownBalconyObservation):b.facade_balcony_from_override({'balconies':'n','balcony_observation':obs})
        with self.assertRaises(b.UnknownBalconyObservation):b.balcony_geometry_enabled({'balconies':False,'balcony_observation':obs})
        with self.assertRaises(b.UnknownBalconyObservation):b.balcony_geometry_enabled({'balconies':None})

    def test_unknown_preflight_holds_before_parts_and_blender_output(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);value,obs=actual_facade_branch(ingest.record_from_row(*self.rows['w984446785']));spec=folder/'spec.json';spec.write_text(json.dumps({'balconies':value,'balcony_observation':obs}));index=folder/'index.json';index.write_text(json.dumps([{'spec':str(spec)}]));sentinel=folder/'keep';sentinel.write_bytes(b'KEEP')
            with self.assertRaises(b.UnknownBalconyObservation):b.preflight_balcony_specs(index)
            self.assertEqual(sentinel.read_bytes(),b'KEEP')
        for name in ['make_parts.py','blender_facades.py']:
            tree=ast.parse((Path(__file__).parent/name).read_text(encoding='utf-8-sig'));main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
            pre=next(n for n in ast.walk(main) if isinstance(n,ast.Call) and ast.unparse(n.func)=='preflight_balcony_specs')
            mkdir=next(n for n in ast.walk(main) if isinstance(n,ast.Call) and ast.unparse(n.func)=='os.makedirs')
            self.assertLess(pre.lineno,mkdir.lineno)
            self.assertNotIn('["balconies"] and',(Path(__file__).parent/name).read_text(encoding='utf-8-sig'))

    def test_UTF8_BOM_multiline_CSV_source_provenance(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'fixture.csv';stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=['osm_id','balconies','notes']);w.writeheader();w.writerow({'osm_id':'L','balconies':'n','notes':'first line\nsecond line'});p.write_bytes(stream.getvalue().encode('utf-8-sig'));records=list(ingest.source_rows([p]));self.assertEqual(len(records),1);self.assertEqual(records[0][1]['csv_record_ordinal'],1);self.assertEqual(records[0][0]['notes'],'first line\nsecond line');self.assertEqual(records[0][1]['source_file_sha256'],hashlib.sha256(p.read_bytes()).hexdigest())

    def test_new_canonical_assessment_preserves_values_and_geometry_hold(self):
        folder=Path(gp("@ws/dot_work/survey/out/corrections/RAJMARG-PRECISE-FRONTAGE-20261016-001"))
        self.assertEqual(hashlib.sha256((folder/'manifest.json').read_bytes()).hexdigest(),'630bc3bbd105d3cb79bce5eedd04004132d7b8d7b9207d4cd0c46be9ec92b6bb')
        for item in json.loads((folder/'manifest.json').read_text(encoding='utf-8'))['files']:
            self.assertEqual(hashlib.sha256((folder/item['path']).read_bytes()).hexdigest(),item['sha256'])
        with (folder/'frontage_assessment.csv').open(encoding='utf-8') as f:
            assessed={r['osm_id']:r for r in csv.DictReader(f)}
        for oid in IDS:
            row,src=self.rows[oid];obs=ingest.record_from_row(row,src)['balcony_observation']
            self.assertEqual(obs['value'],b.normalize_balconies(assessed[oid]['balconies_canonical']))
            self.assertEqual(assessed[oid]['preferred_exact_road_part'],'');self.assertEqual(assessed[oid]['new_geometry_authorized'],'False')


if __name__=='__main__':unittest.main(verbosity=2)
