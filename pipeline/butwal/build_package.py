try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import sys, os, json, math, hashlib, datetime, re, gc
from pathlib import Path
from collections import Counter, defaultdict, deque
os.environ['MPLCONFIGDIR']=gp("pipeline/butwal/out/mplconfig")
os.environ['PROJ_NETWORK']='OFF'
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, gaussian_filter1d
from scipy.spatial import cKDTree
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.features import rasterize
from rasterio.transform import Affine
from pyproj import Transformer, Geod
import shapely
from shapely.geometry import Point, LineString, Polygon, MultiPolygon, mapping, shape, box
from shapely.ops import unary_union, polygonize, substring
from shapely.strtree import STRtree
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(gp("pipeline/butwal")); OUT=Path(gp("map_data")); DOS=Path(gp("@ws/_bmad-output/v6/butwal_dossier"))
for p in [OUT,OUT/'terrain',OUT/'validation',ROOT/'out']:p.mkdir(parents=True,exist_ok=True)
sys.stdout.reconfigure(encoding='utf-8')
def log(s):print(s,flush=True)
ORDER=['owner_refs.md','build_refs.md','google_survey.md','corrections.json','elevation.md','streets.md','buildings.md','places.json','extent.md']
refs={f:(DOS/f).read_text(encoding='utf-8') for f in ORDER}
common=(DOS.parent/'COMMON.md').read_text(encoding='utf-8')
corrections=json.loads(refs['corrections.json'])['corrections'];places=json.loads(refs['places.json'])
traffic=next(c for c in corrections if c['name']=='Traffic Chowk')
FWD=Transformer.from_crs(4326,32644,always_xy=True);INV=Transformer.from_crs(32644,4326,always_xy=True)
OX,OY=FWD.transform(traffic['lon'],traffic['lat'])
FRAME={'horizontal_crs':'EPSG:32644','units':'metres','local_origin':{'name':'Traffic Chowk','latitude':traffic['lat'],'longitude':traffic['lon'],'utm_easting_m':OX,'utm_northing_m':OY,'elevation_offset_m':0},'local_axes':{'x':'east','y':'north','z':'up'},'horizontal_scale':1.0,'vertical_scale':1.0,'vertical_datum':'ALOS AW3D30 EGM96 approximate orthometric elevation; no geoid conversion','geojson_coordinates':'RFC 7946 longitude, latitude, orthometric z where 3D; local metre geometry supplied in properties'}
META={'frame':FRAME,'target_era':2024,'schema_version':'1.0','build_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'evidence_policy':'Only physical Street View or photo observations are confirmed. OSM geometry and model estimates are labelled separately.'}
def native(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)
def writej(path,obj):
    if path.suffix=='.json' and isinstance(obj,dict) and 'metadata' not in obj:obj={'metadata':META,**obj}
    path.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,default=native,separators=(',',':')),encoding='utf-8')
def xy(lat,lon):
    x,y=FWD.transform(lon,lat);return x-OX,y-OY
def ll(x,y):return INV.transform(np.asarray(x)+OX,np.asarray(y)+OY)
def projgeom(g):return shapely.transform(g,lambda a:np.column_stack(FWD.transform(a[:,0],a[:,1]))-np.array([OX,OY]))
def geographic(g):return shapely.transform(g,lambda a:np.column_stack(INV.transform(a[:,0]+OX,a[:,1]+OY)))
def feature(g,props):return {'type':'Feature','geometry':mapping(geographic(g)),'properties':props}
def writegeo(name,features):writej(OUT/name,{'type':'FeatureCollection','metadata':META,'features':features})
def ring_geom(bounds):
    s,w,n,e=bounds; lons=np.r_[np.linspace(w,e,20),np.full(20,e),np.linspace(e,w,20),np.full(20,w)];lats=np.r_[np.full(20,s),np.linspace(s,n,20),np.full(20,n),np.linspace(n,s,20)];x,y=FWD.transform(lons,lats);return Polygon(np.c_[x-OX,y-OY])
CORE_B=(27.664,83.440,27.722,83.486);OUTER_B=(27.655,83.412,27.740,83.495)
CORE=ring_geom(CORE_B);EXT=ring_geom(OUTER_B)
D=json.loads((ROOT/'dl/overpass/butwal_all.json').read_text(encoding='utf-8'))
ways={e['id']:e for e in D['elements'] if e['type']=='way'};relations=[e for e in D['elements'] if e['type']=='relation'];nodes={e['id']:e for e in D['elements'] if e['type']=='node'}
log('Loaded cached OSM and dossier; extracting full outer-extent vectors.')
def waygeom(e,poly=False):
    pts=e.get('geometry',[])
    if not pts or any(p is None for p in pts):return None
    a=np.array([xy(p['lat'],p['lon']) for p in pts]);
    if len(a)<(4 if poly else 2):return None
    g=Polygon(a) if poly else LineString(a)
    if poly and not g.is_valid:g=shapely.make_valid(g)
    return g

def polygons(g):
    if g is None or g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [p for k in g.geoms for p in polygons(k)]
    return []
def lines(g):
    if g is None or g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    if hasattr(g,'geoms'):return [p for k in g.geoms for p in lines(k)]
    return []
def relationgeom(e):
    groups={'outer':[],'inner':[]}
    for m in e.get('members',[]):
        if m['type']!='way':continue
        w=ways.get(m['ref']);pts=m.get('geometry') or (w or {}).get('geometry');
        if not pts or any(p is None for p in pts):continue
        groups['inner' if m.get('role')=='inner' else 'outer'].append(LineString([xy(p['lat'],p['lon']) for p in pts]))
    outer=unary_union(list(polygonize(unary_union(groups['outer'])))) if groups['outer'] else Polygon()
    inner=unary_union(list(polygonize(unary_union(groups['inner'])))) if groups['inner'] else Polygon()
    return outer.difference(inner)
road=[];build=[];waters=[];veg=[];riverareas=[];openareas=[];relation_members=set()
for e in relations:
    t=e.get('tags',{})
    if t.get('type')!='multipolygon':continue
    g=relationgeom(e).intersection(EXT)
    if g.is_empty:continue
    kind='building' if t.get('building') else 'river' if t.get('water')=='river' else 'forest' if t.get('natural')=='wood' else 'field' if t.get('landuse') in ['farmland','meadow','grass'] else 'park' if t.get('leisure') in ['park','garden','pitch'] else None
    if not kind:continue
    relation_members.update(m['ref'] for m in e.get('members',[]) if m['type']=='way')
    obj={'id':'r'+str(e['id']),'g':g,'tags':t}
    if kind=='building':build.append(obj)
    elif kind=='river':riverareas.append(g)
    else:veg.append({**obj,'kind':kind});openareas.append(g) if kind!='forest' else None
for e in ways.values():
    t=e.get('tags',{});wid=e['id']
    if 'highway' in t:
        g=waygeom(e)
        if g is not None:
            g=g.intersection(EXT)
            for j,l in enumerate(lines(g)):
                if l.length>0.01:road.append({'id':str(wid)+'_'+str(j),'osm_id':wid,'g':l,'tags':t,'source_nodes':e['nodes']})
    if t.get('building') and wid not in relation_members:
        g=waygeom(e,True)
        if g is not None and g.intersects(EXT):
            g=unary_union(polygons(g.intersection(EXT)))
            if not g.is_empty:build.append({'id':'w'+str(wid),'g':g,'tags':t})
    if 'waterway' in t and t['waterway'] not in ['riverbank','dam','weir']:
        g=waygeom(e)
        if g is not None and g.intersects(EXT):
            for j,l in enumerate(lines(g.intersection(EXT))):waters.append({'id':'w'+str(wid)+'_'+str(j),'g':l,'tags':t,'kind':t['waterway']})
    if wid in relation_members:continue
    if (t.get('natural')=='water' and t.get('water')=='river') or t.get('waterway')=='riverbank':
        g=waygeom(e,True)
        if g is not None and g.intersects(EXT):riverareas.extend(polygons(g.intersection(EXT)))
    kind='forest' if t.get('natural')=='wood' or t.get('landuse')=='forest' else 'field' if t.get('landuse') in ['farmland','meadow','grass','orchard'] else 'park' if t.get('leisure') in ['park','garden','pitch','playground'] else None
    if kind:
        g=waygeom(e,True)
        if g is not None and g.intersects(EXT):
            g=unary_union(polygons(g.intersection(EXT)))
            if not g.is_empty:veg.append({'id':'w'+str(wid),'g':g,'tags':t,'kind':kind});openareas.append(g) if kind!='forest' else None
RIVER=unary_union(riverareas)
if RIVER.is_empty:raise RuntimeError('Tinau polygons missing')

# All grid nodes use a common origin-aligned lattice. No coordinate compression.
class Grid:
    def __init__(self,g,res):
        self.res=res;x0,y0,x1,y1=g.bounds;self.x0=math.floor(x0/res)*res;self.y1=math.ceil(y1/res)*res
        self.w=math.ceil((x1-self.x0)/res)+1;self.h=math.ceil((self.y1-y0)/res)+1
        self.tr=Affine(res,0,self.x0-res/2,0,-res,self.y1+res/2)
    def mask(self,geoms,dtype='uint8'):
        items=[(g,1) for g in geoms if not g.is_empty]
        return rasterize(items,out_shape=(self.h,self.w),transform=self.tr,dtype=dtype) if items else np.zeros((self.h,self.w),dtype=dtype)
    def sample(self,a,coords):
        c=np.asarray(coords);return map_coordinates(a,[(self.y1-c[:,1])/self.res,(c[:,0]-self.x0)/self.res],order=1,mode='nearest')
    def coords(self):return np.arange(self.w)*self.res+self.x0,self.y1-np.arange(self.h)*self.res
coarse=Grid(EXT,20)
base=np.full((coarse.h,coarse.w),np.nan,dtype='float32')
with rasterio.open(ROOT/'dl/alos/alos_butwal.tif') as src:
    tr=Affine(20,0,OX+coarse.x0-10,0,-20,OY+coarse.y1+10)
    reproject(src.read(1),base,src_transform=src.transform,src_crs=src.crs,dst_transform=tr,dst_crs='EPSG:32644',resampling=Resampling.cubic,dst_nodata=np.nan)
if not np.isfinite(base).all():raise RuntimeError('ALOS coverage/nodata failure')
sl_y,sl_x=np.gradient(base,20);slope=np.hypot(sl_x,sl_y)
forest=coarse.mask([v['g'] for v in veg if v['kind']=='forest'])>0
opens=coarse.mask(openareas+[r['g'].buffer(2) for r in road if not r['tags'].get('bridge')])>0
plain=(base<205)&(slope<.08)&~forest
weights=(opens&plain).astype('float32');den=gaussian_filter(weights,9);smooth=gaussian_filter(base*weights,9)/np.maximum(den,1e-8)
fallback=gaussian_filter(base,9);smooth=np.where(den>.005,smooth,fallback)
# Plane removes town-scale roof bias and keeps the observed ~1% southward fall.
xx,yy=coarse.coords();XX,YY=np.meshgrid(xx,yy)
town=plain&(XX>-1700)&(XX<1700)&(YY<-200)&(YY>-4300)
fit=np.linalg.lstsq(np.c_[XX[town],YY[town],np.ones(town.sum())],smooth[town],rcond=None)[0]
blend=gaussian_filter(plain.astype('float32'),4)*np.clip((215-base)/15,0,1)
bare=(base*(1-blend)+smooth*blend-forest.astype('float32')*3).astype('float32')
log('Bare-earth ALOS surface fitted; deriving measured/rule-based road sections.')
def fnum(v,default):
    try:return float(str(v).split(';')[0].split()[0])
    except (ValueError,TypeError):return default

def roadprops(r):
    t=r['tags'];a=np.asarray(r['g'].coords);lon,lat=ll(a[:,0],a[:,1]);la=float(np.mean(lat));lo=float(np.mean(lon));cl=t['highway'];one=t.get('oneway','no')
    if t.get('junction')=='roundabout' and one=='no':one='yes'
    motor=cl not in ['footway','path','steps','pedestrian','bridleway','cycleway']
    width={'trunk':7.5,'primary':7,'secondary':7,'tertiary':7,'residential':5,'unclassified':5,'service':3.5,'track':3.5,'path':1.8,'footway':1.8,'steps':1.5,'pedestrian':3,'cycleway':2}.get(cl,4)
    lanes=2 if motor and width>=5 else 1;median=0.;foot=[0.,0.];basis='area/class rule, not individually measured';section='ordinary';shoulders=[0.5,0.5];retaining=None
    name=t.get('name:en',t.get('name',''));lname=name.lower()
    if cl.startswith('trunk'):
        if 83.4638<lo<83.4685 and la<27.716:
            if la>27.699:median=2.25 if la<27.704 else 1.5;width=8.5 if one in ['yes','1','-1'] else 17.5;foot=[2.25,2.25];section='divided_2_plus_2'
            elif la<27.686:median=2.5;width=7 if one in ['yes','1','-1'] else 14;foot=[2,2];section='divided_2_plus_2'
            else:median=2;width=12 if one in ['yes','1','-1'] else 24;foot=[2,2];section='hospital_shared_highway'
            lanes=2 if one in ['yes','1','-1'] else 4;basis='Google survey 2024; OSM split carriageways preserved'
        elif lo<83.4603:width=7.5;lanes=2;shoulders=[2,2];section='Chure_foot_shelf' if lo>83.449 and la>27.694 else 'western_two_lane';basis='SV Jun-Jul 2024'
        elif la>27.716:width=7.5;lanes=2;foot=[0,0];section='gorge_shelf';retaining={'height_m':3,'side':'river','rock_cut_height_m':[10,20]};basis='SV Jul 2024 gorge mouth'
        elif lo>83.468 and la<27.689:width=14;lanes=4;section='widening_2024';basis='SV May-Jun 2024, drivable asphalt/dust estimate; ROW is not carriageway width'
    if section=='Chure_foot_shelf':retaining={'height_m':3,'range_m':[2,4],'material':'dressed_stone','side':'uphill'}
    if cl=='residential' and la>27.699 and lo<83.464:width=3.5;surface='concrete';basis='old-town galli rule'
    else:surface=t.get('surface','asphalt' if motor else 'earth')
    if 'amar' in lname or (27.699<la<27.7085 and 83.4640<lo<83.4649 and cl in ['residential','tertiary','secondary'] and abs(a[-1,1]-a[0,1])>abs(a[-1,0]-a[0,0])*2):
        width=6;foot=[0 if la<27.704 else 1.5,1.2 if la<27.704 else 1.5];lanes=2;basis='build_refs Amarpath SV Jul 2024';section='amarpath';surface='asphalt'
    if 'dharma' in lname:width=7;foot=[1.75,1.75];surface='asphalt';basis='Google survey Dharma Path';lanes=2
    if 'padmachandra' in lname:width=5;foot=[0,0];basis='Google survey Devinagar';surface='asphalt'
    if 27.703<la<27.704 and 83.4585<lo<83.4595 and cl in ['residential','service']:width=5;surface='paving_stones';section='gadhi_tole';basis='SV Jun 2024'
    if 27.7015<la<27.703 and 83.4575<lo<83.4595 and cl=='residential':width=7.5;surface='gravel';basis='SV Jun 2024 Mainabagar workshops'
    if r['osm_id']==27032646:width=7.5;lanes=2;median=0;foot=[1.4,1.4];surface='asphalt';basis='playtest 2024 bridge + SV Jul 2024';section='tinau_1981_bridge'
    if t.get('width') and r['osm_id']!=27032646:width=fnum(t['width'],width);basis+='; OSM width tag'
    if t.get('lanes'):lanes=int(fnum(t['lanes'],lanes))
    mapped_split=one in ['yes','1','-1'] and median>0
    return {'osm_way_id':r['osm_id'],'class':cl,'name':name,'carriageway_width_m':width,'lanes':lanes,'median_width_m':median,'median_representation':'adjacent/shared between mapped carriageways' if mapped_split else 'within section','kerb_to_kerb_section_width_m':20 if section=='divided_2_plus_2' and la>27.699 else width+median,'footpath_widths_m':foot,'footpath_heights_m':[.25 if section in ['amarpath','tinau_1981_bridge'] else .2]*2,'kerb_height_m':.25 if section in ['amarpath','tinau_1981_bridge'] else .2 if any(foot) else 0,'surface':surface,'drains':{'type':'covered_RCC_under_footpath' if any(foot) else 'open_side' if motor else 'none','width_m':.75 if cl.startswith('trunk') else .5 if motor else 0,'depth_m':.5 if motor else 0},'oneway':one,'crossfall':.025,'bridge':t.get('bridge','no') not in ['no','',None],'culvert':False,'layer':int(fnum(t.get('layer'),0)),'deck_height_above_bed_m':None,'width_basis':basis,'section_rule':section,'retaining_wall':retaining,'access':t.get('access','yes'),'motor_vehicle':t.get('motor_vehicle','yes' if motor else 'no'),'geometry_source':'OSM 2026-10-11, clipped without horizontal scaling','estimates':True}
for r in road:
    r['props']=roadprops(r);l=r['g'];s=np.unique(np.r_[np.arange(0,l.length,2.),l.length]);r['s']=s;r['a']=np.array([l.interpolate(d).coords[0] for d in s]);r['z']=coarse.sample(bare,r['a']);r['z']=gaussian_filter1d(r['z'],15,mode='nearest') if len(s)>3 else r['z']
MAIN=next(r for r in road if r['osm_id']==27032646);bridge_center=MAIN['g'].interpolate(.5,normalized=True);bridge_ref=float(np.mean(MAIN['z']))+4.0
MAIN['z'][:]=bridge_ref;MAIN['props'].update({'year_built':1981,'target_era':2024,'deck_thickness_m':1.,'deck_height_target_m':[7,9]})
# River anchor profile is an explicit reconstruction, independent of deck raster flattening.
anchors=[(27.655,134),(27.6667,138),(27.6857,153),(27.7040,bridge_ref-8),(27.7139,187),(27.722,199),(27.7283,206),(27.740,235)]
anchory=np.array([xy(la,83.461)[1] for la,z in anchors]);anchorz=np.array([z for la,z in anchors])
def river_z(y):return np.interp(y,anchory,anchorz)
# Reference manual route corrects the observed Danav intake-to-Majuwa alignment; its SW continuation uses OSM.
intake=xy(27.7035,83.4605);majuwa=xy(27.702,83.4587)
canal_candidates=[w for w in waters if w['kind'] in ['canal','river','stream'] and w['g'].distance(Point(majuwa))<80]
danav_manual=LineString([intake,xy(27.7028,83.4597),majuwa,xy(27.7015,83.4575)])
waters.append({'id':'danav_corrected_intake','g':danav_manual,'tags':{},'kind':'danav','manual':True})
for w in waters:
    c=w['g'].interpolate(.5,normalized=True);lo,la=ll(c.x,c.y);name=w['tags'].get('name','')
    if w['kind']=='river' and ('Tinau' in name or 'तिनाउ' in name):w['tinau']=True
    w['width']=20 if w['kind']=='danav' or (w['g'].distance(Point(majuwa))<90) else 3 if w['kind']=='canal' else 11 if w['kind']=='stream' else 2
    w['depth']=2.5 if w['width']==20 else 1.25 if w['kind']=='canal' else 3.5 if w['kind']=='stream' else 1
    if w['width']==20:w['kind']='danav'
    w['wet']=w['kind'] in ['danav','canal','river'];w['water_depth']=.4 if w['wet'] else 0
# Detect water crossings even when OSM omits the bridge/culvert tag.
water_tree=STRtree([w['g'] for w in waters]);water_g=[w['g'] for w in waters]
for r in road:
    p=r['props'];g=r['g'];cross=[waters[int(i)] for i in water_tree.query(g) if g.intersects(water_g[int(i)]) and not waters[int(i)].get('tinau')]
    if cross and not p['bridge']:p['culvert']=True;p['crossing_basis']='geometric water crossing inferred, not physically confirmed'
    if p['bridge'] or p['culvert']:
        r['z']=np.linspace(r['z'][0],r['z'][-1],len(r['z']))
        if r is MAIN:r['z'][:]=bridge_ref
    r['crossings']=cross
# Shared OSM coordinates and equal-level crossings get exactly one junction position and z.
rtree=STRtree([r['g'] for r in road]);junctions=defaultdict(list);intersections=0
for i,r in enumerate(road):
    for j0 in rtree.query(r['g']):
        j=int(j0)
        if j<=i:continue
        q=road[j]
        endpoint_shared=any(Point(a).distance(Point(b))<.002 for a in [r['g'].coords[0],r['g'].coords[-1]] for b in [q['g'].coords[0],q['g'].coords[-1]])
        if r['props']['layer']!=q['props']['layer'] and not endpoint_shared:continue
        hit=r['g'].intersection(q['g'])
        pts=[hit] if hit.geom_type=='Point' else list(hit.geoms) if hit.geom_type=='MultiPoint' else []
        for pt in pts:
            key=(round(pt.x,4),round(pt.y,4));junctions[key].extend([i,j]);intersections+=1
for key,ids in list(junctions.items()):
    ids=sorted(set(ids));junctions[key]=ids;pt=Point(key);zs=[np.interp(road[i]['g'].project(pt),road[i]['s'],road[i]['z']) for i in ids];special=[z for i,z in zip(ids,zs) if road[i]['props']['bridge']]
    zz=float(np.mean(special or zs))
    for i in ids:
        r=road[i];d=r['g'].project(pt);s=r['s'];z=r['z'];idx=np.searchsorted(s,d)
        if idx<len(s) and abs(s[idx]-d)<1e-5:r['z'][idx]=zz
        else:r['s']=np.insert(s,idx,d);r['z']=np.insert(z,idx,zz);r['a']=np.insert(r['a'],idx,list(key),axis=0)
        # Blend back along each connecting arm to avoid a sharp z seam.
        delta=zz-float(np.interp(d,s,z));r['z']+=delta*np.exp(-((r['s']-d)/30)**2);r['z'][np.argmin(abs(r['s']-d))]=zz
# Stamp near each abutment as an embankment; bridge cells themselves stay carved bed.
roadtree=cKDTree(np.concatenate([r['a'] for r in road]));roadz=np.concatenate([r['z'] for r in road])
def street_z(coords):return roadz[roadtree.query(coords,k=1)[1]]
log(f'Extracted {len(road)} road parts, {len(build)} footprint features, {len(waters)} water lines; building 1 m/4 m terrain.')

# Construct a sinuous low-flow strip in the WEST HALF of each broad river cross-section.
flowpts=[]
xmin,ymin,xmax,ymax=RIVER.bounds
for y in np.arange(ymin,ymax+10,10):
    cuts=lines(RIVER.intersection(LineString([(xmin-10,y),(xmax+10,y)])))
    if not cuts:continue
    cut=max(cuts,key=lambda g:g.length);xlo,_,xhi,_=cut.bounds;span=xhi-xlo
    flowpts.append((xlo+min(span*.28,90)+math.sin(y/70)*min(8,span*.05),y))
FLOW=LineString(flowpts).buffer(12.5,cap_style=2).intersection(RIVER)
weirline=LineString(np.array(MAIN['g'].coords)+[0,-50]).intersection(RIVER)
weirparts=lines(weirline);WEIR=unary_union([l.buffer(1.5,cap_style=2) for l in weirparts]);
# Channel surface polylines with non-increasing downstream beds, anchored to nearby road levels.
for w in waters:
    l=w['g'];s=np.unique(np.r_[np.arange(0,l.length,5),l.length]);a=np.array([l.interpolate(d).coords[0] for d in s]);w['a']=a;w['s']=s
    ref=street_z(a);dem=coarse.sample(bare,a);ref=np.minimum(ref,dem+2)
    w['bed_z']=gaussian_filter1d(ref,max(1,10/5),mode='nearest')-w['depth']
    w['surface_z']=w['bed_z']+w['water_depth']
    if w.get('tinau'):w['bed_z']=river_z(a[:,1])-1;w['surface_z']=w['bed_z']+.35
    w['channel_g']=l.buffer(w['width']/2,cap_style=2).intersection(EXT)
# Lined first 250m intake is a separate geometry and depth rule; vegetation follows downstream.
lined=substring(danav_manual,0,min(250,danav_manual.length)).buffer(3.5,cap_style=2)
canal_solid=unary_union([w['channel_g'] for w in waters if not w.get('tinau')]);
lowtree=cKDTree(np.concatenate([w['a'] for w in waters if not w.get('tinau')]))
lowbed=np.concatenate([w['bed_z'] for w in waters if not w.get('tinau')]);lowwidth=np.concatenate([np.full(len(w['a']),w['width']) for w in waters if not w.get('tinau')]);lowdepth=np.concatenate([np.full(len(w['a']),w['depth']) for w in waters if not w.get('tinau')]);lowwet=np.concatenate([np.full(len(w['a']),w['wet']) for w in waters if not w.get('tinau')]);
GRIDS={};HEIGHTS={};MASKS={};grid_meta={}

def build_terrain(name,g,res):
    grid=Grid(g,res);h,w=grid.h,grid.w;xs,ys=grid.coords();z=np.empty((h,w),dtype='float32');
    for row in range(0,h,192):
        y=ys[row:row+192];xx,yy=np.meshgrid(xs,y);z[row:row+len(y)]=map_coordinates(bare,[(coarse.y1-yy)/20,(xx-coarse.x0)/20],order=3,mode='nearest')
    terrain_inside=grid.mask([EXT])>0;coremask=grid.mask([CORE])>0
    riv=grid.mask([RIVER])>0;flow=grid.mask([FLOW])>0;channel=grid.mask([canal_solid])>0;weirmask=grid.mask([WEIR])>0
    wetmask=np.zeros((h,w),'uint8');surface=np.full((h,w),np.nan,'float32')
    # Braided gravel relief is a bounded procedural reconstruction, not claimed survey detail.
    for row in range(0,h,192):
        y=ys[row:row+192];xx,yy=np.meshgrid(xs,y);cut=z[row:row+len(y)];rm=riv[row:row+len(y)];fm=flow[row:row+len(y)];cm=channel[row:row+len(y)];wm=weirmask[row:row+len(y)]
        bed=river_z(yy)+.22*np.sin(xx/28+yy/47)+.13*np.cos(xx/17-yy/61)
        cut[rm]=bed[rm];cut[fm]=(river_z(yy)-1.1)[fm]
        surf=surface[row:row+len(y)];surf[fm]=(river_z(yy)-.7)[fm];wetmask[row:row+len(y)][fm]=1
        if cm.any():
            coords=np.c_[xx[cm],yy[cm]];dist,ind=lowtree.query(coords);half=lowwidth[ind]/2;rel=np.clip(dist/np.maximum(half,.1),0,1)
            # Trapezoid: flat lower half and sloping vegetated banks; depth reference retained separately.
            vals=lowbed[ind]+lowdepth[ind]*np.clip((rel-.5)/.5,0,1);cut[cm]=vals
            ww=(lowwet[ind]>0)&(rel<.35);mm=wetmask[row:row+len(y)];tmp=mm[cm];tmp[ww]=2;mm[cm]=tmp;temp=surf[cm];temp[ww]=lowbed[ind[ww]]+.4;surf[cm]=temp
        cut[wm]=(river_z(yy)+.8)[wm]
        # A west-side bank transition blends incised Tinau bed into terraces over 8m.
    bankdist,bankinds=distance_transform_edt(~riv,sampling=res,return_indices=True)
    transition=(bankdist>0)&(bankdist<8)
    near=z[bankinds[0],bankinds[1]];alpha=np.clip(bankdist/8,0,1);z[transition]=near[transition]*(1-alpha[transition])+z[transition]*alpha[transition]
    del bankdist,bankinds,near,alpha,transition
    # Road seeds carry longitudinal road/deck elevations; nearest seed defines smooth transverse cross-fall.
    seed=np.zeros((h,w),'uint8');seedz=np.zeros((h,w),'float32');seedwidth=np.zeros((h,w),'float32');priority=np.zeros((h,w),'uint8')
    for r in sorted(road,key=lambda q:0 if q['props']['class'] in ['trunk','primary'] else 1,reverse=True):
        pr=r['props'];l=r['g'];s=np.unique(np.r_[np.arange(0,l.length,max(.5,res*.5)),l.length]);a=np.array(shapely.get_coordinates(shapely.line_interpolate_point(l,s)))
        zs=np.interp(s,r['s'],r['z']);ii=np.rint((grid.y1-a[:,1])/res).astype(int);jj=np.rint((a[:,0]-grid.x0)/res).astype(int);valid=(ii>=0)&(ii<h)&(jj>=0)&(jj<w);ii=ii[valid];jj=jj[valid];zs=zs[valid]
        if pr['bridge']:continue
        # Crossings remain voids under separate deck geometry. Riverbed tracks drape on carved gravel.
        over=(riv[ii,jj]|channel[ii,jj])
        if pr['class'] in ['track','path','footway','steps']:zs[over]=z[ii[over],jj[over]]
        keep=~over;ii=ii[keep];jj=jj[keep];zs=zs[keep]
        seed[ii,jj]=1;seedz[ii,jj]=zs;seedwidth[ii,jj]=pr['carriageway_width_m']/2
    dist,inds=distance_transform_edt(1-seed,sampling=res,return_indices=True)
    nearz=seedz[inds[0],inds[1]];half=seedwidth[inds[0],inds[1]];corridor=(dist<half+5)&~riv&~channel
    target=nearz-.025*np.minimum(dist,half);alpha=np.clip((dist-half)/5,0,1);alpha=alpha*alpha*(3-2*alpha)
    z[corridor]=(target*(1-alpha)+z*alpha)[corridor]
    del seed,seedz,seedwidth,priority,dist,inds,nearz,half,target,alpha,corridor
    # Bridge abutment approach embankments blend within 85m, never raster-fill the river.
    for end in [MAIN['g'].coords[0],MAIN['g'].coords[-1]]:
        cx,cy=end;row0=max(0,int((grid.y1-cy-90)/res));row1=min(h,int((grid.y1-cy+90)/res)+1);col0=max(0,int((cx-grid.x0-90)/res));col1=min(w,int((cx-grid.x0+90)/res)+1)
        if row0>=row1 or col0>=col1:continue
        xx,yy=np.meshgrid(xs[col0:col1],ys[row0:row1]);d=np.hypot(xx-cx,yy-cy);rr=riv[row0:row1,col0:col1];weight=np.exp(-(d/30)**2);a=z[row0:row1,col0:col1];mask=(d<85)&~rr;a[mask]=a[mask]*(1-weight[mask])+bridge_ref*weight[mask]
    # outside the geographic extent is kept as padding and masked out for consumers.
    np.save(OUT/'terrain'/f'{name}_height_m.npy',z.astype('float32'),allow_pickle=False)
    np.save(OUT/'terrain'/f'{name}_water_surface_m.npy',surface,allow_pickle=False)
    Image.fromarray(wetmask).save(OUT/'terrain'/f'{name}_water_mask.png')
    Image.fromarray((terrain_inside*255).astype('uint8')).save(OUT/'terrain'/f'{name}_extent_mask.png')
    Image.fromarray((coremask*255).astype('uint8')).save(OUT/'terrain'/f'{name}_core_mask.png')
    lo=float(z.min());hi=float(z.max());enc=np.round((z-lo)/(hi-lo)*65535).astype('uint16');Image.fromarray(enc).save(OUT/'terrain'/f'{name}_height16.png')
    gy,gx=np.gradient(z,res);nx=-gx;ny=gy;nz=np.ones_like(gx);norm=np.sqrt(nx*nx+ny*ny+1);light=np.array([-.5,.5,.7071]);hill=np.clip((nx*light[0]+ny*light[1]+nz*light[2])/norm*.7+.25,0,1)
    Image.fromarray(np.round(hill*255).astype('uint8')).save(OUT/'terrain'/f'{name}_hillshade.png')
    meta={**META,'grid':{'shape_rows_cols':[h,w],'grid_spacing_m':res,'sampling':'vertices; row 0 north; inclusive endpoint vertices','local_northwest_vertex_m':[grid.x0,grid.y1],'utm_northwest_vertex_m':[OX+grid.x0,OY+grid.y1],'local_southeast_vertex_m':[grid.x0+(w-1)*res,grid.y1-(h-1)*res],'affine_pixel_edges_local':list(grid.tr)[:6],'geographic_bounds_s_w_n_e':CORE_B if name=='core' else OUTER_B},'height_min_m':lo,'height_max_m':hi,'png_decode':'z_m = min_m + uint16 * (max_m-min_m)/65535','png_quantisation_m':(hi-lo)/65535,'npy_dtype':'float32','water_surface_nodata':'NaN denotes dry; elevation is orthometric metres','water_mask_values':{'0':'dry','1':'Tinau flow','2':'canal/perennial low-flow water'},'core_precedence':'core 1m replaces outer 4m wherever core_extent_mask is true','detail_accuracy':'Grid resolution is 1/4m; source DEM resolution is ~30m. Fine morphology is constrained reconstruction, not measured lidar.'}
    writej(OUT/'terrain'/f'{name}.meta.json',{'metadata':meta});GRIDS[name]=grid;HEIGHTS[name]=z;MASKS[name]={'river':riv,'water':wetmask,'channel':channel,'surface':surface,'inside':terrain_inside};grid_meta[name]=meta
    log(f'{name}: {h} x {w} vertices at {res}m; {lo:.1f}–{hi:.1f}m')
    gc.collect()
build_terrain('outer',EXT,4);build_terrain('core',CORE,1)
def sampleterrain(coords):
    a=np.atleast_2d(coords);res=GRIDS['outer'].sample(HEIGHTS['outer'],a);inside=shapely.contains_xy(CORE,a[:,0],a[:,1]);res[inside]=GRIDS['core'].sample(HEIGHTS['core'],a[inside]);return res
# Final normal centrelines come from the carved/flattened terrain. Bridges/crossings retain independent deck profiles.
for r in road:
    p=r['props'];bed=sampleterrain(r['a']);r['bed']=bed
    if not p['bridge'] and not p['culvert']:r['z']=bed.astype(float)
    if p['bridge'] or p['culvert']:
        # Local crossing tests use channel interior, avoiding bank/abutment points.
        candidates=[]
        for w in r['crossings']:
            hit=r['g'].intersection(w['g'])
            if hit.geom_type=='Point':d=r['g'].project(hit);ground=float(sampleterrain([[hit.x,hit.y]])[0]);deck=float(np.interp(d,r['s'],r['z']));candidates.append(deck-ground)
        inriver=shapely.contains_xy(RIVER,r['a'][:,0],r['a'][:,1]);
        if inriver.any():candidates.extend((r['z'][inriver]-bed[inriver]).tolist())
        p['deck_height_above_bed_m']=float(np.median(candidates)) if candidates else None;p['deck_clearance_basis']='sampled carved terrain at channel centre/interior; roadway deck top'
# Use one common 3D node at every graph junction, including layer transition bridge abutments.
JZ={}
for key,ids in junctions.items():
    values=[];special=[]
    for i in ids:
        r=road[i];d=r['g'].project(Point(key));v=float(np.interp(d,r['s'],r['z']));values.append(v)
        if r['props']['bridge']:special.append(v)
    z=float(np.mean(special or values));JZ[key]=z
    for i in ids:
        r=road[i];idx=np.argmin(np.linalg.norm(r['a']-np.array(key),axis=1));r['z'][idx]=z
road_features=[]
for r in road:
    p=r['props'];a=r['a'];z=r['z'];lon,lat=ll(a[:,0],a[:,1]);p.update({'part_id':r['id'],'length_m':r['g'].length,'centreline_local_m':np.c_[a,z].tolist(),'terrain_z_samples_m':r['bed'].tolist(),'z_rule':'deck over void' if p['bridge'] or p['culvert'] else 'sampled carved heightfield','core_intersects':r['g'].intersects(CORE)})
    road_features.append({'type':'Feature','id':r['id'],'geometry':{'type':'LineString','coordinates':np.c_[lon,lat,z].tolist()},'properties':p})
writegeo('roads.geojson',road_features)
# Every densified vertex is a graph node; equal XY shared junctions collapse exactly. Layer-separated crossing points remain distinct.
graphnodes={};edges=[];node_lookup={};adj=defaultdict(set);nidcounter=0
for i,r in enumerate(road):
    ids=[]
    for k,(a,z) in enumerate(zip(r['a'],r['z'])):
        xykey=(round(float(a[0]),4),round(float(a[1]),4));shared=xykey in JZ
        key=(*xykey,0 if shared else r['props']['layer'])
        if key not in node_lookup:
            nid=str(len(node_lookup));node_lookup[key]=nid;graphnodes[nid]=[float(a[0]),float(a[1]),JZ[xykey] if shared else float(z)]
        ids.append(node_lookup[key])
    p=r['props'];motor=p['motor_vehicle']!='no' and p['class'] not in ['path','footway','steps','pedestrian','bridleway','cycleway'];one=p['oneway']
    for k in range(len(ids)-1):
        u,v=ids[k:k+2]
        if u==v:continue
        a,b=np.array(graphnodes[u]),np.array(graphnodes[v]);length=float(np.linalg.norm(a[:2]-b[:2]));eid=str(len(edges));edges.append({'id':eid,'from':v if one=='-1' else u,'to':u if one=='-1' else v,'bidirectional':one not in ['yes','1','-1'],'road_part_id':r['id'],'length_m':length,'length_3d_m':float(np.linalg.norm(a-b)),'class':p['class'],'motor_traffic':motor,'pedestrian':p['class']!='motorway','access':p['access'],'left_hand_traffic':True,'lanes':p['lanes'],'speed_estimate_kph':40 if p['class']=='trunk' else 25 if motor else 5,'bridge':p['bridge'],'culvert':p['culvert']});adj[u].add(v);adj[v].add(u)
components=[];seen=set()
for n in graphnodes:
    if n in seen:continue
    q=[n];seen.add(n);component=[]
    while q:
        v=q.pop();component.append(v)
        for k in adj[v]:
            if k not in seen:seen.add(k);q.append(k)
    components.append(component)
components.sort(key=len,reverse=True)
writej(OUT/'roads_graph.json',{'nodes':graphnodes,'edges':edges,'components':{'count':len(components),'sizes_nodes':[len(c) for c in components],'largest_component_nodes':components[0] if components else []},'topology_policy':'Shared source XY and same-layer geometric crossings are noded exactly; grade-separated crossings are not connected. No invented links between isolated OSM networks. Directed edges honour OSM oneway; weak component diagnostics do not imply directed reachability.'})
log('3D roads and routing graph written; estimating footprint attributes and conflicts.')
# Source footprint geometry is retained. Mapping conflicts are flagged, never silently erased or shrunk.
road_geoms=[r['g'] for r in road];tree=STRtree(road_geoms);corridors=[r['g'].buffer(r['props']['carriageway_width_m']/2) for r in road];corrtree=STRtree(corridors)
conflicts=[];bf=[]
for b in build:
    g=b['g'];c=g.centroid;t=b['tags'];lo,la=ll(c.x,c.y);near=int(tree.nearest(c));r=road[near];distance=g.distance(r['g']);mainfront=r['props']['class'] in ['trunk','primary','secondary','tertiary'] and distance<12
    bazaar=(27.693<la<27.709 and 83.462<lo<83.467 and distance<9) or (mainfront and 27.684<la<27.687 and lo>83.463)
    old=(lo<83.462 and la>27.694)
    commercial=bazaar or t.get('building') in ['commercial','retail','hotel']
    levels=4+(int(b['id'][1:])%4) if bazaar else 1+(int(b['id'][1:])%3)
    source='area estimate';levmin,levmax=(4,7) if bazaar else (1,3)
    if t.get('building:levels'):levels=int(fnum(t['building:levels'],levels));source='OSM levels';levmin=levmax=levels
    if b['id']=='w1455381774':levels=12;levmin,levmax=12,13;source='OSM 12; 2024 SV 12–13';commercial=True
    use=t.get('building:use') or t.get('amenity') or ('commercial_residential' if commercial else 'residential' if t.get('building','yes') in ['yes','house','residential'] else t['building'])
    if t.get('building') in ['roof','shed']:levels=1;levmin=levmax=1;use='shed';source='OSM type'
    if t.get('building') in ['school','hospital','college'] and not t.get('building:levels'):levels=3;levmin,levmax=2,5;source='institution area rule'
    plinth=.65 if old else .4 if commercial else .45
    stz=float(street_z([[c.x,c.y]])[0]);ground=float(sampleterrain([[c.x,c.y]])[0]);height=levels*3.05+(.7 if commercial else .3)
    centre_hits=[int(i) for i in tree.query(g) if g.intersects(road_geoms[int(i)])]
    corr_hits=[int(i) for i in corrtree.query(g) if g.intersects(corridors[int(i)])]
    overlap=bool(corr_hits)
    prop={'osm_id':b['id'],'storeys':levels,'storeys_range':[levmin,levmax],'height_estimate_m':height,'height_basis':source,'use':use,'style':'glass_ACP_bazaar_RCC' if bazaar and Point(c.x,c.y).distance(Point(0,0))<400 else 'old_RCC_brick_with_balconies' if old else 'pastel_RCC_flat_roof_brick_infill','shopfront_shutters':commercial,'signboard':commercial or use in ['school','hospital','college'],'rooftop_tank':int(b['id'][1:])%10<7 and use!='shed','compound_wall_height_m':1.4 if not commercial else 0,'plinth_height_above_street_m':plinth,'ground_z_m':ground,'adjacent_street_z_m':stz,'finished_floor_z_m':max(ground,stz+plinth),'overlaps_road_corridor':overlap,'straddles_road_centreline':bool(centre_hits),'overlap_road_part_ids':[road[i]['id'] for i in corr_hits],'centreline_conflict_road_part_ids':[road[i]['id'] for i in centre_hits],'footprint_area_m2':g.area,'centroid_local_m':[c.x,c.y,ground],'footprint_local_m':mapping(g),'geometry_source':'OSM footprint retained; clip only at extent boundary','attribute_confidence':'survey-supported' if source.startswith('OSM 12') else 'mapped-levels' if source=='OSM levels' else 'estimate','core_intersects':g.intersects(CORE)}
    bf.append(feature(g,prop))
    if centre_hits:conflicts.append({'building_id':b['id'],'road_part_ids':prop['centreline_conflict_road_part_ids']})
writegeo('buildings.geojson',bf)
writej(OUT/'validation/building_road_conflicts.json',{'centreline_conflicts':conflicts,'road_corridor_overlap_count':sum(f['properties']['overlaps_road_corridor'] for f in bf),'resolution':'Requires mapping review. All footprints are retained; flagged conflicts must be resolved before automatic collision generation.'})

log('Writing water, vegetation and evidence-qualified landmarks.')
wf=[]
# River surfaces and dry bars are polygons; elevation comes from every vertex, not one flat z for the whole river.
def waterfeature(g,props,zfunc=None):
    if zfunc:
        coords=shapely.get_coordinates(g);z=zfunc(coords);props['water_surface_z_range_m']=[float(np.min(z)),float(np.max(z))]
        props['surface_geometry_local_xyz_m']=mapping(shapely.transform(shapely.force_3d(g),lambda a:np.c_[a[:,:2],zfunc(a[:,:2])],include_z=True))
    props['geometry_local_m']=mapping(g);return feature(g,props)
wf.append(waterfeature(RIVER,{'id':'tinau_active_bed','kind':'riverbed_extent','wet':False,'material':'braided_boulders_gravel','bed_elevation_rule':'piecewise river profile with bounded 0.35m braided relief','source':'OSM river/riverbank polygons; 2024 survey morphology','water_surface_z_m':None}))
wf.append(waterfeature(RIVER.difference(FLOW),{'id':'tinau_dry_bars','kind':'dry_gravel_bars','wet':False,'material':'gravel_boulders_sand','source':'OSM outline and survey-constrained west-half flow reconstruction','water_surface_z_m':None}))
wf.append(waterfeature(FLOW,{'id':'tinau_wet_channel','kind':'low_flow_channel','wet':True,'width_m':25,'water_depth_m':.4,'placement':'west half; bounded sinuous reconstruction','source':'2024 physical survey; not a traced or measured shoreline'},lambda a:river_z(a[:,1])-.7))
for w in waters:
    if w.get('tinau'):continue
    tree_w=cKDTree(w['a'])
    def wz(a,tw=tree_w,zs=w['surface_z']):return zs[tw.query(a,k=1)[1]]
    props={'id':w['id'],'kind':w['kind'],'width_m':w['width'],'depth_below_street_target_m':w['depth'],'wet':w['wet'],'water_depth_m':w['water_depth'],'bed_material':'concrete_lined' if w['kind']=='canal' else 'vegetated_gravel' if w['kind']=='danav' else 'dry_boulders_gravel','water_surface_z_m':float(np.median(w['surface_z'])) if w['wet'] else None,'surface_profile_local_xyz_m':np.c_[w['a'],w['surface_z']].tolist() if w['wet'] else None,'bed_profile_local_xyz_m':np.c_[w['a'],w['bed_z']].tolist(),'source':'corrections + survey reference route' if w.get('manual') else 'OSM geometry + survey/rule depth','certainty':'model estimate; individual crossings require local verification'}
    wf.append(waterfeature(w['channel_g'],props,wz if w['wet'] else None))
wf.append(waterfeature(lined,{'id':'danav_lined_intake_250m','kind':'lined_canal_intake','width_m':7,'depth_target_m':2.5,'wet':True,'lining':'concrete walls and gabion bank at intake','source':'SV Jul 2024 + Google survey; first 250m approximate'},lambda a:street_z(a)-2.1))
wf.append(waterfeature(WEIR,{'id':'tinau_downstream_weir','kind':'weir','distance_downstream_m':50,'width_streamwise_m':3,'walkway':True,'canal_intake_side':'west','source':'SV Jul 2024; placement reconstructed relative to bridge; corrected map anchor approximate'},lambda a:river_z(a[:,1])+.4))
writegeo('water.geojson',wf)
vf=[]
for v in veg:
    p={'osm_id':v['id'],'kind':v['kind'],'geometry_local_m':mapping(v['g']),'ground_cover':'Sal_mixed_Chure_forest' if v['kind']=='forest' else 'grass_crops' if v['kind']=='field' else 'park_tree_grass','tree_species_rule':['Sal','mixed_broadleaf'] if v['kind']=='forest' else ['palm','pipal','banyan','Norfolk_pine','flowering_shrubs'] if v['kind']=='park' else [],'source':'OSM area; species from reference photos or general area rule','surveyed_individual_trees':False}
    vf.append(feature(v['g'],p))
for e in nodes.values():
    if e.get('tags',{}).get('natural')=='tree':
        c=Point(xy(e['lat'],e['lon']))
        if EXT.covers(c):vf.append(feature(c,{'osm_id':'n'+str(e['id']),'kind':'tree','position_local_m':[c.x,c.y,float(sampleterrain([[c.x,c.y]])[0])],'source':'OSM individual tree'}))
writegeo('vegetation.geojson',vf)
# Keep descriptions directly grounded in the supplied notes, without an external text service.
cor_by={c['name']:c for c in corrections};catalog=[p for cat in ['areas','landmarks','bridges'] for p in places[cat]]
keymap={'traffic_chowk':'Traffic Chowk','mahendra_chowk':'Mahendra Chowk','amarpath':'Amarpath Road','fulbari':'Fulbari','pakhapani':'Pakhapani','buddhanagar':'Buddhanagar','mainabagar':'Mainabagar','hanumangadhi':'Hanumangadhi temple','lions_eye':'Lions Eye Hospital','sub_metro_office':'Butwal Sub-Metropolitan City Office','hyatt':'Hyatt Place Butwal','tinau_bridge_mahendra':'Tinau bridge (Mahendra Hwy)','devinagar_tinau_bridge':'Devinagar Tinau bridge','tinau_bridge_north':'Tinau New Bridge (north bridge, Golpark-Pari Butwal)','tinau_suspension':'Tinau suspension footbridge','shanti_chowk':'Shanti Chowk','jama_masjid':'Butwal Jama Masjid (bridgehead)','padma_chaitya':'Padma Chaitya Vihar','ramnagar':'Ramnagar'}
# Specifications follow the dossier priority. Eye-estimated dimensions carry bounds rather than false precision.
specs={
'fulbari':('Manimukunda Sen Park / Fulbari','Newari red brick gateway with round terracotta arch, white मणिमुकुन्द सेन उद्यान / बुटवल रूपन्देही lettering, pagoda pavilion, gold lions, polycarbonate entrance canopy and iron gates. Inside are palms, white I ❤ BUTWAL FULBARI letters with orange-red heart outline, flowering beds, a 6–7m eroded palace ruin, brick plinths and a red-brick pagoda temple. Ferris wheel and amusement rides per local recollection.','reference photos 2018–2025 and gate SV Feb 2019',None),
'jitgadhi':('Jitgadhi Fort complex','Raised earth plateau with curved battered dark-purple/brown brick ramparts 2.5–3.5m above a dry grass moat; rounded lime-plastered 1–1.5m parapets, mature spreading peepal/banyan with red-white trunk band. Bronze soldier statues, cannon, Ujir Singh Thapa statue, GREATER NEPAL mural, busts/fountain, blue-grey museum, steel skywalk and mushroom gate described as separate components.','reference photos 2018–2025; gate SV Jun 2024',[120,80]),
'bmc':('Butwal Multiple Campus','L-shaped 3-storey main block, long arm about 80–100m. Salmon/terracotta pilasters and floor bands frame cream-white infill; courtyard-facing open corridors, dark timber windows, flat parapet roof, white entry canopy. Grass quad, palms/cycads and blue campus / B.Sc.CSIT / THIS WAY boards.','reference photo Oct 2022',[90,18]),
'traffic_chowk':('Traffic Chowk','Open signal-less T/X junction, centre 35–40m corner-to-corner. Police hand control; 22–25m high-mast with about eight heads, two-sided 4x2.5m education billboard and blue-white base/canopy. Red kerbed corner planter and unfinished rebar column. Divided 2+2 highway, planted 2–2.5m median; glass/ACP 4–7-storey blocks, stacked bilingual and phone-brand boards, telecom masts and dense overhead cables.','SV Jul 2024',[40,35]),
'mahendra_chowk':('Mahendra Chowk obelisk','Round fenced lawn island, about 14–18m in build notes, yellow/black kerb and 1.1m black railing. White tapering square pillar about 8m, 1.2m base to 0.6m top, recessed plaque panels and vertical cream/gold disc about 1m. Pale stepped base. Green Tansen / Pokhara 157 gantry south; hospital blue hoarding SW. No statue.','SV May/Jul 2024; elevated photo Aug 2022',[18,18]),
'milan_chowk':('Milan Chowk','Unfinished unmarked graded/dusty junction about 45–55m, earth heaps, excavator, pipe rails, solar lights and cable tangles. SW pedestrian overbridge has 3m concrete stairs, brown/rust handrails, 5.5–6m roadway clearance, green lane guidance fascia and pyramid roof canopy. Yellow triangular stepped plinth with unresolved dark figure at NW; 3–6-storey corner shops, blue glass SE block and cream arcade NE.','SV May 2024',[50,50]),
'horizon_chowk':('Horizon Chowk','Finished 2+2 Siddhartha Highway cross-section: two about 7m carriageways, 2.5m fenced planted median with yellow/black kerbs and lights. Green strip and service road on west; bollarded footpath on east. Arcaded 3–4-storey buildings.','SV May 2024',None),
'bus_park':('Butwal Bus Park','Yard about 120x80m of asphalt and earth with decorated long-distance buses, shade trees and 3–5-storey hotels. AH2 frontage has patched 25m taxi forecourt, low steel railing, two 10x4m billboards on fat 10m columns; blue/grey glass and ACP commercial block north. Footpath about 2m, 0.25m kerb.','SV May 2024; undated yard photo',[120,80]),
'lph':('Lumbini Provincial Hospital','2024 site behind about 150m of blue 2.5m corrugated steel hoarding; cleared/graded new-block works, older 3–4-storey cream/white/pink ward blocks set back 80–120m. Weathered cylindrical concrete water tank on 15m four-leg braced frame. Cream gate with pagoda pillar caps, red Devanagari name band, Buddha-eye mini stupa and small golden seated Buddha. Gate faces Hospital Line provisionally; new interior unseen.','SV May 2024; gate photo Sep 2021',None),
'lions_eye':('Lions Eye Hospital','Mustard yellow four-storey 30–35x12m block below highway grade, full-length open balconies with cream balustrades and columns, blue glazing, AC units, upper steel canopy and west external stair. Navy blue Devanagari hospital banner. Blue corrugated 30x8m OPD shed and grass/earth verge in front; no footpath.','SV Jul 2024',[33,12]),
'hyatt':('Hyatt Place Butwal','12–13-storey grey/beige slab tower with dark glass corner strip, set back about 30m behind one-storey grey colonnaded podium. Drains under construction with stagnant puddles at frontage in 2024.','SV Jun 2024',None),
'jama_masjid':('Butwal Jama Masjid','Bridgehead two-storey compound below west highway embankment; lime-green and white tiled walls, pointed-arch panels, green steel gates/pilasters and white marble courtyard. Only observed details; no invented dome or minaret.','photosphere Aug 2021 and car SV Jul 2024',None),
'golpark':('Golpark','Median-break junction with rounded noses in 1.5m yellow/black median and white two-rail fence. Two 7m carriageways; unfinished gravel/rubble west apron and Jersey blocks, east housing lane against Chure slope. Sky-blue four-storey balcony block NE, cream five-storey narrow tower and red-roofed shop row west.','SV May 2024',None),
'sub_metro_office':('Butwal Sub-Metropolitan City Office','Red/terracotta gate with white Devanagari name band and black iron gates; older red-white two-storey office and newer five-storey red-cream tower, paver forecourt, yellow/black kerbs and palms.','SV Jul 2024',None),
'buddhanagar':('Buddhanagar','West-bank Devinagar bridge area, ward 11. Chautari has a large pipal/banyan, blue-roofed shelter, yellow/black kerbs, fruit cart and आहाना खाजा घर snack shop. Area physically observed; locality name pin-based and medium confidence.','SV Jun 2024',None)
}
observed_ids=set(specs)|{'amarpath','tinau_bridge_mahendra','devinagar_tinau_bridge','shanti_chowk'}
landmarks=[];candidates=[];landmark_tests=[]
buildtree=STRtree([b['g'] for b in build])
def make_landmark(id,name,lat,lon,spec,evidence,size=None,confirmed=False,confidence='medium',parent=None,era_caveat=None):
    pos=None;orientation=None;foot=None;placement='unknown'
    if lat is not None and lon is not None:
        x,y=xy(lat,lon);pos=[x,y,float(sampleterrain([[x,y]])[0])];pt=Point(x,y);ri=int(tree.nearest(pt));rr=road[ri]['g'];d=rr.project(pt);aa=rr.interpolate(max(0,d-5));bb=rr.interpolate(min(rr.length,d+5));orientation=math.degrees(math.atan2(bb.x-aa.x,bb.y-aa.y))%360
        bi=int(buildtree.nearest(pt));bg=build[bi]['g']
        if bg.distance(pt)<15 and (bg.covers(pt) or id in ['hyatt','bmc','lions_eye']):foot=mapping(bg)
        placement='corrected anchor' if name in cor_by or id in keymap and keymap[id] in cor_by else 'OSM/dossier anchor, not a surveyed centroid'
    return {'id':id,'name':name,'confirmed_physical':confirmed,'confidence':confidence,'evidence':evidence,'position_local_m':pos,'position_wgs84':{'lat':lat,'lon':lon} if pos else None,'placement_basis':placement,'position_uncertainty_m':15 if placement=='corrected anchor' else None,'footprint_local_m':foot,'size_estimate_m':size,'orientation_deg_clockwise_from_north':orientation,'orientation_basis':'nearest road bearing; frontage orientation provisional' if pos else 'unknown','spec':spec,'parent_id':parent,'era':2024,'era_caveat':era_caveat,'size_accuracy':'eye estimates typically ±20%; null means unknown'}
for p0 in catalog:
    p=dict(p0);id=p['id'];corr=cor_by.get(keymap.get(id,''));name=p['name'];lat=p.get('lat');lon=p.get('lon');evidence='OSM/text/pin only; physical observation not supplied';confirmed=id in observed_ids;conf=p.get('confidence','low');spec=p.get('desc','')
    if corr:
        lat=corr['lat'];lon=corr['lon'];name=corr['name'];evidence=corr['evidence'];conf=corr['confidence'];spec=corr.get('note',spec)
        confirmed=confirmed or 'SV-seen' in evidence or 'SV-photosphere' in evidence
    if id in specs:name,spec,evidence,size=specs[id]
    else:size=None
    if id=='ramnagar':lat=lon=None;spec='Local knowledge places Ramnagar roughly north of Amarpath. No physically observed location or coordinates supplied; earlier Hyatt-area pin conflicts with local knowledge and is rejected.';evidence='local recollection, position unresolved';confirmed=False
    if id=='pakhapani':spec='Local knowledge places Pakhapani around ward-2 office, corrected candidate retained. Office/name not physically confirmed by photos or Street View.';confirmed=False
    if id=='hanumangadhi':confirmed=False
    if id=='tinau_bridge_mahendra':spec='Single 1981 RCC Mahendra Highway Tinau bridge, about 235m; 7.5m asphalt roadway and 1.3–1.5m footways, 0.25m kerbs, pipe guards and weathered 1.1m white concrete balustrade. Blue-white solar lights every 30–40m. Deck 7–9m over east dry gravel and 8–10m over west wet channel. 3–5m approach embankments; no new twin/signature bridges in 2024.';size=[MAIN['g'].length,10.3]
    if id=='shanti_chowk':spec='Two-lane 7m asphalt and about 5m earth shoulders per side, shade tree and bus shelter; 2–4-storey buildings including blue glass front.'
    if id=='amarpath':spec='Separate north–south bazaar street east of AH2 south leg; 6m carriageway, 1.2–1.5m footpaths with black/white or yellow/black kerbs, tiled shop steps and shutter bays. Saree/cosmetics boards, dense cables. Hatbazar frontage has a two-storey RCC market row.'
    if not confirmed and ('masjid' in name.lower() or 'mosque' in p.get('kind','')):continue
    caveat='Some reference photos are from 2025; existence/details in 2024 are not independently verified.' if id in ['fulbari','jitgadhi'] else None
    item=make_landmark(id,name,lat,lon,spec,evidence,size,confirmed,conf,era_caveat=caveat)
    (landmarks if confirmed else candidates).append(item)
    if corr and lat is not None:landmark_tests.append({'id':id,'offset_from_corrected_anchor_m':math.hypot(*(np.array(item['position_local_m'][:2])-np.array(xy(corr['lat'],corr['lon'])))),'scope':'anchor only; child placement and real-world positional accuracy not certified'})
# Each physically photographed component is named and specified but shares a parent anchor until its internal placement is surveyed.
components_spec=[
('fulbari_gate','Fulbari park gate','fulbari','Newari red brick and terracotta arch, white मणिमुकुन्द सेन उद्यान / बुटवल रूपन्देही lettering; pagoda pavilion, yellow-gold lions, canopy tunnel, iron gate and 2–3 entrance steps.','SV Feb 2019',None,None),
('fulbari_sign','I ❤ BUTWAL FULBARI sign','fulbari','Large white 3D letters and orange-red heart outline on black posts, dirt/grass patch and potted plants; stone/white-edged flower bed, palms, Norfolk pine and flowering shrubs.','photo Dec 2023',None,None),
('fulbari_palace_ruin','Sen palace ruin','fulbari','Eroded pinkish-brown mud-brick/stone ruin, 6–7m high, rough plaster, two rows of arched niches, top plants, brick tiled platform and right-side stone steps.','photo Oct 2018',[10,6,6.5],None),
('fulbari_pagoda','Fulbari pagoda temple','fulbari','Two-tier near-three-tier red brick pagoda, dark timber wraparound veranda, dark/corrugated roofs and gilt finial; three-step brick plinth, grey slab court, green edging and golden lion/bull statue.','photo Jul 2025',None,'Post-2024 photograph only; include as provisional 2024 component.'),
('fulbari_ferris','Fulbari Ferris-wheel playground','fulbari','Ferris wheel and amusement-corner rides per local recollection; wheel dimensions, location and 2024 configuration unresolved.','local recollection',None,'Physical photo/SV proof is not supplied; candidate component.'),
('jitgadhi_tower','Jitgadhi steel lattice viewing tower','jitgadhi','Tapering 30–35m X-braced lattice pylon, internal spiral stairs and quarter-height platform. 4–5m square top deck, white parapet with green JITGADHI FORT letters and Nepal flag.','reference photos 2018–2025',[8,8,32.5],'Photo date for tower unresolved; 2024 existence not independently dated.'),
('jitgadhi_ramparts','Jitgadhi ramparts and moat','jitgadhi','Curved battered purple/brown brick walls 2.5–3.5m above dry grass moat; rounded lime 1–1.5m parapets, raised earth plateau, lower inner walls and low outer kerb wall; mature spreading tree with red-white trunk band.','reference photos 2018–2025',None,None),
('jitgadhi_statues','Jitgadhi soldier statues','jitgadhi','Life-size bronze-painted Gorkhali and some British figures on lawn/rampart: helmets/caps, tunics and sashes; musket firing, bayonet charge, bow, khukuri/sword and four-boss shield poses.','reference photos 2018–2025',[.7,.7,1.8],None),
('jitgadhi_cannon','Jitgadhi cannon','jitgadhi','Bronze-coloured cannon on black wooden carriage and two large black spoked wheels, on rampart with two crouching crew statues.','reference photos 2018–2025',None,None),
('ujir_singh_thapa','Col. Ujir Singh Thapa statue','jitgadhi','Dark grey/black larger-than-life defender statue on pedestal behind white tubular railing: plumed sirpech/crescent, embroidered long coat with flared cuffs and hands on hips; trees behind.','reference photos 2018–2025',None,None),
('greater_nepal_mural','GREATER NEPAL mural','jitgadhi','White wall 15–20m long and 2.5m high, blue border, grey tiled plaza and black cube benches. Green present Nepal and orange historic territories; BEFORE 1816 AD / वि.सं. १८७३, country labels, blue peak triangles, Nepal flag and GREATER NEPAL letters; commander/axis-point list including Col. Ujir Singh Thapa. Small red-roof pagoda behind.','reference photos 2018–2025',[17.5,.3,2.5],None),
('jitgadhi_busts_fountain','Jitgadhi busts and fountain','jitgadhi','Curved red-brick pedestals with white martyr/commander busts beside round blue fountain pool on grey paved plaza.','reference photos 2018–2025',None,None),
('jitgadhi_museum','Jitgadhi museum/visitor building','jitgadhi','Modern blue-grey two-storey visitor/museum building, glazed upper walls and external steel stairs; adjacent green-white single-storey tin-roof office, boundary razor wire.','reference photos 2018–2025',None,None),
('jitgadhi_skywalk','Jitgadhi skywalk','jitgadhi','Black steel truss footbridge across part of ramparts on concrete pillars; exact span and placement unresolved.','reference photos 2018–2025',None,None),
('jitgadhi_gate','Jitgadhi mushroom-tower gate','jitgadhi','Red brick gatehouse with half-round flanking towers, white cylindrical columns and round red umbrella/mushroom canopies with white underside; crenellations, barred iron gate, स्वागतम् / WELCOME TO JITGADI board, tiled ramp, flag and telecom mast. Faces Gadhi Tole.','SV Jun 2024',None,None)
]
by_id={i['id']:i for i in landmarks}
for id,name,parent,spec,evidence,size,caveat in components_spec:
    baseitem=by_id[parent];pp=baseitem['position_wgs84'];confirmed='recollection' not in evidence
    item=make_landmark(id,name,pp['lat'],pp['lon'],spec,evidence,size,confirmed,'medium',parent,caveat);item['placement_basis']='parent anchor only, exact internal placement unresolved';item['position_uncertainty_m']=None;item['orientation_deg_clockwise_from_north']=None;item['orientation_basis']='unresolved';item['footprint_local_m']=None
    (landmarks if confirmed else candidates).append(item)
# Survey-confirmed additions absent from earlier places.json.
extra=[('hatbazar','Hatbazar',27.7066,83.4638,'120x80m block west of Amarpath, open steel-frame grey corrugated sheds about 3m high and blue tarps; 4–6m earth/concrete aisles, shade tree, two-storey market row on Amarpath and fruit/veg stalls in east side lane.','SV Jul 2024 and undated market photos',[120,80]),('kanti_secondary','Kanti Secondary School',27.7067,83.4651,'Four-storey 70–90m cream/pale-yellow main block, maroon-red floor bands, central projecting tower half-storey above wings and navy KANTI SECONDARY SCHOOL board. Continuous field-facing corridors with white railings, 5–7 entrance steps, blue pipes; navy portal arch and blue lattice gates, pale-blue mural wall. About 90x60m grass field north.','SV Jul 2024 school wall; photos/video Jul 2025',[80,18]),('siddhababa_checkpost','Siddhababa police checkpost',27.7208,83.4690,'White river-side kiosk, orange/red barriers and cones, trees and blue-railed park at mouth of sandstone/conglomerate gorge; highway rock cut 10–20m east.','SV Jul 2024',[4,3]),('buddhanagar_chautari','Buddhanagar Chautari',27.6860,83.4529,'Large pipal/banyan with blue-roof shelter, yellow/black kerbs, fruit cart and snack shop at west end of Devinagar bridge; name board unreadable.','SV Jun 2024',None),('majuwa_bridge','Majuwa khola pul',27.702,83.4587,'RCC slab bridge about 20–30m, 8m carriageway, black/white kerbs/posts and two steel pipe rails, no footways. Vegetated channel 15–20m wide, bed 2–3m below deck.','SV Jun 2024',[25,8]),('mainabagar_culvert','Mainabagar highway khola culvert',27.7046,83.4569,'Short about 10m RCC culvert with cream 0.8m arched-opening concrete balustrade; dry 10–12m boulder/gravel bed 3–4m below road, earth/vegetated banks.','SV Jun 2024',[10,11])]
for id,name,lat,lon,spec,evidence,size in extra:landmarks.append(make_landmark(id,name,lat,lon,spec,evidence,size,True,'medium',era_caveat='Some school details first photographed in 2025; retain provisional era flag.' if id=='kanti_secondary' else None))
for label,a in zip(['west','east'],[MAIN['g'].coords[0],MAIN['g'].coords[-1]]):
    lo,la=ll(*a);item=make_landmark('tinau_board_'+label,'Tinau bridge rusty name board ('+label+' end)',float(la),float(lo),'Rusted white enamel board on posts at bridge end, Devanagari text mostly illegible; only …पुल readable. Do not invent a legible plaque.','reference photo',None,True,'medium','tinau_bridge_mahendra');item['placement_basis']='bridge endpoint proxy; actual board offset unresolved';landmarks.append(item)
writej(OUT/'landmarks.json',{'confirmed_landmarks':landmarks,'unverified_candidates':candidates,'policy':'Confirmed means physically seen in referenced photos/SV, not certified unchanged in 2024. Child positions sharing a parent anchor are NOT precise placement coordinates. Unknown dimensions/orientations are null. Pin-only mosques omitted. Ramnagar has no coordinate.','component_layouts':{'bmc':{'plan_shape':'L','long_arm_length_m':[80,100],'storeys':3,'orientation':'unresolved','template_only':True}}})

# Plots identify only public survey anchors.
fig,ax=plt.subplots(figsize=(12,12));grid=GRIDS['outer'];z=HEIGHTS['outer'];gy,gx=np.gradient(z,4);hill=np.clip((.5*gx-.5*gy+.7071)/np.sqrt(gx*gx+gy*gy+1)*.7+.25,0,1)
ax.imshow(hill,extent=[grid.x0/1000,(grid.x0+(grid.w-1)*4)/1000,(grid.y1-(grid.h-1)*4)/1000,grid.y1/1000],cmap='gray',origin='upper')
for r in road:
    a=np.array(r['g'].coords);ax.plot(a[:,0]/1000,a[:,1]/1000,color='#df762e' if r['props']['class']=='trunk' else '#4da8c6',lw=.55 if r['props']['class']=='trunk' else .12,alpha=.8)
for l in lines(CORE.boundary):a=np.array(l.coords);ax.plot(a[:,0]/1000,a[:,1]/1000,'m-',lw=1)
ax.set(xlabel='East of Traffic Chowk (km)',ylabel='North of Traffic Chowk (km)',title='ALOS-based carved terrain and every OSM highway way');fig.tight_layout();fig.savefig(OUT/'validation/terrain_roads.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(5,1,figsize=(12,15))
sections=[('Siddhababa gorge',27.7283,83.468),('Gorge mouth / north bridge',27.7139,83.4632),('Mahendra Highway bridge',27.7040,83.4613),('Devinagar bridge',27.6857,83.4539),('Sima Marg bridge',27.6667,83.4513)]
for ax,(label,lat,lon) in zip(axs,sections):
    cx,cy=xy(lat,lon);s=np.arange(-600,601,1);a=np.c_[s+cx,np.full(len(s),cy)];ax.plot(s,coarse.sample(base,a),label='ALOS DSM',alpha=.6);ax.plot(s,sampleterrain(a),label='Carved bare earth');ax.set(title=label,xlabel='Metres east of public section anchor',ylabel='Orthometric elevation (m)');ax.grid(alpha=.2);ax.legend()
fig.tight_layout();fig.savefig(OUT/'validation/tinau_cross_sections.png',dpi=150);plt.close(fig)
fig,axs=plt.subplots(3,1,figsize=(12,11));selected=[MAIN,max([r for r in road if r['props']['section_rule']=='Chure_foot_shelf'],key=lambda r:r['g'].length),max([r for r in road if r['props']['section_rule']=='gorge_shelf'],key=lambda r:r['g'].length)]
for ax,r,label in zip(axs,selected,['1981 Tinau bridge','Mahendra Highway Chure shelf','Siddhartha Highway gorge shelf']):
    ax.plot(r['s'],r['z'],label='Road/deck');ax.plot(r['s'],sampleterrain(r['a']),label='Carved terrain');ax.set(title=label,xlabel='Centreline chainage (m)',ylabel='Orthometric elevation (m)');ax.legend();ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'validation/road_profiles.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(11,5));a=MAIN['a'];s=MAIN['s'];bed=sampleterrain(a);ax.fill_between(s,bed,MAIN['z'],color='#eee',label='Deck top to ground');ax.plot(s,bed,color='#97652c',label='Carved gravel / low-flow bed');ax.plot(s,MAIN['z'],color='#222',lw=3,label='1981 roadway deck');ax.plot(s,river_z(a[:,1])-.7,color='#367dc0',ls='--',label='Low-flow water profile (where wet)');ax.set(xlabel='West-to-east bridge chainage (m)',ylabel='Orthometric elevation (m)',title='Single 2024 Tinau bridge: deck versus carved bed');ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'validation/bridge_deck_vs_bed.png',dpi=180);plt.close(fig)
source_paths=[ROOT/'dl/overpass/butwal_all.json',ROOT/'dl/alos/alos_butwal.tif']+[DOS/f for f in ORDER]+[DOS.parent/'COMMON.md'];source_info=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size_bytes':p.stat().st_size} for p in source_paths]
writej(OUT/'sources.meta.json',{'sources':source_info,'priority':ORDER,'geometry_date':'2026-10-11','target_era':2024,'historical_gap':'OSM is a 2026 snapshot, not a complete 2024 extract. Documentary 2024 corrections override attributes; future twin bridges are not modelled. Individual features added after 2024 may remain.','dem_source':'JAXA ALOS AW3D30 cached clip; ~30m optical DSM; exact release not proven by cache','model_methods':{'bare_earth':'20m UTM, open-ground road/field/park weighted Gaussian 180m, plain blend ~80m, forest canopy -3m; cubic 1/4m upsampling','river':'OSM outline; survey elevation anchors, west-half 25m sinuous wet strip and bounded braided relief','channels':'OSM plus corrected Danav route; trapezoidal cuts tied to nearby roads','roads':'survey/class rules, smoothed profile, 2.5% crossfall, 5m edge blend; separate crossing decks'}})
writej(OUT/'validation/build_stats.json',{'counts':{'road_parts':len(road),'distinct_osm_highway_ways':len(set(r['osm_id'] for r in road)),'building_features':len(bf),'core_building_features':sum(f['properties']['core_intersects'] for f in bf),'water_features':len(wf),'vegetation_features':len(vf),'confirmed_landmarks':len(landmarks),'candidate_landmarks':len(candidates),'graph_nodes':len(graphnodes),'graph_edges':len(edges)},'network_components':len(components),'building_centreline_conflicts':len(conflicts),'fitted_town_south_slope_pct':float(fit[1]*100),'main_bridge_length_m':MAIN['g'].length,'main_bridge_deck_z_m':bridge_ref,'corrected_anchor_checks':landmark_tests,'descriptions':'Distilled locally from supplied notes; external GLM drafting rejected by approval review.'})
log('Package generated; run validate_package.py for independent checks and manifest.')
