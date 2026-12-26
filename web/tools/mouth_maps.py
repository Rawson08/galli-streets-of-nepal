# The ground picture (public/data/maps.webp, maps_s.webp) knows how far it is to the edge of the tarmac; without this the new mouth west of the bridge is painted as sand.
# Puts the tarmac of src/junction.json into it. Run again after tools/export_world.py: python tools/mouth_maps.py
import json,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt,binary_closing
J=json.load(open('src/junction.json'));w=json.load(open('public/data/world.json',encoding='utf8'));X0,Z0=w['bounds'][0],w['bounds'][2]
O=np.array(J['out']).reshape(-1,2);cx,cz=O.mean(0);R=48
for f,k,q in(('maps',1,74),('maps_s',2,56)):
    im=Image.open(f'public/data/{f}.webp').convert('L');a=np.array(im);H=a.shape[0]//4;i0,j0=int((cx-R-X0)/k),int((cz-R-Z0)/k);n=2*R//k;g=a[H+j0:H+j0+n,i0:i0+n]
    m=Image.new('L',(n*4,n*4),0);ImageDraw.Draw(m).polygon([((x-X0)/k*4-i0*4,(z-Z0)/k*4-j0*4) for x,z in O],fill=1);m=np.array(m).reshape(n,4,n,4).mean((1,3))>.4
    old=g.astype(float);from_m=edt(~m)*k
    # old road and mouth are one surface: distance to the edge of both together, or the old edge stays as a strip of sand between them
    M=binary_closing(m|(old<150),iterations=3//k+1)&((old<150)|m|(from_m<4));sd=np.where(M,-edt(M),edt(~M))*k*15.5+128;new=np.where(from_m<9,np.minimum(old,sd),old).clip(0,255)
    # dots within the mouth's own footways count as road too: these are covered by their stones
    a[H+j0:H+j0+n,i0:i0+n]=np.round(new);Image.fromarray(a).save(f'public/data/{f}.webp',quality=q,method=6);print(f,'dots changed',int((np.abs(new-old)>8).sum()))
