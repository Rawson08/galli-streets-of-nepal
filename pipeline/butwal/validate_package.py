try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import os,sys,json,math,hashlib,re
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
from pyproj import Transformer
import shapely
from shapely.geometry import shape,LineString,Point
from shapely.strtree import STRtree
ROOT=Path(gp("pipeline/butwal"));OUT=Path(gp("map_data"));DOS=Path(gp("@ws/_bmad-output/v6/butwal_dossier"))
sys.stdout.reconfigure(encoding='utf-8')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
roads=read(OUT/'roads.geojson');build=read(OUT/'buildings.geojson');water=read(OUT/'water.geojson');landmarks=read(OUT/'landmarks.json');graph=read(OUT/'roads_graph.json')
meta=roads['metadata'];frame=meta['frame'];o=frame['local_origin'];OX=o['utm_easting_m'];OY=o['utm_northing_m'];proj=Transformer.from_crs(4326,32644,always_xy=True);inv=Transformer.from_crs(32644,4326,always_xy=True)
grids={}
for name in ['core','outer']:
    gm=read(OUT/'terrain'/f'{name}.meta.json')['metadata'];z=np.load(OUT/'terrain'/f'{name}_height_m.npy',mmap_mode='r',allow_pickle=False);grids[name]=(gm,z)
def sn(a,name):
    gm,z=grids[name];g=gm['grid'];x0,y1=g['local_northwest_vertex_m'];sp=g['grid_spacing_m'];a=np.atleast_2d(a)
    return map_coordinates(z,[(y1-a[:,1])/sp,(a[:,0]-x0)/sp],order=1,mode='nearest')
def sample(a):
    a=np.atleast_2d(a);res=sn(a,'outer');lon,lat=inv.transform(a[:,0]+OX,a[:,1]+OY);inside=(lat>=27.664)&(lat<=27.722)&(lon>=83.440)&(lon<=83.486)
    if inside.any():res[inside]=sn(a[inside],'core')
    return res
checks={}
def add(name,status,**kw):checks[name]={'status':status,**kw}
raster=[]
for name,(gm,z) in grids.items():
    png=np.asarray(Image.open(OUT/'terrain'/f'{name}_height16.png'));decoded=png[::19,::19].astype(float)*(gm['height_max_m']-gm['height_min_m'])/65535+gm['height_min_m'];err=float(np.max(np.abs(decoded-z[::19,::19])));wet=np.asarray(Image.open(OUT/'terrain'/f'{name}_water_mask.png'));surf=np.load(OUT/'terrain'/f'{name}_water_surface_m.npy',mmap_mode='r');ok=bool(np.isfinite(z).all()) and str(z.dtype)=='float32' and err<=gm['png_quantisation_m']/2+.0002 and bool(np.isfinite(surf[wet>0]).all())
    raster.append({'name':name,'shape':list(z.shape),'pass':ok,'quantisation_error_max_m':err})
add('terrain_files','PASS' if all(t['pass'] for t in raster) else 'FAIL',results=raster)
source={e['id']:e for e in read(ROOT/'dl/overpass/butwal_all.json')['elements'] if e['type']=='way'};errors=[];ratios=[];coverage=set()
for f in roads['features']:
    p=f['properties'];coverage.add(p['osm_way_id']);a=np.array(p['centreline_local_m']);gc=np.array(f['geometry']['coordinates']);ux,uy=proj.transform(gc[:,0],gc[:,1]);errors.extend(np.hypot(a[:,0]-(ux-OX),a[:,1]-(uy-OY)))
    pts=[t for t in source[p['osm_way_id']].get('geometry',[]) if t];x,y=proj.transform([t['lon'] for t in pts],[t['lat'] for t in pts]);src=np.c_[np.asarray(x)-OX,np.asarray(y)-OY];dd,ii=cKDTree(a[:,:2]).query(src);aa=src[dd<.001];ii=ii[dd<.001]
    for k in range(len(aa)-1):
        d=float(np.linalg.norm(aa[k+1]-aa[k]))
        if d>1:ratios.append(float(np.linalg.norm(a[ii[k+1],:2]-a[ii[k],:2]))/d)
add('scale_1_to_1','PASS' if max(errors,default=1)<.002 and max((abs(v-1) for v in ratios),default=1)<.001 else 'FAIL',original_osm_node_pairs_tested=len(ratios),min_distance_ratio=min(ratios,default=0),max_distance_ratio=max(ratios,default=0),geojson_projection_error_max_m=float(max(errors,default=1)),distinct_osm_highway_ways=len(coverage),scales=[frame['horizontal_scale'],frame['vertical_scale']])
main=next(f for f in roads['features'] if f['properties']['osm_way_id']==27032646);a=np.array(main['properties']['centreline_local_m']);bed=sample(a[:,:2]);clear=a[:,2]-bed;dry=shape(next(f for f in water['features'] if f['properties']['id']=='tinau_dry_bars')['properties']['geometry_local_m']);wet=shape(next(f for f in water['features'] if f['properties']['id']=='tinau_wet_channel')['properties']['geometry_local_m']);dryvals=clear[shapely.contains_xy(dry,a[:,0],a[:,1])];wetvals=clear[shapely.contains_xy(wet,a[:,0],a[:,1])]
add('bridge_clearances','PASS' if len(dryvals) and dryvals.min()>=7 and dryvals.max()<=9 and abs(main['properties']['length_m']-235)<10 else 'FAIL',length_m=main['properties']['length_m'],year_built=main['properties'].get('year_built'),dry_bar_deck_top_clearance_min_max_m=[float(dryvals.min()),float(dryvals.max())] if len(dryvals) else None,wet_bed_deck_top_clearance_min_max_m=[float(wetvals.min()),float(wetvals.max())] if len(wetvals) else None,criterion_m=[7,9],deck_thickness_m=1,bridge_count=sum(f['properties']['section_rule']=='tinau_1981_bridge' for f in roads['features']))
weir=shape(next(f for f in water['features'] if f['properties']['id']=='tinau_downstream_weir')['properties']['geometry_local_m']);bline=LineString(a[:,:2]);dist=weir.centroid.distance(bline)
add('weir_downstream','PASS' if 40<=dist<=60 else 'FAIL',distance_from_bridge_m=dist,northing_delta_m=weir.centroid.y-bline.centroid.y)
rg=[LineString(f['properties']['centreline_local_m']) for f in roads['features']];rtree=STRtree(rg);crosses=[]
for f in water['features']:
    p=f['properties']
    if p['kind'] not in ['stream','danav','canal'] or not p.get('bed_profile_local_xyz_m'):continue
    wg=LineString(np.array(p['bed_profile_local_xyz_m'])[:,:2])
    for ii in rtree.query(wg):
        i=int(ii);rp=roads['features'][i]['properties'];hit=rg[i].intersection(wg);pts=[hit] if hit.geom_type=='Point' else list(hit.geoms) if hit.geom_type=='MultiPoint' else []
        for pt in pts:
            ar=np.array(rp['centreline_local_m']);ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ar[:,:2],axis=0),axis=1))];depth=float(np.interp(rg[i].project(pt),ss,ar[:,2])-sample([[pt.x,pt.y]])[0])
            crosses.append({'water_id':p['id'],'road_part_id':rp['part_id'],'kind':p['kind'],'depth_below_road_m':depth,'expected_m':[2,3] if p['kind']=='danav' else [3,4] if p['kind']=='stream' else [1,1.5]})
for name,kind in [('danav_depth','danav'),('khola_depth','stream'),('minor_canals_depth','canal')]:
    rows=[r for r in crosses if r['kind']==kind];bad=[r for r in rows if not r['expected_m'][0]-.25<=r['depth_below_road_m']<=r['expected_m'][1]+.25]
    add(name,'PASS' if rows and not bad else 'FAIL',crossings_tested=len(rows),outside_target_count=len(bad),depth_min_max_m=[min(r['depth_below_road_m'] for r in rows),max(r['depth_below_road_m'] for r in rows)] if rows else None,outliers=bad,raster_tolerance_m=.25)
lookup=defaultdict(list)
for nid,coords in graph['nodes'].items():lookup[(round(coords[0],4),round(coords[1],4))].append(coords)
gaps=0;zerrors=[]
for f in roads['features']:
    for xyz in f['properties']['centreline_local_m']:
        vs=lookup[(round(xyz[0],4),round(xyz[1],4))]
        if not vs:gaps+=1
        else:zerrors.append(min(abs(v[2]-xyz[2]) for v in vs))
ncom=graph['components']['count']
add('roads_connected','PASS' if ncom==1 and not gaps else 'FAIL',weak_components=ncom,component_sizes_nodes=graph['components']['sizes_nodes'],missing_graph_vertices=gaps,graph_z_error_max_m=max(zerrors,default=0),junction_no_gaps_status='PASS' if not gaps and max(zerrors,default=0)<.002 else 'FAIL',note='All represented junctions are exact; isolated source networks are retained, so global connectivity can fail.')
conflicts=[]
for f in build['features']:
    bg=shape(f['properties']['footprint_local_m']);hits=[roads['features'][int(i)]['properties']['part_id'] for i in rtree.query(bg) if bg.intersects(rg[int(i)])]
    if hits:conflicts.append({'building_id':f['properties']['osm_id'],'road_part_ids':hits})
add('no_building_straddling_centreline','PASS' if not conflicts else 'FAIL',count=len(conflicts),resolution='Mapping review required; all footprints retained and conflict-flagged.')
corr={c['name']:c for c in read(DOS/'corrections.json')['corrections'] if c['lat'] is not None};rows=[]
for item in landmarks['confirmed_landmarks']+landmarks['unverified_candidates']:
    cc=corr.get(item['name']);pp=item['position_local_m']
    if cc and pp and not item['parent_id']:
        x,y=proj.transform(cc['lon'],cc['lat']);rows.append({'id':item['id'],'offset_m':math.hypot(pp[0]-(x-OX),pp[1]-(y-OY))})
add('landmark_corrected_positions','PASS' if rows and max(r['offset_m'] for r in rows)<=15 else 'FAIL',anchors_tested=len(rows),results=rows,criterion_m=15,scope='Corrected anchor transcription only; internal components, physical existence and real-world positional error not certified.')
public=[(27.7019,83.4662),(27.6946,83.4648),(27.6855,83.4652),(27.6795,83.4649),(27.66816,83.46501)];x,y=proj.transform([p[1] for p in public],[p[0] for p in public]);local=np.c_[np.asarray(x)-OX,np.asarray(y)-OY];heights=sample(local);sl=float(np.polyfit(local[:,1],heights,1)[0]*100)
add('town_south_slope','PASS' if .7<=sl<=1.3 else 'WARN',measured_percent=sl,public_anchor_elevations_m=heights.tolist(),nominal_percent=[.8,1.2])
bad=[];lang=[];mb=[];count=0
pat=[re.compile(t,re.I) for t in [r'owner[_ -]?(?:home|house|site)',r'home[_ -]?site',r'private[_ -]?(?:house|home|location)',r'home_neighbourhood']]
for path in OUT.rglob('*'):
    if not path.is_file():continue
    count+=1
    if any(q.search(path.name) for q in pat):bad.append(str(path.relative_to(OUT)))
    if path.suffix in ['.json','.geojson','.md']:
        s=path.read_text(encoding='utf-8')
        if path.suffix in ['.json','.geojson']:
            m=json.loads(s).get('metadata')
            if not m or m.get('frame')!=frame:mb.append(str(path.relative_to(OUT)))
            if any(q.search(s) for q in pat):bad.append(str(path.relative_to(OUT)))
        if re.search(r'\bmomos\b|(?<![\u0900-\u097f])मम(?![\u0900-\u097f])',s):lang.append(str(path.relative_to(OUT)))
add('privacy_scan','PASS' if not bad else 'FAIL',files_scanned=count,flagged_files=bad,scope='Output filenames/labels/keys and public-only plot annotations; no sensitive coordinate lookup performed. The supplied dossier contains no sensitive coordinate to blacklist.')
add('frame_in_all_metadata','PASS' if not mb else 'FAIL',missing_or_inconsistent=mb)
add('language_rule','PASS' if not lang else 'FAIL',flagged_files=lang)
add('era_2024_complete_snapshot','UNVERIFIED',reason='OSM snapshot is 2026-10-11; historical 2024 geometry and dates of every feature were not supplied. Documented 2024 overrides applied.')
fail=[k for k,v in checks.items() if v['status']=='FAIL'];report={'metadata':meta,'overall_status':'NEEDS_SOURCE_REVIEW' if fail else 'PASS_WITH_DOCUMENTED_GAPS','failed_checks':fail,'checks':checks}
def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
write(OUT/'validation/checks.json',report);write(OUT/'validation/channel_crossings.json',{'metadata':meta,'crossings':crosses});write(OUT/'validation/building_road_conflicts.json',{'metadata':meta,'centreline_conflicts':conflicts,'road_corridor_overlap_count':sum(f['properties']['overlaps_road_corridor'] for f in build['features'])})
manifest=[]
for path in sorted(OUT.rglob('*')):
    if path.is_file() and path.name!='manifest.json':manifest.append({'path':str(path.relative_to(OUT)).replace('\\','/'),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
write(OUT/'validation/manifest.json',{'metadata':meta,'files':manifest})
print(json.dumps({'overall_status':report['overall_status'],'checks':{k:v['status'] for k,v in checks.items()},'roads':len(roads['features']),'buildings':len(build['features']),'confirmed_landmarks':len(landmarks['confirmed_landmarks']),'candidate_landmarks':len(landmarks['unverified_candidates']),'size_mb':sum(f['bytes'] for f in manifest)/1e6},indent=2),flush=True)
