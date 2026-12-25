"""Negative probes never write outputs. Positive generation is synthetic/TEMP only."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import sys,os,json,copy,tempfile,hashlib,struct,unittest,importlib.util
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).parent))
import character_zones as cz
import character_output_guard as guard
from character_resolution import ResolutionContext,require_resolved,PendingResolutionError
from test_character_resolution import extract
from shapely.geometry import Point,Polygon
from shapely.strtree import STRtree

EVIDENCE=[]


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch,cls.hashes=guard.pinned_sources()
        cls.ctx=ResolutionContext([],[],cz.PROFILES,cls.hashes)

    def fixture(self,mode='resolved'):
        folder=Path(tempfile.mkdtemp(prefix='galli_gate_v014_'))
        decision=self.ctx.resolve({},Point(0,0))
        if mode=='pending':decision=self.ctx.resolve({'char_type':'D1'},Point(0,0))
        if mode=='stale':decision=copy.deepcopy(decision);decision['source_hashes'][next(iter(decision['source_hashes']))]='0'*64
        spec=dict(osm_id='SYNTHETIC_OK',centroid=[0.,0.],footprint=[[-2.,-2.],[2.,-2.],[2.,2.],[-2.,2.]],frontage=[False]*4,floor_z=0.,ground_z=0.,ground_h=3.,storey_h=3.,storeys=1,seed=0,shutters=False,balconies=False,stair_head=False,parapet='none',resolution=decision)
        (folder/'spec.json').write_text(json.dumps(spec));index=[dict(osm_id=spec['osm_id'],spec=str(folder/'spec.json'))];(folder/'index.json').write_text(json.dumps(index))
        rows={'SYNTHETIC_OK':dict(char_type='D1' if mode=='pending' else None,zone_id=None,flags=[],resolution=decision),'UNSELECTED_PENDING':dict(char_type='D1',resolution=self.ctx.resolve({'char_type':'D1'},Point(10,10)))}
        (folder/'assignment.json').write_text(json.dumps(dict(batch=self.batch,buildings=rows)))
        (folder/'sentinel.txt').write_bytes(b'KEEP_ORIGINAL')
        return folder,rows,spec

    def module_parts(self):
        import types
        p=Path(__file__).parent/'make_parts.py';m=types.ModuleType('actual_parts_integration')
        # Keep the module's existing read-only building_rules path, while staging
        # its code. Installed verification naturally uses this same project path.
        m.__file__=gp("Tools/make_parts.py")
        exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),m.__dict__)
        return m

    def test_each_direct_consumer_pending_and_stale_holds_before_writes(self):
        actual=guard.require_saved_assignment
        for mode in ['pending','stale']:
            folder,rows,spec=self.fixture(mode)
            for name in ['make_meshes.py','make_parts.py','blender_facades.py']:
                with self.subTest(mode=mode,consumer=name):
                    f=extract(name,'main')
                    def fixture_guard(consumer,*args,**kwargs):return actual(consumer,folder/'assignment.json',scope_ids=['SYNTHETIC_OK'])
                    with patch.object(guard,'require_saved_assignment',side_effect=fixture_guard),patch.object(os,'makedirs') as mk:
                        with self.assertRaises(RuntimeError):f()
                        mk.assert_not_called()
                    self.assertEqual((folder/'sentinel.txt').read_bytes(),b'KEEP_ORIGINAL')
                    EVIDENCE.append(dict(consumer=name,mode=mode,held_before_output=True,probe='installed function at real early guard, fixture input only; no engine process'))

    def test_assignment_writer_pending_and_stale_preserves_original(self):
        for mode in ['pending','stale']:
            folder,rows,spec=self.fixture(mode);target=folder/'existing_assignment.json';target.write_bytes(b'ORIGINAL')
            with patch('shutil.move') as mv:
                with self.assertRaises(RuntimeError):cz.write_assign({'SYNTHETIC_OK':rows['SYNTHETIC_OK']},{},self.batch,str(target))
                mv.assert_not_called()
            self.assertEqual(target.read_bytes(),b'ORIGINAL')
            EVIDENCE.append(dict(consumer='character_zones.write_assign',mode=mode,held_before_output=True))

    def test_facade_main_pending_and_stale_stops_before_writer(self):
        for mode in ['pending','stale']:
            folder,rows,spec=self.fixture(mode);selected={'SYNTHETIC_OK':rows['SYNTHETIC_OK']}
            f=extract('make_facade_specs.py','main',dict(collect_buildings=lambda _: ([],set())))
            with patch.object(cz,'find_batch',return_value=self.batch),patch.object(cz,'assign',return_value=(selected,{})),patch.object(cz,'write_assign') as wr,patch.object(os,'makedirs') as mk,patch.object(sys,'argv',['test']):
                with self.assertRaises(RuntimeError):f()
                wr.assert_not_called();mk.assert_not_called()
            EVIDENCE.append(dict(consumer='make_facade_specs.main',mode=mode,held_before_output=True,probe='real preflight with synthetic collected rows; writer monitored, not executed'))

    def test_clutter_inputs_pending_and_stale_hold_without_emission(self):
        for mode in ['pending','stale']:
            folder,rows,spec=self.fixture(mode)
            f=extract('make_clutter.py','load_buildings',dict(character_zones=cz,FACADES=str(folder),Polygon=Polygon,STRtree=STRtree,profile_of=Mock(side_effect=AssertionError('must stop before profile'))))
            obj=type('Dummy',(),{})()
            with patch.object(cz,'load_assign',return_value=rows):
                with self.assertRaises(RuntimeError):f(obj)
            self.assertEqual(obj.specs,[])
            EVIDENCE.append(dict(consumer='make_clutter.load_buildings',mode=mode,held_before_output=True,probe='actual input loader on one synthetic spec; constructor/terrain/private masks not invoked'))

    def test_resolved_scoped_parts_generate_real_GINS_to_fresh_TEMP_only(self):
        folder,rows,spec=self.fixture();m=self.module_parts();output=folder/'FRESH_SYNTHETIC_OUTPUT'
        # The full assignment is deliberately mixed; an unselected pending row
        # must not block this resolved isolated scope or be emitted by it.
        with self.assertRaises(RuntimeError):guard.require_saved_assignment('full',folder/'assignment.json')
        m.main(folder/'index.json',output,folder/'assignment.json')
        index=json.loads((output/'index.json').read_text());counts={}
        for name,item in index.items():
            p=Path(item['ginst']);self.assertEqual(p.parent,output)
            raw=p.read_bytes();self.assertEqual(raw[:4],b'GINS');v,n=struct.unpack_from('<II',raw,4);self.assertEqual(v,1);self.assertEqual(len(raw),12+n*24);self.assertEqual(n,item['count']);counts[name]=n
        self.assertEqual(counts['window16'],4);self.assertEqual(sum(counts.values()),4)
        self.assertEqual((folder/'sentinel.txt').read_bytes(),b'KEEP_ORIGINAL')
        EVIDENCE.append(dict(consumer='make_parts.main',mode='fully_resolved_synthetic',actual_generator=True,output=str(output),GINS_files=len(index),total_instances=4,unselected_pending_not_emitted=True,files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir()}))

    def test_scoped_parts_pending_stale_and_existing_output_refused(self):
        m=self.module_parts()
        for mode in ['pending','stale']:
            folder,rows,spec=self.fixture(mode);target=folder/'NOT_CREATED'
            with self.assertRaises(RuntimeError):m.main(folder/'index.json',target,folder/'assignment.json')
            self.assertFalse(target.exists())
        folder,rows,spec=self.fixture();existing=folder/'existing';existing.mkdir();(existing/'keep').write_bytes(b'KEEP')
        with self.assertRaises(RuntimeError):m.main(folder/'index.json',existing,folder/'assignment.json')
        self.assertEqual((existing/'keep').read_bytes(),b'KEEP')
        production=Path(gp("Data/NEVER_CREATE_gate_fixture"))
        with self.assertRaises(RuntimeError):m.main(folder/'index.json',production,folder/'assignment.json')
        self.assertFalse(production.exists())

    def test_incomplete_hashes_malformed_state_and_centroid_drift_hold(self):
        folder,rows,spec=self.fixture();row=copy.deepcopy(rows['SYNTHETIC_OK']);row['resolution']['source_hashes']={next(iter(self.hashes)):next(iter(self.hashes.values()))}
        with self.assertRaises(RuntimeError):guard.require_current_provenance({'x':row},'incomplete')
        row=copy.deepcopy(rows['SYNTHETIC_OK']);row['resolution']['status']='pending'
        with self.assertRaises(RuntimeError):guard.require_current_provenance({'x':row},'state')
        with self.assertRaises(PendingResolutionError):require_resolved({'x':row},'state')
        with self.assertRaises(PendingResolutionError):cz.profile_of(row)
        spec['centroid']=[1.,0.];(folder/'spec.json').write_text(json.dumps(spec))
        with self.assertRaises(RuntimeError):guard.require_spec_index(folder/'index.json','drift',folder/'assignment.json',scoped=True)

    def test_stale_profile_and_unselected_pending_cannot_enter_scope(self):
        folder,rows,spec=self.fixture();spec['char_type']='A3';(folder/'spec.json').write_text(json.dumps(spec))
        with self.assertRaises(RuntimeError):guard.require_spec_index(folder/'index.json','profile drift',folder/'assignment.json',scoped=True)
        items=json.loads((folder/'index.json').read_text());items.append(dict(osm_id='UNSELECTED_PENDING',spec=str(folder/'spec.json')));(folder/'index.json').write_text(json.dumps(items))
        with self.assertRaises(RuntimeError):guard.require_spec_index(folder/'index.json','pending included',folder/'assignment.json',scoped=True)

    def test_fresh_resolved_assignment_writer_and_unrelated_local_edit_paths(self):
        folder,rows,spec=self.fixture();target=folder/'FRESH_RESOLVED_ASSIGNMENT.json'
        cz.write_assign({'SYNTHETIC_OK':rows['SYNTHETIC_OK']},{},self.batch,str(target))
        self.assertEqual(json.loads(target.read_text())['buildings']['SYNTHETIC_OK']['resolution']['status'],'resolved')
        workspace=Path(gp('@ws/codex_task'))
        for name in ['ue_install_seam_v003.py','ue_install_goods_capture_v007.py','ue_accuracy_install_capture_v005.py']:
            if not (workspace/name).exists():continue  # private workspace script, not published
            text=(workspace/name).read_text(encoding='utf-8-sig')
            self.assertNotIn('character_output_guard',text);self.assertNotIn('character_assign.json',text);self.assertNotIn('character_resolution',text)
        EVIDENCE.append(dict(probe='existing localized UE edit scripts inspected only',whole_city_gate_dependency=False,UE_executed=False))

    def test_partial_resolved_scope_cannot_replace_city_assignment(self):
        folder,rows,spec=self.fixture()
        with patch('shutil.move',side_effect=AssertionError('must stop before moving city assignment')) as mv:
            with self.assertRaises(PendingResolutionError):
                cz.write_assign({'SYNTHETIC_OK':rows['SYNTHETIC_OK']},{},self.batch)
            mv.assert_not_called()
        EVIDENCE.append(dict(consumer='character_zones.write_assign',mode='partial_resolved_to_city_path',held_before_output=True))


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(IntegrationTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(dict(tests=result.testsRun,success=result.wasSuccessful(),evidence=EVIDENCE),indent=2),encoding='utf-8')
    sys.exit(0 if result.wasSuccessful() else 1)
