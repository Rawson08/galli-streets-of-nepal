"""Isolated gate regressions. No generator main/collect_buildings/private reads."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import ast
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

sys.path.insert(0,str(Path(__file__).resolve().parent))
import character_zones as cz
from character_resolution import ResolutionContext, PendingResolutionError, require_resolved
from character_output_guard import require_saved_assignment
import numpy as np
from shapely.geometry import Polygon, Point, LineString

ROOT=Path(gp(""))


def extract(name, function, extra=None):
    source=Path(__file__).parent/name
    tree=ast.parse(source.read_text(encoding='utf-8-sig'))
    node=next(x for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name==function)
    gl=dict(os=os,sys=sys,json=json,__file__=str(source),**(extra or {}))
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'),gl)
    return gl[function]


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch=cz.find_batch();cls.ctx=cz.resolution_context(cls.batch)
        cls.rows=json.loads((ROOT/'Data/character_assign.json').read_text())['buildings']
        cls.d1={k:r for k,r in cls.rows.items() if r.get('char_type')=='D1'}
        cls.specindex={r['osm_id']:r for r in json.loads((ROOT/'Data/facades/index.json').read_text())}

    def context(self,zones=(),exceptions=()):return ResolutionContext(zones,list(exceptions),cz.PROFILES)
    def record(self,kind='institution_tagged_extent',priority=400,automatic=False,**extra):
        return dict(geom=Point(0,0).buffer(10),metadata=dict(exception_id=f'EX-{kind}-{priority}',exception_kind=kind,priority=priority,role='exclude_generic_building_fill',automatic_application=automatic,**extra))

    def test_all_67_D1_rows_pending_including_naive_flag_removal(self):
        self.assertEqual(len(self.d1),67)
        for oid,row in self.d1.items():
            original=copy.deepcopy(row)
            spec=json.loads(Path(self.specindex[oid]['spec']).read_text(encoding='utf-8'))
            for flags in [row['flags'],[]]:
                r=dict(row,flags=flags);r['resolution']=self.ctx.resolve(r,Point(spec['centroid']))
                self.assertEqual(r['resolution']['status'],'pending')
                self.assertIn('reference_only_D1',r['resolution']['reasons'])
                with self.assertRaises(PendingResolutionError):cz.profile_of(r)
            self.assertEqual(original,row)

    def test_all_124_nonautomatic_records_retained_and_never_activated(self):
        original=json.loads((Path(self.batch)/'surface_exceptions.geojson').read_text(encoding='utf-8'))['features']
        records=cz.load_exceptions(self.batch);self.assertEqual(len(records),124)
        byid={r['metadata']['exception_id']:r for r in records}
        for f in original:
            r=byid[f['properties']['exception_id']]
            self.assertEqual(r['metadata'],f['properties'])
            ctx=self.context(exceptions=[r]);out=ctx.resolve({},r['geom'].representative_point())
            self.assertFalse(out['allow_new_treatment']);self.assertEqual(out['active_flags'],[])
            self.assertIn('exception_not_automatic',out['reasons'])

    def test_all_617_flagged_rows_keep_no_refill_even_if_flags_dropped(self):
        flagged={oid:r for oid,r in self.rows.items() if r.get('flags')}
        self.assertEqual(len(flagged),617)
        for oid,row in flagged.items():
            spec=json.loads(Path(self.specindex[oid]['spec']).read_text(encoding='utf-8'))
            for flags in [row['flags'],[]]:
                r=self.ctx.resolve(dict(row,flags=flags),Point(spec['centroid']))
                self.assertFalse(r['allow_new_treatment'],oid)
                self.assertEqual(r['status'],'pending',oid)
                self.assertIn('exception_not_automatic',r['reasons'],oid)

    def test_overlap_priority_retained_not_permission(self):
        one=self.record(priority=400);two=self.record('park_or_garden_surface',900)
        r=self.context(exceptions=[one,two]).resolve({},Point(0,0))
        self.assertEqual([e['priority'] for e in r['exceptions']],[900,400])
        self.assertEqual(r['status'],'pending');self.assertIn('exception_kind_overlap_unresolved',r['reasons'])

    def test_approved_exclusion_and_explicit_owner_mask_beat_precise_and_priority(self):
        e=self.record(automatic=True,approval=dict(status='approved',reference='SYNTHETIC_ONLY'))
        row=dict(precise_row=True,manual={'colour':'red','storeys':4},survey={'storeys':3},explicit_exclusions=[{'role':'owner_no_fill','priority':1}])
        before=copy.deepcopy(row);r=self.context(exceptions=[e]).resolve(row,Point(0,0))
        self.assertEqual(r['status'],'excluded');self.assertFalse(r['allow_new_treatment'])
        self.assertTrue(r['precise_record_preserved']);self.assertEqual(row,before)
        self.assertEqual(r['explicit_exclusions'][0],row['explicit_exclusions'][0])

    def test_missing_approval_unknown_role_and_legacy_flags_hold(self):
        self.assertEqual(self.context(exceptions=[self.record(automatic=True)]).resolve({},Point(0,0))['status'],'pending')
        self.assertEqual(self.context().resolve({'flags':['institution']},Point(0,0))['status'],'pending')
        e=self.record(automatic=True,approval={'status':'approved','reference':'SYNTHETIC_ONLY'});e['metadata']['role']='unimplemented_style'
        self.assertEqual(self.context(exceptions=[e]).resolve({},Point(0,0))['status'],'pending')
        with self.assertRaises(PendingResolutionError):cz.profile_of({'char_type':'D1'})
        with self.assertRaises(PendingResolutionError):cz.profile_of({'char_type':'FUTURE_TYPE'})

    def test_precise_values_preserved_in_resolved_supported_zone(self):
        row=dict(char_type='A3',precise_row=True,manual={'storeys':4,'colour':'#123456'},survey={'storeys':3})
        before=copy.deepcopy(row);r=self.context().resolve(row,Point(50,50),precise=True)
        self.assertEqual(r['status'],'resolved');self.assertTrue(r['precise_record_preserved']);self.assertEqual(row,before)
        self.assertIs(cz.profile_of(dict(row,resolution=r)),cz.PROFILES['A3'])

    def test_zone_overlap_numeric_priority_tie_and_exclusion(self):
        poly=Point(0,0).buffer(20)
        zs=[dict(zone_id='A',type_id='A3',priority=250,order=0,kind='polygon',confidence='low',geom=poly),dict(zone_id='B',type_id='A1',priority=300,order=1,kind='polygon',confidence='low',geom=poly)]
        b=dict(osm_id='SYNTHETIC',poly=Point(0,0).buffer(1),ring=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]),front=[False]*4,explicit_exclusions=[{'role':'no_fill'}])
        r,_=cz.assign([b],'IN_MEMORY_ONLY',precise={'SYNTHETIC'},context=self.context(zs))
        self.assertEqual(r['SYNTHETIC']['zone_id'],'B');self.assertEqual(r['SYNTHETIC']['resolution']['status'],'excluded')
        zs[0]['priority']=300;r,_=cz.assign([b],'IN_MEMORY_ONLY',context=self.context(zs));self.assertEqual(r['SYNTHETIC']['zone_id'],'A')

    def test_synthetic_across_barrier_and_missing_parallel_evidence_pending(self):
        poly=Polygon([(0,0),(2,0),(2,2),(0,2)]);b=dict(osm_id='SYNTHETIC',poly=poly,ring=np.array(poly.exterior.coords)[:-1],front=[False,True,False,False])
        z=dict(zone_id='ROAD',type_id='A1',priority=300,order=0,kind='roads',confidence='low',geom=LineString([(10,-10),(10,10)]))
        river=dict(geom=Polygon([(4,-10),(6,-10),(6,10),(4,10)]),metadata=dict(exception_id='RIVER',exception_kind='river_or_water_surface',automatic_application=False,priority=400,role='exclude_generic_building_fill'))
        r,_=cz.assign([b],'IN_MEMORY_ONLY',context=self.context([z],[river]));r=r['SYNTHETIC']
        self.assertEqual(r['zone_id'],'ROAD') # legacy geometry still a candidate, not approval
        self.assertIn('pending_frontage_association',r['resolution']['reasons']);self.assertFalse(r['resolution']['allow_new_treatment'])
        proof=dict(status='verified',zone_id='ROAD',reference='SYNTHETIC_ONLY',barrier_check='blocked',parallel_road_check='clear')
        row=dict(r,frontage_association=proof);self.assertFalse(self.context([z]).resolve(row,poly.centroid)['allow_new_treatment'])
        proof['barrier_check']='clear';self.assertTrue(self.context([z]).resolve(row,poly.centroid)['allow_new_treatment'])
        proof['parallel_road_check']='unknown';self.assertFalse(self.context([z]).resolve(row,poly.centroid)['allow_new_treatment'])

    def test_unzoned_fallback_preserved_without_reference_claims(self):
        r=self.context().resolve({},Point(0,0));self.assertTrue(r['allow_new_treatment'])
        self.assertIs(cz.profile_of({'resolution':r}),cz.FALLBACK)

    def test_write_assign_does_not_move_or_overwrite_pending_snapshot(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'assign.json';p.write_bytes(b'ORIGINAL')
            with self.assertRaises(PendingResolutionError):cz.write_assign({'x':{'resolution':{'status':'pending','allow_new_treatment':False}}},{},'IN_MEMORY_ONLY',str(p))
            self.assertEqual(p.read_bytes(),b'ORIGINAL')

    def test_clutter_preflight_runs_before_output_parking(self):
        f=extract('make_clutter.py','main',dict(Clutter=Mock(side_effect=PendingResolutionError('pending'))))
        with patch.object(os,'makedirs') as mk,patch('shutil.move') as mv:
            with self.assertRaises(PendingResolutionError):f()
            mk.assert_not_called();mv.assert_not_called()

    def test_clutter_legacy_spec_rechecked_before_profile_and_emission(self):
        oid=next(iter(self.d1))
        with tempfile.TemporaryDirectory() as td:
            (Path(td)/'index.json').write_text(json.dumps([self.specindex[oid]]))
            f=extract('make_clutter.py','load_buildings',dict(character_zones=cz,FACADES=td,Polygon=Polygon,STRtree=None,profile_of=Mock(side_effect=AssertionError('profile must not run'))))
            obj=type('Dummy',(),{})()
            with self.assertRaises(PendingResolutionError):f(obj)
            self.assertEqual(obj.specs,[])

    def test_facade_preflight_runs_before_assignment_specs_indexes(self):
        f=extract('make_facade_specs.py','main',dict(collect_buildings=lambda _: ([],set())))
        pending={'x':{'resolution':{'status':'pending','allow_new_treatment':False}}}
        with patch.object(cz,'find_batch',return_value='IN_MEMORY_ONLY'),patch.object(cz,'assign',return_value=(pending,{})),patch.object(cz,'write_assign') as wr,patch.object(os,'makedirs') as mk,patch.object(sys,'argv',['test']):
            with self.assertRaises(PendingResolutionError):f()
            wr.assert_not_called();mk.assert_not_called()

    def test_direct_legacy_generators_stop_before_outputs(self):
        for name in ['make_meshes.py','make_parts.py','blender_facades.py']:
            with self.subTest(name=name):
                f=extract(name,'main')
                with patch.object(os,'makedirs') as mk:
                    with self.assertRaises(RuntimeError):f()
                    mk.assert_not_called()

    def test_legacy_saved_assignment_cannot_authorize_new_assets(self):
        with self.assertRaises(RuntimeError):require_saved_assignment('TEST_ONLY')
        with self.assertRaises(PendingResolutionError):require_resolved({'legacy':{}},'TEST_ONLY')


if __name__=='__main__':unittest.main(verbosity=2)
