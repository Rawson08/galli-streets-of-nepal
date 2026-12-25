"""Bare earth where the satellite sees no green: raises the fourth part of maps.webp and maps_s.webp (trodden ground: no grass, dust colour) from tools/green.png. Run once after tools/export_world.py wrote them; a second run changes nothing much.
usage: python tools/trees_bare.py public/data"""
import sys,numpy as np
from PIL import Image
g=Image.open(__file__.replace('trees_bare.py','green.png'));D=sys.argv[1]
for f,k in(('maps.webp',dict(quality=70,method=6)),('maps_s.webp',dict(quality=50,method=6))):
    a=np.asarray(Image.open(f'{D}/{f}').convert('L')).copy();n=a.shape[1];h=a.shape[0]//4
    d=np.asarray(g.getchannel(1).resize((n,h),Image.BICUBIC)).astype('f4')/255;t=np.clip((.25-d)/.13,0,1);b=(t*t*(3-2*t)*.72*255).astype('u1');o=a[3*h:];print(f,'bare before',round(o.mean()/255,3),end=' ');a[3*h:]=np.maximum(o,b);print('after',round(a[3*h:].mean()/255,3));Image.fromarray(a).save(f'{D}/{f}',**k)
