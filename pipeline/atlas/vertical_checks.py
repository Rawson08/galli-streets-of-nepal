"""Independent atlas 1b elevation assertions, evidence CSVs and public plots."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
from build_corridors import xy,ll
from elevation import Elevation,flagged

def write_csv(name,rows,fields=None):
    if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
    with (bootstrap.REPORT/name).open('w',newline='',encoding='utf8') as fp:
        writer=csv.DictWriter(fp,fieldnames=fields);writer.writeheader();writer.writerows(rows)

def check(diagnostic=False):
    e=Elevation();profile_stats=[];errors=[];export=json.loads((bootstrap.OUT/'corridors.json').read_text(encoding='utf8'))
    fig,axs=plt.subplots(2,2,figsize=(17,9))
    for i,(rid,r) in enumerate(e.routes.items()):
        dr=np.diff(r['real_station']);dg=np.diff(r['game_station']);dh=np.diff(r['model_height']);dy=np.diff(r['game_y'])
        real_grade=dh/dr;game_grade=dy/dg;error=np.max(np.abs(real_grade-game_grade));errors.append(error)
        assert np.all(dr>0) and np.all(dg>0),'Zero-length vertical sampling segment'
        assert error<1e-6,'Road grade increased or changed relative to inferred source profile'
        assert np.all(dh*dy>=-1e-12),'Lost real-profile climb/descent sign'
        exported=next(v for v in export['routes'] if v['id']==rid)
        assert np.allclose(np.array(exported['points_xzy'])[:,2],r['game_y'],atol=1e-9,rtol=0),'Corridor Y differs from API'
        stored=np.array(exported['points_xzy'],dtype=np.float32).astype(float)
        f32_dist=np.linalg.norm(np.diff(stored[:,:2],axis=0),axis=1)
        assert np.all(f32_dist>0),'Float32 collapsed a road segment'
        f32_grade=np.diff(stored[:,2])/f32_dist
        precision_error=float(np.max(abs(f32_grade-real_grade)))
        assert precision_error<=.01 and np.max(abs(f32_grade))<=.13,'Stored road grade exceeds 1 percentage point quantization margin'
        displacement=r['model_height']-r['unconditioned_height'];raw_dh=np.diff(r['unconditioned_height'])
        indices=np.linspace(0,len(dr)-1,160,dtype=int)
        for j in indices:
            station=(r['real_station'][j]+r['real_station'][j+1])*.5
            assert abs(e.road_elev(rid,station)-(r['game_y'][j]+r['game_y'][j+1])*.5)<1e-8
        profile_stats.append({'route':rid,'samples':len(dr)+1,'grade_error_max':float(error),
                              'max_abs_real_inferred_grade':float(np.max(abs(real_grade))),
                              'max_abs_game_grade':float(np.max(abs(game_grade))),
                              'positive_segments':int((dh>1e-5).sum()),'negative_segments':int((dh<-1e-5).sum()),
                              'float32_grade_error_max':precision_error,'float32_max_abs_grade':float(np.max(abs(f32_grade))),
                              'float32_lost_nonzero_increments':int(((dy!=0)&(np.diff(stored[:,2])==0)).sum()),
                              'conditioning_max_height_change_m':float(np.max(abs(displacement))),
                              'conditioning_rms_height_change_m':float(np.sqrt(np.mean(displacement**2))),
                              'conditioning_raw_sign_reversals':int((raw_dh*dh<0).sum()),
                              'pass':True,'source_status':'Conditioned engineering proxy, not surveyed real road surface'})
        color='#dc3741' if rid=='red' else '#803bcb'
        axs[i,0].plot(r['real_station']/1000,r['dem_height'],lw=.7,color='gray',alpha=.6,label='DEM surface (terrain)')
        axs[i,0].plot(r['real_station']/1000,r['model_height'],color=color,lw=1,label='Conditioned engineering proxy (unverified)')
        axs[i,1].plot(r['game_station']/1000,r['game_y'],color=color,lw=1,label='Game road deck/floor')
        for ax,title,label in [(axs[i,0],rid.title()+' real profile','Real station (km)'),(axs[i,1],rid.title()+' game profile','Game station (km)')]:
            ax.set_title(title);ax.set_xlabel(label);ax.set_ylabel('Elevation (m)');ax.grid(alpha=.2);ax.legend(fontsize=8)
        for wp in exported['waypoints']:
            if wp['name'] in ['Nagdhunga tunnel','Mugling','Daunne','Tansen','Siddhababa']:
                for ax,station,height in [(axs[i,0],wp['real_cumulative_m']/1000,float(np.interp(wp['real_cumulative_m'],r['real_station'],r['model_height']))),
                                          (axs[i,1],wp['game_cumulative_m']/1000,float(np.interp(wp['real_cumulative_m'],r['real_station'],r['game_y'])))]:
                    ax.annotate(wp['name'],(station,height),xytext=(3,12),textcoords='offset points',fontsize=7)
    fig.suptitle('Galli: Streets of Nepal · conditioned proxy grades preserved; actual road survey unresolved')
    fig.tight_layout();fig.savefig(bootstrap.REPORT/'road_elevation_profiles.png',dpi=160);plt.close(fig)
    crossings=[];model_errors=[];omitted=0
    for source in e.data['bridge_river_crossings']:
        p=np.array(source['source_xz']);near=e.near_many(p[None,:]);terrain=e.elev(*source['lat_lon']);deck=float(near['y'][0]);real_model=float(near['h'][0]-source['river_dem_m'])
        game_clear=deck-terrain;err=abs(game_clear-real_model);active=near['distance'][0]<1.
        row={k:source[k] for k in ['bridge_way','river_way','bridge_name','river_name','river_dem_m','deck_dem_endpoint_estimate_m','real_clearance_estimate_m','provisional_uplift_m','osm_layer','source_verified','evidence_status']}
        row.update(routes='|'.join(source['routes']),model_clearance_m=real_model if active else None,game_deck_y=deck if active else None,
                   game_river_y=terrain if active else None,game_clearance_m=game_clear if active else None,
                   clearance_preservation_error_m=err if active else None,active_corridor_crossing=bool(active),
                   source_acceptance='UNRESOLVED: no measured metric deck/river clearance')
        if active:
            assert err<1e-6,'Bridge/river model clearance changed in game'
            assert game_clear>=3.-1e-6,'Bridge model deck does not clear its river'
            model_errors.append(err)
        else:omitted+=1;row['evidence_status']='bridge way crosses river outside the routed portion; no active corridor deck'
        crossings.append(row)
    for s in e.data['structures']:
        if s['kind']=='bridge' and not s['crossings']:
            crossings.append({'bridge_way':s['osm_way_id'],'river_way':None,'bridge_name':s['name'],'routes':'|'.join(s['routes']),
                              'source_verified':False,'evidence_status':'no mapped river intersection','source_acceptance':'UNRESOLVED: missing mapped waterway'})
    write_csv('bridge_river_clearances.csv',crossings)
    active=[r for r in crossings if r.get('active_corridor_crossing')]
    fig,ax=plt.subplots(figsize=(16,6));xx=np.arange(len(active))
    ax.scatter(xx,[r['real_clearance_estimate_m'] for r in active],s=13,color='gray',label='Unverified DEM abutment estimate')
    ax.scatter(xx,[r['game_clearance_m'] for r in active],s=20,color='#3498aa',label='Game model (provisional floor 3 m where unresolved)')
    ax.axhline(0,color='black',lw=.8);ax.set_xlabel('Every routed OSM bridge/river crossing (see CSV for IDs)');ax.set_ylabel('Clearance (m)')
    ax.set_title('Bridge clearances · model preserves its source estimate/margin; actual metric clearance unverified');ax.grid(alpha=.2);ax.legend();fig.tight_layout()
    fig.savefig(bootstrap.REPORT/'bridge_clearances.png',dpi=160);plt.close(fig)
    # Road-neighbourhood residuals tested against the actual DEM and independently
    # projected reference road, not a second copy of the elevation formula.
    residuals=[];biases=[];spreads=[];bed_errors=[];rng=np.random.default_rng(1101)
    for r in e.routes.values():
        indices=rng.choice(len(r['source_xz']),200,replace=False);roadp=r['source_xz'][indices]
        probes=roadp+rng.uniform(-180,180,size=roadp.shape);near=e.reference_many(probes);bench=e.bench_many(probes)
        game=e.elev_many(probes);realh=np.array([e.dem.sample(*ll(p)) for p in probes])
        full_residual=(bench['weight']<1e-10)&(near['distance']<=300)
        residuals.extend(abs((game-near['y'])-(realh-near['h']))[full_residual])
        biases.extend(abs(near['nearest_datum_bias_m']));spreads.extend(near['datum_spread_m'])
        source_near=e.near_many(roadp);surface=e.elev_many(roadp);ordinary=~source_near['structure']
        bed_errors.extend(abs(surface[ordinary]-source_near['y'][ordinary]))
    assert max(bed_errors)<1e-5,'Ordinary road center bed does not sit at road level'
    assert max(residuals,default=0)<1e-6,'Nearby DEM residual changed relative to continuous blended road datum'
    # Local core samples outside the corridor influence: constant datum must
    # reproduce actual DEM differences. A road overlap is explicitly recorded.
    cores=[]
    for i,z in enumerate(e.targets.zones):
        if z['kind'] not in ('site','city'):continue
        center=e.targets.centers[i];angles=np.linspace(0,2*np.pi,17)[:-1]
        radius=min(100,z['radius_m']*.25);pp=center+radius*np.c_[np.cos(angles),np.sin(angles)]
        if i in e.targets.polys:pp=np.array([p for p in pp if e.targets.polys[i].contains(Point(p))])
        if len(pp)<2:continue
        near=e.near_many(pp);eligible=(near['distance']>=e.data['road_fade_end_m'])&(e.bench_many(pp)['weight']<1e-10)
        # Overlapping patch transitions can add a datum gradient. Only sample
        # points for which this zone is the final full-strength local core.
        values=e.elev_many(pp);heights=np.array([e.dem.sample(*ll(p)) for p in pp]);offset=values-heights
        err=float(np.ptp(offset[eligible])) if eligible.sum()>1 else None
        name='Private zone (coordinate withheld)' if z.get('private') else z['id']
        cores.append({'zone':name,'samples':len(pp),'offroad_samples':int(eligible.sum()),'core_residual_range_m':err,
                      'road_overlap_priority':bool((~eligible).any()),'pass':err is None or err<1e-6})
    assert all(r['pass'] for r in cores),'Off-road local 1:1 core has a varying datum'
    real=json.loads((bootstrap.OUT/'corridors_real.json').read_text(encoding='utf8'))
    structures=[]
    for rec in e.data['structures']:
        if rec['kind']!='tunnel':continue
        for rid in rec['routes']:
            r=e.routes[rid];indices=np.flatnonzero(r['way_ids']==rec['osm_way_id']);pts=np.unique(np.r_[indices,indices+1])
            cover=r['dem_height'][pts]-r['model_height'][pts];nr=e.near_many(r['source_xz'][pts])
            actual=e.elev_many(r['source_xz'][pts])-r['game_y'][pts];err=float(np.max(abs(cover-actual)))
            full=e.structure_cover_many(r['source_xz'][pts])>1.-1e-10
            fullerr=float(np.max(abs(cover[full]-actual[full]),initial=0))
            assert fullerr<1e-6,'Interior tunnel surface/road proxy cover changed'
            positive=cover[1:-1] if len(cover)>2 else cover
            structures.append({'kind':'tunnel','osm_way':rec['osm_way_id'],'route':rid,'name':rec['name'],
                'min_interior_dem_cover_m':float(positive.min()),'max_dem_cover_m':float(cover.max()),'cover_preservation_error_m':fullerr,'portal_blend_max_change_m':err,
                'estimated_geometric_consistency':bool(positive.min()>=-1.),'source_verified':False,'status':'portal interpolation; cover unverified by survey'})
    seen=set()
    for route in real['routes']:
        r=e.routes[route['id']]
        for i,edge in enumerate(route['segments']):
            if not flagged(edge['tags'],'cutting') or edge['way'] in seen:continue
            seen.add(edge['way']);a,b=r['segment_ranges'][i];j=(a+b)//2;p=r['source_xz'][j]
            normal=np.array([-(r['source_xz'][min(j+1,len(r['source_xz'])-1),1]-p[1]),r['source_xz'][min(j+1,len(r['source_xz'])-1),0]-p[0]])
            normal/=max(np.linalg.norm(normal),1e-12);sides=np.array([p+normal*100,p-normal*100]);near=e.near_many(sides)
            terrain=e.elev_many(sides);height=np.array([e.dem.sample(*ll(v)) for v in sides]);err=float(np.max(abs((terrain-near['y'])-(height-near['h']))))
            # Surveyed cut faces are not available; expose blending/bench bias.
            structures.append({'kind':'cutting','osm_way':edge['way'],'route':route['id'],'name':edge['tags'].get('name',''),
                'side_a_real_relative_m':float(height[0]-near['h'][0]),'side_b_real_relative_m':float(height[1]-near['h'][1]),
                'residual_preservation_error_m':err,'source_verified':False,'status':'DEM relative terrain; cut faces below pixel resolution'})
    write_csv('tunnels_cuttings.csv',structures)
    # Named road/gorge probes retain signed height relationships at the source.
    rivers=json.loads((bootstrap.OUT/'rivers_real.json').read_text(encoding='utf8'))['data']
    lines=[LineString([xy(p) for p in r['ll']]) for r in rivers];tree=STRtree(lines);features=[]
    for name,rid in [('Siddhababa','red'),('Mugling','red'),('Benighat','purple'),('Daunne','purple')]:
        route=next(v for v in real['routes'] if v['id']==rid);p=xy(route['waypoints'][name]['ll']);j=int(tree.nearest(Point(p)));riverpoint=np.array(lines[j].interpolate(lines[j].project(Point(p))).coords[0])
        near=e.near_many(riverpoint[None,:]);height=e.dem.sample(*ll(riverpoint));terrain=e.elev_many(riverpoint[None,:])[0]
        relative=height-near['h'][0];game_relative=terrain-near['y'][0]
        if near['distance'][0]<=300.:
            assert relative<0 and game_relative<0,'Named gorge does not remain below its road'
        features.append({'place':name,'river_way':rivers[j]['osm_id'],'road_distance_m':float(near['distance'][0]),
                         'real_river_relative_m':float(relative),'game_river_relative_m':float(game_relative),'residual_bias_m':float(game_relative-relative),'nearby_1to1':bool(abs(relative-game_relative)<1e-6)})
        for direction in [np.array([1.,0.]),np.array([-1.,0.]),np.array([0.,1.]),np.array([0.,-1.])]:
            side=p+direction*250.;near=e.near_many(side[None,:]);h=e.dem.sample(*ll(side));rel=h-near['h'][0]
            if rel>10 and near['distance'][0]<=300:
                game_rel=e.elev_many(side[None,:])[0]-near['y'][0]
                features.append({'place':name+' hillside','real_relative_m':float(rel),'game_relative_m':float(game_rel),'residual_bias_m':float(game_rel-rel),'above_road':bool(game_rel>0),'nearby_1to1':bool(abs(game_rel-rel)<1e-6)});break
    (bootstrap.REPORT/'vertical_feature_checks.json').write_text(json.dumps(features,indent=2),encoding='utf8')
    from terrain_checks import check as terrain_check
    terrain=terrain_check(e)
    return {'model_pass':True,'source_clearance_acceptance':False,'source_elevations_surveyed':False,
            'profiles':profile_stats,'nearby_blended_residual_error_max_m':float(max(residuals,default=0)),
            'nearest_road_datum_bias_max_m':float(max(biases,default=0)),'road_datum_spread_max_m':float(max(spreads,default=0)),
            'ordinary_center_bed_error_max_m':float(max(bed_errors,default=0)),'local_cores':cores,
            'bridge_ways':sum(s['kind']=='bridge' for s in e.data['structures']),
            'river_crossings':len(e.data['bridge_river_crossings']),'active_crossings':len(active),'offroute_crossings':omitted,
            'bridges_missing_river':sum(s['kind']=='bridge' and not s['crossings'] for s in e.data['structures']),
            'bridge_model_clearance_error_max_m':float(max(model_errors,default=0)),
            'bridge_provisional_uplifts':sum(s['provisional_uplift_m']>0 for s in e.data['structures']),
            'tunnel_and_cutting_checks':structures,'terrain_checks':terrain,
            'local_road_overlap_policy':'Road grade and full game-width benches take priority; competing nearby road datums blend continuously. Exact local city rises, road grades and overlapping road footprints cannot all hold under compression.'}
