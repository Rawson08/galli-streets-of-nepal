"""Atlas 1b terrain and separate road decks; offline, source confidence explicit.

Road potential: dY = dH_model * ds_game / ds_real (piecewise linear).
Near road: Y_terrain = H_DEM + continuous weighted mean(Y_road-H_model).
Sites/cities: Y_local = Y_anchor + H_DEM - H_DEM(anchor).
Smoothstep blends local patches and 300..900 m road bands to 0.004 relief.
DEM-derived bridge/tunnel profiles are estimates, never surveyed elevations.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json, math
import heapq
import numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely.strtree import STRtree
from shapely import points, distance, contains_xy
from build_corridors import xy,ll
from fetch_dem import DEM
from warp import Warp,Targets
from road_metadata import road_fields
OUT=bootstrap.OUT

def smooth(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)

def flagged(tags,key):return tags.get(key) not in (None,'no','0','false')

def intersections(geometry):
    if geometry.is_empty:return []
    if geometry.geom_type=='Point':return [geometry]
    if geometry.geom_type=='MultiPoint':return list(geometry.geoms)
    if geometry.geom_type=='LineString':return [geometry.interpolate(.5,normalized=True)]
    if hasattr(geometry,'geoms'):return [p for g in geometry.geoms for p in intersections(g)]
    return []

def condition_network(arrays,structures):
    """DEM is terrain, so condition its road proxy without 100% grade spikes.

    Solve a metric graph smoothing objective, then apply Lipschitz envelopes.
    All route copies share nodes before smoothing, preserving the Mugling fork.
    Bridge lower bounds and tunnel portal-interpolated floors stay constraints.
    The 12% cap is an explicit engineering proxy, NOT a measured real-road cap.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    node_map={};route_nodes={};height=[];counts=[];lower=[];upper=[];edges={}
    for rid in ['red','purple']:
        p=arrays[rid+'_source_xz'];hh=arrays[rid+'_model_height'];ways=arrays[rid+'_way_ids'];ids=[]
        for j,point in enumerate(p):
            key=tuple(point.round(6))
            if key not in node_map:
                node_map[key]=len(height);height.append(0.);counts.append(0);lower.append(-np.inf);upper.append(np.inf)
            n=node_map[key];ids.append(n);height[n]+=hh[j];counts[n]+=1
            incident=ways[max(0,j-1):min(len(ways),j+1)]
            for way in incident:
                rec=structures.get(int(way))
                if rec is None:continue
                if rec['kind']=='bridge':lower[n]=max(lower[n],hh[j])
                if rec['kind']=='tunnel':lower[n]=max(lower[n],hh[j]);upper[n]=min(upper[n],hh[j])
        route_nodes[rid]=np.array(ids)
        for a,b,d in zip(ids[:-1],ids[1:],np.diff(arrays[rid+'_real_station'])):
            if a==b:raise ValueError('Road sample collapsed in source graph')
            key=tuple(sorted((a,b)));edges[key]=min(edges.get(key,np.inf),d)
    h=np.array(height)/counts;n=len(h);mass=np.zeros(n);adj=[[] for _ in range(n)];rows=[];cols=[];values=[]
    cap=.12;sigma=60.
    for (a,b),d in edges.items():
        mass[a]+=d*.5;mass[b]+=d*.5;adj[a].append((b,cap*d));adj[b].append((a,cap*d))
        wt=sigma*sigma/d;rows.extend([a,b,a,b]);cols.extend([a,b,b,a]);values.extend([wt,wt,-wt,-wt])
    rows.extend(range(n));cols.extend(range(n));values.extend(mass)
    smoothed=spsolve(coo_matrix((values,(rows,cols)),shape=(n,n)).tocsc(),mass*h)
    def envelope(initial):
        result=np.array(initial,dtype=float);heap=[(v,i) for i,v in enumerate(result) if np.isfinite(v)];heapq.heapify(heap)
        while heap:
            val,a=heapq.heappop(heap)
            if val!=result[a]:continue
            for b,cost in adj[a]:
                v=val+cost
                if v<result[b]:result[b]=v;heapq.heappush(heap,(v,b))
        return result
    low=-envelope(-np.array(lower));high=envelope(upper)
    if np.any(low>high+1e-6):raise ValueError('Structure source bounds cannot fit provisional 12% road profile')
    proxy=(envelope(smoothed)-envelope(-smoothed))*.5
    conditioned=np.minimum(high,np.maximum(low,proxy))
    for rid,ids in route_nodes.items():
        arrays[rid+'_unconditioned_height']=arrays[rid+'_model_height'].copy()
        hh=conditioned[ids];dr=np.diff(arrays[rid+'_real_station']);dg=np.diff(arrays[rid+'_game_station'])
        arrays[rid+'_model_height']=hh;arrays[rid+'_game_y']=np.r_[0.,np.cumsum(np.diff(hh)*dg/dr)]
        if np.max(np.abs(np.diff(hh)/dr))>cap+1e-6:raise AssertionError('Road conditioning grade cap failed')
    return {'method':'60 m metric graph regularization, two-sided Lipschitz envelopes, bridge lower bounds and exact tunnel proxy floors',
            'grade_cap':cap,'sigma_real_m':sigma,'nodes':n,'source_verified':False,
            'note':'12% is a provisional engineering limit. Actual constructed road profiles and local grades still need survey data.'}

def build():
    dem=DEM();warp=Warp()
    real=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'))
    roads=json.loads((OUT/'roads_real.json').read_text(encoding='utf8'))['data']
    rivers=json.loads((OUT/'rivers_real.json').read_text(encoding='utf8'))['data']
    roadlookup={r['osm_id']:r for r in roads}
    riverlines=[LineString([xy(p) for p in r['ll']]) for r in rivers];river_tree=STRtree(riverlines)
    way_routes={}
    for route in real['routes']:
        for edge in route['segments']:
            if flagged(edge['tags'],'bridge') or flagged(edge['tags'],'tunnel'):
                way_routes.setdefault(edge['way'],set()).add(route['id'])
    structures={};crossings=[]
    for way,route_ids in sorted(way_routes.items()):
        road=roadlookup[way];line=LineString([xy(p) for p in road['ll']]);tags=road['tags']
        h0,h1=(dem.sample(*p) for p in (road['ll'][0],road['ll'][-1]))
        kind='bridge' if flagged(tags,'bridge') else 'tunnel'
        record={'osm_way_id':way,'kind':kind,'routes':sorted(route_ids),'name':tags.get('name',''),
                'real_length_m':line.length,'endpoint_dem_m':[h0,h1],'deck_source':'DEM endpoint interpolation; no measured road/deck elevation in OSM',
                'source_verified':False,'provisional_uplift_m':0.,'crossings':[]}
        if kind=='bridge':
            seen=set()
            for j in river_tree.query(line,predicate='intersects'):
                for cross in intersections(line.intersection(riverlines[j])):
                    coord=np.array(cross.coords[0]);key=(rivers[j]['osm_id'],*np.round(coord,3))
                    if key in seen:continue
                    seen.add(key);latlon=ll(coord);station=line.project(cross)
                    water=dem.sample(*latlon);deck=h0+(h1-h0)*station/line.length
                    row={'bridge_way':way,'river_way':rivers[j]['osm_id'],'bridge_name':tags.get('name',''),
                         'river_name':rivers[j]['tags'].get('name:en',rivers[j]['tags'].get('name','')),
                         'routes':sorted(route_ids),'source_xz':coord.tolist(),'lat_lon':latlon,'real_bridge_station_m':station,
                         'river_dem_m':water,'deck_dem_endpoint_estimate_m':deck,'real_clearance_estimate_m':deck-water,
                         'metric_clearance_tag':None,'source_verified':False,
                         'evidence_status':'unverified DEM estimate' if deck-water>=3 else 'DEM cannot resolve deck: provisional 3 m minimum clearance',
                         'osm_layer':tags.get('layer','0')}
                    record['crossings'].append(len(crossings));crossings.append(row)
            if record['crossings']:
                minimum=min(crossings[j]['real_clearance_estimate_m'] for j in record['crossings'])
                record['provisional_uplift_m']=max(0.,3.-minimum)
            else:record['evidence_status']='no mapped river intersection; clearance unresolved'
        structures[way]=record
    for row in crossings:
        row['provisional_uplift_m']=structures[row['bridge_way']]['provisional_uplift_m']
        row['model_clearance_m']=row['real_clearance_estimate_m']+row['provisional_uplift_m']
    arrays={};profiles=[]
    for route in real['routes']:
        source=[];ranges=[];way_ids=[]
        for i,edge in enumerate(route['segments']):
            a,b=xy(route['ll'][i]),xy(route['ll'][i+1]);n=max(1,math.ceil(np.linalg.norm(b-a)/40.))
            pts=a+(b-a)*np.arange(n+1)[:,None]/n
            start=len(source)-1 if source else 0
            source.extend(pts[1:] if source else pts);ranges.append([start,len(source)-1])
            way_ids.extend([edge['way']]*n)
        source=np.array(source);game,_=warp.fwd_many(source)
        rs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(source,axis=0),axis=1))]
        # Sub-millimetre game knots cannot carry a stable global float32 grade.
        # Coalesce only ordinary same-way knots, retain all landmark/structure
        # boundaries, original real stations and original-edge range aliases.
        # The horizontal centreline shortcut deviates by at most 5 mm in game.
        original_samples=len(source);old_way_ids=np.array(way_ids)
        protected={tuple(xy(wp['ll']).round(6)) for wp in route['waypoints'].values()}
        kept=[0]
        for j in range(1,len(source)-1):
            sameway=old_way_ids[j-1]==old_way_ids[j]
            ordinary=int(old_way_ids[j]) not in structures and int(old_way_ids[j-1]) not in structures
            tiny=np.linalg.norm(game[j]-game[kept[-1]])<.005
            if tiny and sameway and ordinary and tuple(source[j].round(6)) not in protected:continue
            kept.append(j)
        # Preserve the route endpoint by removing an eligible preceding knot,
        # not by leaving an unstable tiny terminal segment. Certify the entire
        # proposed shortcut, including any already skipped source knots.
        while len(kept)>1 and np.linalg.norm(game[-1]-game[kept[-1]])<.005:
            j=kept[-1];a=kept[-2]
            eligible=(old_way_ids[j-1]==old_way_ids[j] and int(old_way_ids[j]) not in structures
                      and tuple(source[j].round(6)) not in protected)
            v=game[-1]-game[a];norm=float(v@v)
            if not eligible or norm==0:break
            pts=game[a:];u=np.clip((pts-game[a])@v/norm,0.,1.)
            deviation=np.linalg.norm(pts-game[a]-u[:,None]*v,axis=1).max()
            if deviation>.005:break
            kept.pop()
        kept=np.r_[kept,len(source)-1]
        ranges=np.searchsorted(kept,np.array(ranges),side='right')-1
        way_ids=old_way_ids[kept[:-1]].tolist();source=source[kept];game=game[kept];rs=rs[kept]
        gs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(game,axis=0),axis=1))]
        raw=np.array([dem.sample(*ll(p)) for p in source]);height=raw.copy()
        active={e['way'] for e in route['segments'] if e['way'] in structures}
        for way in sorted(active):
            rec=structures[way];road=roadlookup[way];line=LineString([xy(p) for p in road['ll']])
            intervals=[ranges[i] for i,e in enumerate(route['segments']) if e['way']==way]
            indices=np.unique(np.concatenate([np.arange(a,b+1) for a,b in intervals]))
            st=np.array([line.project(Point(p)) for p in source[indices]])
            height[indices]=np.interp(st,[0,line.length],rec['endpoint_dem_m'])
        uplift_field=np.zeros(len(source))
        for way,rec in structures.items():
            uplift=rec['provisional_uplift_m']
            if uplift:
                # An explicitly provisional approach ramp avoids a vertical step.
                line=LineString([xy(p) for p in roadlookup[way]['ll']])
                dist=np.asarray(distance(points(source),line));blend=1.-smooth(dist/200.)
                uplift_field=np.maximum(uplift_field,uplift*blend)
        height+=uplift_field
        dh=np.diff(height);dr=np.diff(rs);dg=np.diff(gs)
        dy=dh*dg/dr;y=np.r_[0.,np.cumsum(dy)]
        prefix=route['id']+'_'
        for key,val in [('source_xz',source),('game_xz',game),('real_station',rs),('game_station',gs),
                        ('dem_height',raw),('model_height',height),('game_y',y),('segment_ranges',np.array(ranges)),('way_ids',np.array(way_ids))]:
            arrays[prefix+key]=val
        profiles.append({'id':route['id'],'samples':len(source),'real_m':float(rs[-1]),'game_m':float(gs[-1]),
                         'original_samples':original_samples,'coalesced_same_way_knots':int(original_samples-len(source)),
                         'max_coalescing_deviation_game_m':.005,'coalescing_station_policy':'retain original real cumulative stations; original zero-game-length edges alias a retained point range',
                         'height_status':'DEM terrain; bridge abutment and tunnel portal estimates; explicit provisional uplift where deck unresolved',
                         'grade_margin':.01})
        print('atlas-1b vertical profile',route['id'],len(source),'samples',flush=True)
    conditioning=condition_network(arrays,structures)
    np.savez(OUT/'elevation_profiles.npz',**arrays)
    metadata={str(edge['way']):road_fields(edge['tags']) for route in real['routes'] for edge in route['segments']}
    data={'generator':'atlas-1b','profiles':profiles,'structures':list(structures.values()),'bridge_river_crossings':crossings,'road_metadata':metadata,
          'road_band_m':300.,'road_fade_end_m':900.,'farfield_scale':.004,'datum':'game road Y=0 at Kalanki; real DEM datum is first corridor point',
          'formula':'DeltaY=DeltaH_model*DeltaGameStation/DeltaRealStation; near=DEM+compact Shepard mean(Yroad-Hmodel); local=Yanchor+DEM-DEM(anchor); cubic smoothstep bands; game-metre bench footprints',
          'terrain_api':'elev(lat,lon) returns ground/river/terrain surface, never elevated bridge deck or tunnel floor',
          'road_api':'road_elev(route,real_station_m) returns distinct deck/floor Y',
          'road_conditioning':conditioning,'source_clearance_acceptance':False,
          'reference_blend':{'support_real_m':900.,'kernel':'(1-smoothstep(d/900))/(d*d+1e-12)^2','epsilon_m':1e-6,
                             'overlap_policy':'continuous blend of incompatible road datums; nearest-road residual bias recorded'},
          'bench':{'units':'GAME metres','half_width':'OSM/shared road_metadata real width /2','fade_game_m':2.,
                   'structure_end_taper_real_m':'min(20,0.1*structure_length)','structure_lateral_fade_real_m':20.,'river_crossing_pin_radius_real_m':10.,
                   'overlap_policy':'continuous deck blend; exact full-width ground/deck agreement requires separated road geometry'},
          'source_limit':'No metric bridge deck/clearance elevations in cached OSM; zoom-11 DEM is not a deck/road survey'}
    (OUT/'elevation_model.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    print('atlas-1b structures',len(structures),'bridge/river crossings',len(crossings),'all metric clearances source-unverified',flush=True)

class Elevation:
    def __init__(self):
        self.dem=DEM();self.targets=Targets();self.warp=Warp()
        self.data=json.loads((OUT/'elevation_model.json').read_text(encoding='utf8'))
        state=np.load(OUT/'elevation_profiles.npz',allow_pickle=False);self.routes={}
        for rec in self.data['profiles']:
            rid=rec['id'];self.routes[rid]={key:state[rid+'_'+key] for key in ['source_xz','game_xz','real_station','game_station','dem_height','unconditioned_height','model_height','game_y','segment_ranges','way_ids']}
        # Deduplicate the shared prefix. Nearest geometry queries project onto
        # true road segments, rather than a nearest-vertex staircase datum.
        seen=set();aa=[];bb=[];hh=[];yy=[];rr=[];ss=[];roadwidth=[];structure=[];ga=[];gb=[]
        for rid,r in self.routes.items():
            for j,(a,b) in enumerate(zip(r['source_xz'][:-1],r['source_xz'][1:])):
                key=tuple(np.r_[a,b].round(6))
                if key in seen:continue
                seen.add(key);aa.append(a);bb.append(b);ga.append(r['game_xz'][j]);gb.append(r['game_xz'][j+1]);hh.append(r['model_height'][j:j+2]);yy.append(r['game_y'][j:j+2]);rr.append(rid);ss.append(r['real_station'][j:j+2])
                meta=self.data['road_metadata'][str(r['way_ids'][j])];roadwidth.append(meta['width_m']);structure.append(meta['bridge'] or meta['tunnel'])
        self.a=np.array(aa);self.b=np.array(bb);self.h=np.array(hh);self.y=np.array(yy);self.route_ids=np.array(rr);self.stations=np.array(ss)
        self.width=np.array(roadwidth);self.structure=np.array(structure)
        self.lines=np.array([LineString([a,b]) for a,b in zip(self.a,self.b)]);self.tree=STRtree(self.lines)
        self.ga=np.array(ga);self.gb=np.array(gb)
        self.game_lines=np.array([LineString([a,b]) for a,b in zip(self.ga,self.gb)])
        self.game_tree=STRtree(self.game_lines)
        self.ordinary_indices=np.flatnonzero(~self.structure)
        self.bench_tree=STRtree(self.game_lines[self.ordinary_indices])
        # Continuous holes through benches at bridges and tunnels. Abutment and
        # portal ends taper, rather than switching a boolean at an OSM node.
        roads=json.loads((OUT/'roads_real.json').read_text(encoding='utf8'))['data'];lookup={r['osm_id']:r for r in roads}
        self.structure_lines=[]
        for rec in self.data['structures']:
            line=LineString([xy(p) for p in lookup[rec['osm_way_id']]['ll']])
            self.structure_lines.append(line)
        self.structure_tree=STRtree(self.structure_lines)
        self.water_pins=np.array([r['source_xz'] for r in self.data['bridge_river_crossings']])
        self.water_tree=STRtree(points(self.water_pins))
        self.real_datum=float(next(iter(self.routes.values()))['dem_height'][0]);self.patch_datums=[]
        for i,z in enumerate(self.targets.zones):
            if z['kind'] not in ('site','city'):self.patch_datums.append(None);continue
            center=self.targets.centers[i];hc=self.dem.sample(*z['center_ll']);nr=self.near_many(center[None,:])
            far=(hc-self.real_datum)*self.data['farfield_scale']
            base=far if nr['distance'][0]>self.data['road_fade_end_m'] else float(nr['y'][0]+hc-nr['h'][0])
            self.patch_datums.append((hc,base))
        # Overlapping local patches must share a constant vertical datum. Without
        # this, blending two individually correct patches creates a false height
        # gradient in a neighbouring core (e.g. city and temple).
        supports={i:(self.targets.polys[i].buffer(z['transition_m']) if i in self.targets.polys
                     else Point(self.targets.centers[i]).buffer(z['radius_m']+z['transition_m']))
                  for i,z in enumerate(self.targets.zones) if self.patch_datums[i] is not None}
        parents={i:i for i in supports}
        def root(i):
            while parents[i]!=i:i=parents[i]
            return i
        for i in supports:
            for j in supports:
                if j>i and supports[i].intersects(supports[j]):parents[root(j)]=root(i)
        groups={}
        for i in supports:groups.setdefault(root(i),[]).append(i)
        for ids in groups.values():
            anchor=max(ids,key=lambda i:(self.targets.zones[i]['kind']=='city',self.targets.zones[i]['radius_m']))
            h0,y0=self.patch_datums[anchor];offset=y0-h0
            for i in ids:
                hi,_=self.patch_datums[i];self.patch_datums[i]=(hi,hi+offset)
    def near_many(self,p):
        p=np.atleast_2d(np.asarray(p,dtype=float));pair,dist=self.tree.query_nearest(points(p),all_matches=True,return_distance=True)
        order=np.lexsort((pair[1],-self.structure[pair[1]].astype(int),pair[0]));pair=pair[:,order];dist=dist[order]
        keep=np.r_[True,pair[0,1:]!=pair[0,:-1]];pair=pair[:,keep];dist=dist[keep]
        indices=np.empty(len(p),dtype=int);indices[pair[0]]=pair[1];distance_values=np.empty(len(p));distance_values[pair[0]]=dist
        a=self.a[indices];v=self.b[indices]-a;u=np.clip(np.sum((p-a)*v,axis=1)/np.sum(v*v,axis=1),0.,1.)
        def interp(arr):return arr[indices,0]*(1.-u)+arr[indices,1]*u
        return {'distance':distance_values,'h':interp(self.h),'y':interp(self.y),'station':interp(self.stations),
                'route':self.route_ids[indices],'source_xz':a+u[:,None]*v,'segment_index':indices,
                'half_width':self.width[indices]*.5,'structure':self.structure[indices]}
    def reference_many(self,p):
        """Continuous compact Shepard blend of all road datums within 900 m.

        Projection onto each segment is continuous; weights vanish smoothly at
        the support edge and become interpolatory on a road. Nearby hairpins
        cannot each impose a different exact datum on the same terrain point.
        Their competing datums blend; nearest-road bias is reported separately.
        """
        p=np.atleast_2d(np.asarray(p,dtype=float));nearest=self.near_many(p)
        out={k:nearest[k].copy() for k in ['h','y']};spread=np.zeros(len(p))
        for start in range(0,len(p),512):
            pp=p[start:start+512];pair=self.tree.query(points(pp),predicate='dwithin',distance=900.)
            if not pair.size:continue
            ii,jj=pair;a=self.a[jj];v=self.b[jj]-a
            u=np.clip(np.sum((pp[ii]-a)*v,axis=1)/np.sum(v*v,axis=1),0.,1.)
            d=np.linalg.norm(pp[ii]-a-u[:,None]*v,axis=1)
            wt=(1.-smooth(d/900.))/(d*d+1e-12)**2
            den=np.bincount(ii,weights=wt,minlength=len(pp));active=den>0
            for key,arr in [('h',self.h),('y',self.y)]:
                val=arr[jj,0]*(1.-u)+arr[jj,1]*u
                num=np.bincount(ii,weights=wt*val,minlength=len(pp))
                out[key][start:start+len(pp)][active]=num[active]/den[active]
            datum=(self.y[jj,0]-self.h[jj,0])*(1.-u)+(self.y[jj,1]-self.h[jj,1])*u
            mean=out['y'][start:start+len(pp)]-out['h'][start:start+len(pp)]
            variance=np.bincount(ii,weights=wt*(datum-mean[ii])**2,minlength=len(pp))
            spread[start:start+len(pp)][active]=np.sqrt(variance[active]/den[active])
        out['distance']=nearest['distance'];out['datum_spread_m']=spread
        out['nearest_datum_bias_m']=out['y']-out['h']-(nearest['y']-nearest['h'])
        return out
    def structure_cover_many(self,p):
        p=np.atleast_2d(p);cover=np.zeros(len(p))
        pair=self.structure_tree.query(points(p),predicate='dwithin',distance=20.)
        for i,j in pair.T:
            line=self.structure_lines[j];pt=Point(p[i]);d=line.distance(pt);st=line.project(pt)
            taper=min(20.,line.length*.1)
            value=(1.-smooth(d/20.))*smooth(min(st,line.length-st)/taper)
            cover[i]=max(cover[i],value)
        # Every declared river crossing is a continuous terrain constraint.
        pair=self.water_tree.query(points(p),predicate='dwithin',distance=10.)
        if pair.size:
            ii,jj=pair;value=1.-smooth(np.linalg.norm(p[ii]-self.water_pins[jj],axis=1)/10.)
            np.maximum.at(cover,ii,value)
        return cover
    def bench_many(self,p):
        """Full metre widths in GAME space; blend overlapping ordinary decks.

        Different-height overlapping road footprints cannot both be a single
        ground surface. Report their spread; road decks remain separate surfaces.
        """
        p=np.atleast_2d(p);gp,_=self.warp.fwd_many(p);weight=np.zeros(len(p));y=np.zeros(len(p));spread=np.zeros(len(p))
        radius=float(self.width.max()*.5+2.)
        for start in range(0,len(p),512):
            pp=gp[start:start+512];pair=self.bench_tree.query(points(pp),predicate='dwithin',distance=radius)
            if not pair.size:continue
            ii,j0=pair;jj=self.ordinary_indices[j0];a=self.ga[jj];v=self.gb[jj]-a
            u=np.clip(np.sum((pp[ii]-a)*v,axis=1)/np.sum(v*v,axis=1),0.,1.)
            d=np.linalg.norm(pp[ii]-a-u[:,None]*v,axis=1);foot=1.-smooth((d-self.width[jj]*.5)/2.)
            wt=foot/(d*d+1e-12)**2;val=self.y[jj,0]*(1.-u)+self.y[jj,1]*u
            den=np.bincount(ii,weights=wt,minlength=len(pp));num=np.bincount(ii,weights=wt*val,minlength=len(pp));active=den>0
            target=np.divide(num,den,out=np.zeros_like(num),where=active)
            variance=np.bincount(ii,weights=wt*(val-target[ii])**2,minlength=len(pp))
            y[start:start+len(pp)]=target;spread[start:start+len(pp)]=np.sqrt(np.divide(variance,den,out=np.zeros_like(den),where=active))
            np.maximum.at(weight[start:start+len(pp)],ii,foot)
        weight*=1.-self.structure_cover_many(p)
        return {'weight':weight,'y':y,'deck_spread_m':spread}
    def elev_many(self,p):
        p=np.atleast_2d(np.asarray(p,dtype=float));height=np.array([self.dem.sample(*ll(a)) for a in p])
        result=(height-self.real_datum)*self.data['farfield_scale']
        # Broad city height patches are superseded by sites; all local patch
        # datums are constant so their core DEM residuals remain unscaled.
        for i,z in sorted(enumerate(self.targets.zones),key=lambda iz:(iz[1]['kind']=='site',iz[1]['scale'])):
            datum=self.patch_datums[i]
            if datum is None:continue
            if z['shape']=='circle':d=np.linalg.norm(p-self.targets.centers[i],axis=1)-z['radius_m']
            else:
                poly=self.targets.polys[i];d=np.asarray(distance(points(p),poly));d[contains_xy(poly,p[:,0],p[:,1])]=-1.
            weight=1.-smooth(d/z['transition_m']);local=datum[1]+height-datum[0]
            result=result*(1.-weight)+local*weight
        near=self.reference_many(p);weight=1.-smooth((near['distance']-self.data['road_band_m'])/(self.data['road_fade_end_m']-self.data['road_band_m']))
        nearby=near['y']+height-near['h'];result=result*(1.-weight)+nearby*weight
        bench=self.bench_many(p);result=result*(1.-bench['weight'])+bench['y']*bench['weight']
        return result
    def elev(self,lat,lon):return float(self.elev_many(np.array([xy([lat,lon])]))[0])
    def road_elev(self,route,real_station_m):
        if route not in self.routes:raise ValueError('Unknown atlas corridor')
        r=self.routes[route]
        if not 0<=real_station_m<=r['real_station'][-1]:raise ValueError('Road station outside corridor')
        return float(np.interp(real_station_m,r['real_station'],r['game_y']))

_default=None
def elev(lat,lon):
    global _default
    if _default is None:_default=Elevation()
    return _default.elev(lat,lon)
def road_elev(route,real_station_m):
    global _default
    if _default is None:_default=Elevation()
    return _default.road_elev(route,real_station_m)

if __name__=='__main__':build()
