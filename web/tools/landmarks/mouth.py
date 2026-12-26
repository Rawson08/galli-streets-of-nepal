"""The mouth of the road that leaves the highway west of the Tinau bridge: it opens wide, runs round a small island with a banded pedestal and a tall mast in its middle, and goes down into the quarter.
Drawn here: kerbs, footways, walls, rails, island. The tarmac and the ground the wheels feel go to src/junction.json (put into the map squares by src/junction.js)."""
import json
from parts import *
CENTRE=(-638,-274)
A=np.array([-.150,.9887]);A/=np.linalg.norm(A);S=np.array([A[1],-A[0]]);O=np.array([-637.7,-280.4])   # along the side road (away from the highway) and across it (+ = east)
E=np.array([.9943,.1064]);E/=np.linalg.norm(E);N=np.array([-E[1],E[0]])                              # along the highway's edge, and away from it
SW,SE,END,FW=-3.25,3.75,15.55,2.0      # tarmac from SW to SE where the old road goes on, END metres down
PT=[(-1,16.17),(0,16.17),(2.5,16.02),(5.5,15.70),(9.5,15.46),(13.5,15.11),(15.55,14.90),(17,14.78)]
W=lambda s,t:O+S*s+A*t
def edge(k):   # height of the highway's edge, x -> y
    X=np.arange(-662,-613,2.);Y=[k.g(x,O[1]+(x-O[0])*E[1]/E[0]-.7) for x in X];return lambda x:float(np.interp(x,X,Y))
def fillet(s,way):
    """from the side road's edge line (across = s, at END) round to the highway's edge; way = -1 west, +1 east"""
    p=W(s,END);c=np.linalg.solve(np.stack([A,-E],1),O-(O+S*s));corner=O+S*s+A*c[0];d=np.linalg.norm(p-corner);q=corner+E*way*d
    ang=math.acos(np.clip(np.dot(A,E*way),-1,1));R=d*math.tan(ang/2);C=p+S*way*R;a0=math.atan2(*(p-C)[::-1]);a1=math.atan2(*(q-C)[::-1]);da=(a1-a0+math.pi)%(2*math.pi)-math.pi
    return C,R,a0,da,q
def build(k):
    yh=edge(k);n=22;m=14;rows=[];V=[];I=[]
    prof=lambda t:float(np.interp(t,[p[0] for p in PT],[p[1] for p in PT]))
    ts=np.linspace(-1,17,37);sm=np.array([np.mean([prof(np.clip(t+d,-1,17)) for d in(-1,-.5,0,.5,1)]) if t<14 else prof(t) for t in ts])
    def Y(p):
        p=np.asarray(p,float);t=float((p-O)@N);ta=float((p-O)@A);f=min(1,max(0,ta/END));t=t*(1-f)+ta*f;w=min(1,max(0,1-t/5));w=w*w*(3-2*w);return float(np.interp(t,ts,sm))+(yh(p[0])-sm[2])*w
    FL,FR=fillet(SW,-1),fillet(SE,1);print('radii',FL[1],FR[1]);arc=lambda F,q,r=0:F[0]+(F[1]-r)*np.array([math.cos(F[2]+F[3]*q),math.sin(F[2]+F[3]*q)])
    for i in range(n+1):   # rows from the end of the road up to the highway
        a,b=arc(FL,i/n),arc(FR,i/n);rows.append([a+(b-a)*j/m for j in range(m+1)])
    rows[0]=[p+A*.08 for p in rows[0]];rows.append([p-N*.15 for p in rows[-1]])   # a little lip under the old tarmac closes the joint
    for i,r in enumerate(rows):
        for p in r:V.append([p[0],Y(p-A*.08)-.006 if i==0 else Y(p) if i<=n else Y(p+N*.15)-.012,p[1]])
    for i in range(n+1):
        for j in range(m):a=i*(m+1)+j;b,c,d=a+1,a+m+2,a+m+1;I+=[a,b,c,a,c,d]
    V=np.array(V);T=V[np.array(I).reshape(-1,3)];ny=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1];s0=np.sign(ny[np.abs(ny).argmax()]);assert (np.sign(ny[np.abs(ny)>1e-6])==s0).all()
    if s0<0:I=[v for t in np.array(I).reshape(-1,3) for v in(t[0],t[2],t[1])]
    CON_=M(CO,0xb5aea1,.92);PV_=M(PV,0xb0a898,.9);YK,BK=M(PL,0xe0b21c,.7),M(PL,0x232427,.75);STO=M(BB,0x9a9184,.95);RAIL=M(PL,0x8d9296,.45,.7);LINE=M(PL,0xc9a032,.8)
    X=lambda p,y:(p[0],y,p[1])
    def face(p0,p1,y0,y1,z0,z1,m,out):   # upright strip p0-p1 from y to z, looking towards out
        v=[X(p0,y0),X(p1,y1),X(p1,z1),X(p0,z0)];f=np.cross(np.subtract(v[1],v[0]),np.subtract(v[2],v[0]));k.quad(*(v if f[0]*out[0]+f[2]*out[1]>0 else v[::-1]),m)
    def flat(P,m):
        f=np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]));P=P if f[1]>0 else P[::-1];(k.quad if len(P)==4 else k.tri)(*P,m)
    foot=[]
    for nm,F,way in(('west',FL,-1),('east',FR,1)):   # footways round both bends, .15 above the tarmac
        k.cur=(nm,0);q=[i/26 for i in range(27)];a=[arc(F,t) for t in q];b=[arc(F,t,FW) for t in q];ya=[Y(p)+.15 for p in a];yb=[Y(p)+.17 for p in a]
        ed=[p+(o-p)/np.linalg.norm(o-p)*.16 for p,o in zip(a,b)];foot.append(a+b[::-1])
        lo=[min([k.g(*(o+(o-p)/FW*d)) for d in(.0,.6,1.2)]+[y])-.5 for p,o,y in zip(a,b,yb)]
        for i in range(26):
            c=BK if i%2 else YK;j=i+1
            face(a[i],a[j],ya[i]-.4,ya[j]-.4,ya[i],ya[j],c,a[i]-b[i]);flat([X(a[i],ya[i]),X(a[j],ya[j]),X(ed[j],ya[j]),X(ed[i],ya[i])],c)
            flat([X(ed[i],ya[i]),X(ed[j],ya[j]),X(b[j],yb[j]),X(b[i],yb[i])],PV_)
            face(b[i],b[j],lo[i],lo[j],yb[i],yb[j],STO,b[i]-a[i])
        for i in range(26):   # the yellow line at the edge of the highway goes on round the bend
            u,v=q[i],q[i+1];P=[arc(F,u,-.30),arc(F,v,-.30),arc(F,v,-.42),arc(F,u,-.42)];flat([X(p,Y(p)+.016) for p in P],LINE)
        face(a[0],b[0],ya[0]-.9,lo[0],ya[0],yb[0],CON_,A);face(a[-1],b[-1],ya[-1]-.9,lo[-1],ya[-1],yb[-1],CON_,E*way)
        gap=lambda i:yb[i]-k.g(*(b[i]+(b[i]-a[i])/FW*1.6));run=[i for i in range(0,27,2) if gap(i)>.8]   # thin metal rail where the ground falls away behind
        for u,v in zip(run,run[1:]):
            if v-u>2:continue
            p,o=b[u]+(a[u]-b[u])*.06,b[v]+(a[v]-b[v])*.06
            for h in(.95,.52):k.tube([X(p,yb[u]+h),X(o,yb[v]+h)],.024,RAIL,5,False)
            d=(o-p)/np.linalg.norm(o-p);e=np.array([-d[1],d[0]])*.05;k.solid([tuple(p+e),tuple(o+e),tuple(o-e),tuple(p-e)],min(yb[u],yb[v])-.2,1.25)
        for i in run:p=b[i]+(a[i]-b[i])*.06;k.tube([X(p,yb[i]-.05),X(p,yb[i]+1.0)],.03,RAIL,6)
        print(nm,'drop behind',[round(gap(i),1) for i in range(0,27,2)])
    # island: an oval of grass with a kerb, long side along the highway, in the middle of the mouth
    k.cur=('island',0);c=O+N*4.4;c=c+E*float((W(.25,4.4)-c)@E);LA,LB=2.05,1.35
    print('island middle',c.round(2),'free beside it',[round(min(np.linalg.norm(arc(F,t)-(c+E*w*LA)) for t in np.linspace(0,1,400)),2) for F,w in((FL,-1),(FR,1))])
    rg=lambda f,n=28:[c+E*math.sin(q)*(LA+f)+N*math.cos(q)*(LB+f) for q in np.linspace(0,2*math.pi,n,endpoint=False)]
    o,i_=rg(0),rg(-.18);yi=lambda p:Y(p)+.18
    for j in range(28):
        u=(j+1)%28;m_=BK if j%2 else YK;p,q=o[j],o[u];face(p,q,Y(p)-.3,Y(q)-.3,yi(p),yi(q),m_,p-c)
        flat([X(p,yi(p)),X(q,yi(q)),X(i_[u],yi(q)),X(i_[j],yi(p))],m_);flat([X(c,yi(c)+.05),X(i_[j],yi(p)),X(i_[u],yi(q))],M(GS,0x8c9a56,.95))
    y=yi(c)+.03;yaw=math.atan2(-N[0],-N[1])   # the front looks to the highway
    with k.at(c[0],y,c[1],yaw):
        RED,BLU,WHI=M(PL,0xb23a30,.7),M(PL,0x2f5da8,.7),M(PL,0xe8e5dc,.7);MA=M(PL,0x878b8e,.5,.6)
        k.lathe([(.95,-.25),(.95,.62),(.90,.66),(.70,.66)],RED,24);k.lathe([(.70,.66),(.70,1.28)],BLU,24);k.lathe([(.70,1.28),(.70,1.68),(.64,1.72),(0,1.72)],WHI,24)
        k.tube([(0,1.7,0),(0,8,0),(0,15.6,0)],.15,MA,10);k.lathe([(.32,1.72),(.32,1.78),(.2,1.8)],MA,10)
        k.box(-.82,2.9,-.42,.82,4.25,.42,WHI,.03);k.box(-.86,2.84,-.46,.86,2.92,.46,MA);k.box(-.86,4.23,-.46,.86,4.31,.46,MA)
        for q in range(4):   # lamps on top
            with k.at(0,15.5,0,q*math.pi/2+math.pi/4):k.tube([(0,0,0),(0,.05,.75)],.04,MA,5);k.box(-.2,-.06,.6,.2,.08,1.05,MA);k.quad((-.17,-.065,1.0),(.17,-.065,1.0),(.17,-.065,.65),(-.17,-.065,.65),M(PL,0xfff1d6,.4,0,.99),two=True)
        k.solid([(math.sin(q)*.95,math.cos(q)*.95) for q in np.linspace(0,6.2832,10,endpoint=False)],y-.4,4.6)
        with k.level(1):   # yellow and black board for those who come along the highway
            for x in(-.62,.62):k.tube([(x,-.1,1.12),(x,1.2,1.12)],.03,MA,5)
            k.box(-.8,.55,1.10,.8,1.2,1.15,BK)
            for q in range(4):x=-.8+q*.4;k.tri((x,.55,1.156),(x+.2,.55,1.156),(x+.4,1.2,1.156),YK);k.tri((x,.55,1.156),(x+.4,1.2,1.156),(x+.2,1.2,1.156),YK)
    with k.level(2):
        for q in range(9):
            a_=q*2.4+.3;r=.80+.1*(q%3);p=c+E*math.sin(a_)*(LA*r-.25)+N*math.cos(a_)*(LB*r-.2)
            if abs((p-c)@N)<1.05 and abs((p-c)@E)<1.1:continue
            leaves(k,p[0],yi(p)+.16,p[1],.2+.05*(q%3),'leafA',4,(168,170,120))
    out=[*[arc(FL,t,FW) for t in np.linspace(0,1,14)],*[arc(FR,t,FW) for t in np.linspace(1,0,14)]];k.clear=[[round(float(v),1) for p in out for v in p]]   # no tree, no parked thing in the mouth
    # heights the wheels feel, one a metre, in 1/50 m
    import shapely.geometry as sg
    PA=sg.Polygon([arc(FL,t) for t in np.linspace(0,1,40)]+[arc(FR,t) for t in np.linspace(1,0,40)]);IS=sg.Polygon(o);FO=[sg.Polygon(f).buffer(0) for f in foot];x0,z0,x1,z1=-661,-286,-613,-261;G=[];Q=[]
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            p=np.array([x,z],float);s=sg.Point(x,z);G.append(round(50*(yi(p) if IS.contains(s) else Y(p) if PA.buffer(.05).contains(s) else Y(p)+.16 if any(f.contains(s) for f in FO) else 0)))
            s=sg.Point(x+.5,z+.5);Q.append(2 if IS.contains(s) or any(f.contains(s) for f in FO) else 1 if PA.contains(s) else 0)
    L=lambda a,n=2:[round(float(v),n) for v in np.asarray(a).ravel()]
    P=[]
    for F in(FL,FR):P.append([round(float(v),2) for t in np.linspace(0,1,20) for p in[arc(F,t,FW/2)] for v in(p[0],Y(p)+.16,p[1])])
    json.dump(dict(isl=[*L(c),LA,LB],row=m+1,paths=P,ed=[L(arc(F,1)) for F in(FL,FR)],o=L(O),n=L(N,5),e=L(E,5),a=L(A,5),end=END,out=L(out),v=L(V,3),i=[int(v) for v in I],x0=x0,z0=z0,w=x1-x0+1,g=G,q=''.join(map(str,Q))),open('src/junction.json','w'),separators=(',',':'))
    json.dump(dict(c=L(c),end=L(W(.25,END-2)),A=L(A,4),S=L(S,4),N=L(N,4),E=L(E,4)),open('build/j/geo.json','w'))
