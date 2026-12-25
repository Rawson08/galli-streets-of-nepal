# The tightest six-cornered outline (symmetric, since cards are mirrored at random) that holds each picture of the leaf sheet: half widths at the foot, the middle and the top, and the height of the middle.
# usage: python -I tools/trees_hull.py <work>/sheet.png <work>/hull.json
import sys,numpy as np;from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA');a=np.array(im)[...,3];S=a.shape[0]/4
C=dict(mangoA=[0,0,1,1],mangoB=[1,0,1,1],peepal=[2,0,1,1],sal=[3,0,1,1],ashoka=[0,1,1,1],hedge=[1,1,1,1],boug=[2,1,1,1],bougG=[3,1,1,1],coco=[0,2,1,2],sissoo=[1,2,1,1],vine=[1,3,1,1],banana=[2,2,1,2],grass=[3,2,.5,1],neem=[3,3,1,1])
o={}
for k,(x,y,w,h) in C.items():
    c=a[int(y*S):int((y+h)*S),int(x*S):int((x+w)*S)]>70;H,W=c.shape;t=1-(np.arange(H)+.5)/H
    ext=np.array([max((abs(np.nonzero(r)[0]-W/2+.5)/(W/2)).max(initial=0),0) for r in c]);m=ext>0;t,ext=t[m],np.minimum(1,ext[m]+2.5/W*2)
    best=(4,1,1,1,.5)
    for tm in np.linspace(.15,.8,14):
        for mid in np.linspace(.2,1,33):
            A=t<=tm;b0=((ext[A]-mid*t[A]/tm)/np.maximum(1-t[A]/tm,1e-6)).max(initial=.04);u=(1-t[~A])/(1-tm);b2=((ext[~A]-mid*u)/np.maximum(1-u,1e-6)).max(initial=.04)
            if b0>1 or b2>1:continue
            z=(b0+mid)*tm+(mid+b2)*(1-tm)
            if z<best[0]:best=(z,b0,mid,b2,tm)
    best=best if best[0]<4 else (2,1,1,1,.5);o[k]=[round(min(1,float(v)),2) for v in best[1:]];print(k,o[k],'full',round(c.mean(),2),'of the square',round(best[0]/2,2))
import json;json.dump(o,open(sys.argv[2],'w'))
