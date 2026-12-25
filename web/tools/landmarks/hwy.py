"""The highway's middle strip from Traffic Chowk to Golpark as Street View shows it (May 2024): white lamp posts with a blue foot, two arms, solar panels and a slanting light box every 25 m or so, bent yellow posts with small plates
at the blue pipe fence. The fence and the low red wall are the map's own (coloured in src/realhouses.js). Four pieces, hw1 to hw4, no place cards."""
import json
from parts import *
HIDE=False
P=lambda c,r=.8,**q:M(PL,c,r,**q)
WHI=P(0xe9e9e4,.5,metal=.2);BLU=P(0x35509c,.6);YEL=P(0xe8b81a,.6);PAN=P(0x1c2438,.2,metal=.3);GREY=P(0xb9bcbf,.5,metal=.3)
def build(k):
    L=[q for q in json.load(open('build/median.json'))];z0=k.d['z'];cuts=[(-195,-331,-55),(-458,-590,-331),(-714,-846,-590),(-985,-1125,-846)];a,b=next((c[1],c[2]) for c in cuts if c[0]==z0);L=[q for q in L if a<q[1]<=b]
    i=0;last=-1e9
    for n,(x,z,y,w) in enumerate(L):
        nb=[q for q in(L[n-1] if n else None,L[n+1] if n+1<len(L) else None) if q and abs(q[1]-z)<6]
        if len(nb)<2:continue   # not at the ends
        d=np.array([nb[1][0]-nb[0][0],nb[1][1]-nb[0][1]],float);d/=np.linalg.norm(d);yaw=math.atan2(-d[1],d[0]);k.cur=('m%d'%int((z-a)//45),0)
        if z-last>24:   # local x runs along the road, z across it
            last=z;i+=1
            with k.at(x,y-.1,z,yaw):
                k.tube([(0,-.3,0),(0,1.5,0)],.13,BLU,7,False);k.tube([(0,1.5,0),(0,8.4,0)],.1,WHI,7,False);k.solid([(-.14,-.14),(.14,-.14),(.14,.14),(-.14,.14)],y,3)
                for s in(-1,1):
                    k.tube([(0,6.9,0),(0,7.35,s*1.75)],.035,GREY,4,False);k.box(-.13,7.3,s*1.75-.32,.13,7.4,s*1.75+.32,GREY,f='fkrlt');k.quad((-.11,7.295,s*1.75+.3),(.11,7.295,s*1.75+.3),(.11,7.295,s*1.75-.3),(-.11,7.295,s*1.75-.3),P(0xfff1d6,.4,em=2.2),two=True)
                for s in(-1,1):   # two panels on a slant
                    T=[(-.62,8.55,s*.08),(.62,8.55,s*.08),(.62,8.95-.55,s*1.05),(-.62,8.95-.55,s*1.05)];k.quad(*T,PAN,two=True)
                # light box, readable from both carriageways' directions
                with k.at(0,3.55,0,math.pi/2 if d[1]>0 else -math.pi/2,0,.06):
                    k.box(-.62,0,-.17,.62,1.75,.17,P(0xd9dad6,.6),f='rltb');
                    for q,zz in((0,.172),(math.pi,-.172)):
                        with k.at(0,0,0,q):k.quad((-.62,0,.172),(.62,0,.172),(.62,1.75,.172),(-.62,1.75,.172),P_('m_lb%d'%((i+(q>0))%4),.55,.3))
        with k.level(1):
            s=1 if n%2 else -1
            with k.at(x,y-.05,z,yaw):
                f=s*(w/2+.02)
                k.tube([(-.24,-.15,f),(-.24,1.12,f),(0,1.36,f),(.24,1.12,f),(.24,-.15,f)],.03,YEL,4,False)
                if n%3==0:k.quad((-.5*s,.82,f+s*.05),(.5*s,.82,f+s*.05),(.5*s,1.06,f+s*.05),(-.5*s,1.06,f+s*.05),P_('m_lbp',.05,.6))
