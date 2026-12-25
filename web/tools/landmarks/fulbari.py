"""Square before the garden everybody calls Fulbari, from visitors' round pictures in Street View (August and September 2022, docs/streetview_butwal.json; their compass is turned by about 60 degrees, so the sides were set by the
hills and the town): a wide square of grey stones with small brown ones, yellow and black kerb and trees to the valley in the east; on the park side a pink two-storey house with green pillared windows, the dark red gate with a
round arch and a small bell roof, turquoise walls with clipped shrubs behind white lattice, a long grey unfinished house, a pale blue-white one and the restaurant's look-out. Behind the gate lawn, yellow hedges, red ixora, a white shrine."""
from parts import *
CENTRE=(-676,-462)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
PINK=P(0xe8b79c,.85);GRN=P(0x5f8f6c,.75);TUR=P(0x25c4c0,.75);BRR=P(0x6e2b26,.8);BR2=P(0x8c3a30,.75);GRY=M(CO,0x7e8184,.95);BLU=P(0xc3d3e6,.85);WH=P(0xeeece4,.75);WL=P(0xe6f0f2,.6);REDB=P(0xa9342f,.8);YEL=P(0xe0ac22,.75);BLK=P(0x2c3140,.8);OR=P(0xdca184,.85);TIN=M(CI,0x5b6068,.6,.2);LGT=M(PL,0xfff0c0,.5,0,1.0);IRON=P(0x33211f,.6,metal=.4)
O=(-676.4,-456.8);YAW=math.atan2(.905,.425);CX,SX=math.cos(YAW),math.sin(YAW)
def W(x,z):return O[0]+x*CX+z*SX,O[1]-x*SX+z*CX
def G(k,x,z):return k.g(*W(x,z))
class at_:   # local frame: x along the square to the north, z out to the valley, y = height above sea
    def __init__(s,k,x,y,z,a=0):X,Z=W(x,z);s.c=k.at(X,y,Z,YAW+a)
    def __enter__(s):return s.c.__enter__()
    def __exit__(s,*a):return s.c.__exit__(*a)
def pwin(k,f,x,y,w=1.0,h=1.5,m=GRN,cell='win'):
    """window with two small columns and a pointed gable"""
    f.win(x,y,w,h,cell,DARK,2,sill=False);k.box(x-.28,y-.22,0,x+w+.28,y-.05,.26,m,f='frltb')
    with k.level(1):
        for u in(x-.14,x+w+.14):k.tube([(u,y-.05,.1),(u,y+h,.1)],.075,m,7)
    k.box(x-.32,y+h,0,x+w+.32,y+h+.16,.26,m,f='frltb');a,b,c=(x-.36,y+h+.16),(x+w+.36,y+h+.16),(x+w/2,y+h+.68);k.tri((*a,.2),(*b,.2),(*c,.2),m);k.quad((*c,.2),(*c,0),(*a,0),(*a,.2),m,two=True);k.quad((*b,.2),(*b,0),(*c,0),(*c,.2),m,two=True);k.tri((x-.1,y+h+.24,.21),(x+w+.1,y+h+.24,.21),(x+w/2,y+h+.54,.21),PINK if m is GRN else m)
def pave(k):
    k.cur=('square',0);n=1.5;xs=np.arange(-27,34.1,n);zs=np.arange(2.2,17.3,n)
    for a in xs[:-1]:
        for b in zs[:-1]:
            V=[(a,b+n),(a+n,b+n),(a+n,b),(a,b)];i,j=round((a+27)/n)%2,round((b-2.2)/n)%2;k.quad(*[(W(x,z)[0],max(G(k,x,z),(G(k,x-.7,z)+G(k,x+.7,z))/2,(G(k,x,z-.7)+G(k,x,z+.7))/2)+.075,W(x,z)[1]) for x,z in V],{**P_('m_pave',0,.85)},sub=(i/2,(1-j)/2,(i+1)/2,(2-j)/2))
    kerb(k,[W(x,17.4) for x in np.linspace(34,-27,28)],YEL,BLK,.3,.34,.75,None,False,.03)
    for x in np.linspace(-26,33,24):
        A,B=W(x-1.3,17.5),W(x+1.3,17.5);k.solid([A,B,W(x+1.3,17.8),W(x-1.3,17.8)],k.g(*A)-.3,.65)
def pink(k):
    k.cur=('pink',0);w,d,H=10.6,8.5,7.6;y=G(k,-8,0)+.95
    with at_(k,-13.6,y,-.2):
        put(k,w,d,H)
        f=Face(k,w,PINK)
        for q in(0,1):
            yy=1.0+q*3.7
            for x in(.75,2.25):pwin(k,f,x,yy)
            for x in(6.6,8.5):pwin(k,f,x,yy,1.05,1.6,cell='curtain')
        f.h.append((4.45,5.5,1.2,5.0));k.reveal(4.45,5.5,1.2,5.0,.18,GRN);k.quad((4.45,1.2,-.16),(5.5,1.2,-.16),(5.5,5.0,-.16),(4.45,5.0,-.16),P_('win2',.5,.15));arch(k,4.45,1.2,1.05,3.8,PINK,0,.18,rise=.5);k.box(4.2,5.15,0,5.75,5.35,.4,GRN,f='frltb');k.tri((4.1,5.35,.36),(5.85,5.35,.36),(4.97,6.05,.36),GRN)
        f.done(-1.4,H);k.box(0,3.35,-.02,3.8,3.6,.9,PINK,f='frltb')
        for q in(-.05,3.9,6.0,w-.2):k.box(q,-1,0,q+.25,H,.14,PINK,f='frl')
        k.box(-.15,H-.1,-d-.1,w+.15,H+.18,.5,GRN,f='fkrltb');k.box(3.9,H+.18,-1.6,6.2,H+1.3,.3,PINK,f='fkrlt');k.tri((3.6,H+1.3,.45),(6.5,H+1.3,.45),(5.05,H+2.05,.45),GRN);k.quad((3.6,H+1.3,.45),(5.05,H+2.05,.45),(5.05,H+2.05,-1.6),(3.6,H+1.3,-1.6),GRN,two=True);k.quad((5.05,H+2.05,.45),(6.5,H+1.3,.45),(6.5,H+1.3,-1.6),(5.05,H+2.05,-1.6),GRN,two=True)
        k.quad((0,H+.19,0),(w,H+.19,0),(w,H+.19,-d),(0,H+.19,-d),CON);tank(k,8.6,-5.5,H+.19)
        for yw,x,z,L in((math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yw):
                f=Face(k,L,PINK);[pwin(k,f,a,1.0+q*3.7,1.0,1.4) for q in(0,1) for a in np.arange(1.2,L-1.6,2.9)];f.done(-1.4,H)
        f=None;k.box(4.2,-1.4,.0,w,0,1.6,WL,f='frlt');k.solidbox(4.2,0,w,1.6,0.02,-1.0) if False else k.solid([(4.2,0),(w,0),(w,1.6),(4.2,1.6)],y-1.4,1.4)
        for i in range(5):t=-.19*(i+1);k.box(4.2,t-.6,1.6+.34*i,w,t,1.94+.34*i,WL if i%2 else WH,f='frlt');k.solid([(4.2,1.6+.34*i),(w,1.6+.34*i),(w,1.94+.34*i),(4.2,1.94+.34*i)],y+t-.6,.6)
        with k.level(1):
            for x in(5.6,6.9,8.2,9.5):k.tube([(x,0,.7),(x,.95,.7),(x,.15,3.2),(x,-.9,3.2)],.035,IRON,5)
def gate(k):
    k.cur=('gate',0);y=G(k,0,.6)+.35
    with at_(k,0,y,0):
        k.box(-2.7,-1.2,-2.6,2.7,0,2.2,WL,f='frlt');k.solid([(-2.7,-2.6),(2.7,-2.6),(2.7,2.2),(-2.7,2.2)],y-1.2,1.2);k.box(-2.9,-1.2,2.2,2.9,-.17,2.75,REDB,f='frlt')
        for s in(-1,1):
            x0,x1=(-2.75,-1.55) if s<0 else(1.55,2.75);k.box(x0,-.3,-1.1,x1,3.05,.5,BRR,f='fkrlt');k.solidbox(x0,-1.1,x1,.5,4.4)
            with k.level(1):
                for q in np.arange(.2,3,.42):k.box(x0-.03,q,-1.13,x1+.03,q+.07,.54,BR2,f='fkrltb')
                k.box(x0+.35,1.2,.5,x1-.35,2.3,.56,IRON,f='frltb')
            k.box(x0-.1,3.05,-1.2,x1+.1,3.25,.62,BR2,f='fkrltb')
            lamp=(x0+x1)/2;k.lathe([(.05,3.25),(.05,3.5),(.17,3.62),(.17,3.8),(0,3.95)],LGT,8,lamp,.2)
        # round arch with white letters
        R1,R2=1.55,2.55;n=12;A=[math.pi*i/n for i in range(n+1)]
        for i in range(n):
            a,b=A[i],A[i+1];p=lambda r,t,z:(-math.cos(t)*r,3.1+math.sin(t)*r*.72,z)
            m={**P_('m_fgate',.45,.7)};k.quad(p(R1,a,.4),p(R1,b,.4),p(R2,b,.4),p(R2,a,.4),m,sub=(i/n,0,(i+1)/n,1));k.quad(p(R1,b,-1.0),p(R1,a,-1.0),p(R2,a,-1.0),p(R2,b,-1.0),BRR);k.quad(p(R1,b,.4),p(R1,a,.4),p(R1,a,-1.0),p(R1,b,-1.0),BR2);k.quad(p(R2,a,.4),p(R2,b,.4),p(R2,b,-1.0),p(R2,a,-1.0),BR2)
            with k.level(1):
                for r in(R1,R2):k.quad(p(r-.05,a,.44),p(r-.05,b,.44),p(r+.05,b,.44),p(r+.05,a,.44),BR2)
        # little bell roof on top
        with k.at(0,4.75,-.35):k.box(-.6,0,-.6,.6,.4,.6,BRR,f='fkrlt');k.lathe([(1.15,.35),(.95,.5),(.55,.85),(.42,1.15),(.5,1.2),(.3,1.42),(.34,1.47),(.2,1.7),(.23,1.74),(.1,1.98),(.05,2.35),(0,2.5)],P(0xc98a8c,.7),12)
        for s,a in((-1,.5),(1,math.pi-.5)):   # iron leaves with sun rays, open
            with k.at(s*1.5,0,-.4,a):k.quad((0,.08,0),(1.45,.08,0),(1.45,2.6,0),(0,2.6,0),{**M(AT,(120,115,112),.5,.6,0,'steelgate'),'na':1},two=True)
def wallrow(k,x0,x1,z,lat=True,h=2.3):
    """turquoise wall in steps with the slope, planter with lattice and shrubs before it"""
    n=max(1,round((x1-x0)/3));b=(x1-x0)/n
    for i in range(n):
        x=x0+i*b;y=max(G(k,x,z),G(k,x+b,z));q=min(G(k,x,z+1.7),G(k,x+b,z+1.7))
        with at_(k,x,y,z):
            k.box(0,-1.5,-.15,b,h,.12,TUR,f='fkrlt');k.solidbox(0,-.15,b,.15,h);k.box(0,h,-.2,b,h+.1,.18,WH,f='fkrltb')
            if i%2:k.lathe([(.04,h+.1),(.04,h+.3),(.13,h+.4),(.13,h+.55),(0,h+.66)],LGT,8,b/2,0)
            if lat:
                o=q-y;k.box(0,o-.4,1.45,b,o+.42,1.75,REDB,f='frltk',top=WH);k.solid([(0,.1),(b,.1),(b,1.75),(0,1.75)],q-.4,1.2)
                for j in range(int(b/.42)):k.lathe([(.15,0),(.1,.03),(0,.035)],WH,6,0,0) if False else k.quad((j*.42+.06,o+.08,1.76),(j*.42+.36,o+.05,1.76),(j*.42+.39,o+.3,1.76),(j*.42+.1,o+.33,1.76),WH)
                k.quad((0,o+.42,1.7),(b,o+.42,1.7),(b,o+1.05,1.7),(0,o+1.05,1.7),{**M(AT,0xffffff,.8,0,0,'m_lat'),'na':1},two=True);k.tube([(0,o+1.07,1.7),(b,o+1.07,1.7)],.03,IRON,5)
                k.quad((0,o+.36,1.45),(b,o+.36,1.45),(b,o+.6,.1),(0,o+.6,.1),P(0x4a3a2a,.95))
                for j in range(3):leaves(k,b*(j+.5)/3,o+.75,.8,.48,'leafA',5,(225,255,150) if (i+j)%3 else (190,225,170))
def grey(k):
    """the long grey house without paint, pale blue house beside it, look-out of the restaurant on the roof"""
    k.cur=('grey',0);w,d,H=17.5,9,8.2;z0=-5.4;y=G(k,12,z0)+.3
    with at_(k,4.2,y,z0):
        put(k,w,d,H)
        for yw,x,z,L in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yw):
                f=Face(k,L,GRY);n=int(L//3.4);[pwin(k,f,a*(L/n)+1.0,q,1.35,1.7,GRY,'win') for q in(1.0,4.8) for a in range(n)];f.done(-1.6,H);k.box(-.05,3.7,-.02,L+.05,3.95,.22,GRY,f='frltb')
        roof(k,w,d,H,GRY,.8)
        with k.level(1):acbox(k,4,3.0,0);acbox(k,10.5,6.9,0)
    k.cur=('tower',0)
    with at_(k,12.5,y+H,z0-.8):
        a,b=6.4,5.2;k.box(0,0,-b,a,2.2,0,OR,f='fkrlt')
        for x in(.15,a-.4):
            for z in(-.4,-b+.15):k.box(x,2.2,z,x+.25,7.0,z+.25,CON,f='fkrl')
        k.box(-.5,2.2,-b-.5,a+.5,2.4,.5,CON,f='fkrltb');k.box(.5,2.4,-b+.4,a-.5,4.3,-.5,P(0x25407c,.7),f='fkrl');k.quad((.3,2.55,-.35),(a-.3,2.55,-.35),(a-.3,4.1,-.35),(.3,4.1,-.35),P_('m_frest',.6,.5))
        k.box(-.7,4.4,-b-.7,a+.7,4.6,.7,CON,f='fkrltb')
        for yw,x,z,L in((0,-.7,.7,a+1.4),(math.pi/2,a+.7,.7,b+1.4),(-math.pi/2,-.7,-b-.7,b+1.4)):
            with k.at(x,0,z,yw):k.quad((0,4.6,0),(L,4.6,0),(L,5.6,0),(0,5.6,0),P_('m_ftower',.6,.5));k.quad((L,4.6,-.05),(0,4.6,-.05),(0,5.6,-.05),(L,5.6,-.05),CON)
        k.quad((-1.1,6.6,1.4),(a+1.1,6.6,1.4),(a+1.1,7.7,-b-1.1),(-1.1,7.7,-b-1.1),TIN,two=True)
    k.cur=('blue',0);w,d,H=8,7,7.4;y2=G(k,26,-6.6)+.5   # set back: the lane to the north passes its corner
    with at_(k,22.4,y2,-7.6):
        put(k,w,d,H)
        for yw,x,z,L in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yw):
                f=Face(k,L,BLU);n=2;b=L/n;[pwin(k,f,a*b+b/2-.55,4.5,1.1,1.5,WH) for a in range(n)];f.win(1,1,1.4,1.4)
                if L>9 and yw==0:f.shop(4.2,2.6,7,2.4,y=.03);f.win(8.4,1.1,1.4,1.3)
                f.done(-1.5,H);k.box(-.05,3.6,-.02,L+.05,3.8,.18,WH,f='frltb')
        roof(k,w,d,H,BLU,.7);tank(k,3,-4,H,0x2f7a45);tank(k,5,-4,H,0x2f7a45)
def stalls(k):
    """toy and snack stalls with bright cloths at the south end"""
    k.cur=('stalls',0)
    for i,(c,t) in enumerate(((0x2f62b8,'h_tomato'),(0xc42b2b,'snack'),(0xe9e4d6,'crate'),(0x2f62b8,'h_banana'))):
        x=-25.5+i*2.7;y=G(k,x+1.2,3.4)+.05
        with at_(k,x,y,2.4):
            k.box(.1,-.4,0,2.4,.8,1.3,REDB if i%2 else P(0x9a2430,.8),f='fkrlt')
            for j in range(4):k.box(.15+j*.56,.8,.1,.65+j*.56,1.05,1.2,P_(['h_tomato','h_cauli','h_banana','crate'][(i+j)%4],.35),f='fkrlt')
            k.quad((.05,1.1,.02),(2.45,1.1,.02),(2.45,2.2,.02),(.05,2.2,.02),{**P_(['cloth1','shop12','cloth5','shop9'][i],.6,.8),'na':1})
            for u in(.1,2.4):
                for v in(0,1.5):k.tube([(u,-.3,v),(u,2.45 if v==0 else 2.2,v)],.03,STEEL,5)
            k.quad((-.1,2.15,1.9),(2.6,2.15,1.9),(2.6,2.6,-.2),(-.1,2.6,-.2),P(c,.8),two=True);k.quad((-.1,1.9,1.9),(2.6,1.9,1.9),(2.6,2.15,1.9),(-.1,2.15,1.9),P(c,.8),two=True)
            k.box(1.1,2.2,.8,1.3,2.3,1.0,M(PL,0xffffff,.5,0,1),f='fkrltb');k.solidbox(0,0,2.5,1.3,1.1)
def shrub(k,x,z,y,rgb,n=6,r=.5):leaves(k,x,y+r*.7,z,r,'leafA',n,rgb)
def garden(k):
    k.cur=('garden',0)
    for a in range(6):   # way of white slabs from the gate up the slope
        z=-2.6-a*3.2;V=[(-1.3,z),(1.3,z),(1.3,z-3.0),(-1.3,z-3.0)];k.quad(*[(W(x,q)[0],G(k,x,q)+.07,W(x,q)[1]) for x,q in V],M(CO,0xbab6ac,.9))
    HD=M(GS,0xb9c23a,.95)
    def hedge(x,z0,z1,o=0):
        n=max(1,round((z0-z1)/2))
        for i in range(n):
            z=z0-(z0-z1)*(i+1)/n;y=G(k,x+.3,z+1)-.1
            with at_(k,x,y,z):k.box(0,-.4,0,.7,.55,(z0-z1)/n+.02,HD,.08,f='frlkt')
            with k.level(1):X,Z=W(x+.35,z+1);leaves(k,X,y+.5,Z,.55,'leafA',3,(235,255,120),.5)
    for x in(-2.4,1.7):hedge(x,-4,-21)
    for x in(-4.6,-6.6):hedge(x,-11,-20)
    for i in range(12):
        s=-1 if i%2 else 1;X,Z=W(s*(3.1+.5*(i%3)),-5-i*1.35) if s<0 or i>9 else W(-3.3,-5-i*1.35);leaves(k,X,k.g(X,Z)+.5,Z,.55,'g_bougain' if i%3 else 'leafA',5,(255,130,110) if i%3 else (190,220,150))
    # white shrine with a pyramid roof on a lattice plinth
    y=G(k,-8.6,-14)+.3
    with at_(k,-10,y,-13):k.box(-.6,-1,-3.2,3.2,.5,.6,WH,f='fkrlt');k.solidbox(-.6,-3.2,3.2,.6,3.5);k.box(0,.5,-2.6,2.6,2.7,0,WH,f='fkrlt');k.quad((.85,.5,.01),(1.75,.5,.01),(1.75,2.1,.01),(.85,2.1,.01),WOOD);k.box(-.2,2.7,-2.8,2.8,2.85,.2,WH,f='fkrltb');[k.tri(A,B,(1.3,4.4,-1.3),P(0xd6d3ca,.85)) for A,B in(((-.1,2.85,.1),(2.7,2.85,.1)),((2.7,2.85,.1),(2.7,2.85,-2.7)),((2.7,2.85,-2.7),(-.1,2.85,-2.7)),((-.1,2.85,-2.7),(-.1,2.85,.1)))]
    # letters with a heart, beside the way (project's notes of photos in the park)
    y=G(k,-6,-7.5)+.25
    with at_(k,-9.6,y,-9.6):k.box(-.1,-.8,-.3,5.6,.1,.3,WL,f='fkrlt');k.quad((0,.1,.05),(5.5,.1,.05),(5.5,1.75,.05),(0,1.75,.05),{**M(AT,0xffffff,.6,0,.5,'m_flove'),'na':1},two=True);k.solidbox(0,-.3,5.5,.3,1.5)
def build(k):
    k.hide=[(-678,-470),(-686,-453)];Q=lambda *V:[c for v in V for c in W(*v)]
    k.clear=[Q((-28,1.2),(35,1.2),(35,18.6),(-28,18.6)),Q((-15,-10),(35,-10),(35,3),(-15,3)),Q((-10.5,-21.5),(4,-21.5),(4,2),(-10.5,2))]
    pave(k);pink(k);gate(k)
    k.cur=('walls',0);wallrow(k,2.9,21.5,-.6);wallrow(k,-27,-14,-.6,False)
    k.cur=('walls',0)
    for x in(9,24):   # clipped round shrubs on a stem, cycads
        X,Z=W(x,.4);y=G(k,x,.4)+.3
        if x<20:k.tube([(X,y,Z),(X,y+2.0,Z)],.12,WOOD,6);[leaves(k,X+a,y+2.6+b,Z+c,1.05,'leafA',7,(170,215,130),.75) for a,b,c in((-.7,0,-.5),(.7,.1,.5),(0,.45,0))]
    grey(k);stalls(k);garden(k)
