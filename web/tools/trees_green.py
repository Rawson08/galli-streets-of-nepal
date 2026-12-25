"""Fetches the open green data of the square and lays it on the game's metre grid: canopy height 1 m (Meta and WRI, CC BY 4.0) and Sentinel-2 bands 10 m
(Copernicus, free and open). Only the needed windows are read. usage: python tools/trees_green.py OUT.npz tools/green.png     needs rasterio, pyproj, numpy"""
import os,sys,json,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.windows import from_bounds,Window
from rasterio.transform import Affine
from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='3')
E0,N0,UE,UN=-232.25,-21.89,743189.9630886554,3066615.0644775545   # as in tools/export_world.py; the map's own zero in UTM 44N
b=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public/data/world.json')))['bounds'];b=[b[0],b[2],b[1],b[3]]
print('bounds',b);x0,z0,x1,z1=[int(np.floor(v)) for v in b[:2]]+[int(np.ceil(v)) for v in b[2:]];W,H=x1-x0,z1-z0
T1=Affine(1,0,UE+E0+x0,0,-1,UN+N0-z0);out={'x0':x0,'z0':z0}      # row = z-z0, column = x-x0
c=np.zeros((H,W),'u1');t=Transformer.from_crs(32644,3857,always_xy=True);X,Y=t.transform([UE+E0+x0,UE+E0+x1]*2,[UN+N0-z0,UN+N0-z0,UN+N0-z1,UN+N0-z1])
for q in('123130330',):
    with rasterio.open(f'/vsicurl/https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{q}.tif') as r:
        w=from_bounds(min(X)-20,min(Y)-20,max(X)+20,max(Y)+20,r.transform).intersection(Window(0,0,r.width,r.height)).round_offsets().round_lengths();print(q,w);a=r.read(1,window=w);k=np.zeros((H,W),'u1')
        reproject(a,k,src_transform=r.window_transform(w),src_crs=r.crs,dst_transform=T1,dst_crs='EPSG:32644',resampling=Resampling.nearest);c=np.maximum(c,k)
out['chm']=c;print('canopy',c.shape,c.max(),(c>=3).mean())
for d in['S2C_44RQR_20250330_0','S2C_44RQR_20260414_0','S2C_44RQR_20251016_0','S2C_44RQR_20261110_0']:
    y,m=d[10:14],str(int(d[14:16]))
    for B in['B02','B03','B04','B08']:
        with rasterio.open(f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/44/R/QR/{y}/{m}/{d}_L2A/{B}.tif') as r:
            w=from_bounds(UE+E0+x0,UN+N0-z1,UE+E0+x1,UN+N0-z0,r.transform);w=Window(int(w.col_off)-3,int(w.row_off)-3,int(w.width)+7,int(w.height)+7);a=r.read(1,window=w);c=np.zeros((H//5,W//5),'u2')
            reproject(a,c,src_transform=r.window_transform(w),src_crs=r.crs,dst_transform=T1*Affine.scale(5),dst_crs='EPSG:32644',resampling=Resampling.bilinear);out[d[10:18]+B]=c
    print(d,out[d[10:18]+'B04'].mean(),out[d[10:18]+'B08'].mean())
np.savez_compressed(sys.argv[1],**out)
# the small picture the planting reads: one point for 2 x 2 m, red = highest crown in it (m x 7), green = how green it stays in the dry spring (NDVI x 255), blue = autumn; alpha = town (more than 6 % houses in 61 m)
from PIL import Image
from scipy.ndimage import uniform_filter
nd=lambda d:(lambda r,n:np.kron((n-r)/(n+r+1),np.ones((5,5))))(out[d+'B04'].astype(float),out[d+'B08'].astype(float));P=lambda a:np.pad(a,((0,H-a.shape[0]),(0,W-a.shape[1])),mode='edge')
two=lambda a,f:f(a[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2),axis=(1,3));q=lambda a:np.clip(a*255,0,255).astype('u1')
m=np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public/data/maps.webp')).convert('L'))[:H]
town=uniform_filter((m<8).astype('f4'),61)>.06
Image.fromarray(np.stack([two(np.minimum(out['chm'],36)*7,np.max).astype('u1'),q(two(P((nd('20250330')+nd('20260414'))/2),np.mean)),q(two(P((nd('20251016')+nd('20261110'))/2),np.mean)),two(town*255,np.max).astype('u1')],-1),'RGBA').save(sys.argv[2],optimize=True)
