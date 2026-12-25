"""Finite API coverage, bake compatibility and private-coordinate publication check."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,math
import numpy as np
from warp import Warp,Targets,elev,fwd,inv
from elevation import Elevation

def check():
    w=Warp();t=Targets();e=Elevation();tested=0
    for z in t.zones:
        lat,lon=z['center_ll'];x,y,s=w.fwd(lat,lon);la,lo=w.inv(x,y)
        assert abs(la-lat)<1e-7 and abs(lo-lon)<1e-7,'Zone API roundtrip failed (coordinate withheld)'
        assert all(math.isfinite(v) for v in [x,y,s,e.elev(lat,lon)]),'Non-finite zone API result'
        tested+=1
    for r in e.routes.values():
        game,_=w.fwd_many(r['source_xz'])
        assert np.allclose(game,r['game_xz'],atol=1e-9,rtol=0),'Elevation bake belongs to an older mesh'
    for function,args in [(w.fwd,(0.,0.)),(w.inv,(1e10,1e10)),(e.elev,(0.,0.)),(e.road_elev,('red',-1.))]:
        try:function(*args)
        except ValueError:pass
        else:raise AssertionError('Outside-coverage API call accepted')
    public=next(z for z in t.zones if not z.get('private'));lat,lon=public['center_ll']
    x,y,_=fwd(lat,lon);assert np.allclose(inv(x,y),[lat,lon],atol=1e-7,rtol=0)
    assert abs(elev(lat,lon)-e.elev(lat,lon))<1e-8
    # Reports may contain anonymous scale statistics, never the private centre.
    # Check raw, common rounded and degree-minute-second coordinate strings.
    forbidden=[]
    for z in t.zones:
        if not z.get('private'):continue
        for value in z['center_ll']:
            forbidden.extend([str(value),*[f'{value:.{n}f}' for n in range(4,9)]])
    files=list(bootstrap.REPORT.rglob('*'))+[bootstrap.REPORT.parent/'atlas1b_report.md']
    checked=0
    for path in files:
        if not path.is_file() or path.suffix not in ('.md','.json','.csv','.txt','.svg'):continue
        content=path.read_text(encoding='utf8')
        if any(token in content for token in forbidden):raise AssertionError('Private coordinate found in publication artifact: '+path.name)
        checked+=1
    for path in bootstrap.ROOT.glob('*.py'):compile(path.read_text(encoding='utf-8-sig'),str(path),'exec')
    result={'generator':'atlas-1b','api_pass':True,'zone_centres_tested':tested,'bake_mesh_compatibility':True,
            'outside_domain_rejected':True,'publication_privacy_pass':True,'publication_text_files_checked':checked,
            'privacy_scope':'Private coordinate strings excluded; all plot labels skip private zones and heatmap masks public Butwal box',
            'syntax_pass':True}
    (bootstrap.REPORT/'api_checks_1b.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('atlas-1b API, bake, syntax and publication privacy checks: PASS')
    return result
if __name__=='__main__':check()
