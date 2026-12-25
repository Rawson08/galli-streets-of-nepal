# atlas-1: AWS Terrarium corridor coverage, zoom 11; bounded download concurrency.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import argparse, json, math
from concurrent.futures import ThreadPoolExecutor
from fetch_osm import download
from build_corridors import xy,ll
import numpy as np
ROOT,OUT=bootstrap.ROOT,bootstrap.OUT
SOURCE=ROOT/'dl'/'dem_aws_terrarium_20261011'
SOURCE.mkdir(parents=True,exist_ok=True)
def tile(lat,lon,z):
    n=2**z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def fetch(z=11,country=False):
    c=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'));wanted=set()
    # Cover a 5 km band around all road vertices, retaining DEM beyond the road itself.
    for r in c['routes']:
        for la,lo in r['ll']:
            x0,y0=tile(la-.045,lo-.052,z);x1,y1=tile(la+.045,lo+.052,z)
            wanted.update((x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y1),int(y0)+1))
    if country:
        from boundary import outline
        from shapely.geometry import Polygon,box
        ring=max(outline(),key=len);region=Polygon([(p[1],p[0]) for p in map(ll,ring)]).buffer(.025)
        lo0,la0,lo1,la1=region.bounds;x0,y1=tile(la0,lo0,z);x1,y0=tile(la1,lo1,z)
        def latitude(y):return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**z))))
        for x in range(int(x0),int(x1)+1):
            for y in range(int(y0),int(y1)+1):
                bounds=box(x/2**z*360-180,latitude(y+1),(x+1)/2**z*360-180,latitude(y))
                if region.intersects(bounds):wanted.add((x,y))
    previous=json.loads((OUT/'dem_manifest.json').read_text(encoding='utf8')) if (OUT/'dem_manifest.json').exists() else {'tiles':[]}
    cached={(r['z'],r['x'],r['y']):r for r in previous['tiles']}
    def get(t):
        x,y=t
        if (z,x,y) in cached and (ROOT/cached[(z,x,y)]['path']).exists():return cached[(z,x,y)]
        folder=ROOT/'dl/dem_terrarium_step1b_20261011'/f'{z}_{x}_{y}';folder.mkdir(parents=True,exist_ok=True)
        dest=folder/'tile.png';download(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',dest)
        from PIL import Image
        with Image.open(dest) as im:
            if im.size!=(256,256):raise ValueError('Unexpected DEM tile size')
            im.verify()
        return {'z':z,'x':x,'y':y,'path':str(dest.relative_to(ROOT))}
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(get,sorted(wanted)))
    (OUT/'dem_manifest.json').write_text(json.dumps({'generator':'atlas-1b','source':'AWS elevation-tiles-prod / Mapzen Terrain Tiles','zoom':z,'tiles':rows,'coverage':'whole Nepal plus 5 km corridor bands' if country else '5 km buffered two OSM corridors','decode':'height_m = R*256 + G + B/256 - 32768','attribution':'Mapzen; SRTM/GMTED2010 data courtesy of USGS; NASA/NGA','licence_notes':'retain downloaded joerd attribution.md including source-specific redistribution caveats; no blanket CC0 claim'},indent=2),encoding='utf8')
    print('atlas-1 DEM cached',len(rows),'zoom',z,'tiles')
class DEM:
    def __init__(self):
        self.manifest=json.loads((OUT/'dem_manifest.json').read_text(encoding='utf8'));self.paths={(t['z'],t['x'],t['y']):ROOT/t['path'] for t in self.manifest['tiles']};self.cache={}
    def sample(self,lat,lon):
        from PIL import Image
        z=self.manifest['zoom'];x,y=tile(lat,lon,z);key=(z,int(x),int(y))
        if key not in self.paths:raise ValueError('DEM query outside cached corridor coverage')
        if key not in self.cache:
            with Image.open(self.paths[key]) as im:a=np.array(im.convert('RGB'),dtype=float)
            self.cache[key]=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
        # Pixel-center bilinear sampling with cross-tile borders.
        fx=x*256-.5;fy=y*256-.5;ix=math.floor(fx);iy=math.floor(fy);tx=fx-ix;ty=fy-iy
        def pixel(px,py):
            k=(z,px//256,py//256)
            if k not in self.paths:k=key;px=min(255,max(0,px-int(x)*256));py=min(255,max(0,py-int(y)*256))
            if k not in self.cache:
                with Image.open(self.paths[k]) as im:a=np.array(im.convert('RGB'),dtype=float)
                self.cache[k]=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
            return self.cache[k][py%256,px%256]
        return float((1-ty)*((1-tx)*pixel(ix,iy)+tx*pixel(ix+1,iy))+ty*((1-tx)*pixel(ix,iy+1)+tx*pixel(ix+1,iy+1)))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--zoom',type=int,choices=[10,11,12],default=11);ap.add_argument('--country',action='store_true');a=ap.parse_args();fetch(a.zoom,a.country)
