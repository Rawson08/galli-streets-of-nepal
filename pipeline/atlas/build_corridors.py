try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# atlas-1: connected, undirected offline OSM corridor extraction (LHT metadata).
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json, math, heapq, re
import numpy as np
from scipy.spatial import cKDTree
from pyproj import Transformer
ROOT,OUT=bootstrap.ROOT,bootstrap.OUT
PROJECT=Path(gp("@ws/galli-prototype"))
PROJ=Transformer.from_crs('EPSG:4326','EPSG:32644',always_xy=True)
UNPROJ=Transformer.from_crs('EPSG:32644','EPSG:4326',always_xy=True)
def xy(ll):
    x,y=PROJ.transform(ll[1],ll[0]);return np.array([x,-y])
def ll(p):
    lo,la=UNPROJ.transform(p[0],-p[1]);return [la,lo]
# These are search hints, not invented route geometry. Exported route points are OSM nodes.
HINTS={
 'Kalanki':[27.6931,85.2807], 'Nagdhunga tunnel':[27.6998,85.2170],
 'Naubise':[27.7214,85.1551], 'Galchhi':[27.7982,85.0030],
 'Benighat':[27.8143,84.7792], 'Malekhu':[27.8088,84.8327],
 'Mugling':[27.8585,84.5578], 'Dumre':[27.9697,84.4170],
 'Damauli':[27.9734,84.2725], 'Pokhara':[28.1980,83.9860],
 'Putalibazar':[28.0980,83.8740], 'Waling':[27.9850,83.7600],
 'Tansen':[27.8665,83.5460], 'Siddhababa':[27.7310,83.4660],
 'Narayanghat':[27.6990,84.4180], 'Bharatpur':[27.6830,84.4360],
 'Narayani bridge':[27.7040,84.4140], 'Chitwan turnoff':[27.6810,84.4090],
 'Devghat':[27.7460,84.4180], 'Daunne':[27.5670,83.8710],
 'Bardaghat':[27.5550,83.7920], 'Sunwal':[27.6340,83.6540],
 'Butwal north stub':[27.7260,83.4650], 'Butwal east stub':[27.6930,83.4940]}
COMMON=['Kalanki','Nagdhunga tunnel','Naubise','Galchhi','Malekhu','Benighat','Mugling']
RED=COMMON+['Dumre','Damauli','Pokhara','Putalibazar','Waling','Tansen','Siddhababa','Butwal north stub']
PURPLE=COMMON+['Narayanghat','Narayani bridge','Daunne','Bardaghat','Sunwal','Butwal east stub']

def anchors():
    b=json.loads((PROJECT/'data/btl_roads.json').read_text(encoding='utf8'))
    k=json.loads((PROJECT/'data/ktm_roads.json').read_text(encoding='utf8'))
    hw=b['highway'];deg={}
    for e in b['edges']:
        for n in [e['a'],e['b']]:deg[n]=deg.get(n,0)+1
    # A clipped trunk endpoint can also touch secondary streets, so total graph
    # degree is not an endpoint test. Select the easternmost Mahendra node itself.
    candidates={n for e in b['edges'] if e['cls']=='trunk' and ('Mahendra' in e.get('name','') or 'NH01' in e.get('ref','')) for n in [e['a'],e['b']]}
    if not candidates:raise RuntimeError('No Mahendra Highway anchor in current Butwal graph')
    east=max(candidates,key=lambda n:b['nodes'][n][0])
    assert east!=hw['end'] and b['nodes'][east][0]>hw['end_xy'][0], 'East and north Butwal anchors must differ'
    # Unwarped endpoints are outside any private zone lens. Invert the city's original projection.
    def unb(p):
        a,o=b['origin'];ox,oz=b['offset'];s=b['scale']
        return [a-(p[1]-oz)/(110540*s),o+(p[0]-ox)/(111320*math.cos(math.radians(a))*s)]
    def unk(p):
        a,o=k['origin'];s=k['scale'];return [a-p[1]/(110540*s),o+p[0]/(111320*math.cos(math.radians(a))*s)]
    return {'generator':'atlas-1','Kalanki':{'ll':unk(hw['start_xy']),'game':hw['start_xy'],'node':hw['start']},'Butwal north stub':{'ll':unb(hw['end_xy']),'game':hw['end_xy'],'node':hw['end']},'Butwal east stub':{'ll':unb(b['nodes'][east]),'game':b['nodes'][east],'node':east},'policy':'Kalanki exact; rigid module translations/rotation reported for Butwal; no city rescale hidden'}

def build():
    roads=json.loads((OUT/'roads_real.json').read_text(encoding='utf8'))['data']
    places=json.loads((OUT/'places_real.json').read_text(encoding='utf8'))['data']
    osm_places={}
    for name in HINTS:
        candidates=[p for p in places if name.lower() in [p['tags'].get('name','').lower(),p['tags'].get('name:en','').lower()] and np.linalg.norm(xy([p['lat'],p['lon']])-xy(HINTS[name]))<15000]
        if candidates:
            match=min(candidates,key=lambda p:np.linalg.norm(xy([p['lat'],p['lon']])-xy(HINTS[name])))
            HINTS[name]=[match['lat'],match['lon']];osm_places[name]={'osm_id':match['osm_id'],'ll':HINTS[name],'tags':match['tags']}
    an=anchors();(OUT/'anchors.json').write_text(json.dumps(an,indent=2),encoding='utf8')
    for n in ['Kalanki','Butwal north stub','Butwal east stub']:HINTS[n]=an[n]['ll']
    nodes={};adj={};edges=[]
    for w in roads:
        if not any(27.4<=p[0]<=28.3 and 83.3<=p[1]<=85.4 for p in w['ll']):continue
        t=w['tags']
        if t.get('access') in ('no','private') or t.get('motor_vehicle')=='no':continue
        for a,b,p,q in zip(w['node_ids'],w['node_ids'][1:],w['ll'],w['ll'][1:]):
            nodes[a]=p;nodes[b]=q
            d=float(np.linalg.norm(xy(p)-xy(q)))
            if d<=0:continue
            i=len(edges);edges.append({'a':a,'b':b,'way':w['osm_id'],'tags':t,'real_m':d})
            # Major route preference avoids cutting through minor shortcuts. Preserve tunnels in routing.
            factor={'motorway':1,'trunk':1,'primary':1.15,'secondary':2,'trunk_link':1.05,'primary_link':1.2,'secondary_link':2}.get(t.get('highway'),3)
            adj.setdefault(a,[]).append((b,i,d*factor));adj.setdefault(b,[]).append((a,i,d*factor))
    ids=list(nodes);coords=np.array([xy(nodes[i]) for i in ids]);tree=cKDTree(coords)
    # Snap each hint to the nearest node on trunk/primary roads; tunnel hint explicitly snaps to a tunnel way.
    majorids={e[k] for e in edges if e['tags'].get('highway') in ('trunk','primary','motorway') for k in ['a','b']}
    tunnelids={e[k] for e in edges if e['tags'].get('tunnel') not in (None,'no') and 'agdhunga' in e['tags'].get('name','') for k in ['a','b']}
    if not tunnelids:tunnelids={e[k] for e in edges if e['tags'].get('tunnel') not in (None,'no') and np.linalg.norm(xy(nodes[e['a']])-xy(HINTS['Nagdhunga tunnel']))<10000 for k in ['a','b']}
    snaps={}
    for name,p in HINTS.items():
        allowed=tunnelids if name=='Nagdhunga tunnel' and tunnelids else majorids
        n=min(allowed,key=lambda i:np.linalg.norm(xy(nodes[i])-xy(p)))
        snaps[name]={'node':n,'ll':nodes[n],'hint_snap_m':float(np.linalg.norm(xy(nodes[n])-xy(p))),'source':'OSM road node; OSM place or curated search hint','place':osm_places.get(name)}
    def path(a,b):
        dist={a:0};prev={};heap=[(0,a)]
        while heap:
            d,n=heapq.heappop(heap)
            if d!=dist[n]:continue
            if n==b:break
            for m,e,w in adj[n]:
                nd=d+w
                if nd<dist.get(m,math.inf):dist[m]=nd;prev[m]=(n,e);heapq.heappush(heap,(nd,m))
        if b not in dist:raise RuntimeError('OSM graph is disconnected; no fabricated connector permitted')
        out=[]
        while b!=a:
            n,e=prev[b];out.append((n,b,e));b=n
        return out[::-1]
    common=[];common_indices={COMMON[0]:0}
    for a,b in zip(COMMON,COMMON[1:]):
        common+=path(snaps[a]['node'],snaps[b]['node']);common_indices[b]=len(common)
    routes=[]
    for name,color,names in [('red','#dc3741',RED),('purple','#803bcb',PURPLE)]:
        chain=common.copy();indices=common_indices.copy()
        for a,b in zip(names[len(COMMON)-1:],names[len(COMMON):]):
            chain+=path(snaps[a]['node'],snaps[b]['node']);indices[b]=len(chain)
        route={'id':name,'color':color,'waypoint_order':names,'waypoint_indices':indices,'waypoints':{n:snaps[n] for n in names},'ll':[nodes[chain[0][0]]]+[nodes[b] for a,b,e in chain],'node_ids':[chain[0][0]]+[b for a,b,e in chain],'segments':[{**edges[e],'a':a,'b':b} for a,b,e in chain]}
        route['real_m']=sum(e['real_m'] for e in route['segments']);routes.append(route)
        print('atlas-1',name,'real km',round(route['real_m']/1000,2),'segments',len(chain),'tunnel segments',sum(e['tags'].get('tunnel') not in (None,'no') for e in route['segments']))
    extras={n:{'ll':HINTS[n],'source':'OSM place point' if n in osm_places else 'curated off-road POI; project review','place':osm_places.get(n),'nearest_road':snaps[n]} for n in ['Bharatpur','Chitwan turnoff','Devghat']}
    (OUT/'corridors_real.json').write_text(json.dumps({'generator':'atlas-1','licence':'ODbL-1.0','attribution':'© OpenStreetMap contributors','shared_nodes':len(common)+1,'routes':routes,'nearby_sites':extras},separators=(',',':')),encoding='utf8')
    print('atlas-1 hint snaps max metres',round(max(s['hint_snap_m'] for s in snaps.values())))
if __name__=='__main__':build()
