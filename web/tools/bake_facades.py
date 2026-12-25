"""Paints the sheet of facade parts (windows, doors, shutters, grilles, railings...) with its relief, and the sheet of stains.
Every part is drawn from rectangles, lines and circles in metres, each with a height; light, shade and the normal map follow from the heights.
usage: python tools/bake_facades.py <out folder>  -> fac.webp (colour + mask) facn.webp (relief + roughness) + _s versions for phones, stain.webp, fac.json
Mask of openings: 0 = glass or hole. Mask of grilles, railings and other cut-outs: 0 = nothing there."""
import sys,os,json,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,zoom
O=sys.argv[1];U=128;SS=3;rng=np.random.default_rng(7)
def noise(h,w,s,seed):
    r=np.random.default_rng(seed).random((max(2,int(h/s)+3),max(2,int(w/s)+3)));z=zoom(r,(h/(r.shape[0]-2),w/(r.shape[1]-2)),order=1)[:h,:w];return z
class Part:
    def __init__(s,name,uw,uh,w,h,bg=(.5,.5,.5),mask=1.,z=0.,rough=.7,kind='open'):
        s.name,s.uw,s.uh,s.w,s.h,s.kind=name,uw,uh,w,h,kind;s.W,s.H=uw*U*SS,uh*U*SS;s.kx,s.ky=s.W/w,s.H/h
        s.c=Image.new('RGB',(s.W,s.H),tuple(int(v*255) for v in bg));s.a=Image.new('L',(s.W,s.H),int(mask*255));s.z=Image.new('F',(s.W,s.H),z);s.r=Image.new('L',(s.W,s.H),int(rough*255))
        s.dc,s.da,s.dz,s.dr=map(ImageDraw.Draw,(s.c,s.a,s.z,s.r))
    def P(s,x,y):return (x*s.kx,s.H-y*s.ky)
    def _p(s,f,col,m,z,r):
        f(s.dc,tuple(int(min(1,max(0,v))*255) for v in col));f(s.da,int(m*255));f(s.dz,z)
        if r is not None:f(s.dr,int(r*255))
    def rect(s,x0,y0,x1,y1,col=(.8,.8,.8),z=.01,m=1.,r=.6):
        a,b=s.P(x0,y1),s.P(x1,y0);s._p(lambda d,v:d.rectangle([a[0],a[1],b[0]-1,b[1]-1],fill=v),col,m,z,r);return s
    def frame(s,x0,y0,x1,y1,t,col=(.8,.8,.8),z=.02,r=.6):
        for q in((x0,y0,x1,y0+t),(x0,y1-t,x1,y1),(x0,y0,x0+t,y1),(x1-t,y0,x1,y1)):s.rect(*q,col,z,1.,r)
        return s
    def glass(s,x0,y0,x1,y1):return s.rect(x0,y0,x1,y1,(.5,.5,.5),-.012,0.,.05)
    def line(s,pts,t,col=(.8,.8,.8),z=.02,r=.5):
        q=[s.P(*p) for p in pts];w=max(2,round(t*(s.kx+s.ky)/2));s._p(lambda d,v:d.line(q,fill=v,width=w,joint='curve'),col,1.,z,r);return s
    def arc(s,cx,cy,rad,a0,a1,t,col=(.8,.8,.8),z=.02):return s.line([(cx+rad*math.cos(a),cy+rad*math.sin(a)) for a in np.linspace(math.radians(a0),math.radians(a1),28)],t,col,z)
    def disc(s,cx,cy,rad,col=(.8,.8,.8),z=.02,m=1.,r=.5,ry=None):
        a,b=s.P(cx-rad,cy+(ry or rad)),s.P(cx+rad,cy-(ry or rad));s._p(lambda d,v:d.ellipse([a[0],a[1],b[0],b[1]],fill=v),col,m,z,r);return s
    def poly(s,pts,col,z=.01,m=1.,r=.6):q=[s.P(*p) for p in pts];s._p(lambda d,v:d.polygon(q,fill=v),col,m,z,r);return s
    def add(s,f):   # f(x,y) metres -> extra height, added where something solid is
        y,x=np.mgrid[0:s.H,0:s.W];s.extra=f(x/s.kx,(s.H-y)/s.ky);return s
    def done(s,grime=.35,wear=.0):
        k=lambda im:np.asarray(im,'f4');Z=k(s.z)+getattr(s,'extra',0);A=k(s.a)/255;C=k(s.c)/255;R=k(s.r)/255;cut=s.kind=='cut'
        if cut:Z=np.where(A>.5,Z,-.02)
        px=1/s.kx;Zs=gaussian_filter(Z,.0025/px)
        occ=np.clip((gaussian_filter(Z,.02/px)-Z)*16,0,.62)+np.clip((gaussian_filter(Z,.07/px)-Z)*7,0,.35)
        lit=np.clip((Z-np.roll(Zs,-int(.006/px)-1,0))*9,-.25,.22)   # light from above on edges
        n=noise(s.H,s.W,U*SS*.35,len(s.name)*7)*.6+noise(s.H,s.W,U*SS*.08,len(s.name)*5+1)*.4
        y=np.linspace(1,0,s.H)[:,None];g=np.clip(1-y*4.5,0,1)*grime
        C=C*(1-occ[...,None])*(1+lit[...,None])*(.86+.26*n)[...,None];C=C*(1-g[...,None]*(.4+.8*n[...,None]))+np.array([.36,.30,.22])*g[...,None]*(.4+.8*n[...,None])*.75
        if wear:
            q=np.clip((noise(s.H,s.W,U*SS*.14,41+len(s.name))*.55+noise(s.H,s.W,U*SS*.03,43)*.45-.66)*14,0,1)*wear;C=C*(1-q[...,None])+np.array([.33,.19,.11])*q[...,None];R=R*(1-q)+.9*q
        gy,gx=np.gradient(Zs,px,px);sc=.55;nx,ny=-gx*sc,gy*sc;l=np.sqrt(nx*nx+ny*ny+1);N=np.stack([nx/l,ny/l],2)*.5+.5
        ds=lambda a:np.asarray(a,'f4').reshape(s.uh*U,SS,s.uw*U,SS,-1).mean((1,3))
        if cut:   # colour under the holes follows the metal, so edges stay clean
            w=A[...,None]+1e-3;b=ds(C*w)/ds(w);C2=b
        else:C2=ds(C)
        return C2,ds(A),ds(N),ds(R)
P=[]
G=(.86,.86,.84);D=(.55,.55,.54);METAL=(.62,.63,.64)
# ---------- windows. The border left and right of the drawing is the wall's own surround, added by the shader
def leafs(p,n,top,t=.055,z=.03,bars=2,vent=True,solidlow=0):
    w,h=p.w,p.h;p.rect(0,0,w,h,G,0);p.frame(0,0,w,h,.06,G,.045);lw=(w-.06)/n
    for i in range(n):
        x0=.03+i*lw+.012;x1=.03+(i+1)*lw-.012;p.rect(x0-.02,.05,x1+.02,h-.05,(.25,.25,.25),0)
        y1=h-.05 if not vent else h*(1-top)
        p.rect(x0,.055,x1,y1,G,z);yb=.055+t+solidlow;p.glass(x0+t,yb,x1-t,y1-t)
        if solidlow:p.rect(x0+t+.03,.055+t,x1-t-.03,yb-.05,G,z+.012)
        for b in range(1,bars+1):yy=yb+(y1-t-yb)*b/(bars+1);p.rect(x0+t,yy-.011,x1-t,yy+.011,G,z-.004)
        if vent:p.rect(x0,y1+.035,x1,h-.055,G,z);p.glass(x0+t*.8,y1+.035+t*.8,x1-t*.8,h-.055-t*.8);p.rect(x0-.02,y1,x1+.02,y1+.035,G,.045)
        p.rect(x1-t*.75,h*.36,x1-t*.4,h*.36+.10,METAL,z+.02,r=.35)
    return p
P.append(leafs(Part('win3',4,3,1.8,1.4),3,.24).done(.2,.25))
P.append(leafs(Part('win2',3,3,1.3,1.4),2,.26,bars=1).done(.2,.2))
P.append(leafs(Part('wood2',3,3,1.3,1.4),2,.0,.075,bars=2,vent=False,solidlow=.28).done(.25,.3))
p=Part('slide',4,3,1.8,1.35);p.rect(0,0,1.8,1.35,G,0).frame(0,0,1.8,1.35,.045,G,.04,.35)
for x0,x1,z in((.04,.93,.015),(.87,1.76,.032)):p.rect(x0,.045,x1,1.0,G,z,r=.35).glass(x0+.045,.09,x1-.045,.955)
p.rect(.04,1.0,1.76,1.045,G,.04,r=.35).glass(.045,1.045,1.755,1.305).rect(.885,.5,.915,.62,(.2,.2,.2),.045);P.append(p.done(.12))
p=Part('ribbon',4,3,2.7,1.6);p.rect(0,0,2.7,1.6,G,0).frame(0,0,2.7,1.6,.05,G,.04,.35)
for i in range(3):
    x0=.05+i*.8667;p.glass(x0,.05,x0+.8667,1.55);
for i in(1,2):p.rect(.05+i*.8667-.022,.05,.05+i*.8667+.022,1.55,G,.035,r=.35)
p.rect(.05,1.08,2.65,1.12,G,.034,r=.35);P.append(p.done(.1))
p=Part('vent',2,2,.7,.6);p.rect(0,0,.7,.6,G,0).frame(0,0,.7,.6,.05,G,.03)
for i in range(6):p.poly([(.05,.07+i*.08),(.65,.07+i*.08),(.65,.12+i*.08),(.05,.12+i*.08)],(.7,.74,.76),.012+.0*i,r=.25)
P.append(p.done(.2))
# ---------- doors
p=Part('wdoor',2,4,1.0,2.15);p.rect(0,0,1,2.15,G,0).frame(0,-.1,1,2.15,.07,G,.05).rect(.07,.02,.93,2.08,G,.02)
for x0,x1 in((.14,.47),(.53,.86)):
    for y0,y1 in((.16,.72),(.84,1.36),(1.48,1.98)):p.rect(x0,y0,x1,y1,D,.004).rect(x0+.03,y0+.03,x1-.03,y1-.03,G,.018)
p.rect(.485,.02,.515,2.08,G,.032).rect(.55,1.0,.58,1.16,(.75,.68,.45),.05,r=.3);P.append(p.done(.4,.35))
p=Part('sdoor',2,4,1.0,2.15);p.rect(0,0,1,2.15,G,0,r=.45).frame(0,-.1,1,2.15,.05,G,.04,.45).rect(.05,.02,.95,2.1,G,.015,r=.45)
for y0,y1 in((.12,1.0),(1.1,2.0)):
    p.frame(.12,y0,.88,y1,.03,G,.032,.45);cy=(y0+y1)/2;p.line([(.5,y0+.1),(.8,cy),(.5,y1-.1),(.2,cy),(.5,y0+.1)],.022,G,.03).disc(.5,cy,.07,G,.03)
p.rect(.86,1.02,.9,1.18,METAL,.06,r=.3);P.append(p.done(.45,.5))
p=Part('gdoor',2,4,1.0,2.15);p.rect(0,0,1,2.15,G,0).frame(0,-.1,1,2.15,.06,G,.05).rect(.06,.02,.94,1.72,G,.02).rect(.06,1.72,.94,1.77,G,.05).glass(.09,1.8,.91,2.06)
for x0,x1 in((.13,.47),(.53,.87)):p.glass(x0,.84,x1,1.64).rect(x0,1.22,x1,1.245,G,.016).rect(x0,.14,x1,.72,D,.004).rect(x0+.03,.17,x1-.03,.69,G,.018)
p.rect(.487,.02,.513,1.72,G,.032);P.append(p.done(.35,.3))
# ---------- shop fronts
p=Part('shutter',4,4,3.0,2.7);p.rect(0,0,3,2.7,G,0,r=.42).rect(0,0,.07,2.7,D,.03,r=.45).rect(2.93,0,3,2.7,D,.03,r=.45).rect(.07,0,2.93,.10,G,.022,r=.42).rect(1.32,.035,1.68,.06,(.35,.35,.35),.04).rect(.55,.03,.63,.075,(.4,.38,.3),.04).rect(2.37,.03,2.45,.075,(.4,.38,.3),.04).rect(0,2.52,3,2.7,D,.05,r=.5)
p.add(lambda x,y:np.where((x>.07)&(x<2.93)&(y>.1)&(y<2.52),.012*np.abs(np.sin(y*math.pi/.078))**.7,0));P.append(p.done(.55,.13))
p=Part('shopglass',4,4,3.0,2.7);p.rect(0,0,3,2.7,G,0).frame(0,0,3,2.7,.05,G,.05,.3).glass(.05,.35,1.95,2.05).glass(2.05,.06,2.92,2.05).glass(.05,2.12,2.95,2.65).rect(.05,.05,1.95,.33,(.7,.7,.7),.02).rect(1.0,.33,1.04,2.08,G,.04,r=.3).rect(1.95,0,2.05,2.08,G,.05,r=.3).rect(.05,2.05,2.95,2.12,G,.05,r=.3).rect(2.05,.05,2.95,.17,G,.03).rect(2.13,.9,2.16,1.35,METAL,.08,r=.2);P.append(p.done(.2))
p=Part('chgate',4,4,3.0,2.7);p.rect(0,0,3,2.7,(.1,.1,.1),-.05,0.,.9).frame(0,-.1,3,2.7,.06,G,.05,.5)
n=17
for i in range(n+1):x=.08+i*2.84/n;p.rect(x-.013,.03,x+.013,2.62,G,.03,r=.5)
for i in range(n):
    x0=.08+i*2.84/n;x1=x0+2.84/n
    for y in(.25,.95,1.65,2.3):p.line([(x0,y),(x1,y+.3)],.016,G,.02).line([(x0,y+.3),(x1,y)],.016,G,.02)
P.append(p.done(.3,.45))
p=Part('curtain',3,3,2.0,3.0);p.glass(0,0,2,3)
for x in(0,.98,1.96):p.rect(x,0,x+.04,3,G,.03,r=.3)
for y in(0,.93,2.1):p.rect(0,y,2,y+.045,G,.028,r=.3)
P.append(p.done(0))
p=Part('jali',2,2,1.2,1.2,kind='open');p.rect(0,0,1.2,1.2,G,.05,r=.9)
for i in range(6):
    for j in range(6):x,y=i*.2+.02,j*.2+.02;p.rect(x,y,x+.16,y+.16,(.08,.08,.08),-.06,0.,.9);p.disc(x+.08,y+.08,.048,G,.04,r=.9).disc(x+.08,y+.08,.024,(.08,.08,.08),-.06,0.,.9).rect(x+.07,y,x+.09,y+.035,G,.04,r=.9).rect(x+.07,y+.125,x+.09,y+.16,G,.04,r=.9).rect(x,y+.07,x+.035,y+.09,G,.04,r=.9).rect(x+.125,y+.07,x+.16,y+.09,G,.04,r=.9)
P.append(p.done(.2))
# ---------- grilles (in front of windows)
def cut(n,uw,uh,w,h):return Part(n,uw,uh,w,h,(.6,.6,.6),0.,-.02,.5,'cut')
p=cut('gbars',3,3,1.8,1.4)
for i in range(13):x=.04+i*1.72/12;p.rect(x-.011,0,x+.011,1.4,G,.012)
for y in(.12,.52,.92,1.30):p.rect(0,y-.013,1.8,y+.013,G,.02)
P.append(p.done(0,.3))
p=cut('gdiam',3,3,1.8,1.4);p.frame(0,0,1.8,1.4,.03,G,.02)
for i in range(6):
    x=.03+i*.348;[p.line([(x-.35*q,y),(x+.174-.35*q,y+.23),(x+.348-.35*q,y),(x+.174-.35*q,y-.23),(x-.35*q,y)],.018,G,.012) for y in(.24,.70,1.16) for q in(0,)]
for y in(.47,.93):p.rect(0,y-.012,1.8,y+.012,G,.016)
P.append(p.done(0,.3))
p=cut('gsq',3,3,1.8,1.4);p.frame(0,0,1.8,1.4,.03,G,.02)
for i in range(1,6):p.rect(i*.3-.011,0,i*.3+.011,1.4,G,.012)
for j in range(1,5):p.rect(0,j*.28-.011,1.8,j*.28+.011,G,.014)
for i in(1,4):
    for j in(1,3):p.arc(i*.3+.15,j*.28+.14,.105,0,360,.018,G,.016)
P.append(p.done(0,.3))
p=cut('gfan',3,3,1.8,1.4);p.frame(0,0,1.8,1.4,.03,G,.02)
for i in range(6):x=.15+i*.3;p.rect(x-.011,0,x+.011,1.4,G,.012);p.arc(x,1.05,.14,0,180,.018,G,.016).arc(x,.35,.14,180,360,.018,G,.016).disc(x,.7,.045,G,.018)
P.append(p.done(0,.3))
# ---------- railings, 2.5 m x 1 m
p=cut('rtube',4,2,2.5,1.0)
for y,t in((.965,.05),(.72,.03),(.5,.03),(.28,.03),(.08,.03)):p.rect(0,y-t/2,2.5,y+t/2,G,.02,r=.3)
for x in(.02,.83,1.66,2.48):p.rect(x-.02,0,x+.02,.98,G,.026,r=.3)
P.append(p.done(0,.2))
p=cut('rbars',4,2,2.5,1.0)
for i in range(21):x=.02+i*.123;p.rect(x-.011,.06,x+.011,.95,G,.012)
p.rect(0,.94,2.5,.99,G,.024).rect(0,.06,2.5,.095,G,.02).rect(0,.78,2.5,.805,G,.02)
P.append(p.done(0,.35))
p=cut('riron',4,2,2.5,1.0);p.rect(0,.94,2.5,.99,G,.024).rect(0,.05,2.5,.085,G,.02).rect(0,.76,2.5,.785,G,.02)
for i in range(6):
    x=.02+i*.492;p.rect(x-.013,.05,x+.013,.96,G,.018)
    if i<5:
        c=x+.246;p.arc(c-.105,.5,.1,-60,250,.02,G,.014).arc(c+.105,.36,.1,120,430,.02,G,.014).line([(c-.15,.09),(c+.15,.76)],.018,G,.012).line([(c+.15,.09),(c-.15,.76)],.018,G,.012).disc(c,.43,.045,G,.02)
        for q in(-.15,0,.15):p.arc(c+q,.86,.055,0,360,.013,G,.014)
P.append(p.done(0,.3))
p=cut('rbal',4,2,2.5,1.0);p.rect(0,.84,2.5,1.0,G,.06,r=.9).rect(0,0,2.5,.12,G,.05,r=.9)
for i in range(12):
    x=.104+i*.2083
    for y0,y1,w in((.12,.17,.062),(.17,.21,.035),(.62,.66,.05),(.66,.79,.03),(.79,.84,.06)):p.rect(x-w,y0,x+w,y1,G,.035,r=.9)
    ys=np.linspace(.2,.64,18);ws=.032+.044*np.sin(np.clip((ys-.2)/.44,0,1)**.62*math.pi)
    for q in range(5):f=1-q*.2;p.poly([(x-a*f,b) for a,b in zip(ws,ys)]+[(x+a*f,b) for a,b in zip(ws[::-1],ys[::-1])],G,.02+.01*q,r=.9)
P.append(p.done(.25))
p=cut('rjali',4,2,2.5,1.0);p.rect(0,0,2.5,1.0,G,.05,r=.9)
for i in range(8):
    for j in range(2):
        x,y=.05+i*.3025,.14+j*.36;p.rect(x,y,x+.28,y+.33,G,-.02,0.);c=(x+.14,y+.165);p.line([(x,y),(x+.28,y+.33)],.05,G,.03,r=.9).line([(x+.28,y),(x,y+.33)],.05,G,.03,r=.9).disc(*c,.075,G,.035,r=.9).disc(*c,.038,G,-.02,0.)
P.append(p.done(.2))
# ---------- things
CL=[(.78,.16,.18),(.93,.92,.88),(.16,.32,.62),(.95,.72,.2),(.2,.5,.42),(.85,.45,.55),(.35,.3,.42),(.9,.5,.2),(.55,.72,.86)]
p=cut('clothes',4,3,3.0,1.8);p.rect(.02,0,.05,1.8,METAL,.01).rect(2.95,0,2.98,1.8,METAL,.01);p.line([(.03,1.76),(.8,1.70),(1.5,1.68),(2.2,1.70),(2.97,1.76)],.012,(.8,.8,.8),.0)
x=.16;i=0
while x<2.75:
    w=[.42,.34,.3,.55,.26,.4][i%6];h=[.62,.8,.5,1.05,.42,.7][(i*5+1)%6];c=CL[(i*4+2)%9];y=1.70
    if x+w>2.9:break
    if i%3==0:p.poly([(x,y),(x+w,y),(x+w+.10,y-.24),(x+w+.02,y-.30),(x+w-.04,y-.18),(x+w-.04,y-h),(x+.04,y-h),(x+.04,y-.18),(x-.02,y-.30),(x-.10,y-.24)],c,.02,r=.95)
    elif i%3==1:p.poly([(x,y),(x+w,y),(x+w,y-h),(x+w*.56,y-h),(x+w*.5,y-h*.45),(x+w*.44,y-h),(x,y-h)],c,.02,r=.95)
    else:p.rect(x,y-h,x+w,y,c,.02,r=.95);[p.rect(x,y-h+q*h,x+w,y-h+q*h+.025,tuple(min(1,v*1.35+.08) for v in c),.02,r=.95) for q in(.1,.22,.85)]
    x+=w+.09;i+=1
p.add(lambda x,y:.012*np.sin(x*34+np.sin(y*3)*1.5));P.append(p.done(0))
p=cut('dish',2,2,.95,1.1);p.rect(.45,0,.5,.6,METAL,0).rect(.3,0,.65,.04,METAL,.01)
for q in range(7):f=1-q*.14;p.disc(.475,.66,.42*f,(.74,.75,.76),-.004*q,r=.5,ry=.40*f)
p.line([(.475,.34),(.56,.62)],.02,(.4,.4,.4),.05).disc(.56,.63,.035,(.3,.3,.32),.06);P.append(p.done(.1,.4))
p=cut('ac',2,2,.85,.6);p.rect(0,0,.85,.6,(.86,.86,.83),.0,r=.5).disc(.31,.3,.25,(.3,.31,.32),-.03,r=.6)
for q in range(5):p.arc(.31,.3,.05+q*.045,0,360,.012,(.75,.75,.74),.004)
p.line([(.06,.3),(.56,.3)],.014,(.75,.75,.74),.006).line([(.31,.05),(.31,.55)],.014,(.75,.75,.74),.006).rect(.62,.08,.8,.5,(.8,.8,.78),.008);[p.rect(.64,.12+q*.06,.78,.14+q*.06,(.4,.4,.4),.002) for q in range(6)];P.append(p.done(.35,.5))
p=cut('meter',2,2,.6,.6)
for x,y in((.02,.06),(.31,.02)):p.rect(x,y,x+.26,y+.5,(.62,.63,.6),.03,r=.5).rect(x+.05,y+.26,x+.21,y+.44,(.12,.13,.14),.035,r=.2).rect(x+.08,y+.35,x+.18,y+.40,(.8,.82,.78),.04)
P.append(p.done(.2,.3))
p=cut('solar',3,2,2.0,1.4);[p.rect(x,0,x+.04,.35,METAL,0) for x in(.1,1.86)];p.rect(0,.25,2,1.1,METAL,.01,r=.4)
for i in range(18):p.rect(.05+i*.106,.3,.05+i*.106+.075,1.08,(.05,.07,.13),.03,r=.15)
p.rect(-.0,1.08,2,1.4,(.86,.87,.88),.05,r=.3);P.append(p.done(.05))
# ---------- pack on 16 x 16 units
free=np.ones((16,16),bool);A=np.zeros((16*U,16*U,4),'f4');NR=np.zeros((16*U,16*U,3),'f4');NR[...]=(.5,.5,.7);cells={}
NAMES=['win3','win2','wood2','slide','ribbon','vent','wdoor','sdoor','gdoor','shutter','shopglass','chgate','curtain','jali','gbars','gdiam','gsq','gfan','rtube','rbars','riron','rbal','rjali','clothes','dish','ac','meter','solar'];assert len(NAMES)==len(P)
sz=[(p[0].shape[0]//U,p[0].shape[1]//U) for p in P];import random;random.seed(1)
for go in range(4000):   # try orders until all fit
    free[:]=True;at={};od=sorted(range(len(P)),key=lambda i:-sz[i][0]*sz[i][1]-random.random()*(go and 7)) 
    for i in od:
        h,w=sz[i];at[i]=next(((y,x) for y in range(17-h) for x in range(17-w) if free[y:y+h,x:x+w].all()),None)
        if at[i] is None:break
        free[at[i][0]:at[i][0]+h,at[i][1]:at[i][1]+w]=False
    else:break
else:raise SystemExit('parts do not fit')
for i,(y,x) in at.items():
    C,a,N,R=P[i];h,w=sz[i];Y,X=y*U,x*U;A[Y:Y+h*U,X:X+w*U]=np.concatenate([C,a],2);NR[Y:Y+h*U,X:X+w*U]=np.concatenate([N,R],2);cells[NAMES[i]]=[x/16,y/16,w/16,h/16]
print('free units',int(free.sum()))
im=Image.fromarray((A.clip(0,1)*255).astype('u1'),'RGBA');nr=Image.fromarray((NR.clip(0,1)*255).astype('u1'))
im.save(O+'/fac.webp',quality=80,method=6,exact=True);nr.save(O+'/facn.webp',quality=82,method=6)
def half(a):b=a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,-1).mean((1,3));return Image.fromarray((b.clip(0,1)*255).astype('u1'))
half(A).save(O+'/fac_s.webp',quality=80,method=6,exact=True);half(NR).save(O+'/facn_s.webp',quality=80,method=6)
# ---------- stains: multiplied onto the wall. 4 x 2 pictures of 256: three streak fans, damp foot, bare patch, crack, soot, repaired patch
K=256;S=np.ones((2*K,4*K,3),'f4');yy,xx=np.mgrid[0:K,0:K]/K;edge=np.clip(np.minimum(xx,1-xx)*9,0,1)*np.clip(np.minimum(yy,1-yy)*9,0,1);col=lambda d,c:1-d[...,None]*(1-np.array(c))
for q in range(3):
    c1=gaussian_filter(np.random.default_rng(q).random(K),[2,3.5,1.5][q],mode='wrap');c1=(c1-c1.min())/np.ptp(c1);ln=np.random.default_rng(q+9).random(K);ln=gaussian_filter(ln,4);ln=(ln-ln.min())/np.ptp(ln);d=np.clip(c1*1.7-.62,0,1)*np.clip(1-(yy/(.25+.75*ln))**1.4,0,1)*np.clip(np.minimum(xx,1-xx)*7,0,1);d=d*(.7+.5*noise(K,K,9,q));S[:K,q*K:q*K+K]=col(np.clip(d*.85,0,.8),(.30,.27,.22))
n1=noise(K,K,40,3)*.6+noise(K,K,11,4)*.4;d=np.clip((yy-.35)*1.7+(n1-.5)*1.5,0,1)*np.clip(np.minimum(xx,1-xx)*7,0,1);S[:K,3*K:]=col(d*.62,(.42,.40,.30))
n2=noise(K,K,52,5)*.62+noise(K,K,14,6)*.28+noise(K,K,4,8)*.1;m=np.clip((n2*edge-.47)*26,0,1);rim=np.clip(gaussian_filter(m,2.2)-m,0,1);S[K:,:K]=col(m*.75,(.52,.50,.47))*(1-rim[...,None]*.5)
q=4;im2=Image.new('L',(K*q,K*q));dr=ImageDraw.Draw(im2);r=__import__('random').Random(11)
def crack(x,y,a,n,w,dep=0):   # one hairline that wanders down, thins out and splits
    for i in range(n):
        a+=r.uniform(-.55,.55);a=a*.8+math.pi/10 if dep==0 else a;l=r.uniform(5,15)*q;X,Y=x+math.cos(a)*l,y+math.sin(a)*l
        if not(8*q<X<248*q and 6*q<Y<248*q):break
        dr.line([(x,y),(X,Y)],fill=int(185-95*i/n),width=round(max(1,w*(1-i/n)+.6)));x,y=X,Y
        if dep<2 and r.random()<.17:crack(x,y,a+r.choice((-1,1))*r.uniform(.5,1.1),n//3,w*.6,dep+1)
crack(120*q,8*q,math.pi/2,24,5.2)
S[K:,K:2*K]=1-np.asarray(im2.filter(ImageFilter.GaussianBlur(.8)).resize((K,K),Image.LANCZOS),'f4')[...,None]/255
S[K:,2*K:3*K]=col(np.clip((n1-.36)*1.9,0,1)*edge*np.clip(1.15-yy,0,1)*.75,(.24,.22,.2))
sq=(np.clip((np.minimum(xx,1-xx)-.06+(n1-.5)*.07)*60,0,1)*np.clip((np.minimum(yy,1-yy)-.08+(n1-.5)*.07)*60,0,1));S[K:,3*K:]=col(sq*(.8+.4*(n2-.5))*.5,(.60,.60,.60))
Image.fromarray((S.clip(0,1)*255).astype('u1')).save(O+'/stain.webp',quality=78,method=6)
json.dump({'cells':cells},open(O+'/fac.json','w'),separators=(',',':'))
bg=Image.new('RGB',im.size,(70,90,160));bg.paste(im.convert('RGB'),(0,0),im.split()[3].point(lambda v:max(v,40)));os.makedirs('build',exist_ok=True);bg.resize((1500,1500),3).save('build/_fac.jpg',quality=88);nr.resize((1000,1000),3).save('build/_facn.jpg');Image.open(O+'/stain.webp').save('build/_stain.jpg');print({f:os.path.getsize(O+'/'+f)>>10 for f in('fac.webp','facn.webp','fac_s.webp','facn_s.webp','stain.webp')})
