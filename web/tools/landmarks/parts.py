"""Things that several places share: windows, shops, boards, roofs, poles, plants, statues' plinths, stalls."""
import math,numpy as np
from kit import *
CON=M(CO,0xa9a59b,.9);PALE=M(CO,0xc9c5ba,.88);STEEL=M(PL,0x8f959a,.45,.85);DARK=M(PL,0x24272b,.5,.6);WHITE=M(PL,0xe9e6dc,.7);RUST=M(PL,0x7a4a2e,.9,.2);BLACK=M(PL,0x141518,.6);WOOD=M(PL,0x6b4a2c,.8);GOLD=M(PL,0xd9a62e,.3,.95);TARP=M(PL,0x2b63b0,.7)
def pane(k,x0,x1,y0,y1,z,cell='win',em=.04):
    if em<.1 and k.R()<.38:em=k.R(.4,.95)   # somebody is home: this window is lit after dark
    k.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),{**P_(cell,em,.09),'m':.0,'na':1})
class Face:
    """one front of a building; collect the openings, then done()"""
    def __init__(s,k,w,mat,z=0):s.k=k;s.w=w;s.m=mat;s.z=z;s.h=[]
    def win(s,x,y,w,h,cell='win',fr=WHITE,n=2,sill=True,hood=False,grille=False,ac=0,dep=.17):
        k=s.k;z=s.z;s.h.append((x,x+w,y,y+h));k.reveal(x,x+w,y,y+h,dep,mul(s.m,.95),z);pane(k,x,x+w,y,y+h,z-dep+.02,cell)
        with k.level(1):
            t=.055;zz=z-dep+.02;k.box(x,y,zz,x+w,y+t,zz+.05,fr,f='ftr');k.box(x,y+h-t,zz,x+w,y+h,zz+.05,fr,f='fb');
            for i in range(n+1):c=x+(w-t)*i/n;k.box(c,y+t,zz,c+t,y+h-t,zz+.05,fr,f='frl')
            if h>1.5:k.box(x+t,y+h*.68,zz,x+w-t,y+h*.68+t,zz+.045,fr,f='ftb')
            if sill:k.box(x-.07,y-.07,z-.02,x+w+.07,y,z+.09,PALE,.015,f='fkrltb')
            if hood:k.box(x-.12,y+h+.06,z-.02,x+w+.12,y+h+.14,z+.42,PALE,.015)
            if grille:
                g=M(AT,0xffffff,.6,.3,0,'grille');m=max(1,round(w/1.1))
                for i in range(m):k.quad((x+w*i/m,y,z+.03),(x+w*(i+1)/m,y,z+.03),(x+w*(i+1)/m,y+h,z+.03),(x+w*i/m,y+h,z+.03),g,two=True)
            if ac:acbox(k,x+w/2-.4,y-.72,z)
    def glass(s,x,y,w,h,nx,ny,cell='win2',fr=DARK,dep=.1):
        k=s.k;z=s.z;s.h.append((x,x+w,y,y+h));k.reveal(x,x+w,y,y+h,dep,s.m,z)
        for i in range(nx):
            for j in range(ny):pane(k,x+w*i/nx,x+w*(i+1)/nx,y+h*j/ny,y+h*(j+1)/ny,z-dep+.01,cell)
        with k.level(1):
            for i in range(nx+1):c=x+(w-.05)*i/nx;k.box(c,y,z-dep,c+.05,y+h,z-dep+.06,fr,f='frl')
            for j in range(ny+1):c=y+(h-.05)*j/ny;k.box(x,c,z-dep,x+w,c+.05,z-dep+.06,fr,f='ftb')
    def shop(s,x,w,pic,h=2.6,dep=1.7,y=.18,goods=None,half=False,awn=None):
        """an open shop with depth; pic = number of the picture on its back wall, None = shut"""
        k=s.k;z=s.z;s.h.append((x,x+w,y,y+h));fl=M(CO,0x9c958a,.6)
        if pic is None:
            k.reveal(x,x+w,y,y+h,.12,s.m,z);n=max(1,round(w/2.4))
            for i in range(n):k.quad((x+w*i/n,y,z-.1),(x+w*(i+1)/n,y,z-.1),(x+w*(i+1)/n,y+h,z-.1),(x+w*i/n,y+h,z-.1),P_('shutter',0,.5))
            return
        e=.42;k.quad((x,y,z-dep),(x+w,y,z-dep),(x+w,y+h,z-dep),(x,y+h,z-dep),{**P_(f'shop{pic}',.95,.8),'na':1},sub=(0,0,min(1,w/3.2) if w<2.6 else 1,1))
        si={**P_(f'shop{pic}',.6,.8,(215,210,205)),'na':1};k.quad((x,y,z),(x,y,z-dep),(x,y+h,z-dep),(x,y+h,z),si,sub=(0,0,.5,1));k.quad((x+w,y,z-dep),(x+w,y,z),(x+w,y+h,z),(x+w,y+h,z-dep),si,sub=(.5,0,1,1))
        k.quad((x,y,z),(x+w,y,z),(x+w,y,z-dep),(x,y,z-dep),fl);k.quad((x,y+h,z-dep),(x+w,y+h,z-dep),(x+w,y+h,z),(x,y+h,z),M(PL,0xd9d5ca,.9,0,.25))
        with k.level(1):
            k.box(x+w*.2,y+h-.09,z-dep*.55,x+w*.8,y+h-.04,z-dep*.55+.06,M(PL,0xffffff,.5,0,1),f='fkb')      # tube light
            k.box(x-.02,y+h-.28,z-.03,x+w+.02,y+h+.02,z+.12,M(PL,0x6f7a80,.5,.5),.02);k.box(x,y,z-.04,x+.06,y+h,z+.03,DARK,f='frl');k.box(x+w-.06,y,z-.04,x+w,y+h,z+.03,DARK,f='frl')
            k.box(x-.06,0,z-.05,x+w+.06,y,z+.38,CON,.02,f='frlt')   # step
            q=goods if goods is not None else pic
            c0,c1=x+.25,x+w*(.62 if half else .72)
            if q in(0,4,7):   # sacks and crates in front
                for i in range(int(w/.62)):
                    X=x+.12+i*.62
                    if q==4:
                        with k.at(X,y,z-.35,0,.35):k.box(0,.32,-.3,.56,.52,.3,P_('crate'));k.quad((.03,.5,.28),(.53,.5,.28),(.53,.56,-.28),(.03,.56,-.28),P_(['h_tomato','h_cauli','h_banana'][i%3],0,.8))
                    else:
                        with k.at(X+.28,y,z-.35):k.lathe([(.24,0),(.27,.12),(.25,.42),(.2,.46)],P_('sack',0,.95),9);k.lathe([(.2,.45),(.02,.52)],P_('sack',0,.95),9)
            elif q in(1,15,8):   # clothes on a rail across the front
                k.tube([(x+.1,y+h-.42,z-.25),(x+w-.1,y+h-.42,z-.25)],.015,STEEL,5)
                n=int((w-.3)/.5)
                for i in range(n):
                    X=x+.2+i*(w-.3)/n;c=['cloth0','cloth2','cloth5','cloth1','cloth7','cloth3'][int(k.R(0,6))]
                    if abs(i-n/2)<.9:continue
                    k.quad((X,y+h-1.75,z-.22+k.R(-.03,.03)),(X+.44,y+h-1.75,z-.22),(X+.44,y+h-.42,z-.25),(X,y+h-.42,z-.25),{**P_(c,.15,.9),'na':1},two=True)
            else:
                k.box(c0,y,z-1.05,c1,y+.95,z-.6,M(PL,0x7b5b3e if q%2 else 0xb9b4a8,.6),.02);k.box(c0-.04,y+.95,z-1.1,c1+.04,y+1.0,z-.55,M(PL,0xd8d4c8,.3),.01)
                for i in range(3):k.quad((c0+.08+i*(c1-c0)/3,y+1.0,z-.8),(c0+(i+.85)*(c1-c0)/3,y+1.0,z-.8),(c0+(i+.85)*(c1-c0)/3,y+1.32,z-.84),(c0+.08+i*(c1-c0)/3,y+1.32,z-.84),P_('snack',.3))
            if k.R()<.6:strip(k,x+.12,y+h-.3,z+.02)
        if awn:awning(k,x-.1,x+w+.1,y+h+.02,z,awn)
    def board(s,x,y,w,h,cell,t=.12,em=.3,tilt=0):
        if 2.85<=y<=2.96 and h<1:y,h=2.8,.69
        board(s.k,x,y,w,h,s.z,cell,t,em,tilt)
    def done(s,y0,y1,x0=0):s.k.wall(s.w,y0,y1,s.h,s.m,s.z,x0)
def strip(k,x,y,z):
    for i in range(2):k.quad((x+i*.2,y-.62,z),(x+.17+i*.2,y-.62,z),(x+.17+i*.2,y,z),(x+i*.2,y,z),P_('strip0',.15),two=True)
def board(k,x,y,w,h,z,cell,t=.12,em=.3,tilt=0):
    with k.at(x,y,z,0,tilt):
        k.box(0,0,.02,w,h,t,M(PL,0x3c4046,.5,.5),f='rltbk');k.quad((0,0,t),(w,0,t),(w,h,t),(0,h,t),P_(cell,em,.42))
        with k.level(2):
            f=M(PL,0xb8bcc0,.35,.8);b=.035;k.box(-b,-b,t-.03,w+b,0,t+.02,f);k.box(-b,h,t-.03,w+b,h+b,t+.02,f);k.box(-b,0,t-.03,0,h,t+.02,f);k.box(w,0,t-.03,w+b,h,t+.02,f)
def acbox(k,x,y,z):
    k.box(x,y,z+.06,x+.82,y+.56,z+.36,M(PL,0xdcdcd4,.6),.02);k.quad((x+.02,y+.02,z+.365),(x+.8,y+.02,z+.365),(x+.8,y+.54,z+.365),(x+.02,y+.54,z+.365),P_('ac'))
    for q in(.12,.66):k.box(x+q,y-.05,z,x+q+.04,y,z+.38,RUST)
    k.tube([(x+.8,y+.2,z+.1),(x+.98,y+.1,z+.05),(x+1.0,y-.9,z+.04)],.018,M(PL,0xe8e4d8,.8),5)
def awning(k,x0,x1,y,z,col,out=1.5,drop=.45):
    m=M(PL,col,.8);a=(y+.35,z+.02);b=(y+.35-drop,z+out);k.quad((x0,b[0],b[1]),(x1,b[0],b[1]),(x1,a[0],a[1]),(x0,a[0],a[1]),m);k.quad((x1,b[0]-.02,b[1]),(x0,b[0]-.02,b[1]),(x0,a[0]-.02,a[1]),(x1,a[0]-.02,a[1]),mul(m,.55))
    n=max(3,int((x1-x0)/.35));
    for i in range(n):
        p,q=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;k.quad((p,b[0]-.22,b[1]),(q,b[0]-.22,b[1]),(q,b[0],b[1]),(p,b[0],b[1]),mul(m,1 if i%2 else 1.45),two=True)
    with k.level(1):
        for x in(x0+.08,x1-.08):k.tube([(x,y-.5,z),(x,b[0]-.03,b[1])],.018,STEEL,5)
def lattice(k,x,z,y,h,w0=1.6,w1=.7,m=None,dishes=True):   # telephone mast on a roof
    m=m or M(PL,0xb7bbbe,.5,.6);n=max(3,int(h/1.7));C=((-1,-1),(1,-1),(1,1),(-1,1));W=lambda t:(w0+(w1-w0)*t)/2
    for a,b in C:k.tube([(x+a*W(0),y,z+b*W(0)),(x+a*W(1),y+h,z+b*W(1))],.045,m,4,False)
    for i in range(n+1):
        t=i/n;q=W(t)
        for e in range(4):
            a,b=C[e],C[(e+1)%4];k.tube([(x+a[0]*q,y+h*t,z+a[1]*q),(x+b[0]*q,y+h*t,z+b[1]*q)],.022,m,3,False)
            if i<n:p=W((i+1)/n);k.tube([(x+a[0]*q,y+h*t,z+a[1]*q),(x+b[0]*p,y+h*(i+1)/n,z+b[1]*p)],.02,m,3,False)
    if dishes:
        for i in range(6):
            a=i*1.047;q=W(.9)+.35
            with k.at(x+math.sin(a)*q,y+h*(.92 if i%2 else .72),z+math.cos(a)*q,a):k.box(-.13,-.9,0,.13,.9,.12,M(PL,0xe2e3e0,.6))
def tank(k,x,z,y,col=0x1c1d20,h=1.35,r=.55):
    m=M(PL,col,.45);k.lathe([(r,0),(r,.3),(r*1.04,.33),(r,.36),(r,.7),(r*1.04,.73),(r,.76),(r,h*.8),(r*.75,h*.95),(.22,h),(.22,h+.08),(0,h+.08)],m,14,x,z) if 0 else None
    with k.at(x,y,z):k.lathe([(r,0),(r,.72),(r*1.05,.76),(r,.8),(r*.98,h*.82),(r*.7,h*.95),(.2,h),(0,h+.04)],m,8) if k.lean else k.lathe([(r,0),(r,.3),(r*1.05,.34),(r,.38),(r,.72),(r*1.05,.76),(r,.8),(r*.98,h*.82),(r*.7,h*.95),(.22,h),(.22,h+.07),(0,h+.07)],m,14)
def roof(k,w,d,y,m,par=.85,slab=.35,top=None,over=0,trim=None):
    """flat roof with a parapet over 0..w, -d..0"""
    t=top or M(CO,0x98938a,.92);T=trim or PALE;k.quad((0,y,0),(w,y,0),(w,y,-d),(0,y,-d),t)
    if over:k.box(-over,y-slab,-d-over*0,w+over,y,over,T,.03)
    q=.14
    if par:
        for a in((0,-q,w,0),(0,-d,w,-d+q),(0,-d+q,q,-q),(w-q,-d+q,w,-q)):k.box(a[0],y,a[1],a[2],y+par,a[3],m,f='fkrlt',top=T)
def lamp_head(k,x,y,z,s=1):k.box(x-.18*s,y-.1*s,z-.14*s,x+.18*s,y+.1*s,z+.14*s,M(PL,0xdfe2e4,.4,.3),.02);k.quad((x-.15*s,y-.08*s,z+.145*s),(x+.15*s,y-.08*s,z+.145*s),(x+.15*s,y+.08*s,z+.145*s),(x-.15*s,y+.08*s,z+.145*s),M(PL,0xfff3d8,.2,0,1))
def leaves(k,x,y,z,r,cell='leafA',n=7,rgb=(255,255,255),sq=1):   # a bush or a crown of crossed pictures
    m={**M(AT,rgb,.9,0,0,cell),'na':1}
    for i in range(n):
        a=k.R(0,3.14);t=k.R(-.5,.5);c,s_=math.cos(a)*r,math.sin(a)*r;ox,oy,oz=k.R(-.25,.25)*r,k.R(-.2,.2)*r*sq,k.R(-.25,.25)*r;u=r*sq;q=math.sin(t)*u;v=math.cos(t)*u
        V=[(x+ox-c+s_*q/r,y+oy-v,z+oz-s_-c*q/r),(x+ox+c+s_*q/r,y+oy-v,z+oz+s_-c*q/r),(x+ox+c-s_*q/r,y+oy+v,z+oz+s_+c*q/r),(x+ox-c-s_*q/r,y+oy+v,z+oz-s_+c*q/r)]
        N=[np.array([p[0]-x,p[1]-y+r*.7,p[2]-z]) for p in V];N=[q/np.linalg.norm(q) for q in N];k.quad(*V,mul(m,k.R(.8,1.05)),n=np.array(N),two=True)
def palm(k,x,z,h,r=2.6,n=15,y=None):
    y=k.g(x,z) if y is None else y;b=k.R(-.5,.5);k.tube([(x,y-.2,z),(x+b*.15,y+h*.3,z),(x+b*.5,y+h*.65,z+b*.2),(x+b,y+h,z+b*.4)],[.24,.19,.16,.13],M(CO,0x857461,.95),9,False);X,Y,Z=x+b,y+h,z+b*.4
    for i in range(n):
        a=i*2.399;el=1.1-1.7*(i/n);L=r*k.R(.85,1.1);ca,sa=math.cos(a),math.sin(a);pr=None;w=.42
        for j in range(4):
            t=j/3;R_=L*(t*math.cos(el*.6));H=L*(t*math.sin(el)-1.0*t*t*.62);p=(X+ca*R_,Y+H,Z+sa*R_);e=(-sa*w,0,ca*w)
            if pr:
                q,v0=pr;m={**M(AT,(235,240,215),.75,0,0,'g_frond'),'na':1};k.quad((q[0]-e[0],q[1]-.12,q[2]-e[2]),(q[0]+e[0],q[1]-.12,q[2]+e[2]),(p[0]+e[0],p[1]-.12,p[2]+e[2]),(p[0]-e[0],p[1]-.12,p[2]-e[2]),m,sub=(0,v0,1,t),n=(0,1,0),two=True)
            pr=(p,t)
def kerb(k,pts,m1,m2,w=.22,h=.24,L=.55,y=None,closed=True,b=.035):
    """painted kerb stones along a line (their inner side is on the left)"""
    P=np.array(pts+([pts[0]] if closed else []),float);d=np.linalg.norm(np.diff(P,axis=0),axis=1);S=np.r_[0,np.cumsum(d)];n=max(2,2*round(S[-1]/L/2)) if closed else max(1,round(S[-1]/L));at=lambda s:np.array([np.interp(s,S,P[:,0]),np.interp(s,S,P[:,1])])
    for i in range(n):
        a,c=at(S[-1]*i/n),at(S[-1]*(i+1)/n);t=c-a;l=np.linalg.norm(t);g=k.g(*a) if y is None else y
        with k.at(a[0],g,a[1],math.atan2(-t[1],t[0])):k.box(.004,-.12,-w,l-.004,h,0,m1 if i%2 else m2,b,f='fkrlt')
def pole(k,x,z,y=None,h=8.5,yaw=0):   # concrete electric pole with arms and wires' knobs
    y=k.g(x,z) if y is None else y;m=M(CO,0x9d988e,.9);k.tube([(x,y-.2,z),(x,y+h,z)],[.17,.1],m,8)
    with k.at(x,y+h-.6,z,yaw):
        k.box(-.75,0,-.05,.75,.08,.05,RUST)
        with k.level(1):
            for q in(-.65,-.25,.25,.65):k.lathe([(.03,.08),(.05,.14),(.05,.21),(.02,.26)],M(PL,0xe7e2d5,.3),5,q)
def wire(k,a,b,sag=.5,r=.012,n=7,m=BLACK):k.tube([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-sag*4*t*(1-t),a[2]+(b[2]-a[2])*t) for t in np.linspace(0,1,n)],r,m,3,False)
def umbrella(k,x,z,y,h=2.0,r=1.1,c1=0xc8321f,c2=0xf0ece0,n=8,tilt=0):
    with k.at(x,y,z,0,tilt):
        k.tube([(0,0,0),(0,h,0)],.018,STEEL,5)
        for i in range(n):
            a,b=i/n*6.2832,(i+1)/n*6.2832;p=lambda t,q,yy:(math.sin(t)*q,yy,math.cos(t)*q);m=M(PL,c1 if i%2 else c2,.8,0,.03)
            k.quad(p(a,r,h-.42),p(b,r,h-.42),p(b,r*.55,h-.12),p(a,r*.55,h-.12),m,two=True);k.tri(p(a,r*.55,h-.12),p(b,r*.55,h-.12),(0,h,0),m);k.tri(p(b,r*.55,h-.13),p(a,r*.55,h-.13),(0,h-.02,0),mul(m,.6));k.quad(p(a,r,h-.54),p(b,r,h-.54),p(b,r,h-.42),p(a,r,h-.42),m,two=True)
def basket(k,x,z,y,cell='h_tomato',r=.3,h=.24):
    with k.at(x,y,z):k.lathe([(r*.75,0),(r,h)],P_('basket',0,.9),10);k.lathe([(r*.97,h-.03),(r*.6,h+.07),(0,h+.13)],P_(cell,0,.8),10);U=None
def heap(k,x,z,y,cell,r=.3,h=.24):   # basket with a flat picture of what is in it
    with k.at(x,y,z):
        k.lathe([(r*.72,0),(r*.95,h*.6),(r,h)],P_('basket',0,.9),10)
        n=10;c=k.cells[cell]
        for i in range(n):
            a,b=i/n*6.2832,(i+1)/n*6.2832;q=lambda t,s,yy:(math.sin(t)*s,yy,math.cos(t)*s);uv=lambda t,s:(c[0]+c[2]*(.5+.46*s*math.sin(t)),c[1]+c[3]*(.5+.46*s*math.cos(t)));V=[q(a,r*.96,h-.02),q(b,r*.96,h-.02),(0,h+.14,0)];k.add([V],[[(math.sin(a)*.4,.9,math.cos(a)*.4),(math.sin(b)*.4,.9,math.cos(b)*.4),(0,1,0)]],[[uv(a,1),uv(b,1),uv(0,0)]],P_(cell,0,.7))
def flagstring(k,a,b,sag=.8,n=5,cell='flags',h=.42):
    P=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-sag*4*t*(1-t),a[2]+(b[2]-a[2])*t) for t in np.linspace(0,1,n+1)];wire(k,a,b,sag,.008)
    m={**P_(cell,.05,.9),'na':1}
    for p,q in zip(P,P[1:]):o=k.R(-.12,.12);k.quad((p[0]+o,p[1]-h,p[2]+o),(q[0]+o,q[1]-h,q[2]+o),q,p,m,two=True)
def balcony(k,x0,x1,y,out,rail='grille',slab=PALE,m=None,h=1.0):
    k.box(x0,y-.14,-.02,x1,y,out,slab,.02)
    with k.level(1):
        if rail=='wall':k.box(x0,y,out-.1,x1,y+h,out,m or WHITE,.02);k.box(x0,y,0,x0+.1,y+h,out-.1,m or WHITE);k.box(x1-.1,y,0,x1,y+h,out-.1,m or WHITE)
        else:
            g=M(AT,0xffffff,.6,.3,0,rail);n=max(1,round((x1-x0)/1.0));z=out-.05
            for i in range(n):k.quad((x0+(x1-x0)*i/n,y,z),(x0+(x1-x0)*(i+1)/n,y,z),(x0+(x1-x0)*(i+1)/n,y+h,z),(x0+(x1-x0)*i/n,y+h,z),g,two=True)
            for x in(x0+.04,x1-.04):k.quad((x,y,0),(x,y,z),(x,y+h,z),(x,y+h,0),g,two=True)
            k.tube([(x0,y+h,z),(x1,y+h,z)],.025,STEEL,5)
def shell(k,w,d,h,side=None,back=None,brick=False,wins=True):
    """the three plain sides of a building whose front is z=0"""
    s=side or WHITE;b=back or s;n=int(h//3.1);ho=[]
    for yaw,x,z,W in((math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
        with k.at(x,0,z,yaw):
            f=Face(k,W,b if yaw==math.pi else s)
            if wins:
                for i in range(1,n):
                    for j in range(max(1,int(W//4.2))):
                        if k.R()<.75:f.win(1.3+j*4.0,i*3.1+.95,1.3,1.35,n=2)
            f.done(-.6,h)
            if brick:
                for i in range(1,n+1):k.box(0,i*3.1-.28,-.02,W,i*3.1,.03,CON,f='ftb')
                for j in range(int(W//3.4)+2):x=min(W-.3,j*3.4);k.box(x,-.6,-.02,x+.3,h,.035,CON,f='frl')
def put(k,w,d,h):k.solid([(0,0),(w,0),(w,-d),(0,-d)],k.world(0,0,0)[1]-1,h+1)
_ST={}
def fig(k,name,col,s=1.0,m=None):
    """a posed figure (landmarks_statues.py), faces +z. col = one material, or a function(part,colour,position)->rgb. Gives back its bones L hand, R hand, head, pelvis"""
    if name not in _ST:_ST[name]=np.load('build/st/%s.npz'%name)
    d=_ST[name];P=d['P'].reshape(-1,3,9);V=P[...,:3]*s;N=P[...,3:6]
    # its left hand is at +x when seen from the front, which is our +x too
    if not callable(col):k.add(V,N,np.zeros((len(V),3,2))+V[...,:2],{**col,'na':0})
    else:
        c=np.array([col(int(a),p[:,6:9].mean(0),p[:,:3].mean(0)) for a,p in zip(d['mat'],P)]).round(-1);u,inv=np.unique(c,axis=0,return_inverse=True);inv=inv.ravel()
        for i,q in enumerate(u):f=inv==i;k.add(V[f],N[f],V[f][...,:2],M(PL,tuple(q),.85))
    return d['bones']*s
def rod(k,p,q,r,m,n=6):k.tube([p,q],r,m,n)
BRONZE=M(PL,0x6a5b40,.6,.35);BRONZE2=M(PL,0x51493a,.65,.35);DBR=M(PL,0x46474a,.5,.4)
def woman(k,x,y,z,yaw,pose,kurta,skirt,scarf,bag=None):
    """a woman who does the washing: long skirt, blouse, scarf over the hair"""
    with k.at(x,y,z,yaw):
        c=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255],float);SK=c(0x8a5a3c)
        def col(part,rgb,p):
            sk=rgb[0]>rgb[2]*1.28 and rgb[0]>.3
            if p[1]<.12:return SK*.9
            return SK if sk and (abs(p[0])>.17 or p[1]>(.82 if pose=='wash' else 1.42) or p[2]>.24) and not(.25<p[1]<.8 and pose=='wash') else c(skirt) if p[1]<(.42 if pose=='wash' else .95) else c(kurta)
        b=fig(k,pose,col,.93);hx,hy,hz=b[2];S=M(PL,skirt,.9);F_=M(PL,scarf,.9)
        if pose=='wash':
            k.lathe([(.38,.03),(.40,.2),(.36,.42),(.2,.5),(0,.5)],S,14,0,-.02)
        else:k.lathe([(.27,.06),(.23,.5),(.18,.92),(.17,1.0)],S,14,b[3][0],b[3][2])
        k.lathe([(.02,hy-.13),(.14,hy-.06),(.125,hy+.06),(.12,hy+.13),(.08,hy+.2),(0,hy+.22)],F_,12,hx,hz-.045,a0=math.radians(62),a1=math.radians(298))
        k.quad((hx-.13,hy-.4,hz-.17),(hx+.13,hy-.4,hz-.17),(hx+.1,hy-.02,hz-.15),(hx-.1,hy-.02,hz-.15),F_,two=True)
        if pose=='wring':k.tube([tuple(b[0]+[0,0,.03]),(0,(b[0][1]+b[1][1])/2-.06,b[0][2]+.08),tuple(b[1]+[0,0,.03])],.045,M(PL,0x3f77b5,.8),6)
def soldier(k,pose,x,y,z,yaw,m=BRONZE,s=1.08,plinth=.18,hat=True,arm=True):
    with k.at(x,y,z,yaw):
        if plinth:k.box(-.5,-.3,-.5,.5,plinth,.5,M(CO,0xb7b0a2,.9),.03,f='fkrlt')
        with k.at(0,plinth,0):
            b=fig(k,pose,m,s);hx,hy,hz=b[2];px,py,pz=b[3];D=mul(m,.72)
            if pose!='kneel':   # long tunic, sash and cross belt
                k.lathe([(.25*s,py-.42*s),(.235*s,py-.2*s),(.185*s,py+.1*s),(.19*s,py+.14*s)],m,12,px,pz);k.lathe([(.192*s,py+.06*s),(.2*s,py+.1*s),(.192*s,py+.16*s)],D,12,px,pz)
            if hat:k.lathe([(.0,hy+.05*s),(.135*s,hy+.09*s),(.15*s,hy+.13*s),(.135*s,hy+.18*s),(.1*s,hy+.23*s),(0,hy+.245*s)],D,12,hx,hz-.0);k.lathe([(.13*s,hy+.09*s),(.152*s,hy+.115*s),(.13*s,hy+.14*s)],m,12,hx,hz)
            L,R_=b[0],b[1]
            if pose=='kneel' and arm:rod(k,(R_[0]-.02,R_[1]-.25,R_[2]-.3),(R_[0]+.05,R_[1]+.2,R_[2]+.75),.016,D);k.lathe([(0,-.1),(.05,-.09),(.05,.09),(0,.1)],D,8,R_[0]+.05,R_[2]+.75) if 0 else None
            if pose=='musket':d=np.array([L[0]-R_[0],L[1]-R_[1]+.03,L[2]-R_[2]]);d/=np.linalg.norm(d);d=np.array([d[0]*.25,d[1]*.3+.02,1.]);d/=np.linalg.norm(d);o=np.array(R_)+[.02,.05,.02];a,c=o-d*.45,o+d*1.0;rod(k,tuple(o-d*.1),tuple(c),.017,D);k.tube([tuple(a-[0,.07,0]),tuple(o-d*.12),tuple(o+d*.55)],[.05,.03,.02],m,6);rod(k,tuple(c),tuple(c+d*.38),[.009,.002],m,4)
            if pose=='spear':x0,z0=R_[0]-.02,R_[2]+.03;rod(k,(x0,0,z0),(x0,2.45,z0),.018,D);k.lathe([(.0,2.38),(.045,2.5),(0,2.78)],m,4,x0,z0)
            if pose=='bow':
                c=np.array(L)+[0,.0,.05];P=[(c[0]+.02,c[1]+.75*math.sin(t),c[2]-.35+.42*math.cos(t)) for t in np.linspace(-1.25,1.25,9)];k.tube(P,[.008,.013,.016,.018,.02,.018,.016,.013,.008],D,5);g=np.array(R_)+[.02,.02,.05];wire(k,P[0],tuple(g),0,.004,2,m);wire(k,P[-1],tuple(g),0,.004,2,m);rod(k,tuple(g),(c[0]+.02,c[1]+.02,c[2]+.3),.006,m,4)
            if pose=='khukuri':
                with k.at(L[0],L[1],L[2]+.09,.15,math.pi/2):k.lathe([(.27*s,-.03),(.27*s,.0),(.18*s,.04),(0,.065)],D,16);[k.lathe([(.035,.03),(.03,.075),(0,.08)],m,6,q*.1,w*.1) for q in(-1,1) for w in(-1,1)]
                P=[(R_[0],R_[1]+.03,R_[2]),(R_[0],R_[1]+.15,R_[2]+.02),(R_[0],R_[1]+.3,R_[2]+.1),(R_[0],R_[1]+.42,R_[2]+.22)];w=[.02,.028,.045,.01]
                for (a,b1),(w0,w1) in zip(zip(P,P[1:]),zip(w,w[1:])):k.quad((a[0],a[1]-w0,a[2]+w0),(b1[0],b1[1]-w1,b1[2]+w1),(b1[0],b1[1]+w1,b1[2]-w1),(a[0],a[1]+w0,a[2]-w0),mul(m,1.3),two=True)
def arch(k,x,y,w,h,m,z=0,dep=.2,rise=None,cusp=0,n=8,line=None):
    """fills the top corners of the opening x..x+w, y..y+h so that it becomes a pointed (or lobed) arch, with its inner faces"""
    rise=rise or w*.62;ys=y+h-rise;c=[]
    for i in range(n+1):
        t=i/n;px=t;py=(1-(1-t)**2.0)**.62;c.append((px,py))   # left foot to the point
    if cusp:
        q=[]
        for i,(a,b) in enumerate(c):
            s=abs(math.sin(math.pi*cusp*i/n));q.append((a+(.07*s if 0<i<n else 0),b-(.05*s if 0<i<n else 0)))
        c=q
    L=[(x+a*w/2,ys+b*rise) for a,b in c];R_=[(x+w-a*w/2,ys+b*rise) for a,b in c]
    for i in range(n):
        a,b=L[i],L[i+1];k.tri((x,y+h,z),(a[0],a[1],z),(b[0],b[1],z),m);a2,b2=R_[i],R_[i+1];k.tri((x+w,y+h,z),(b2[0],b2[1],z),(a2[0],a2[1],z),m)
        k.quad((a[0],a[1],z),(a[0],a[1],z-dep),(b[0],b[1],z-dep),(b[0],b[1],z),m);k.quad((a2[0],a2[1],z-dep),(a2[0],a2[1],z),(b2[0],b2[1],z),(b2[0],b2[1],z-dep),m)
        if line:
            with k.level(1):
                for p,q in((a,b),(b2,a2)):
                    d=np.array([-(q[1]-p[1]),q[0]-p[0]]);d=d/(np.linalg.norm(d)+1e-9)*.09;k.quad((p[0],p[1],z+.02),(q[0],q[1],z+.02),(q[0]+d[0],q[1]+d[1],z+.02),(p[0]+d[0],p[1]+d[1],z+.02),line)
def column(k,x,z,h,r,shaft,cap,base=None,n=14,y=0):
    with k.at(x,y,z):
        b=base or cap;k.box(-r*1.45,0,-r*1.45,r*1.45,.22,r*1.45,b,.02,f='fkrlt');k.lathe([(r*1.3,.22),(r*1.35,.3),(r*1.05,.38)],b,n);k.lathe([(r,.38),(r*1.02,h*.4),(r*.86,h-.62)],shaft,n)
        k.lathe([(r*.86,h-.62),(r*1.0,h-.6),(r*.95,h-.54),(r*1.15,h-.36),(r*1.35,h-.2),(r*1.5,h-.14)],cap,n)
        with k.level(1):
            for i in range(8):
                a=i*.785
                with k.at(math.sin(a)*r*.98,h-.54,math.cos(a)*r*.98,a,.35):k.box(-r*.24,0,0,r*.24,.26,.05,cap,.015)
        k.box(-r*1.6,h-.14,-r*1.6,r*1.6,h,r*1.6,cap,.02)
