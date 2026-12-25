"""Reproducible public-site lookup from the cached, untrusted OSM PBF."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,osmium
TERMS=['sauraha','breeding','tengboche','lukla','kala patthar','namche','maya devi','ashoka']
KEEP={'name','name:en','int_name','aeroway','amenity','place','tourism','natural','ele','boundary','wikidata'}
def catalog():
    rows=[]
    for item in osmium.FileProcessor(str(bootstrap.ROOT/'dl/geofabrik_nepal_20261011/nepal.osm.pbf')).with_locations().with_filter(osmium.filter.KeyFilter('name','name:en','aeroway')):
        tags=dict(item.tags);name=(tags.get('name','')+' '+tags.get('name:en','')).lower()
        if not any(t in name for t in TERMS) and tags.get('aeroway') not in ('runway','aerodrome'):continue
        row={'id':item.id,'tags':{k:v for k,v in tags.items() if k in KEEP}}
        if isinstance(item,osmium.osm.Node):row.update(type='node',ll=[item.location.lat,item.location.lon])
        elif isinstance(item,osmium.osm.Way):
            try:coords=[[n.location.lat,n.location.lon] for n in item.nodes]
            except osmium.InvalidLocationError:continue
            row.update(type='way',ll=coords[len(coords)//2],geometry_ll=coords)
        elif isinstance(item,osmium.osm.Relation):row['type']='relation'
        else:continue
        rows.append(row)
    (bootstrap.OUT/'site_catalog.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    print('atlas-1b public site catalog built from cached OSM')
    return rows
if __name__=='__main__':catalog()
