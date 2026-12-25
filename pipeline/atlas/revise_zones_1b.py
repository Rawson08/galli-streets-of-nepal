"""Apply the project's chosen public sites without logging private local data."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json
import numpy as np
from shapely.geometry import Polygon,LineString,Point,shape
from shapely.ops import substring
from build_corridors import xy,ll

def revise():
    root,out=bootstrap.ROOT,bootstrap.OUT
    cfg=json.loads((root/'zones.json').read_text(encoding='utf8'))
    cfg.update(generator='atlas-1b',default_scale=.004,boundary_scale=.03)
    cfg['outline_constraint']='Real OSM Nepal outline follows one similarity; Hausdorff error <2% width'
    cfg['zones']=[z for z in cfg['zones'] if z['id'] not in ('Chitwan visitor core','Sagarmatha Namche visitor core') and not z.get('owner_step1b')]
    def circle(name,center,radius,scale=1.,kind='site',source=None):
        cfg['zones'].append(dict(id=name,kind=kind,shape='circle',center_ll=center,radius_m=radius,
            transition_m=max(350,radius*.8),scale=scale,interior_fraction=.7,owner_step1b=True,
            source=source or 'curated local extent around cached OSM point',boundary_status='approved place scope; prototype extent, not cadastral boundary'))
    def polygon(name,poly,scale=1.,kind='site',source='cached OSM geometry with curated buffer'):
        center=np.array(poly.centroid.coords[0]);ring=np.array(poly.exterior.coords)
        cfg['zones'].append(dict(id=name,kind=kind,shape='polygon',center_ll=ll(center),polygon_ll=[ll(p) for p in ring],
            radius_m=float(np.linalg.norm(ring-center,axis=1).max()),transition_m=500.,scale=scale,interior_fraction=.8,
            owner_step1b=True,source=source,boundary_status='approved place scope; prototype buffer'))
    circle('Sauraha village',[27.5795,84.4960],550.,source='OSM Sauraha lodging/streets and bus-terminal area')
    circle('Sauraha park entrance',[27.5741111,84.4937879],220.,source='OSM node 567142502 park information/entrance area')
    catalog_path=out/'site_catalog.json'
    if not catalog_path.exists():
        from catalog_sites import catalog
        catalog()
    places=json.loads(catalog_path.read_text(encoding='utf8'))
    breeding=next(r for r in places if r['type']=='way' and r['id']==44696492)
    polygon('Sauraha elephant breeding centre',Polygon([xy(p) for p in breeding['geometry_ll']]).buffer(100),source='OSM way 44696492 with 100 m surrounding area')
    rivers=json.loads((out/'rivers_real.json').read_text(encoding='utf8'))['data']
    rapti=[r for r in rivers if 'rapti' in str(r['tags']).lower()]
    at=Point(xy([27.574,84.491]))
    river=min((LineString([xy(p) for p in r['ll']]) for r in rapti),key=lambda r:r.distance(at))
    st=river.project(at);bank=substring(river,max(0,st-650),min(river.length,st+650)).buffer(110,cap_style='flat')
    polygon('Sauraha Rapti riverbank',bank,source='cached OSM Rapti centreline; 1.3 km visitor stretch with 110 m bank buffer')
    roads=json.loads((out/'roads_real.json').read_text(encoding='utf8'))['data']
    bridge=next(r for r in roads if r['osm_id']==45310600)
    polygon('Narayanghat Narayani bridge',LineString([xy(p) for p in bridge['ll']]).buffer(90),source='OSM bridge way 45310600 with 90 m approaches/banks buffer')
    circle('Lukla airstrip and town',[27.6889719,86.7306718],650.,source='OSM village node 303021945; extent includes Tenzing-Hillary airstrip')
    circle('Namche Bazaar',[27.8041662,86.7097956],450.,source='OSM village node 274016404')
    circle('Tengboche monastery area',[27.8358088,86.7646093],300.,source='OSM village node 274018195 and monastery relation 13050800')
    circle('Everest Kala Patthar viewpoint area',[27.9958,86.8284407],350.,source='OSM Kala Patthar peak/viewpoint node 564117511; Everest summit landscape remains compressed')
    circle('Lumbini monastic zone',[27.4915,83.2756],2450.,.06,'town',source='curated monastic masterplan surroundings; sacred garden takes priority')
    for z in cfg['zones']:
        if z['id']=='Lumbini sacred garden':z['boundary_status']='Approved sacred-garden core including Maya Devi temple, pond and Ashokan pillar; monastic zone compressed'
    features=json.loads((out/'boundaries_real.json').read_text(encoding='utf8'))['data']['features']
    parks=[]
    for name in ['Chitwan','Sagarmatha']:
        matches=[b for b in features if b.get('geometry') and b['properties'].get('boundary')=='national_park' and name.lower() in str(b['properties']).lower()]
        for b in matches:
            parks.append({'name':name+' National Park','osm_relation':b['properties']['osm_id'],'real_geometry':b['geometry'],
                          'background_target':.004,'scope':'whole available park geometry remains present; only selected sites are 1:1',
                          'source_scope':b['properties'].get('description','OSM assembled park relation')})
    (out/'parks_real.json').write_text(json.dumps({'generator':'atlas-1b','data':parks,'licence':'ODbL-1.0'},separators=(',',':')),encoding='utf8')
    (root/'zones.json').write_text(json.dumps(cfg,indent=2),encoding='utf8')
    print('atlas-1b zones:',len(cfg['zones']),'public added places; private configuration retained without logging')

if __name__=='__main__':revise()
