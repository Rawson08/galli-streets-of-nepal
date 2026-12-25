# atlas-1: cache untrusted OSM bytes; execute only this locally authored parser.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap
import argparse, hashlib, json, time, urllib.request
ROOT, OUT = bootstrap.ROOT, bootstrap.OUT
SOURCE = ROOT / 'dl' / 'geofabrik_nepal_20261011'
SOURCE.mkdir(parents=True, exist_ok=True)

def download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return
    partial = dest.with_suffix(dest.suffix + '.partial')
    req = urllib.request.Request(url, headers={'User-Agent':'Galli-atlas-1 offline research'})
    with urllib.request.urlopen(req, timeout=180) as r, partial.open('wb') as f:
        while chunk := r.read(1024 * 1024):
            f.write(chunk)
    partial.replace(dest)
    (dest.with_suffix(dest.suffix+'.meta.json')).write_text(json.dumps({
        'generator':'atlas-1','url':url,'retrieved_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'bytes':dest.stat().st_size,'sha256':hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()
    },indent=2),encoding='utf8')

def fetch():
    download('https://download.geofabrik.de/asia/nepal-latest.osm.pbf',SOURCE/'nepal.osm.pbf')
    download('https://download.geofabrik.de/asia/nepal.poly',SOURCE/'nepal.poly')
    download('https://raw.githubusercontent.com/tilezen/joerd/master/docs/attribution.md',ROOT/'dl'/'dem_aws_terrarium_20261011'/'attribution.md')

def parse():
    import osmium
    from shapely.geometry import LineString, mapping
    from shapely.ops import polygonize, unary_union
    relations, places = [], []
    class Index(osmium.SimpleHandler):
        def node(self,n):
            t=dict(n.tags)
            if t.get('place') in ('city','town','village','hamlet'):
                places.append({'osm_id':n.id,'lat':n.location.lat,'lon':n.location.lon,'tags':t})
        def relation(self,r):
            t=dict(r.tags)
            if t.get('boundary')=='administrative' or t.get('heritage')=='1' or t.get('boundary')=='national_park':
                relations.append({'osm_id':r.id,'tags':t,'members':[{'id':m.ref,'type':m.type,'role':m.role} for m in r.members]})
    handler=Index()
    for item in osmium.FileProcessor(str(SOURCE/'nepal.osm.pbf')).with_filter(osmium.filter.KeyFilter('place','boundary','heritage')):
        if isinstance(item,osmium.osm.Node):handler.node(item)
        elif isinstance(item,osmium.osm.Relation):handler.relation(item)
    print('atlas-1 indexed',len(places),'places and',len(relations),'relations',flush=True)
    needed={m['id'] for r in relations for m in r['members'] if m['type']=='w'}
    boundary_ways, roads, rivers = {}, [], []
    class Ways(osmium.SimpleHandler):
        def way(self,w):
            t=dict(w.tags)
            major=t.get('highway') in ('motorway','trunk','primary','secondary','motorway_link','trunk_link','primary_link','secondary_link')
            river=t.get('waterway') in ('river','stream')
            if not (major or river or w.id in needed): return
            try: p=[[n.location.lat,n.location.lon] for n in w.nodes]
            except osmium.InvalidLocationError: return
            if len(p)<2:return
            if w.id in needed: boundary_ways[w.id]=p
            # River coverage includes a broad band containing both routes.
            inside=any(27.35<=a<=28.35 and 83.2<=b<=85.55 for a,b in p)
            row={'osm_id':w.id,'tags':t,'node_ids':[n.ref for n in w.nodes],'ll':p}
            if major:roads.append(row)
            if river and inside:rivers.append(row)
    Ways().apply_file(str(SOURCE/'nepal.osm.pbf'),locations=True,idx='flex_mem')
    features=[]
    for r in relations:
        outer=[LineString([(b,a) for a,b in boundary_ways[m['id']]]) for m in r['members'] if m['type']=='w' and m['role'] in ('','outer') and m['id'] in boundary_ways]
        inner=[LineString([(b,a) for a,b in boundary_ways[m['id']]]) for m in r['members'] if m['type']=='w' and m['role']=='inner' and m['id'] in boundary_ways]
        polygons=list(polygonize(outer))
        geom=unary_union(polygons) if polygons else None
        if geom is not None and inner:geom=geom.difference(unary_union(list(polygonize(inner))))
        features.append({'type':'Feature','properties':{'osm_id':r['osm_id'],**r['tags'],'assembly_complete':bool(polygons)},'geometry':mapping(geom) if geom is not None else None,'members':r['members']})
    for name,data in [('roads',roads),('rivers',rivers),('places',places),('boundaries',{'type':'FeatureCollection','features':features})]:
        (OUT/(name+'_real.json')).write_text(json.dumps({'generator':'atlas-1','source':'Geofabrik Nepal OSM','licence':'ODbL-1.0','attribution':'© OpenStreetMap contributors','data':data},separators=(',',':')),encoding='utf8')
    print('atlas-1 OSM parsed:',len(roads),'major road ways;',len(rivers),'rivers;',len(places),'places;',len(features),'boundaries')

if __name__=='__main__':
    (ROOT/'dl'/'dem_aws_terrarium_20261011').mkdir(parents=True,exist_ok=True)
    ap=argparse.ArgumentParser();ap.add_argument('--parse-only',action='store_true');ap.add_argument('--fetch-only',action='store_true');a=ap.parse_args()
    if not a.parse_only:fetch()
    if not a.fetch_only:parse()
