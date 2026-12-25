from parts import *
CENTRE=(-438,-188);BRK=M(BB,0x6f5349,.92);BRK2=M(BB,0x5e463d,.95);REDB=M(BB,0x98483a,.88);RED=M(PL,0x9c3527,.78);LIME=M(CO,0xb9b2a4,.95);WH=M(PL,0xe8e5dc,.75);OLV=M(PL,0x6d7436,.75);STONE=M(PV,0xb0a79a,.9);GRASS=M(GS,0x9aa36c,.95)
C=(-423.,-190.);RAD=16.2;TOP=13.3
def arcp(a0,a1,n,r=RAD,c=C):return [(c[0]+math.sin(a)*r,c[1]+math.cos(a)*r) for a in np.linspace(a0,a1,n)]
# outline of the raised ground: straight west wall, round bastion, open back in the north west (heading of the outside: 0 = south, pi/2 = east)
OUT_=[(-458,-183.6),(-436.3,-181.0)]+arcp(math.radians(-50),math.radians(172),25)+[(-432.6,-205.2),(-433.4,-193.4),(-441,-191.2),(-458,-189.4)]
def outline():return OUT_
def rampart(k):
    P=OUT_;n=len(P);ctr=np.array([-428,-190.]);k.cur=('wall',0)
    nor=[]
    for i in range(n):
        a,b=np.array(P[i]),np.array(P[(i+1)%n]);t=(b-a)/np.linalg.norm(b-a);nor.append(np.array([-t[1],t[0]]))   # outside is on the left of the walk?
    ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));nor=[q if ar<0 else -q for q in nor]
    def mit(i):   # corner offset direction
        a,b=nor[(i-1)%n],nor[i%n];m=a+b;m/=max(.35,(m@m)/2);return m
    off=lambda i,d:np.array(P[i%n])+mit(i%n)*d
    for i in range(n):
        q=lambda j,d,y:(off(j,d)[0],y,off(j,d)[1])
        g=lambda j:k.g(*off(j,.6));lo0,lo1=g(i)-.5,g(i+1)-.5;fr=i<26;   # front part: bastion and west wall, back part is lower and plain
        nn=nor[i];s0=np.array([mit(i)[0],.16,mit(i)[1]]);s1=np.array([mit(i+1)[0],.16,mit(i+1)[1]]);
        if not(0<i<26):s0=s1=np.array([nn[0],.16,nn[1]])
        # outside goes from the later point to the earlier one so that it faces out
        F=lambda y0a,y0b,d0,y1,d1,m:k.quad(q(i,d0,y0a),q(i+1,d0,y0b),q(i+1,d1,y1),q(i,d1,y1),m,n=np.array([s0,s1,s1,s0])/np.linalg.norm(s0))
        L=np.linalg.norm(np.array(P[i])-np.array(P[(i+1)%n]))
        if L>8:   # long pieces in shorter lengths so that the shade follows the ground
            pass
        F(lo0,lo1,.62,TOP-.1,.12,BRK);
        k.quad(q(i,.12,TOP-.1),q(i+1,.12,TOP-.1),q(i+1,.22,TOP-.02),q(i,.22,TOP-.02),BRK2);k.quad(q(i,.22,TOP-.02),q(i+1,.22,TOP-.02),q(i+1,.22,TOP+.1),q(i,.22,TOP+.1),BRK2);k.quad(q(i,.22,TOP+.1),q(i+1,.22,TOP+.1),q(i+1,.05,TOP+.1),q(i,.05,TOP+.1),BRK2)
        # broad parapet of brick with a worn lime top and firing notches
        if fr or i==n-1:
            a,b=off(i,0),off(i+1,0);m=max(1,round(L/3.2)) if L>5 else 1
            if i==0:gaps=[(.80,.94)]   # the steps come up here
            else:gaps=[]
            for j in range(m):
                t0,t1=j/m,(j+1)/m
                if any(t0<g1 and t1>g0 for g0,g1 in gaps):
                    for g0,g1 in gaps:
                        if t0<g0:parap(k,a,b,t0,g0,nn)
                        if t1>g1:parap(k,a,b,g1,t1,nn)
                    continue
                parap(k,a,b,t0,t1,nn,notch=(i%2==0 or L>5))
    k.cur=('ground',0)
    for t in ears([tuple(p) for p in (P if ar<0 else P[::-1])]):k.tri(*[(q[0],TOP,q[1]) for q in t],GRASS)
    # path of flat stones behind the parapet
    for i in range(26):
        a,b=off(i,-1.0),off(i+1,-1.0);c,d=off(i,-2.6),off(i+1,-2.6);k.quad((a[0],TOP+.03,a[1]),(b[0],TOP+.03,b[1]),(d[0],TOP+.03,d[1]),(c[0],TOP+.03,c[1]),STONE) if ar<0 else k.quad((b[0],TOP+.03,b[1]),(a[0],TOP+.03,a[1]),(c[0],TOP+.03,c[1]),(d[0],TOP+.03,d[1]),STONE)
    k.solid([tuple(p) for p in [off(i,.3 if i>1 else .02) for i in range(n)]],9.0,TOP-9.0)
    # low white kerb wall and the dry moat around the bastion
    k.cur=('moat',1);R=arcp(math.radians(-38),math.radians(168),40,21.5)
    for a,b in zip(R,R[1:]):
        t=np.array(b)-a;l=np.linalg.norm(t)
        with k.at(a[0],0,a[1],math.atan2(-t[1],t[0])):
            y0,y1=k.g(*a),k.g(*b);y=min(y0,y1);h=max(y0,y1)+.42;k.box(0,y-.3,-.15,l+.02,h,.15,mul(WH,k.R(.86,1)),.03,f='fkrlt');k.solid([(0,-.15),(l,-.15),(l,.15),(0,.15)],y-.3,h-y+.3)
    for i in range(30):
        a=k.R(-.7,2.8);r=k.R(17.4,21);x,z=C[0]+math.sin(a)*r,C[1]+math.cos(a)*r;leaves(k,x,k.g(x,z)+.2,z,.34,'g_weed' if i%3==0 else 'g_grass',2)
    for i in range(26):
        a=k.R(-.8,2.9);r=k.R(12.2,13.1);x,z=C[0]+math.sin(a)*r,C[1]+math.cos(a)*r;leaves(k,x,TOP+.13,z,k.R(.16,.28),'g_grass',2)
def parap(k,a,b,t0,t1,nn,notch=False):
    p=a+(b-a)*t0;t=(b-a)/np.linalg.norm(b-a);l=np.linalg.norm(b-a)*(t1-t0);yaw=math.atan2(nn[0],nn[1]);r=np.array([math.cos(yaw),-math.sin(yaw)]);o=p if r@t>0 else a+(b-a)*t1
    with k.at(o[0],TOP,o[1],yaw):   # +x along the wall, +z outside
        h=.95;cut=[(0,l)] if not notch else [(0,l/2-.3),(l/2+.3,l)]
        for x0,x1 in cut:
            k.box(x0,-.05,-.78,x1,h-.12,.05,BRK,0,f='fkrl');k.box(x0-.0,h-.12,-.86,x1+.0,h,.12,LIME,.05)
        if notch:k.box(l/2-.3,-.05,-.78,l/2+.3,.42,.05,BRK,0,f='fkt',top=LIME)
        k.solid([(0,-.8),(l,-.8),(l,.1),(0,.1)],TOP,h)
def steps(k):
    a,b=np.array(OUT_[0]),np.array(OUT_[1]);t=(b-a)/np.linalg.norm(b-a);yaw=math.atan2(-t[1],t[0]);p=a+(b-a)*.80;w=np.linalg.norm(b-a)*.14
    k.cur=('wall',0);g=k.g(p[0],p[1]+5)-.05;n=int(round((TOP-g)/.22));h=(TOP-g)/n
    with k.at(p[0],0,p[1],yaw):
        for i in range(n):   # from the top down, outwards
            y=TOP-i*h;z=(i-1)*.36;k.box(0,y-h-.02,z-.02,w,y,z+.36,STONE,.02,f='ft') if i else None
            k.solid([(0,z-.02),(w,z-.02),(w,z+.36),(0,z+.36)],g-1,y-g+1) if i else None
        L=(n-1)*.36
        for x in(-.4,w):
            # sloping side walls
            for x_,f in((x,'l'),(x+.4,'r')):
                V=[(x_,g-.4,0),(x_,g-.4,L),(x_,g+.5,L),(x_,TOP+.6,0)];k.quad(*(V if f=='l' else [V[1],V[0],V[3],V[2]]),BRK)
            k.quad((x,g-.4,L),(x+.4,g-.4,L),(x+.4,g+.5,L),(x,g+.5,L),BRK);k.quad((x-.04,g+.5,L+.04),(x+.44,g+.5,L+.04),(x+.44,TOP+.64,0),(x-.04,TOP+.64,0),LIME)
            for i in range(4):k.solid([(x,L*i/4),(x+.4,L*i/4),(x+.4,L*(i+1)/4),(x,L*(i+1)/4)],g-1,TOP+.6-(TOP-g)*(i+.5)/4-g+1)
def gate(k):
    k.cur=('gate',0);X,Z=-463,-166;y=k.g(X,Z+2)
    with k.at(X,y,Z,0):
        for sx in(-1,1):
            with k.at(sx*4.3,0,0):   # round brick tower
                k.lathe([(1.62,-.4),(1.62,.35),(1.5,.42),(1.45,3.3)],REDB,24);k.lathe([(1.45,3.3),(1.6,3.36),(1.6,3.5),(1.5,3.56),(1.5,4.15)],WH,24,mats=[WH,WH,WH,REDB])
                for i in range(12):
                    a=i/12*6.2832
                    with k.at(math.sin(a)*1.5,4.15,math.cos(a)*1.5,a):k.box(-.27,0,-.22,.27,.42,.02,REDB,0,f='fkrlt');k.box(-.15,.1,.02,.15,.3,.045,M(PL,0x2f7a4a,.7),0,f='frlt')
                k.lathe([(1.3,4.1),(0,4.1)],CON,20)
                for a in(0,1.35,-1.35):
                    with k.at(math.sin(a)*1.44,0,math.cos(a)*1.44,a):k.box(-.55,1.15,-.12,.55,2.35,.05,WH,.02);k.quad((-.46,1.24,.056),(.46,1.24,.056),(.46,2.26,.056),(-.46,2.26,.056),{**P_('win2',.05,.09),'na':1});k.box(-.66,1.02,-.1,.66,1.14,.16,WH,.02)
                # ring of columns that carry the big flat disc
                for a in(.65,-.65,2.5,-2.5):
                    with k.at(math.sin(a)*1.95,0,math.cos(a)*1.95):k.lathe([(.24,-.4),(.24,.5),(.17,.55),(.16,4.9)],WH,12,mats=[RED,WH,WH]);k.lathe([(.16,4.9),(.24,5.05),(.24,5.25)],BLACK,12)
                k.lathe([(0,5.25),(2.9,5.25)][::-1],WH,32) if 0 else None
                k.lathe([(0,5.25),(3.05,5.25)],mul(WH,.95),32);k.lathe([(3.05,5.25),(3.1,5.28),(3.1,5.72),(3.02,5.76),(0,5.78)],REDB,32,mats=[WH,REDB,REDB,CON])
                with k.level(1):
                    for a in np.linspace(0,6.2832,10,endpoint=False):k.lathe([(.0,5.235),(.09,5.235)],M(PL,0xfff1cf,.3,0,1),8,math.sin(a)*2.4,math.cos(a)*2.4)
        # the middle: red panel over a green band
        k.box(-2.9,3.05,-.35,2.9,3.7,.35,OLV,.03);k.box(-2.9,3.7,-.3,2.9,5.1,.3,RED,.04);k.box(-3.0,5.1,-.38,3.0,5.24,.38,WH,.03)
        k.quad((-2.6,3.1,.36),(2.6,3.1,.36),(2.6,3.66,.36),(-2.6,3.66,.36),P_('welcome',.35));k.quad((-2.5,3.9,.306),(2.5,3.9,.306),(2.5,4.9,.306),(-2.5,4.9,.306),P_('jitgadi',.35));k.quad((2.6,3.75,-.36),(-2.6,3.75,-.36),(-2.6,4.95,-.36),(2.6,4.95,-.36),P_('jitgadi',.3))
        with k.level(1):
            for i in range(30):x=-2.8+i*.193;k.box(x-.035,5.02,.3,x+.035,5.08,.325,M(PL,0xfff6de,.4,0,.9),f='f');k.box(x-.035,3.72,.3,x+.035,3.78,.325,M(PL,0xfff6de,.4,0,.9),f='f')
        # one leaf of the gate is open, the other shut
        for hx,sg,a in((-2.75,1,0),(2.75,-1,1.25)):
            with k.at(hx,0,0,a if sg<0 else 0):
                X1=sg*2.6;l,r=min(0,X1),max(0,X1);k.box(l,.12,-.03,r,.2,.03,DARK);k.box(l,2.55,-.03,r,2.63,.03,DARK);k.box(l,1.2,-.03,r,1.27,.03,DARK)
                for i in range(15):
                    x=l+.03+i*(r-l-.06)/14;k.box(x-.018,.15,-.018,x+.018,2.6+.25*math.sin(math.pi*abs(x/2.6)*.5),.018,DARK,f='fkrl')
                k.solidbox(l,-.08,r,.08,2.6,y)
        for s_ in(-1,1):k.solid([(s_*4.3+math.sin(a)*2.1,math.cos(a)*2.1) for a in np.linspace(0,6.2832,8,endpoint=False)],y-.5,6)
    # boundary wall left and right: white over green, Y posts and razor wire
    k.cur=('fence',1);GR_=M(PL,0x3f7f55,.8)
    def fence(x0,z0,x1,z1):
        t=np.array([x1-x0,z1-z0]);l=np.linalg.norm(t);n=max(1,round(l/3));yaw=math.atan2(-t[1],t[0])
        for i in range(n):
            p=np.array([x0,z0])+t*i/n;q=p+t/n;g0=min(k.g(*p),k.g(*q));e=l/n
            with k.at(p[0],g0,p[1],yaw):
                k.box(0,-.4,-.1,e,.75,.1,GR_,0,f='fk');k.box(0,.75,-.1,e,1.95,.1,WH,0,f='fk');k.box(-.02,1.95,-.15,e+.02,2.05,.15,CON,.02);k.box(-.14,-.4,-.14,.14,2.12,.14,WH,.02,f='fkrlt')
                with k.level(2):rod(k,(0,2.1,0),(0,2.45,0),.02,DARK,4);rod(k,(0,2.45,0),(0,2.7,.22),.018,DARK,4);rod(k,(0,2.45,0),(0,2.7,-.22),.018,DARK,4);k.quad((0,2.4,0),(e,2.4,0),(e,2.78,0),(0,2.78,0),M(AT,0xffffff,.5,.4,0,'razor'),two=True)
                k.solid([(0,-.12),(e,-.12),(e,.12),(0,.12)],g0,2.3)
    fence(-486+13.5,-160.5,-469.4,-166);fence(-456.6,-166,-452,-166);fence(-452,-166,-449.5,-169.2);fence(-449.5,-169.2,-431,-169.2);fence(-431,-169.2,-405,-166)
def tower(k):
    X,Z=-448.6,-175.2;y=k.g(X,Z);H=27.;k.cur=('tower',0);m=M(PL,0xcfd2d2,.55,.35);W=lambda t:1.95-1.05*(t/H)**.8
    with k.at(X,y,Z,.05):
        k.box(-2.5,-.4,-2.5,2.5,.25,2.5,CON,.04,f='fkrlt')
        n=9;lv=[H*(i/n)**.94 for i in range(n+1)]
        for sx in(-1,1):
            for sz in(-1,1):
                for a,b in zip(lv[::3],lv[3::3]):k.tube([(sx*W(a),a+.25,sz*W(a)),(sx*W(b),b+.25,sz*W(b))],.085,m,6,False)
        for a,b in zip(lv,lv[1:]):
            for yaw in range(4):
                with k.at(0,.25,0,yaw*math.pi/2):
                    p,q=W(a),W(b);rod(k,(-p,a,p),(q,b,q),.035,m,4);rod(k,(p,a,p),(-q,b,q),.035,m,4);rod(k,(-q,b,q),(q,b,q),.035,m,4)
        with k.level(1):   # stair around a middle pipe
            k.tube([(0,.2,0),(0,H,0)],.09,m,6,False);S=int(H/.32)
            for i in range(S):
                with k.at(0,.4+i*.32,0,i*.5):k.box(.05,0,-.02,.85,.03,.24,mul(m,.8),0,f='fktb')
        # deck with a white parapet and the green name
        yy=H+.25;k.box(-2.3,yy,-2.3,2.3,yy+.16,2.3,CON,.03)
        for yaw in range(4):
            with k.at(0,yy+.16,0,yaw*math.pi/2):
                k.box(-2.3,0,2.18,2.3,1.1,2.3,WH,.02);k.quad((-2.1,.12,2.306),(2.1,.12,2.306),(2.1,1.0,2.306),(-2.1,1.0,2.306),P_('killa',.3))
                k.tube([(-2.2,1.1,2.2),(-2.2,2.75,2.2)],.05,m,6,False)
        k.box(-2.5,yy+2.85,-2.5,2.5,yy+2.95,2.5,M(CI,0x4c7f5c,.6,.3),.02);k.tube([(0,yy+2.9,0),(0,yy+8.4,0)],[.05,.03],STEEL,6);
        P0=yy+8.2;k.quad((0,P0-2.6,0),(2.05,P0-2.6,.35),(2.05,P0,.35),(0,P0,0),{**P_('flag',.1,.8),'na':1},two=True)
        k.solidbox(-2.3,-2.3,2.3,2.3,3,y)
def cannon(k,x,y,z,yaw):
    k.cur=('men',0);BL=M(PL,0x1b1a19,.65);IR=M(PL,0x74694f,.38,.8)
    with k.at(x,y,z,yaw):
        for s_ in(-1,1):
            with k.at(s_*.62,.68,0,0,0,math.pi/2):
                k.lathe([(.60,-.05),(.68,-.05),(.68,.05),(.60,.05),(.60,-.05)],BL,24);k.lathe([(.0,-.09),(.12,-.09),(.12,.09),(0,.09)],BL,10)
            for i in range(10):a=i/10*6.2832;rod(k,(s_*.62,.68+math.sin(a)*.1,math.cos(a)*.1),(s_*.62,.68+math.sin(a)*.62,math.cos(a)*.62),.024,BL,4)
        rod(k,(-.62,.68,0),(.62,.68,0),.05,BL)
        for s_ in(-1,1):   # two cheeks that run back to the ground
            V=[(-2.0,.05),(-1.9,.28),(.05,.92),(.35,.92),(.35,.62),(-.2,.55)];s0=s_*.2
            for xx,rev in((s0-.05,0),(s0+.05,1)):
                p=[(xx,q[1],q[0]) for q in V]
                for t in((0,1,5),(1,2,5),(2,3,5),(3,4,5)):q=[p[j] for j in t];k.tri(*(q if rev else q[::-1]),BL);k.tri(*(q[::-1] if rev else q),BL)
            for a,b in zip(V,V[1:]):k.quad((s0-.05,a[1],a[0]),(s0+.05,a[1],a[0]),(s0+.05,b[1],b[0]),(s0-.05,b[1],b[0]),BL,two=True)
        with k.at(0,1.0,-.75,0,math.pi/2-.07):k.lathe([(0,-.18),(.05,-.16),(.06,-.1),(.04,-.06),(.19,0),(.21,.08),(.2,.4),(.175,.45),(.17,.95),(.185,1.0),(.15,1.05),(.12,1.85),(.15,1.9),(.17,2.0),(.15,2.05),(.085,2.05),(.08,1.7),(0,1.7)],IR,18)
        k.solidbox(-.75,-1.9,.75,1.2,1.1,y)
def statues(k):
    k.cur=('men',0);al=lambda deg,r:(C[0]+math.sin(math.radians(deg))*r,C[1]+math.cos(math.radians(deg))*r,math.radians(deg))
    x,z,a=al(38,13.2);cannon(k,x,TOP+.03,z,a)
    for dx,dz,ya in((-1.15,-.9,a+1.0),(1.2,-1.1,a-.7)):
        c,s=math.cos(a),math.sin(a);soldier(k,'kneel',x+c*dx+s*dz,TOP+.03,z-s*dx+c*dz,ya,plinth=0,arm=dx>0)
    for d,p in((8,'musket'),(66,'musket'),(94,'bow'),(122,'spear'),(-18,'spear')):x,z,a=al(d,14.1);soldier(k,p,x,TOP+.03,z,a,m=BRONZE if d%4 else BRONZE2);k.solid([(x-.4,z-.4),(x+.4,z-.4),(x+.4,z+.4),(x-.4,z+.4)],TOP,1.9)
    x,z,a=al(20,8.2);soldier(k,'khukuri',x,TOP+.03,z,a,plinth=.4);k.solid([(x-.5,z-.5),(x+.5,z-.5),(x+.5,z+.5),(x-.5,z+.5)],TOP,2.2)
    # the colonel on a round red plinth inside a low red wall with a silver rail
    X,Z=-441.8,-174.6;y=k.g(X,Z)
    with k.at(X,y,Z,0):
        k.lathe([(2.3,-.4),(2.3,.5),(2.36,.52),(2.36,.62),(2.1,.62),(2.1,.1)],RED,28,mats=[REDB,WH,WH,WH,REDB]);k.lathe([(2.1,.1),(0,.1)],STONE,24)
        k.lathe([(1.0,.1),(1.0,.3),(.8,.36),(.76,1.25),(.95,1.32),(.95,1.45),(0,1.45)],RED,24,mats=[WH,RED,RED,WH,WH,CON])
        n=14
        for i in range(n):
            t=i/n*6.2832;t1=(i+1)/n*6.2832;p=(math.sin(t)*2.23,.62,math.cos(t)*2.23);q=(math.sin(t1)*2.23,.62,math.cos(t1)*2.23);rod(k,p,(p[0],1.35,p[2]),.028,STEEL,6)
            for h in(.35,.72):rod(k,(p[0],p[1]+h,p[2]),(q[0],q[1]+h,q[2]),.024,STEEL,5)
        k.quad((-.42,.55,.80),(.42,.55,.80),(.42,1.1,.785),(-.42,1.1,.785),P_('info',.1))
        with k.at(0,1.45,0):
            b=fig(k,'hips',DBR,1.38);hx,hy,hz=b[2];px,py,pz=b[3];s=1.38
            k.lathe([(.33*s,py-.5*s),(.3*s,py-.3*s),(.2*s,py+.08*s),(.21*s,py+.16*s)],DBR,18,px,pz);k.lathe([(.2*s,py+.05*s),(.225*s,py+.1*s),(.2*s,py+.17*s)],mul(DBR,1.5),16,px,pz)
            k.lathe([(.29*s,hy+.1*s),(.3*s,hy+.12*s),(.14*s,hy+.15*s),(.13*s,hy+.26*s),(.08*s,hy+.3*s),(0,hy+.31*s)],DBR,18,hx,hz);k.lathe([(0,hy+.1*s),(.29*s,hy+.1*s)],DBR,18,hx,hz)
            k.tube([(hx,hy+.28*s,hz+.08),(hx+.03,hy+.42*s,hz+.02),(hx+.05,hy+.46*s,hz-.12),(hx+.05,hy+.38*s,hz-.24)],[.03,.06,.055,.02],DBR,6);k.lathe([(0,0),(.05,.01),(0,.03)],GOLD,8,hx,hz+.2) if 0 else None
            for i in range(5):k.box(-.02,1.55-i*.12,.2,.02,1.58-i*.12,.27,mul(DBR,1.8))
        k.solid([(math.sin(t)*2.36,math.cos(t)*2.36) for t in np.linspace(0,6.2832,10,endpoint=False)],y-.3,1.3)
def bust(k,x,z,yaw):
    y=k.g(x,z)
    with k.at(x,y,z,yaw):
        k.box(-.5,-.3,-.5,.5,.18,.5,RED,.02,f='fkrlt');k.box(-.36,.18,-.36,.36,1.1,.36,RED,.02,f='fkrlt');k.box(-.44,1.1,-.44,.44,1.2,.44,WH,.02);k.quad((-.25,.45,.366),(.25,.45,.366),(.25,.85,.366),(-.25,.85,.366),P_('info',.1))
        w=M(PL,0xf0ede4,.5)
        k.lathe([(.13,1.2),(.1,1.26),(.1,1.34),(.15,1.38)],w,14);d=np.load('build/st/hips.npz');P=d['P'].reshape(-1,3,9);b=d['bones'];f=(P[...,1].min(1)>1.33)&(np.abs(P[...,0]-b[2][0]).max(1)<.235);V=P[f][...,:3]*1.25;V=V-[b[2][0]*1.25,1.33*1.25-1.36,b[2][2]*1.25];k.add(V,P[f][...,3:6],V[...,:2],w)
        hy=b[2][1]*1.25-1.33*1.25+1.36;k.lathe([(.0,1.37),(.24,1.37)][::-1],w,12);k.lathe([(.118,hy+.1),(.122,hy+.17),(.09,hy+.25),(.03,hy+.27),(0,hy+.27)],w,14)
        k.solidbox(-.5,-.5,.5,.5,2,y)
def yard(k):
    k.cur=('yard',0)
    # paved way from the gate to the steps, terrain hugging
    def pave(p,q,w):
        p,q=np.array(p,float),np.array(q,float);t=q-p;l=np.linalg.norm(t);t/=l;n=np.array([-t[1],t[0]])*w/2;m=max(1,int(l/1.6))
        for i in range(m):
            a,b=p+t*l*i/m,p+t*l*(i+1)/m;Y=lambda v:(v[0],k.g(*v)+.05,v[1]);k.quad(Y(a+n),Y(b+n),Y(b-n),Y(a-n),STONE)
    pave((-463,-164),(-463,-176.8),4.6);pave((-465.3,-176),(-436,-176),4.2) if 0 else pave((-465.3,-178.4),(-436,-177.6),3.4)
    for x in(-459,-456.4,-453.8):bust(k,x,-181.6,0)
    # blue-rimmed basin
    y=k.g(-456,-172.4)
    with k.at(-456,y,-172.4,.0):
        n=26;E=lambda r,t:(math.sin(t)*r*1.45,math.cos(t)*r);BL=M(PL,0x2f6fb4,.5)
        for i in range(n):
            a,b=i/n*6.2832,(i+1)/n*6.2832;p=lambda r,t,yy:(E(r,t)[0],yy,E(r,t)[1]);k.quad(p(1.9,a,-.2),p(1.9,b,-.2),p(1.9,b,.5),p(1.9,a,.5),WH);k.quad(p(1.92,a,.5),p(1.92,b,.5),p(1.62,b,.5),p(1.62,a,.5),BL);k.quad(p(1.62,b,.05),p(1.62,a,.05),p(1.62,a,.5),p(1.62,b,.5),M(PL,0x7fb3d6,.5));k.tri(p(1.62,a,.3),p(1.62,b,.3),(0,.3,0),M(PL,0x3d6f78,.06))
        k.lathe([(.22,0),(.16,.5),(.12,.95),(.5,1.1),(.52,1.16),(0,1.12)],WH,14);k.lathe([(.08,1.1),(.06,1.5),(.22,1.6),(.23,1.64),(0,1.62)],WH,12);k.solid([E(1.95,t) for t in np.linspace(0,6.2832,10,endpoint=False)],y-.3,.85)
    # GREATER NEPAL wall
    X,Z=-420.5,-222;y=k.g(X,Z);k.cur=('north',0)
    with k.at(X,y,Z,-.35):
        k.box(-4.2,-.6,-.18,4.2,.5,.18,REDB,.02,f='fkrlt');k.box(-4.0,.5,-.14,4.0,3.3,.14,WH,.03);k.quad((-3.8,.65,.146),(3.8,.65,.146),(3.8,3.15,.146),(-3.8,3.15,.146),P_('greater',.1));k.solidbox(-4.2,-.2,4.2,.2,3.3,y)
        for q in(-4.0,4.0):k.tube([(q,.5,0),(q,3.6,0)],.07,STEEL,8);k.lathe([(.0,3.6),(.12,3.68),(0,3.8)],GOLD,8,q)
    # half round rows of seats
    AX,AZ=-408.5,-226;y=k.g(AX,AZ)
    for i in range(5):
        r0,r1=4.2+i*.95,4.2+(i+1)*.95;h=.32*(i+1);n=20
        for j in range(n):
            a,b=math.pi/2+math.pi*j/n+.15,math.pi/2+math.pi*(j+1)/n+.15;p=lambda r,t,yy:(AX+math.sin(t)*r,y+yy,AZ+math.cos(t)*r);k.quad(p(r0,b,h-.4),p(r0,a,h-.4),p(r0,a,h),p(r0,b,h),WH);k.quad(p(r0,b,h),p(r0,a,h),p(r1,a,h),p(r1,b,h),mul(WH,.96) if j%5 else CON)
            if i==4:k.quad(p(r1,a,-1),p(r1,b,-1),p(r1,b,h),p(r1,a,h),mul(WH,.9))
        k.solid([(AX+math.sin(t)*r0,AZ+math.cos(t)*r0) for t in np.linspace(math.pi/2+.15,math.pi*1.5+.15,9)]+[(AX+math.sin(t)*r1,AZ+math.cos(t)*r1) for t in np.linspace(math.pi*1.5+.15,math.pi/2+.15,9)],y-1,h+1)
def tree(k):
    # the old peepal: white and red bands on the trunk, a round orange seat about it
    X,Z=C[0]-1.5,C[1]-5.0;k.cur=('peepal',0);B=M(CO,0x8a7f70,.95)
    with k.at(X,TOP,Z):
        k.lathe([(2.3,0),(2.3,.5),(2.36,.54),(2.36,.62),(1.0,.64)],M(PL,0xc9582c,.8),24,mats=[M(PL,0xb5532f,.85),WH,WH,CON]);k.tube([(0,0,0),(.05,.7,0)],[1.05,.72],B,14,False);k.tube([(.05,.7,0),(.07,1.25,0)],[.72,.66],WH,14,False);k.tube([(.07,1.25,0),(.09,1.6,0)],[.66,.63],M(PL,0xb03226,.8),14,False);k.tube([(.09,1.6,0),(.1,2.1,0)],[.63,.6],WH,14,False);k.tube([(.1,2.1,0),(.15,3.4,.05)],[.6,.55],B,14,False)
        T=[]
        for i in range(9):
            a=i*2.4;r=k.R(2.6,4.6);h=k.R(5.2,8.8) if i else 9.4;r=r if i else .6;p=(.15,3.2,.05);q=(math.sin(a)*r*.45,3.2+(h-3.2)*.55,math.cos(a)*r*.45);e=(math.sin(a)*r,h,math.cos(a)*r);k.tube([p,q,e],[.32,.2,.07],B,7,False);T.append(e);T.append(((q[0]+e[0])/2+k.R(-1,1),(q[1]+e[1])/2+.6,(q[2]+e[2])/2+k.R(-1,1)))
        k.solid([(math.sin(t)*2.3,math.cos(t)*2.3) for t in np.linspace(0,6.2832,8,endpoint=False)],TOP,.62);k.solid([(math.sin(t)*.7,math.cos(t)*.7) for t in np.linspace(0,6.2832,6,endpoint=False)],TOP,4)
        k.cur=('leaf',0)
        for e in T:leaves(k,e[0],e[1]+.3,e[2],k.R(1.7,2.3),'g_peepal',7,(235,240,220),.72)
def green(k):
    # an oval bed with a clipped hedge, benches by the way
    k.cur=('yard',0);X,Z=-456.,-177.0
    for X,Z,a0,b0 in((-468.4,-172.5,1.9,3.2),):
        y=k.g(X,Z)
        for r,h,w in((1.0,.42,.45),(.45,.55,.0)):
            n=22
            for i in range(n):
                a,b=i/n*6.2832,(i+1)/n*6.2832;H=M(FF,0x5d7a3a,.95);q=lambda t,d,yy:(X+math.sin(t)*(a0*r-d),y+yy,Z+math.cos(t)*(b0*r-d))
                k.quad(q(a,0,-.2),q(b,0,-.2),q(b,.06,h),q(a,.06,h),H);k.quad(q(a,.06,h),q(b,.06,h),q(b,w or a0*r-.01,h),q(a,w or a0*r-.01,h),mul(H,1.15))
                if w:k.quad(q(b,w,-.1),q(a,w,-.1),q(a,w,h),q(b,w,h),mul(H,.8))
        with k.level(1):
            for i in range(12):a=i*.55;leaves(k,X+math.sin(a)*a0*.68,y+.25,Z+math.cos(a)*b0*.68,.3,'g_bougain' if i%2 else 'h_marigold',3)
            for i in range(26):a=i*.25;leaves(k,X+math.sin(a)*(a0-.2),y+.42,Z+math.cos(a)*(b0-.2),.26,'leafA',2)
    for x in(-447.5,-444.):
        with k.at(x,k.g(x,-179.9),-179.9,0):
            for q in(-.6,.6):k.box(q-.05,-.2,-.2,q+.05,.42,.2,CON,.01)
            k.box(-.8,.42,-.23,.8,.48,.23,WOOD,.01);k.box(-.8,.62,-.27,.8,.95,-.23,WOOD,.01);[k.box(q-.03,.42,-.27,q+.03,.95,-.23,DARK) for q in(-.6,.6)];k.solidbox(-.8,-.27,.8,.23,.9)
def build(k):
    k.hide=[(-437,-187),(-470,-163)];rampart(k);steps(k);gate(k);tower(k);statues(k);yard(k);green(k);tree(k)
    # few draws: join the parts that are seen together
    for a,b in((('gate',0),('front',0)),(('yard',0),('front',0)),(('tower',0),('front',0)),(('wall',0),('fort',0)),(('ground',0),('fort',0)),(('men',0),('fort',0)),(('peepal',0),('fort',0)),(('north',0),('fort',0)),(('gate',1),('front',1)),(('tower',1),('front',1)),(('fence',1),('front',1)),(('yard',1),('front',1))):k.ch.setdefault(b,[]).extend(k.ch.pop(a,[]))
