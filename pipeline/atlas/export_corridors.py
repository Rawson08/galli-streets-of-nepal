# atlas-1: game road metadata, dense warp sampling, DEM heights and route alignment.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,math,re
import numpy as np
from warp import Warp
from build_corridors import xy,ll
from fetch_dem import DEM
from elevation import Elevation
OUT=bootstrap.OUT
from road_metadata import number,road_fields
def export():
    c=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'));w=Warp();dem=DEM();elevation=Elevation()
    anchors=json.loads((OUT/'anchors.json').read_text(encoding='utf8'))
    alignment={'generator':'atlas-1b','owner_relocation_approved':'2026-10-11','atlas_global_rotation_rad':w.data['rotation_rad'],'modules':{},
               'migration_formula':'new anchor=fwd(anchor lat,lon); delta=new-old; rebake every city vertex through original inverse projection then fwd. Independent anchor deltas are not one rigid city transform.'}
    for name,a in anchors.items():
        if not isinstance(a,dict) or 'll' not in a:continue
        x,z,s=w.fwd(*a['ll']);delta=np.array([x,z])-a['game']
        alignment['modules'][name]={'current_game_xz':a['game'],'atlas_xz':[x,z],'translation_current_to_atlas_xz':delta.tolist(),'offset_m':float(np.linalg.norm(delta)),'module_rotation_rad':w.data['rotation_rad'],'note':'Translation aligns this anchor only; existing 0.3 city spacing must be rebaked through fwd for the 0.1 atlas.'}
    for r in c['routes']:
        q,s=w.fwd_many(np.array([xy(p) for p in r['ll']]))
        route_points=[];real_sum=game_sum=0;segments=[]
        datum=dem.sample(*r['ll'][0]);features=[]
        for i,e in enumerate(r['segments']):
            vertical=elevation.routes[r['id']];vrange=vertical['segment_ranges'][i]
            rp=vertical['source_xz'][vrange[0]:vrange[1]+1];gp=vertical['game_xz'][vrange[0]:vrange[1]+1]
            actual,_=w.fwd_many(rp)
            if not np.allclose(actual,gp,atol=1e-9,rtol=0):raise AssertionError('Rebuild elevation after horizontal mesh changed')
            gm=float(np.linalg.norm(np.diff(gp,axis=0),axis=1).sum())
            height=vertical['game_y'][vrange[0]:vrange[1]+1].tolist()
            if len(height)!=len(rp):raise AssertionError('Vertical and horizontal sampling disagree')
            start=len(route_points)-1 if route_points else 0
            pts=[[float(g[0]),float(g[1]),float(h)] for g,h in zip(gp,height)]
            if route_points:route_points.extend(pts[1:])
            else:route_points.extend(pts)
            fields=road_fields(e['tags']);row={'osm_way_id':e['way'],'osm_nodes':[e['a'],e['b']],'point_range':[start,len(route_points)-1],'real_m':e['real_m'],'game_m':gm,'real_start_m':real_sum,'game_start_m':game_sum,**fields};segments.append(row)
            row['coalesced_game_edge']=bool(vrange[0]==vrange[1])
            if fields['bridge'] or fields['tunnel']:features.append({'segment_index':i,'osm_way_id':e['way'],'kind':'bridge' if fields['bridge'] else 'tunnel','name':fields['name'],'point_range':row['point_range']})
            real_sum+=e['real_m'];game_sum+=gm
        waypoints=[]
        for name in r['waypoint_order']:
            wp=r['waypoints'][name];idx=r['waypoint_indices'][name];x,z,scale=w.fwd(*wp['ll'])
            place=wp.get('place')
            if place:
                place=dict(place);place['x'],place['z'],place['local_scale']=w.fwd(*place['ll'])
            waypoints.append({'name':name,'osm_node':wp['node'],'lat_lon':wp['ll'],'x':x,'z':z,'local_scale':scale,'place':place,'real_cumulative_m':sum(e['real_m'] for e in segments[:idx]),'game_cumulative_m':sum(e['game_m'] for e in segments[:idx]),'hint_snap_m':wp['hint_snap_m']})
        # Preserve route identity before replacing bulky source routing state.
        r.update({'points_xzy':route_points,'segments':segments,'waypoints':waypoints,'real_m':real_sum,'game_m':game_sum,'features':features,'y_datum_real_m':datum,
                  'height_status':'conditioned engineering proxy grades preserved; real road profile and bridge metric clearances unresolved',
                  'elevation_profile':{'artifact':'elevation_profiles.npz','route_prefix':r['id']+'_','model':'elevation_model.json'},
                  'real_heights_m':vertical['model_height'].tolist(),'dem_surface_heights_m':vertical['dem_height'].tolist(),
                  'real_station_m':vertical['real_station'].tolist(),'game_station_m':vertical['game_station'].tolist()})
        r.pop('ll',None);r.pop('node_ids',None)
        print('atlas-1 exported',r['id'],round(real_sum/1000,2),'real km ->',round(game_sum/1000,3),'game km',flush=True)
    for name,wp in c['nearby_sites'].items():wp['x'],wp['z'],wp['local_scale']=w.fwd(*wp['ll'])
    c['point_layout']='points_xzy: [x metres, z metres, y metres]; Godot Vector3(x,y,z); widths remain real metres';c['generator']='atlas-1b'
    (OUT/'corridors.json').write_text(json.dumps(c,separators=(',',':')),encoding='utf8')
    (OUT/'anchor_alignment.json').write_text(json.dumps(alignment,indent=2),encoding='utf8')
    # Rivers: real geometry retained alongside warped positions for downstream carving.
    rivers=json.loads((OUT/'rivers_real.json').read_text(encoding='utf8'))
    for river in rivers['data']:
        q,sc=w.fwd_many(np.array([xy(p) for p in river['ll']]));river['game_xz']=q.tolist();river['local_scale']=sc.tolist()
    rivers['generator']='atlas-1';(OUT/'rivers_warped.json').write_text(json.dumps(rivers,separators=(',',':')),encoding='utf8')
    parks=json.loads((OUT/'parks_real.json').read_text(encoding='utf8'))
    from shapely.geometry import shape,mapping,Polygon,MultiPolygon
    from shapely import transform,segmentize
    def park_transform(coords):
        pts=np.array([xy([a,b]) for b,a in coords]);pos,_=w.fwd_many(pts)
        return pos
    for park in parks['data']:
        # Densify in source metres before the piecewise affine warp, retaining
        # bends between sparse OSM perimeter vertices and all polygon holes.
        source=transform(shape(park['real_geometry']),lambda coords:np.array([xy([a,b]) for b,a in coords]))
        def warp_polygon(poly):
            exterior=w.fwd_many(w.split_line(np.array(poly.exterior.coords)))[0]
            holes=[w.fwd_many(w.split_line(np.array(r.coords)))[0] for r in poly.interiors]
            return Polygon(exterior,holes)
        warped=warp_polygon(source) if source.geom_type=='Polygon' else MultiPolygon([warp_polygon(poly) for poly in source.geoms])
        if not warped.is_valid:raise AssertionError('Warped park polygon invalid; refine boundary sampling')
        park['game_geometry_xz']=mapping(warped);park['sampling']='exact intersections with source mesh edges'
    (OUT/'parks_warped.json').write_text(json.dumps(parks,separators=(',',':')),encoding='utf8')
if __name__=='__main__':export()
