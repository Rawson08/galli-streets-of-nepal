"""The long-distance bus. usage: python bus.py  (then node tools/ownveh/pack.mjs IndianBus)"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')).replace('\\','/')
WX=(3.096,-2.317);WR=.5
mat('mari',hexc('f08a0c'),.9);mat('mariy',hexc('f7c21a'),.9);mat('leaf',hexc('2f7a2c'),.8);mat('yak',hexc('17120f'),.95);mat('yakr',hexc('b01020'),.9);mat('gold',(.70,.45,.09),.3,.8);mat('cream',hexc('e8dcbc'),.7);mat('seatr',hexc('7a1f2a'),.9);mat('seatb',hexc('24406e'),.9);mat('wood',hexc('7a5a38'),.85);mat('sack',hexc('c9b68e'),.95);mat('hub',hexc('d8a514'),.45);mat('hub2',hexc('b81a1e'),.45);mat('stripe',hexc('e8b414'),.5);mat('deck',hexc('8d9299'),.55,.5);mat('jerry',hexc('d4a017'),.5)
T=2048.
def cell(x,y,w,h):return lambda a,b:np.stack([(x+3+np.clip(a,0,1)*(w-6))/T,(y+3+np.clip(b,0,1)*(h-6))/T],-1)
BAND=[cell(1024*(i%2),140+208*(i//2),1024,200) for i in range(4)];OVERS=[cell(1024*i,556,1024,120) for i in(0,1)]   # traffic_draw.js keeps a picture for each of these cells: a triangle never lies in two
FACE,TAIL,BOARD,FLAP,FLOW,SIGN,CHECK,TARP=cell(0,690,1024,312),cell(1024,690,1024,322),cell(0,1024,1024,136),cell(1040,1024,300,240),cell(1360,1024,256,256),cell(1630,1024,400,240),cell(0,1290,512,512),cell(520,1290,512,512)
MIDF,TOPF=5.0,2.62
def skin():
    # half outline seen from above, and how the wall leans in towards the top
    plan=[(5.47,0),(5.47,.45),(5.455,.85),(5.39,1.13),(5.2,1.238),(4.7,1.25),(3.6,1.25),(2.2,1.25),(.6,1.25),(-1.2,1.25),(-3,1.25),(-4.6,1.25),(-5.18,1.238),(-5.39,1.12),(-5.455,.85),(-5.47,.45),(-5.47,0)]
    rows=[(.40,.05),(.44,.012),(.70,0),(1.05,0),(1.40,0),(1.62,0),(1.95,.008),(2.25,.02),(2.42,.035),(2.54,.06),(2.62,.13),(2.655,.26),(2.665,.36)];net=[]
    for i,(x,z) in enumerate(plan):
        a=A(plan[max(0,i-1)]);b=A(plan[min(len(plan)-1,i+1)]);t=unit(b-a);n=A([-t[1],t[0]])if i not in(0,len(plan)-1) else A([1 if i==0 else -1,0]);n=n if np.dot(n,A([x,z]))>0 else -n;f=max(0,n[0])
        net.append([(x-n[0]*d-f*.085*max(0,y-1.45),y,max(0,z-n[1]*d) if z else 0) for y,d in rows])
    return Ring(net)
S=skin()
def side(q,s):   # places on the right (s=1) or left wall, given ahead and up
    r=S.inv(q,'z');return r*A([s,1.])
def fr(q):       # places on the front, given to the right and up
    q=A(q,float);r=S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x');r[:,0]*=np.where(q[:,0]<0,-1,1);return r
def rr(q):
    q=A(q,float);S.front=-1;r=S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x',.121);S.front=1;return r*1.
def rear(q):     # the back wall: the map is cut there, so its places run past the seam
    q=A(q,float);r=rr(q);r[:,0]=np.where(q[:,0]<0,2*S.W-r[:,0],r[:,0]);return r
def rect(a,b,c,d,r=0,st=None,seg=3):
    q=[(a,b),(c,b),(c,d),(a,d)];q=rpoly(q,r,seg) if r else A(q,float);return dens(q,st) if st else q
WIN=[];x=4.02
for i in range(9):WIN.append((x-.93,x));x-=.99
def build(Q,see=True):
    """see = with everything one meets inside"""
    g=Geo(Q);near=Q==0;W=S.W;regs=[];lines=[]
    arc=g.pick(20,12)
    for s in(1,-1):
        for wx in WX:
            c=circle((wx,WR+.02),.60,arc,-.06*math.pi,1.06*math.pi);c=np.concatenate([c,[(wx-.60,.36),(wx+.60,.36)]]) if False else c;c=[p for p in c];c=[(wx+.595,.405)]+[p for p in c if p[1]>.45]+[(wx-.595,.405)]
            regs.append(reg(side(c,s),None,0,'under',lip=.10))
        # bands
        X4=np.linspace(-5.12,5.05,5)
        for k in range(4):
            a,b=X4[k],X4[k+1]
            def uv(P,s=s,k=k,a=a,b=b):t=(P[...,0]-a)/(b-a);return (BAND[k](t,(1.47-P[...,1])/.36) if s>0 else BAND[3-k](1-t,(1.47-P[...,1])/.36))
            regs.append(reg(side(dens(rect(a,1.11,b,1.47),1.3 if near else 3),s),'tex',uv=uv))
            def uo(P,s=s,k=k,a=a,b=b):t=(P[...,0]-a)/(b-a);return (OVERS[k%2](t,(2.50-P[...,1])/.17) if s>0 else OVERS[1-k%2](1-t,(2.50-P[...,1])/.17))
            regs.append(reg(side(dens(rect(a,2.33,b,2.50),1.3 if near else 3),s),'tex',uv=uo))
        # windows: rubber, then the glass a little deeper; on phones they stand open
        wins=[(4.12,5.10)] if s>0 else [(5.0,5.17)];wins+=[w for w in WIN if s>0 or w[1]<3.95]
        for a,b in wins:
            if b>5.1 and s<0 and not near:continue
            regs.append(reg(side(rect(a-.028,1.515,b+.028,2.295,.07,seg=g.pick(3,1)),s),'dullsteel' if near else 'black'))
            q=side(rect(a,1.545,b,2.265,.05,seg=g.pick(3,1)),s);regs.append(reg(q,'glass' if near else None,.02,'black',lip=.05))
        # luggage doors
        if near:
            for a,b in((2.30,1.28),(1.22,.2),(.14,-.88),(-.94,-1.62),(-3.02,-4.0),(-4.06,-4.95)):lines.append(groove(S,side(rect(b,.50,a,1.05,.03),s),.007,.008,closed=True))
        else:
            for a in(1.25,.17,-.91,-4.03):lines.append(groove(S,side([(a,.50),(a,1.05)],s),.014,0))
    # the passenger door, front left: two leaves with glass above and below
    D=(3.78,4.72);regs.append(reg(side(rect(D[0]-.03,.43,D[1]+.03,2.32,.05),-1),'black'));regs.append(reg(side(rect(D[0],.45,D[1],2.29,.03),-1),'paint',.03,'black'))
    for k in(0,1):
        a=D[0]+.05+k*.46;b=a+.38
        for y0,y1 in((1.40,2.22),(.95,1.33)):regs.append(reg(side(rect(a,y0,b,y1,.05,seg=g.pick(3,1)),-1),'glass',.045,'black',**{'from':.03}))
    if near:lines.append(groove(S,side([((D[0]+D[1])/2,.46),((D[0]+D[1])/2,2.28)],-1),.012,.03))
    # front: painted face, windscreen in two panes, grille and lamps
    uf=lambda P:FACE(.5-P[...,2]/2.3,(1.45-P[...,1])/.70);z=1.13
    regs.append(reg(fr(dens(rect(-z,.75,z,1.45,.05),.4 if near else .8)),'tex',uv=uf))
    regs.append(reg(fr(dens(rect(-1.13,1.50,1.13,2.45,.10),.3 if near else .7)),'rubber'))
    for s in(1,-1):
        a,b=(.022,1.095) if s>0 else (-1.095,-.022);regs.append(reg(fr(dens(rect(a,1.535,b,2.415,.08),.3 if near else .6)),'glass',.012,'rubber'))
    regs.append(reg(fr(rect(-.46,.80,.46,1.03,.05)),'under',.05,'chrome'))
    # back: window, landscape
    ub=lambda P:TAIL(.5+P[...,2]/2.2,(1.47-P[...,1])/.69);regs.append(reg(rear(dens(rect(-1.1,.78,1.1,1.47,.03),.4 if near else .8)),'tex',uv=ub))
    regs.append(reg(rear(dens(rect(-.80,1.56,.80,2.22,.10),.4)),'rubber'));regs.append(reg(rear(dens(rect(-.765,1.595,.765,2.185,.08),.4)),'glass',.012,'rubber'))
    xs=[0];X=S.W
    cor=np.interp(np.linspace(0,1,g.pick(9,5)),[0,1],[S.inv([(1.0,1.2)],'x')[0,0],S.inv([(4.95,1.2)],'z')[0,0]]);cr=np.linspace(S.inv([(-4.95,1.2)],'z')[0,0],rr([(1.0,1.2)])[0,0],g.pick(9,5));mid=np.linspace(cor[-1],cr[0],g.pick(30,4))   # close enough together for a dent to show
    f=[0,*cor,*mid[1:-1],*cr,X];xs=sorted(set([-v for v in f]+f+[2*X-v for v in cr]))
    # the seam of the map runs down the left rear quarter, away from everything drawn
    seam=S.inv([(-5.19,1.2)],'z')[0,0];lo=-seam;hi=2*X-seam;xs=[v for v in xs if lo+.02<v<hi-.02]+[lo,hi]
    ys=np.interp([.40,.45,.62,.80,.98,1.16,1.34,1.52,1.8,2.1,2.40,2.50,2.57,2.62,2.65,2.668] if near else [.40,.45,1.4,2.5,2.6,2.668],S.p(np.full(400,X*.5),np.linspace(0,S.H,400))[:,1],np.linspace(0,S.H,400));ys[-1]=S.H
    # left things were drawn at negative places; those behind the seam move over
    patch(g,S,xs,ys,'paint',regs,lines)
    n=g.pick(24,10);t=np.linspace(0,1,n);xc,xb=S.inv([(5.2,1.2)],'z')[0,0],S.inv([(-5.2,1.2)],'z')[0,0];e=lambda a,b:S.p(np.linspace(a,b,n),np.full(n,S.H));F,B=e(0,xc),e(X,xb);sd=e(xc,xb);m=np.stack([np.linspace(F[0,0],B[0,0],n),F[0,1]+(B[0,1]-F[0,1])*t+.05*np.sin(t*math.pi),0*t],1);m[0]=F[0];m[-1]=B[0]
    C=Coons(F,B,m,sd);i0=g.mark();patch(g,C,np.linspace(0,C.W,g.pick(12,5)),np.linspace(0,C.H,g.pick(5,3)),'paint');g.mirror(i0)
    # ---- under it
    g.box((0,.55,0),(10.5,.03,.80),'under',skip='xXzZ')
    for a,b in((5.25,WX[0]+.61),(WX[0]-.61,WX[1]+.61),(WX[1]-.61,-5.25)):
        for s in(1,-1):g.box(((a+b)/2,.55,s*.8),(a-b,.03,.80),'under',skip='zZ')
    for wx in WX:
        for s in(1,-1):
            i0=g.mark();r=.60;a=np.linspace(-.05*math.pi,1.05*math.pi,g.pick(12,6));P=np.stack([np.stack([wx+r*np.cos(a),WR+.02+r*np.sin(a),np.full(len(a),z)],1) for z in(1.16,.62 if wx>0 else .42)]);N=np.stack([np.stack([-np.cos(a),-np.sin(a),0*a],1)]*2);g.quads(P,N,'under');zz=.62 if wx>0 else .42;q=circle((0,0),r,g.pick(12,6),-.05*math.pi,1.05*math.pi);g.flat(q,[],(wx,WR+.02,zz),(1,0,0),(0,1,0),'under')
            if s<0:g.move(i0,np.diag([1,1,-1.]))
    if near:
        for s in(1,-1):g.box((0,.5,s*.42),(10,.16,.07),'under')
        for wx in WX:g.tube([(wx,.5,-.75),(wx,.5,.75)],.06,'under',6)
        g.lathe([(0,-.16),(.12,-.12),(.17,0),(.12,.12),(0,.16)],(WX[1],.5,0),(0,0,1),'under',10);g.tube([(4,.42,.3),(-4.6,.40,.32),(-5.45,.38,.34)],.04,'dullsteel',6)
        g.box((.7,.42,.95),(1.0,.36,.42),'dullsteel',.08,seg=2);g.tube([(1.0,.42,.75),(1.0,.42,1.17)],.182,'under',4) if False else None
        # mud flaps with a lotus
        for wx,w in((WX[0],.42),(WX[1],.60)):
            for s in(1,-1):
                zc=s*(1.25-w/2-.03);u=np.linspace(0,1,2);P=A([[[wx-.68,.62-.44*b,zc+(a-.5)*w*-1] for b in(0,1)] for a in(0,1)]);g.quads(P,np.broadcast_to(A([-1.,0,0]),P.shape),'tex',np.stack([np.stack([FLAP(a,b) for b in(0.,1.)]) for a in(0.,1.)]))
    # ---- bumpers, painted in stripes
    for s,x in((1,5.52),(-1,-5.52)):
        g.box((x,.585,0),(.10,.19,2.30),'dullsteel',.02 if near else 0);k=9
        for i in range(k):
            zz=-1.1+i*2.2/(k-1)
            if abs(zz)<.34:continue
            g.box((x+s*.0505,.585,zz),(.006,.15,.13),'stripe',skip='x' if s>0 else 'X')
        if near:
            for q in(1,-1):g.tube([(x-s*.16,.58,q*.6),(x,.58,q*.6)],.04,'under',5,caps=False)
    # ---- front lamps and grille
    fx=lambda y,z:S.p(*[fr([(z,y)])[:,k] for k in(0,1)])[0,0]
    for s in(1,-1):
        for zz,r in((.80,.105),(.585,.07)):
            c=(fx(.90,zz)-.012,.905,s*zz);g.lathe([(r+.022,-.02),(r+.022,.03),(r+.008,.045),(r,.035)],c,(1,0,0),'chrome',g.pick(20,9));g.lathe([(r,.030),(r*.93,.034),(r*.90,.046),(r*.45,.058),(r*.40,.056),(r*.16,.060),(0,.061)],c,(1,0,0),['gap','lamp','lamp','lampd','lamp','bulb'],g.pick(20,9),hard=25)
        g.box((fx(.9,1.0)+.012,.905,s*1.0),(.04,.13,.07),'amber',.015 if near else 0)
    for y in np.linspace(.835,.995,g.pick(5,3)):g.tube([(fx(.9,.1)-.018,y,-.44),(fx(.9,.1)-.018,y,.44)],.011,'chrome',g.pick(5,3),caps=False)
    # ---- the board over the windscreen, with lamps and trumpets
    x0=5.34;P=A([[[x0+.045,2.475+.27*b,-1.05+2.1*a] for b in(1,0)] for a in(1,0)]);N=np.broadcast_to(A([1.,0,0]),P.shape);g.quads(P,N,'tex',np.stack([np.stack([BOARD(a,b) for b in(0.,1.)]) for a in(0.,1.)]));g.box((x0-.10,2.61,0),(.26,.285,2.14),'paint',.02 if near else 0,skip='');
    for i in range(5):g.lathe([(.035,0),(.033,.02),(0,.035)],(x0-.08,2.755,-.9+i*.45),(0,1,0),['amber','red','lampd','red','amber'][i],g.pick(10,5))
    if near:
        for zz in(-.45,.35):g.lathe([(.012,-.26),(.016,-.05),(.03,.02),(.062,.07),(.05,.065),(.015,0)],(4.95,2.80,zz),(1,0,0),'chrome',12,hard=70);g.box((4.8,2.74,zz),(.06,.12,.04),'dullsteel')
    # ---- back: lamps, ladder
    for s in(1,-1):
        for i,m in enumerate(('red','amber','clear' if near else 'white')):
            g.lathe([(.062,-.03),(.062,.025),(.05,.03)],(-5.455,.98-i*.0,s*1.0) if False else (-5.40-.055,1.62+i*.145,s*.98),(-1,0,0),'chrome',g.pick(14,7));g.lathe([(.05,.03),(.03,.042),(0,.046)],(-5.455,1.62+i*.145,s*.98),(-1,0,0),m,g.pick(14,7),hard=70)
        g.box((-5.475,.70,s*.95),(.03,.09,.22),'red',.01 if near else 0)
    for zz in(.42,.80):g.tube([(-5.50,.74,zz),(-5.60,.80,zz),(-5.60,2.62,zz),(-5.52,2.86,zz),(-5.05,2.93,zz)],.017,'dullsteel',g.pick(6,3))
    for i in range(g.pick(8,8)):g.tube([(-5.60,.92+i*.25,.42),(-5.60,.92+i*.25,.80)],.013,'dullsteel',g.pick(5,3),caps=False)
    # ---- roof rack: a grid people sit on, a rail round it, and the load at the back
    a,b,w=4.0,-5.05,1.08
    for y,r in((2.76,.016),(2.93,.02)):g.tube(dens(rpoly([(a,-w),(a,w),(b,w),(b,-w)],.12,g.pick(3,1)),9) if False else [(x,y,z) for x,z in rpoly([(a,-w),(a,w),(b,w),(b,-w)],.12,g.pick(3,1))],r,'deck',g.pick(6,3),closed=True)
    for x in np.linspace(a-.1,b+.1,g.pick(10,5)):
        for s in(1,-1):g.tube([(x,2.60,s*w*.985),(x,2.94,s*w)],.014,'deck',g.pick(5,3),caps=False)
    for zz in np.linspace(-.9,.9,g.pick(9,5)):g.box(((a+b)/2,2.765,zz),(a-b,.016,.055),'deck',skip='xX' if near else 'xXy')
    # load: tarpaulin over boxes, sacks, a bedding roll, cans
    n=g.pick(15,7);k=g.pick(11,5);u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,k),indexing='ij');rs=np.random.RandomState(3);h=.33*np.clip(1-np.abs(u)**5,0,1)*np.clip(1-np.abs(v)**5,0,1)*(1+.13*np.sin(u*5+1)+.10*np.cos(v*6+u*3));P=np.stack([-3.6+u*.98+.02*np.sin(v*9),2.78+h,v*.74+.02*np.sin(u*11)],-1);N=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N*=np.where(N[...,1:2]<0,-1,1);g.quads(P,N,'tex',TARP((u+1)/2,(v+1)/2))
    if near:
        for x in(-4.1,-3.6,-3.1):q=[(x,2.80,-.76)]+[(x+.02*math.sin(t*4),2.80+.335*(1-abs(t)**5)*(1+.13*math.sin((x+3.6)/.98*5+1)+.10*math.cos(t*6+(x+3.6)/.98*3)),t*.75) for t in np.linspace(-.97,.97,13)]+[(x,2.80,.76)];g.tube(q,.008,'sack',4)
    for x,zz,r in((-2.25,.45,.17),(-2.2,-.42,.19)):g.lathe([(0,-.42),(.6*r,-.40),(r*.95,-.3),(r,0),(r*.96,.28),(.55*r,.38),(.35*r,.45),(0,.46)],(x,2.78+r*.8,zz),(.15,0,1),'sack',g.pick(12,6),hard=80)
    r=.15;i0=g.mark();g.lathe([(0,-.45),(r,-.45),(r*1.03,0),(r,.45),(0,.45)],(-1.75,2.78+r,0),(0,0,1),'seatr',g.pick(14,7))
    if near:
        for zz in(-.25,.25):g.lathe([(r*1.06,-.012),(r*1.06,.012)],(-1.75,2.78+r,zz),(0,0,1),'sack',14)
        for zz in(-.7,-.52):g.box((-1.35,2.94,zz),(.17,.32,.16),'jerry',.03);g.lathe([(.025,0),(.025,.03),(0,.03)],(-1.35,3.10,zz),(0,1,0),'red',8)
    # ---- mirrors on long arms, wipers, handles
    for s in(1,-1):
        g.tube([(5.30,2.30,s*1.18),(5.55,2.36,s*1.34),(5.62,2.28,s*1.40),(5.62,1.80,s*1.40)],.013,'black',g.pick(6,3));g.box((5.60,1.98,s*1.40),(.05,.44,.20),'black',.02 if near else 0);g.box((5.572,1.98,s*1.40),(.004,.39,.16),'chrome',skip='X')
        if near:
            y0,z0=1.50,s*.62;q=[(fx(1.52+.0,.3)+.035,1.49,s*.30),(5.455,1.72,s*.44),(5.415,2.02,s*.62)];g.tube(q,.008,'black',5);d=A([5.44,1.78,s*.36]);g.tube([(5.462,1.60,s*.52),(5.402,2.18,s*.60)],.009,'rubber',4)
            for x in(1.8,.72,-.38,-3.5,-4.5):g.box((x,.99,s*1.258),(.12,.025,.018),'dullsteel',.005)
    if near:g.tube([(3.74,1.05,-1.27),(3.74,1.10,-1.31),(3.74,1.75,-1.31),(3.74,1.80,-1.27)],.012,'chrome',6)
    # bars over the open windows
    if near:
        for s in(1,-1):
            for y in(1.72,1.90):g.tube([(3.98 if s>0 else 3.0,y,s*1.262),(-4.86,y,s*1.262)],.008,'steel',4)
            for a_,b_ in WIN:
                if s>0 or b_<3.95:g.box(((a_+b_)/2,1.905,s*1.232),(.028,.70,.012),'dullsteel')
    # ---- ornaments: marigold strings, tassels, streamers
    def string(p,q,sag,k,r):
        t=np.linspace(0,1,k*2+1);P=lerp(p,q,t[:,None]);P[:,1]-=sag*4*t*(1-t);rr_=np.where(np.arange(len(t))%2,r,r*.62);g.tube(P,rr_,'mari',g.pick(6,3));
        if near:
            for i in range(5,len(t)-1,10):g.tube(P[i-1:i+2],[r*.7,r*1.12,r*.7],'mariy',6)
    for p,q,s_ in(((5.44,2.47,-1.06),(5.44,2.47,0),.17),((5.44,2.47,0),(5.44,2.47,1.06),.17),((5.56,1.42,-1.02),(5.56,1.42,1.02),.0)):
        if s_:string(p,q,s_,g.pick(26,7),.030)
    for zz in(-1.06,0,1.06):string((5.445,2.47,zz),(5.44,2.20 if zz==0 else 2.05,zz),0,g.pick(8,3),.030)
    def tassel(p,l,r,top='yakr',low='yak'):g.lathe([(.004,.02),(r*.55,0),(r*.6,-l*.2)],p,(0,1,0),top,g.pick(8,4));g.lathe([(r*.5,-l*.2),(r*.95,-l*.5),(r*1.25,-l),(0,-l*.9)],p,(0,1,0),low,g.pick(8,4),hard=70)
    for s in(1,-1):
        tassel((5.62,1.75,s*1.40),.42,.055);tassel((5.55,.50,s*1.10),.13,.034)
        if near:
            for i,m in enumerate(('yakr','mariy','leaf')):tassel((-5.56,.50,s*(1.05-i*.12)),.2,.035,'gold',m)
    # ---- inside
    if see:
        L=Moved(S,.05);il=[reg(side(rect(a,1.545,b,2.265),s),None) for s in(1,-1) for a,b in([(4.12,5.10)] if s>0 else [])+[w for w in WIN if s>0 or w[1]<3.95]]+[reg(side(rect(D[0],.45,D[1],2.29),-1),None)]
        for wx in WX:
            pass
        e0=S.inv([(5.05,1.2)],'z')[0,0];e1=S.inv([(-5.1,1.2)],'z')[0,0];yy=[np.interp(v,S.p(np.full(400,X*.5),np.linspace(0,S.H,400))[:,1],np.linspace(0,S.H,400)) for v in(1.13,2.45,2.57)]
        for s in(1,-1):
            i0=len(g.L);q=[r for r in il if (r['poly'][:,0].mean()>0)==(s>0)];patch(g,L,sorted([s*e0,s*e1]+([s*(e0+e1)/2] if near else [])),yy,'cream',q)
            for i in range(i0,len(g.L)):p,m,Pp,Nn,u=g.L[i];g.L[i]=(p,m,Pp[:,::-1],-Nn[:,::-1],u) if m=='cream' else g.L[i]
        g.box((-.1,2.575,0),(10.2,.01,2.24),'cream',skip='xXzZY');g.box((-.2,.80,0),(10.1,.02,2.36),'carpet',skip='xXzZy')
        def seat(x,zc,w,m,y=1.12):
            b=.045 if near else 0;g.box((x,y,zc),(.44,.13,w),m,b,skip='' if near else 'yx');R=rot((0,0,1),.16);g.box((x-.25,y+.36,zc),(.09,.66,w),m,b,R=R,skip='' if near else 'y')
            if near:g.box((x-.305,y+.60,zc),(.115,.20,w*.96),'white',.03,R=R);[g.box((x-.02,.93,zc+q*w*.4),(.36,.26,.03),'dullsteel') for q in(1,-1)]
        for i in range(8):
            for s in(1,-1):
                if i==0 and s<0:continue
                seat(3.32-i*.95-.02,s*.64,.86,'seatr' if i%2 else 'seatb')
        seat(-4.55,0,2.2,'seatb');seat(4.36,.58,.5,'black',1.13)
        g.box((4.75,1.02,-.12),(1.1,.46,.52),'dash',.08 if near else 0);g.box((5.22,1.32,0),(.22,.30,2.1),'dash2',.05 if near else 0);g.box((5.33,1.0,0),(.04,.75,2.2),'dash',skip='XyYzZ');g.box((5.10,1.47,.58),(.10,.16,.42),'dash',.03 if near else 0)
        if near:
            for q in(-.1,.02,.13):g.lathe([(.05,0),(.045,.01),(0,.01)],(5.05,1.48,.58+q),(-1,.25,0),'white',12)
            g.tube([(5.0,.85,.58),(4.90,1.40,.58)],.03,'black',8)
        # the helm lies almost flat, as in every bus
        i0=g.mark();c=A([4.88,1.43,.58]);R=.225;ax=unit([-.10,.995,0]);uu=unit(np.cross(ax,[0,0,1]));t=np.linspace(0,2*math.pi,g.pick(33,13))[:-1];g.tube(c+R*(np.cos(t)[:,None]*uu+np.sin(t)[:,None]*A([0,0,1.])),.015,'gloss',g.pick(8,4),closed=True)
        for k in(.5,2.6,4.7):g.tube([c-ax*.03,c-ax*.02+R*.5*(math.cos(k)*uu+math.sin(k)*A([0,0,1.])),c+R*(math.cos(k)*uu+math.sin(k)*A([0,0,1.]))],.012,'dullsteel',g.pick(5,3),caps=False)
        g.lathe([(.05,-.05),(.05,-.01),(.03,.005),(0,.006)],c,ax,'red',g.pick(14,6));g.tag(i0,'helm')
        if near:   # fringe with gold over the windscreen, a picture-less shrine of flowers
            for i in range(26):zz=-1.0+i*.08;g.add([[(5.33,2.42,zz),(5.33,2.42,zz+.08),(5.33,2.33,zz+.04)]],[[(-1,0,0)]*3],['yakr','gold'][i%2])
            string((5.30,1.52,-.30),(5.30,1.52,.10),-.02,8,.02)
    # ---- the wheel arches are open at the bottom: the cut leaves a strip of wall and of its edge there, across the mouth
    for i,(p,m,P,N,uv) in enumerate(g.L):
        if m not in('paint','under') or p!='body':continue
        k=np.zeros(len(P),bool)
        for wx in WX:k|=(P[...,1].max(1)<.476)&(P[...,1].min(1)>.39)&(np.abs(P[...,2]).min(1)>1.0)&(np.abs(P[...,0]-wx).max(1)<.601)&(np.ptp(P[...,0],axis=1)>.15)
        if k.any():print('arch strip',m,k.sum());g.L[i]=(p,m,P[~k],N[~k],None if uv is None else uv[~k])
    # ---- wheels: painted hubs with nuts, 3 cm inside the wall
    for nm,(x,y,zz) in WHEELS.items():
        s=1 if zz>0 else -1;i0=g.mark();dual=x<0
        def tyre(z0,w):r,n=wheel(g,WR,w,{'rim':.30});[None for _ in()];g.move(j0,t=(0,0,z0));return r,n
        j0=g.mark();r,n=tyre(.13 if dual else 0,.145 if dual else .16);zo=.13 if dual else 0
        if dual:j0=g.mark();tyre(-.19,.145)
        d=-.10 if dual else 0
        g.lathe([(.30,zo+.115),(.285,zo+.12),(.27,zo+.02+d*.4),(.20,zo+.0+d*.5),(.17,zo+.05+d*.4)] ,(0,0,0),(0,0,1),['steel','hub2','hub','hub'],g.pick(24,10),hard=50) 
        g.lathe([(.17,zo+.05+d*.4),(.12,zo+.07),(.105,zo+.13),(.05,zo+.155),(0,zo+.158)],(0,0,0),(0,0,1),['hub','hub2','hub2','chrome'],g.pick(18,8),hard=50)
        if near:
            for k in range(8):an=k*math.pi/4;g.lathe([(.016,0),(.016,.035),(0,.036)],(.145*math.cos(an),.145*math.sin(an),zo+.055+d*.3),(0,0,1),'chrome',6)
            for k in range(8):   # openings in the disc
                an=(k+.5)*math.pi/4;g.lathe([(.024,0),(0,.0005)],(.235*math.cos(an),.235*math.sin(an),zo+.018+d*.45),(0,0,1),'gap',8)
        if s<0:g.move(i0,rot((0,1,0),math.pi))
        g.move(i0,t=(x,y,zz));g.tag(i0,nm)
    return g
WHEELS={'wf0':(WX[0],WR,1.058),'wf1':(WX[0],WR,-1.058),'wr2':(WX[1],WR,.93),'wr3':(WX[1],WR,-.93)}
if __name__=='__main__':
    write(ROOT+'/build/own/IndianBus.own',{'near':build(0),'mid':build(1)},{'name':'IndianBus','flip':True,'paint':(.035,.13,.40),'wheels':{k:[v[0],v[1],v[2]] for k,v in WHEELS.items()},'helm':{'c':[4.88,1.43,.58],'axis':[-.10,.995,0]},'tex':ROOT+'/build/own/bus.png'})
