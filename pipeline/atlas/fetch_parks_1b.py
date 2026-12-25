"""Cache NTNC's full Chitwan geometry as untrusted JSON, with provenance."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,urllib.request,time,hashlib
from urllib.parse import urlencode
from shapely.geometry import shape
folder=bootstrap.ROOT/'dl/ntnc_chitwan_20261011';folder.mkdir(parents=True,exist_ok=True)
url='http://geoportal.ntnc.org.np/geoserver/ows?'+urlencode({'service':'WFS','version':'1.0.0','request':'GetFeature','typeName':'ntnc:Chitwan_National_Park','outputFormat':'application/json','srsName':'EPSG:4326'})
dest=folder/'chitwan.geojson'
if not dest.exists():
    request=urllib.request.Request(url,headers={'User-Agent':'Galli-atlas-1b source research'})
    with urllib.request.urlopen(request,timeout=30) as response:raw=response.read(8_000_000)
    parsed=json.loads(raw)
    if parsed.get('type')!='FeatureCollection' or not parsed.get('features'):raise ValueError('Unexpected NTNC response; not a geographic feature collection')
    dest.write_bytes(raw)
    (folder/'chitwan.geojson.meta.json').write_text(json.dumps({'url':url,'retrieved_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},indent=2),encoding='utf8')
data=json.loads(dest.read_text(encoding='utf8'))
for f in data['features']:
    g=shape(f['geometry'])
    if not g.is_valid or not (83<g.bounds[0]<86 and 26<g.bounds[1]<29):raise ValueError('Unexpected Chitwan geometry')
print('NTNC full Chitwan geometry cached; inspect attribution/licence before derived export')
