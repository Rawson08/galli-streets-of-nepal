# Builds the driver's places. usage: python tools/cockpit/bake.py <out folder> [arms auto moto ...]
import sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from geo import *
OUT=sys.argv[1];WANT=sys.argv[2:]
BLK=0x17181a;RUB=0x1b1b1c;STEEL=0x9a9c9e;CHR=0xd5d8da;JEAN=0x222b3a;JACK=0x1f2227
rad=math.radians
class Kit:
    def __init__(s):s.n=[];s.ex={}
    def node(s,name,at=None,parent=None,mesh=True,**ex):
        m=Mesh() if mesh else None;s.n.append(dict(name=name,at=np.eye(4) if at is None else at,parent=parent,m=m,extras=ex or None));return m
    def world(s,n):
        W=n['at'];p=n['parent']
        while p:
            q=[x for x in s.n if x['name']==p][0];W=q['at']@W;p=q['parent']
        return W
    def save(s,name,extra=None,**kw):
        L=[]
        for n in s.n:
            if n['m'] is None or not n['m'].n:continue
            g=n['m'].get();W=s.world(n);g['W']=g['V']@W[:3,:3].T+W[:3,3];g['WN']=nrm(g['N']@W[:3,:3].T);n['g']=g;L.append(g)
        shade(L,extra,**kw);os.makedirs(OUT,exist_ok=True);t=write(f'{OUT}/{name}.glb',[{k:v for k,v in n.items() if k!='m'} for n in s.n],s.ex);print(name,t,'triangles',len(L),'pieces',os.path.getsize(f'{OUT}/{name}.glb')>>10,'KB before packing',flush=True)
def boxes(L):
    # plain blocks that only take light away: (x0,x1,y0,y1,z0,z1)
    O=[]
    for a,b,c,d,e,f in L:
        V=[(x,y,z) for x in(a,b) for y in(c,d) for z in(e,f)];O.append((V,[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]))
    return O
# ---- things that many vehicles share
def screw(m,p,z,r=.006,col=STEEL):
    m.lathe([(r,0),(r,.0015),(r*.7,.003),(0,.0032)],8,at=frame(p,z),col=col,r=.35,m=.9,wear=.6);m.box(r*1.3,r*.25,.0008,at=frame(p,z)@T(0,0,.0033),col=0x222222,r=.8,sub=1,mg=9)
def dial(K,parent,at,name,R,pic,what,maxv,a0=-130,a1=130,ink=0xff5a1f,bez=CHR,deep=.012,now=0):
    # a clock: ring, face, and a needle that turns
    m=[n for n in K.n if n['name']==parent][0]['m'];m.lathe([(R*1.16,-.012),(R*1.17,deep*.6),(R*1.10,deep),(R*1.02,deep*.8),(R,0)],36,at=at,col=bez,r=.22,m=.95 if bez!=BLK else .1,wear=.35);m.pic(pic,R*2,R*2,at,off=0,r=.32)
    n=K.node(name,at@T(0,0,.0035),parent,what=what,max=maxv,a0=a0,a1=a1)
    L=R*.78;V=[(-R*.028,-R*.2,0),(R*.028,-R*.2,0),(R*.010,L,0),(-R*.010,L,0)];n.add(V,[(0,0,1)]*4,[[0,1,2],[0,2,3]],col=ink,r=.6,k='glow',occ=False);n.lathe([(R*.11,-.001),(R*.11,.002),(R*.08,.0035),(0,.0038)],14,col=0x0c0c0c,r=.4)
def grip(K,parent,name,at):
    # where a hand holds on, see hold()
    K.node(name,at,parent,mesh=False)
def hold(p,left,up):
    # frame of a gripping hand: x = towards the driver's left along the bar, y = out through the back of the hand
    x=nrm(A(*left));y=A(*up);y=nrm(y-x*(y@x));g=np.eye(4);g[:3,0]=x;g[:3,1]=y;g[:3,2]=np.cross(x,y);g[:3,3]=p;return g
def rubber(m,a,b,R=.0165,ribs=16):
    # ribbed handle rubber from a to b with a fat end
    a=A(*a);b=A(*b);L=np.linalg.norm(b-a);P=[(R*.72,0),(R,.001)]
    for i in range(ribs):
        z=.012+(L-.03)*i/ribs;w=(L-.03)/ribs;P+=[(R,z),(R,z+w*.55),(R*.93,z+w*.62),(R*.93,z+w*.93)]
    P+=[(R,L-.016),(R*1.32,L-.013),(R*1.32,L-.003),(R*1.1,L),(0,L+.001)];m.lathe(P,16,at=frame(a,b-a),col=RUB,r=.82,k='rubber')
def lever(m,p,d,out,up,L=.15,col=0xb9bcbd):
    # brake or clutch lever: p = pivot, d = along the bar outwards, out = ahead
    p=A(*p);d=A(*d);o=A(*out);u=A(*up);P=spline([p,p+o*.030+d*.012,p+o*.048+d*.05,p+o*.046+d*L*.75,p+o*.056+d*L],5);m.tube(P,np.linspace(.0062,.0052,len(P)),8,col=col,r=.32,m=.9,wear=.5,sq=.62);m.ball(P[-1],.0085,8,6,col=col,r=.3,m=.9)
def cable(m,P,R=.0036,col=0x141414):m.tube(spline(P,7),R,6,col=col,r=.55,k='rubber')
def flex(m,P,R=.006,col=CHR):m.tube(spline(P,8),R,8,col=col,r=.3,m=.8)
def legs(m,hip,knee,foot,sp,sk=None,sf=None):
    # thighs, shins and shoes in jeans. hip,knee,foot = (x,z), sp = half the distance between them
    sk=sk or sp;sf=sf or sp
    for s in(1,-1):
        P=spline([A(hip[0],s*sp,hip[1]),A((hip[0]+knee[0])/2,s*(sp+sk)/2,(hip[1]+knee[1])/2+.015),A(knee[0]-.03,s*sk,knee[1]+.005),A(knee[0]+.03,s*sk,knee[1]-.05),A((knee[0]+foot[0])/2+.02,s*(sk+sf)/2,(knee[1]+foot[1])/2),A(foot[0],s*sf,foot[1]+.05)],6);n=len(P);t=np.linspace(0,1,n);R=np.interp(t,[0,.3,.5,.62,.8,1],[.092,.080,.066,.060,.054,.050])+.0022*np.sin(t*70)*np.exp(-((t-.5)/.12)**2)+.0012*np.sin(t*43+s)
        def c(t,th):
            q=lin(JEAN)*np.ones((len(t),1));fade=np.exp(-((t-.33)/.22)**2)*np.clip(np.cos(th-math.pi*.0)*.5+.5,0,1);return q*(1+.8*fade[:,None])
        m.tube(P,R,14,col=c,r=.93,k='fabric');f=A(foot[0]+.06,s*sf,foot[1]);m.box(.27,.092,.028,at=T(*(f-A(0,0,.045)))@rot('z',s*6),r=.012,seg=1,col=0xe2ddd2);m.box(.25,.086,.075,at=T(*(f-A(.005,0,.005)))@rot('z',s*6),r=.034,seg=2,col=0x7a5230,wear=.4,k='vinyl')
def chest(m,x,z,w=.17,d=.115,h=.30):
    P=[A(x-.03,0,z-h),A(x-.01,0,z-h*.5),A(x,0,z),A(x-.03,0,z+h*.36)];n=np.linspace(0,1,14)
    for i,(a,b) in enumerate(((1.0,.95),)):
        u=lambda q,v:(np.interp(q,[0,.33,.7,1],[p[0] for p in P])+np.cos(v*2*np.pi)*np.interp(q,[0,.3,.7,.9,1],[.9,1,1.05,.72,.02])*d,np.sin(v*2*np.pi)*np.interp(q,[0,.3,.7,.9,1],[.86,.93,1.05,.80,.02])*w,np.interp(q,[0,.33,.7,1],[p[2] for p in P]));m.sheet(u,14,25,flip=True,col=JACK,r=.86,k='fabric')
    m.tube([(x+d*.98,0,z-h*.75),(x+d*1.0,0,z-h*.3),(x+d*1.05,0,z+.02)],.004,6,col=0xb9a46a,r=.3,m=.9)
def phone(K,at,parent=None,W=.086,H=.182,arm=None):
    # phone in a holder; its picture is drawn by the game. at: z towards the driver, y up
    m=K.node('phone',at,parent);m.box(W,H,.009,at=T(0,0,-.0052),r=.004,seg=2,col=0x0f1012)
    x,y=W/2-.0035,H/2-.004;m.add([(-x,y,0),(x,y,0),(x,-y,0),(-x,-y,0)],[(0,0,1)]*4,[[0,3,2],[0,2,1]],uv=[(0,0),(.5,0),(.5,1),(0,1)],k='screen',r=.12,occ=False)
    for s in(1,-1):m.box(.012,.05,.020,at=T(s*(W/2+.003),-.005,-.004),r=.004,col=BLK,k='rubber')
    m.box(.05,.010,.022,at=T(0,-H/2-.004,-.003),r=.003,col=BLK);m.box(.052,.07,.014,at=T(0,-.01,-.017),r=.005,col=BLK);m.ball((0,-.01,-.03),.012,col=0x333537,r=.4)
def wheel(K,at,R,thick,style,col=BLK,name='steer'):
    # steering wheel in its own xy plane, z towards the driver, y up
    m=K.node(name,at,axis='z');a=np.linspace(0,2*np.pi,65)[:-1];wv=thick*(1+.05*np.maximum(0,np.cos(a*28))) if style!='truck' else thick;m.tube(np.stack([np.cos(a)*R,np.sin(a)*R,0*a],1),wv,12,closed=True,col=col,r=.55,k='vinyl',wear=.3)
    return m
def arrow_garland(m,pts,r=.016,**k):m.marigold(spline(pts,8),r,**k)
# ==== City Safari and auto rickshaw
def auto():
    K=Kit();b=K.node('base')
    # the front shell, worked out as a bent skin: t = -1..1 round the front (1 = left), z = height
    xf=lambda z:.985-np.maximum(0,z-1.0)*.30-np.maximum(0,1.0-z)*.05
    hw=lambda z:.575-.05*np.maximum(0,z-1.0)/.6
    S=lambda t,z,o=0.:np.stack([xf(z)-.30*(1-np.cos(1.2*t))-o*np.cos(t*.9),(hw(z)-o)*np.sin(1.2*t)/math.sin(1.2),z+0*t],-1)
    wear=lambda k:(lambda u,v:np.clip(k*(rng.random(len(u))*.5+.3),0,1))
    b.sheet(lambda u,v:S(1-2*u,.30+.72*v),40,16,flip=True,k='paint',col=0xffffff,r=.42,w=wear(.35))
    lo=rrect(.80,.262,.10,5);lo=np.concatenate([a+(b-a)*np.arange(k)[:,None]/k for a,b in zip(lo,np.roll(lo,-1,0)) for k in[max(1,int(np.linalg.norm(b-a)/.13))]]);lz=1.315;n=len(lo);t_out=np.linspace(0,1,n,endpoint=False)
    # ring between the opening and the edge of the shell
    ang=np.arctan2(lo[:,1]/.262,lo[:,0]/.80);out=np.stack([np.cos(ang),np.sin(ang)],1);out/=np.abs(out).max(1,keepdims=True)
    def ring(u,v):
        f=u*n;i=np.floor(f+1e-6).astype(int);w=(f-i)[...,None];a=lo[i%n]*(1-w)+lo[(i+1)%n]*w;q=out[i%n]*(1-w)+out[(i+1)%n]*w;t=a[:,:,0]*(1-v)+q[:,:,0]*v;z=lz+a[:,:,1]*(1-v)+np.where(q[:,:,1]>0,q[:,:,1]*.40,q[:,:,1]*.295)*v;return S(t,z)
    b.sheet(ring,n+1,9,k='paint',col=0xffffff,r=.42,w=lambda u,v:(v<.05)*.95+.15)
    rim=np.array([S(np.array(p[0]),np.array(lz+p[1]),.004) for p in lo]);b.tube(rim,.0125,8,closed=True,col=0x1c1c1c,k='rubber',r=.7);b.tube(np.array([S(np.array(p[0]*.985),np.array(lz+p[1]*.96),.012) for p in lo]),.0045,6,closed=True,col=0x8f9294,r=.35,m=.85,wear=.8)
    for p in lo[::5]:screw(b,S(np.array(p[0]*1.055),np.array(lz+p[1]*1.10),.001),S(np.array(p[0]*.9),np.array(lz+p[1]*.9),.2)-S(np.array(p[0]*.9),np.array(lz+p[1]*.9)),.0052)
    # tray under the windscreen
    zt=1.0
    def tray(u,v):
        t=1-2*u;q=S(t*.985,np.full_like(t,zt),.0);x0=.70+.10*(1-np.abs(t)**3);x=q[...,0]*v+np.minimum(x0,q[...,0]-.01)*(1-v);return np.stack([x,q[...,1]*(.94+.06*v),zt+.055*np.exp(-((v-1)/.16)**2)-.004*np.sin(v*3.14)],-1)
    b.sheet(tray,41,12,flip=True,k='paint',col=0xffffff,r=.40,w=lambda u,v:(v<.04)*1.+.22+.25*(np.abs(v-.4)<.2))
    lip=[tray(np.array([[q]]),np.array([[0.]]))[0,0] for q in np.linspace(0,1,41)];b.tube(np.array(lip)+A(0,0,-.006),.011,8,k='paint',col=0xffffff,r=.4,wear=.9)
    def skirt(u,v):
        p=tray(u,np.zeros_like(u));d=v;return np.stack([p[...,0]+.10*d**1.5+.01,p[...,1]*(1-.03*d),p[...,2]-.012-.30*d],-1)
    b.sheet(skirt,31,8,col=0x26282a,r=.78,k='vinyl',w=.2)
    # lid, stickers and switches on the tray and skirt
    b.box(.12,.20,.010,at=T(.845,-.02,zt+.006),r=.004,k='paint',col=0xf0f0f0)
    for y in(-.09,.05):screw(b,(.80,y,zt+.011),(0,0,1))
    sk=lambda y,z,tilt=14:frame((0,0,0),(-1,0,math.tan(rad(-tilt))))
    def onskirt(y,d):
        # spot on the skirt, d = 0..1 down, facing the driver
        u=np.array([[(1-y/.54)/2]]);p=skirt(u,np.array([[d]]))[0,0];q=skirt(u,np.array([[d+.05]]))[0,0];r_=skirt(u+.02,np.array([[d]]))[0,0];z=nrm(np.cross(q-p,r_-p));z=z if z[0]<0 else -z;return frame(p,z,up=nrm(p-q))
    b.pic('keys',.13,.038,onskirt(-.03,.26)@T(0,0,.004),r=.4);b.pic('tSmoke',.075,.088,onskirt(-.33,.44)@T(0,0,.006),wear=.3);b.pic('tFare',.165,.046,onskirt(.20,.44)@T(0,0,.012),wear=.3);b.pic('tSeat',.12,.034,onskirt(-.15,.52)@T(0,0,.006))
    k0=onskirt(-.155,.27);b.lathe([(.012,0),(.012,.006),(.009,.008),(0,.008)],16,at=k0,col=CHR,r=.25,m=.95);b.box(.004,.022,.03,at=k0@T(0,0,.02),r=.001,col=0x3a3a3a)
    # windscreen: mullions, wiper with its motor at the top
    for s in(1,-1):b.tube([S(np.array(s*.50),np.array(z),.006) for z in np.linspace(1.06,1.575,8)],.0075,8,k='paint',col=0xffffff,r=.4,wear=.5,sq=1.4)
    pv=S(np.array(.02),np.array(1.56),.03);b.box(.07,.12,.05,at=T(*(pv+A(-.012,0,.012)))@rot('y',16),r=.012,seg=2,col=0x202326,wear=.4)
    w0=S(np.array(.02),np.array(1.55),-.012);w1=S(np.array(.26),np.array(1.18),-.012);b.tube([w0,w0+(w1-w0)*.5+A(.004,0,0),w1],.0036,6,col=0x111111,r=.4,m=.3);d=nrm(w1-w0);b.tube([w0+(w1-w0)*.40+A(-.006,0,0),w1+d*.09+A(-.006,0,0)],.0048,5,col=0x0d0d0d,k='rubber')
    # canopy, its ribs, the cloth that hangs from its front edge
    roof=lambda x,y:1.735-.10*(np.abs(y)/.56)**3-.03*np.clip((x-.35)/.45,0,1)**2
    b.sheet(lambda u,v:(-.42+1.20*u,.56*(1-2*v),roof(-.42+1.20*u,.56*(1-2*v))),25,17,flip=True,k='vinyl',col=0x5e594c,r=.9,w=0.)
    for x in(.42,.0,-.38):y=np.linspace(-.55,.55,15);b.tube(np.stack([0*y+x,y,roof(x,y)-.014],1),.011,8,col=0x4a4d50,r=.4,m=.7,wear=.8)
    for s in(1,-1):
        b.tube([(.80,s*.535,1.585),(.3,s*.555,1.60),(-.42,s*.555,1.60)],.012,8,col=0x4a4d50,r=.4,m=.7,wear=.9);b.tube(spline([(.80,s*.545,1.62),(.835,s*.55,1.30),(.80,s*.565,1.0),(.79,s*.56,.62),(.74,s*.555,.33)],6),.017,10,k='paint',col=0xffffff,r=.38,wear=.9)
        b.hang('fringe2',[(.79,s*.548,1.592),(.3,s*.562,1.60),(-.42,s*.562,1.60)],.085,8)
        b.box(.50,.012,.05,at=T(.50,s*.555,.335),r=.005,k='paint',col=0xffffff)
    hx=np.linspace(-.92,.92,13);H=np.array([S(np.array(t),np.array(1.622),.045) for t in hx]);b.hang('fringe',H,.082,8)
    P=[S(np.array(t),np.array(1.612-.050*(1-((t*2.0)%1.0*2-1)**2)),.062) for t in np.linspace(-.9,.9,40)];b.marigold(P,.0135)
    # seat front, floor mat, pedal
    b.box(.34,.62,.10,at=T(-.06,0,.735),r=.035,seg=2,col=0x5b1216,k='vinyl',wear=.5);b.box(.30,.56,.36,at=T(-.07,0,.51),r=.01,k='paint',col=0xc8c8c8,wear=.7)
    b.box(.95,1.08,.02,at=T(.40,0,.30),r=.004,col=0x242526,k='rubber',sub=.12)
    for y in np.linspace(-.5,.5,18):b.tube([(.06,y,.311),(.80,y,.311)],.003,4,col=0x1c1d1e,k='rubber',cap=False)
    b.box(.09,.075,.012,at=T(.70,-.20,.40)@rot('y',-38),r=.004,col=0x3a3b3c,k='rubber',wear=.8);b.tube([(.72,-.20,.39),(.80,-.20,.34)],.009,6,col=STEEL,m=.8,r=.4)
    legs(b,(-.02,.865),(.44,.845),(.58,.40),.10,.20,.17);chest(b,-.115,1.17)
    # fare meter on the left, on its bracket
    mt=frame((.725,.33,1.095),(-.86,-.36,.36));b.box(.185,.104,.10,at=mt@T(0,0,-.052),r=.008,seg=2,col=0x2d3135,wear=.8);b.pic('meter',.178,.097,mt,off=.0012,r=.45)
    b.add([(-.064,.018,0),(.064,.018,0),(.064,-.017,0),(-.064,-.017,0)],[(0,0,1)]*4,[[0,3,2],[0,2,1]],uv=[(.52,.02),(.98,.02),(.98,.16),(.52,.16)],k='screen',r=.2,at=mt@T(0,.004,.0022),occ=False);b.box(.012,.012,.10,at=T(.75,.33,1.02),col=STEEL,m=.7,ro=.5);b.tube([(.72,.42,1.12),(.70,.445,1.15),(.69,.45,1.185)],.004,6,col=0xc3122a)
    # phone on the right, on a bent arm from the tray
    pa=frame((.725,-.235,1.135),(-.90,.26,.34));phone(K,pa);b.tube(spline([(.80,-.255,1.0),(.80,-.262,1.05),(.775,-.25,1.10),(.757,-.244,1.12)],6),.0065,8,col=0x222426,k='rubber');b.lathe([(.028,0),(.028,.006),(.012,.013),(.009,.016)],16,at=T(.80,-.255,1.0),col=0x1a1b1c)
    # things lying about: folded newspaper, plastic flowers, a string of small flags, lace on the edge
    b.box(.13,.11,.010,at=T(.85,.13,1.012)@rot('z',20),r=.003,col=0xd8d3c4,k='fabric');b.pic('scene',.085,.06,T(.85,.13,1.018)@rot('z',-70),off=.0004)
    b.hang('lace',np.array(lip)[3:38]+A(-.0165,0,.006),.052,10,out=(-.004,0,0),k='cloth',col=0xc9c2b4)
    b.hang('flags',[S(np.array(t),np.array(1.095-.018*(1-(t/.76)**2)),.02) for t in np.linspace(-.76,.76,17)],.036,5)
    for i,(x,y,c) in enumerate(((.88,-.36,0xe0408a),(.90,-.33,0xffc21a),(.875,-.325,0xd5182b),(.905,-.375,0xf2f2f2))):b.tube([(.885,-.35,1.0),(x,y,1.075+i%2*.02)],.0018,5,col=0x2f7a3a);b.ball((x,y,1.085+i%2*.02),.017,12,6,bump=.25,sc=(1,1,.6),col=c,r=.8)
    b.lathe([(.020,0),(.026,.04),(.024,.045),(0,.044)],14,at=T(.885,-.35,1.0),col=0xc9a227,r=.3,m=.7)
    # stickers on the glass and the shell
    def onglass(t,z,o=.004):
        p=S(np.array(t),np.array(z),o);q=S(np.array(t+.02),np.array(z),o);r_=S(np.array(t),np.array(z+.02),o);zz=nrm(np.cross(q-p,r_-p));zz=zz if zz[0]<0 else -zz;return frame(p,zz)
    
    b.pic('tMother',.17,.054,onglass(.63,1.12));b.pic('tPermit',.075,.093,onglass(-.67,1.135));b.pic('tLove',.062,.058,onglass(-.55,1.115));wrap=lambda name,t,z,w,h,o=.014:b.sheet(lambda u,v:S(t+(.5-u)*w/.66,z+(.5-v)*h,o),9,3,flip=True,uv=uvr(name),col=0xffffff,r=.45,occ=False)
    wrap('tSafari',0,1.667,.25,.078);wrap('tSlow',.42,1.665,.18,.052);wrap('tAgain',-.42,1.665,.17,.048);wrap('scene',.72,1.662,.075,.056);wrap('tLove',-.72,1.662,.055,.052);wrap('band',0,.60,.62,.075,.010)
    for s in(1,-1):
        for i in range(5):b.pic('diamonds',.105,.020,onglass(s*.875,1.16+i*.105,.010)@rot('z',90))
    # mirrors on bent arms from the posts
    for i,s in enumerate((1,-1)):
        c=A(.705,s*.375,1.475);f=frame(c,(-.93,-s*.30,.03));b.tube(spline([(.80,s*.53,1.30),(.745,s*.50,1.33),(.715,s*.42,1.38),c+A(.012,s*.01,-.03)],7),.0062,8,col=0x26282a,r=.35,m=.6,wear=.7);b.lathe([(.0,-.022),(.05,-.018),(.073,-.006),(.0765,.002),(.071,.0035)],30,at=f,col=0x141516,r=.35);q=K.node('mir%d'%i,f,side=float(s));th=np.linspace(0,2*np.pi,33)[:-1];V=np.concatenate([[(0,0,.004)],np.stack([np.cos(th)*.071,np.sin(th)*.071,0*th+.002],1)]);ii=np.arange(32)+1;q.add(V,np.concatenate([[(0,0,1)],np.stack([np.cos(th)*.12,np.sin(th)*.12,0*th+1],1)]),np.stack([0*ii,ii,ii%32+1],1),uv=np.stack([V[:,0]/.142+.5,.5-V[:,1]/.142],1),k='mirror',r=.06,occ=False)
    # ---- handlebar
    axis=nrm(A(-.26,0,1));C=A(.635,0,1.075);st=K.node('steer',T(*C),axis=[float(axis[0]),float(axis[2]),0.]);
    st.tube([(.035,0,-.12),(.012,0,-.03)],.021,14,col=0x2e3134,r=.5,m=.5,wear=.6);b.lathe([(.048,0),(.045,.03),(.034,.05),(.03,.055)],20,at=T(.70,0,.985)@rot('y',-15),col=RUB,k='rubber',r=.8)
    # head: a rounded cover with the clock on top
    def head(u,v):
        a=v*2*np.pi;y=(1-2*u)*.135;w=.044+.028*np.exp(-(y/.052)**2);h=.024+.022*np.exp(-(y/.058)**2);p=np.where(np.abs(u-.5)>.499,.55,1.);return np.stack([np.cos(a)*w*p-.18*np.abs(y)**1.6*2,y,np.sin(a)*h*p+.006],-1)
    st.sheet(head,31,25,flip=False,k='paint',col=0xffffff,r=.34,w=lambda u,v:.25+.6*(np.abs(u-.5)>.43));
    for s in(1,-1):
        a=A(-.010,s*.125,.004);e=A(-.062,s*.325,-.012);d=nrm(e-a);st.tube([a-d*.02,e],.0112,10,col=STEEL,r=.32,m=.9,wear=.5);p0=a+d*.055;p1=p0+d*.142;rubber(st,p0,p1);st.box(.044,.046,.040,at=frame(a+d*.022,d),r=.007,seg=2,col=0x191a1b,wear=.6)
        for i,c in enumerate((0xc3122a,0xe8e8e8) if s>0 else (0x178a49,0xf2a51a)):st.box(.010,.012,.007,at=T(*(a+d*(.014+.017*i)+A(-.010,0,.0215))),r=.002,col=c)
        grip(K,'steer','grip'+('L' if s>0 else 'R'),hold(p0+d*.070,d*s,(-.30,0,1)))
        lever(st,a+d*.030+A(.020,0,-.002),d,nrm(A(1,0,-.10)),(0,0,1),.150);cable(st,[a+d*.030+A(.03,0,.002),a+A(.07,s*.01,.012),A(.085,s*.05,-.005),A(.075,s*.02,-.10)])
    dial(K,'steer',frame((-.012,0,.074),(-.62,0,.78)),'needle0',.046,'dSafari','speed',60);st.lathe([(.056,-.045),(.057,-.012)],30,at=frame((-.012,0,.074),(-.62,0,.78)),col=0x1a1b1d,r=.4)
    f2=frame((-.030,.088,.040),(-.55,0,.83));st.box(.034,.034,.018,at=f2@T(0,0,-.009),r=.004,col=0x1a1b1d);st.pic('dFuel',.030,.030,f2);
    # marigolds and a red cloth round the head
    th=np.linspace(0,2*np.pi,26);st.marigold(np.stack([.004+.078*np.cos(th),.066+.010*np.sin(th*2),.004+.050*np.sin(th)],1),.0125);st.marigold(np.stack([.004+.076*np.cos(th),-.070-.008*np.sin(th*2),.004+.050*np.sin(th)],1),.0125,cols=(0xd5182b,0xffc21a,0xd5182b));st.marigold([(-.055,.070,-.03),(-.058,.074,-.075),(-.052,.072,-.12)],.0125)
    # hanging from the wiper motor: beads, a small bell and a tassel
    g=K.node('dangle0',T(.765,.105,1.565));g.tube([(0,0,0),(0,0,-.10)],.0011,4,col=0xc3122a)
    for i in range(7):g.ball((0,0,-.02-.0125*i),.0058+.0014*(i==3),8,6,col=[0xc3122a,0xffc21a,0x178a49][i%3],r=.25)
    g.lathe([(.002,-.106),(.010,-.110),(.013,-.126),(.017,-.134),(.0155,-.135),(.010,-.124),(0,-.115)],16,col=0xd9a93a,r=.22,m=1.)
    for i in range(12):a=i*.524;g.tube([(.004*math.cos(a),.004*math.sin(a),-.134),(.010*math.cos(a),.010*math.sin(a),-.165),(.011*math.cos(a),.011*math.sin(a),-.195)],.0016,4,col=0xd5182b,k='fabric')
    gl=K.node('glass');gl.sheet(lambda u,v:S(.80*(1-2*u),lz-.262+.524*v,-.002),17,5,uv=(0,1,1,0),r=.1,occ=False)
    K.save('auto',boxes([(-.55,-.45,-.6,.6,.3,1.75),(-.5,.8,-.58,.58,1.76,1.8)]))
# ==== sleeves and hands
def arms():
    from hand import hand
    h=hand();K=Kit();S=np.array([[1,0,0],[0,0,1],[0,-1,0]],float);skin=lin(0xc58a58)
    n=len(h['V']);c=skin*np.ones((n,1));c=c*(1-.10*h['kn'][:,None])*np.where(True,1,1);c[:,1:]*=(1-.16*h['kn'][:,None]);c[:,1:]*=(1-.10*h['tip'][:,None]);pal=np.clip(-h['V'][:,1]*18,0,1)*.0
    for side in(1,-1):
        m=K.node('arm'+('R' if side>0 else 'L'));mir=A(side,1,1)
        def put(V,N,F,X,**k):
            V=np.asarray(V)*(mir);N=np.asarray(N)*mir;F=np.asarray(F)[:,::-1] if side<0 else np.asarray(F);m.add(V@S,N@S,F,**k);XS.append(X)
        XS=[];X=np.zeros((n,4));X[:,3]=1-h['bare'];put(h['V'],h['N'],h['F'],X,col=c,r=.52,k='skin',w=h['kn'])
        def part(fn,L0,X):
            # build with a side mesh in the arm's own frame (x = wrist to shoulder, y = up, z = out)
            q=Mesh();fn(q);g=q.get();V=g['V'];x=V[:,0];e=.265;w=1/(1+np.exp(-(x-e)/.018));XX=np.zeros((len(V),4));XX[:,0]=1-w;XX[:,1]=w
            V2=V*A(1,1,side);N2=g['N']*A(1,1,side);F=g['F'][:,::-1] if side<0 else g['F'];m.V.append(V2@S);m.N.append(N2@S);m.F.append(F+m.n);m.C.append(g['C']);m.M.append(g['M']);m.U.append(g['U']);m.occ.append(g['occ']);m.n+=len(V);XS.append(XX)
        def wrist(q):
            t=np.linspace(-.022,.09,9);q.tube(np.stack([t,0*t,0*t],1),np.interp(t,[-.022,.02,.09],[.0235,.0245,.028]),18,col=skin,r=.52,k='skin',sq=1.22,cap=False)
            if side<0:   # a cheap watch
                th=np.linspace(0,2*np.pi,31)[:-1];q.tube(np.stack([0*th+.024,np.cos(th)*.0262,np.sin(th)*.0318],1),.0042,6,closed=True,col=0x18191b,k='rubber',sq=1.9,r=.5);q.lathe([(.0165,0),(.0168,.005),(.0145,.007),(.0142,.0062)],24,at=frame((.024,.026,0),(0,1,0),(1,0,0)),col=CHR,r=.2,m=1.);q.pic('dTach',.028,.028,frame((.024,.026,0),(0,1,0),(-1,0,0)),off=.0063,r=.1)
            else:   # red and yellow thread from the temple
                for j,cc in enumerate((0xd5182b,0xffc21a,0xd5182b)):th=np.linspace(0,2*np.pi,31)[:-1];q.tube(np.stack([.020+.0035*j+.0016*np.sin(th*3+j),np.cos(th)*.0252,np.sin(th)*.0306],1),.0019,5,closed=True,col=cc,k='fabric')
        def sleeve(q):
            t=np.concatenate([np.linspace(.040,.075,7),np.linspace(.085,.56,60)]);R=np.interp(t,[.04,.075,.08,.12,.22,.27,.34,.56],[.0345,.0350,.0405,.0425,.050,.053,.056,.070]);R=R+.0011*np.where(t<.076,np.sin(t*1200),0)+(t>.08)*(.0022*np.sin(t*95+np.sin(t*31)*2)*(.35+np.exp(-((t-.265)/.07)**2)*1.2)+.0012*np.sin(t*210))
            def c(u,th):
                x=t[np.clip((u*(len(t)-1)).round().astype(int),0,len(t)-1)];o=lin(JACK)*np.ones((len(u),1));st=(np.abs(((th-2.6)%(2*math.pi))-math.pi)<.26)&(x>.08);return np.where(st[:,None]|((x>.40)&(x<.43))[:,None],lin(0xcc8f26),o)
            y=-.012*np.sin(np.clip((t-.05)/.5,0,1)*math.pi)*0;q.tube(np.stack([t,y,0*t],1),R,20,col=c,r=.84,k='fabric',cap=False);q.tube(np.stack([A(.0402,.0398),A(0,0),A(0,0)],1),A(.0345,.0250),20,col=JACK,r=.9,k='fabric',cap=False)
        part(wrist,0,0);part(sleeve,0,0);m.X=np.concatenate(XS)
    L=[]
    for q in K.n:g=q['m'].get();g['X']=q['m'].X;g['W']=g['V'];g['WN']=g['N'];q['g']=g;L=[g];hp=g['X'][:,0]+g['X'][:,1]<.01;shade([g],rays=40,R=.05,floor=.18);g['ao'][~hp]=np.maximum(g['ao'][~hp],.8)
    print('arms',write(f'{OUT}/arms.glb',[{k:v for k,v in n.items() if k!='m'} for n in K.n],dict(wrist=h['wrist'].tolist())),'triangles')
import kits
kits.setup(globals())
for n in WANT or ['arms','auto','moto','scooter','bike','car','bus','truck']:
    (globals().get(n) or getattr(kits,n))()
