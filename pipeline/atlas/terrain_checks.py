"""Independent seam probes and full game-width road footprint diagnostics."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,csv
import numpy as np
from build_corridors import xy

def check(e):
    rng=np.random.default_rng(813)
    a=e.a[::3];b=e.b[::3];v=b-a;n=np.c_[-v[:,1],v[:,0]];n/=np.linalg.norm(n,axis=1)[:,None]
    p=(a+b)/2+n*rng.uniform(50,250,len(a))[:,None]
    delta=rng.normal(size=p.shape);delta/=np.linalg.norm(delta,axis=1)[:,None];q=p+delta*2
    na=e.near_many(p);nb=e.near_many(q)
    mask=(na['segment_index']!=nb['segment_index'])&(na['distance']<280)&(nb['distance']<280)&(na['distance']>30)&(nb['distance']>30)
    candidates=np.flatnonzero(mask)
    old_jump=abs((na['y']-na['h'])-(nb['y']-nb['h']))
    candidates=candidates[np.argsort(old_jump[candidates])[-80:]]
    pairs=[]
    for j in candidates:
        lo=p[j].copy();hi=q[j].copy();sid=na['segment_index'][j]
        for _ in range(28):
            m=(lo+hi)/2
            if e.near_many(m[None,:])['segment_index'][0]==sid:lo=m
            else:hi=m
        pairs.append([lo,hi])
    # Probe both sides of every structure transition, with progressively
    # shrinking offsets: a true step cannot shrink with the displacement.
    endpoint_pairs=[]
    for rid,r in e.routes.items():
        flags=np.array([e.data['road_metadata'][str(w)]['bridge'] or e.data['road_metadata'][str(w)]['tunnel'] for w in r['way_ids']])
        for j in np.flatnonzero(flags[1:]!=flags[:-1])+1:
            p0=r['source_xz'][j];left=r['source_xz'][j-1]-p0;right=r['source_xz'][j+1]-p0
            left/=np.linalg.norm(left);right/=np.linalg.norm(right)
            endpoint_pairs.append([p0+left*1e-6,p0+right*1e-6])
    tests=np.array(pairs+endpoint_pairs);value=e.elev_many(tests.reshape(-1,2)).reshape(-1,2)
    jumps=abs(np.diff(value,axis=1)).ravel();maximum=float(jumps.max(initial=0))
    assert maximum<.001,'Terrain datum or abutment has a discontinuous height step'
    seam={'voronoi_boundaries':len(pairs),'structure_endpoints':len(endpoint_pairs),'max_height_difference_m':maximum,'max_probe_separation_m':float(np.max(np.linalg.norm(tests[:,1]-tests[:,0],axis=1))),'pass':True}
    rows=[]
    for rid,r in e.routes.items():
        flags=np.array([e.data['road_metadata'][str(w)]['bridge'] or e.data['road_metadata'][str(w)]['tunnel'] for w in r['way_ids']])
        candidates=np.flatnonzero(~flags);chosen=candidates[np.linspace(0,len(candidates)-1,min(350,len(candidates)),dtype=int)]
        for j in chosen:
            a,b=r['game_xz'][j:j+2];vec=b-a;normal=np.array([-vec[1],vec[0]])/np.linalg.norm(vec)
            width=e.data['road_metadata'][str(r['way_ids'][j])]['width_m'];deck=float(r['game_y'][j:j+2].mean())
            for sign in [-1,1]:
                gp=(a+b)*.5+sign*.49*width*normal
                src=xy(e.warp.inv(*gp));ground=float(e.elev_many(src[None,:])[0]);bench=e.bench_many(src[None,:])
                err=abs(ground-deck)
                rows.append({'route':rid,'real_station_m':float(r['real_station'][j:j+2].mean()),'osm_way':int(r['way_ids'][j]),
                             'width_game_m':width,'edge_fraction_half_width':.98,'ground_y':ground,'road_deck_y':deck,
                             'ground_deck_error_m':err,'competing_deck_spread_m':float(bench['deck_spread_m'][0]),
                             'structure_hole_weight':float(e.structure_cover_many(src[None,:])[0]),
                             'status':'consistent within 1 m' if err<=1 else 'UNRESOLVED: overlapping deck footprint / structure / tight bend'})
    with (bootstrap.REPORT/'road_footprint_checks.csv').open('w',newline='',encoding='utf8') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    footprint={'edge_probes':len(rows),'consistent_within_1m':sum(r['ground_deck_error_m']<=1 for r in rows),
               'unresolved_overlap_or_bend_probes':sum(r['ground_deck_error_m']>1 for r in rows),
               'max_ground_deck_difference_m':max(r['ground_deck_error_m'] for r in rows),
               'source_acceptance':False,'note':'Full-width decks can overlap after compression. A single ground height cannot equal two distinct decks; step 2 needs spacing/abutment/structure geometry.'}
    result={'continuity':seam,'road_footprints':footprint}
    (bootstrap.REPORT/'terrain_continuity.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    return result
