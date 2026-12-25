"""Hatbazar on Amarpath as Street View shows it (July 2024, docs/streetview_butwal.json): the long two-storey market block of old concrete with a continuous balcony, red pillar stubs, blue shop boards and three steps along
the whole front, a third storey at its north part; across the road a row of low shops under one rusty tin roof and a long cream three-storey house behind. The west side (Hatbazar Line) was not seen: plain shutters there."""
from parts import *
CENTRE=(22,-555)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
OLD=M(CO,0xaaa294,.95);OLD2=M(CO,0x8f877a,.95);WALL=P(0xd9d3c4,.88);REDP=P(0xb0402f,.75);SLAB=P(0x94503c,.8);CRM=P(0xe3d6a4,.85);BRNF=P(0x5a3a28,.7);TIN=M(CI,0x8a5a45,.8,.05);TIN2=M(CI,0x9a8d80,.75,.1);TARP=[P(0x4b4173,.85),P(0x7d8a86,.85),P(0x2b56a8,.8),P(0x6f8f3c,.85)]
def tarp(k,x0,x1,y,z,m,out=1.2,drop=1.0):
    """a cloth hung slanting from the balcony against the sun"""
    n=4
    for i in range(n):
        a,b=i/n,(i+1)/n;f=lambda t:(y-drop*t-.12*math.sin(t*3.14),z+out*t)
        for A,B,s in((f(a),f(b),1),):k.quad((x0,B[0],B[1]),(x1,B[0],B[1]),(x1,A[0],A[1]),(x0,A[0],A[1]),mul(m,1-.1*(i%2)),two=True)
    for x in(x0+.1,x1-.1):k.tube([(x,y-drop,z+out),(x-.1,y+.1,z+.1)],.01,DARK,3,False)
def steps(k,W,y0,z,gmin,n=3,rise=.18,run=.34):
    m=max(n,int(math.ceil((y0-gmin)/rise)))
    for i in range(m):
        t=y0-rise*(i+1);a=z+run*i;k.box(0,t-.45,a,W,t,a+run,OLD2 if i%2 else OLD,f='frlt');k.solidbox(0,a,W,a+run,rise,t-rise) if False else k.solid([(0,a),(W,a),(W,a+run),(0,a+run)],t-.4,.4)
def block(k,name,S,N,dep,shops,upper,tall=0):
    """S,N = south and north corner of the front; shops: bay -> (picture, board, cloth); upper: bay -> board over n bays"""
    S,N=np.array(S,float),np.array(N,float);t=N-S;W=np.linalg.norm(t);t/=W;yaw=math.atan2(-t[1],t[0]);nb=round(W/4.15);b=W/nb;nz=np.array([-t[1],t[0]])
    if nz[0]<0:nz=-nz
    G=[k.g(*(S+t*W*q+nz*o)) for q in np.linspace(0,1,9) for o in(1.5,3)];y0=max(G)+.42;OUT=1.35;F1=3.5;F2=7.25;F3=10.9
    with k.at(S[0],y0,S[1],yaw):
        k.cur=(name,0);k.solid([(0,0),(W,0),(W,-dep),(0,-dep)],y0-1.5,F2+1.5)
        if tall:k.solid([(W-tall*b if False else 0,0),(tall*b,0),(tall*b,-dep),(0,-dep)],y0+F2,F3-F2)
        # plinth, steps
        k.box(0,-.9,0,W,0,1.55,OLD,f='frlt');k.solid([(0,0),(W,0),(W,1.55),(0,1.55)],y0-1,1.0);steps(k,W,0,1.55,min(G)-y0) if False else None
        m=max(3,int(math.ceil((y0-min(G))/.18)))
        for i in range(m):
            q=-.18*(i+1);a=1.55+.34*i;k.box(0,q-.5,a,W,q,a+.34,OLD2 if i%2 else OLD,f='frlt');k.solid([(0,a),(W,a),(W,a+.34),(0,a+.34)],y0+q-.5,.5)
        f=Face(k,W,WALL);g=Face(k,W,WALL)
        for i in range(nb):
            a=i*b;s=shops.get(i);k.cur=(name+str(i//4),0)
            if s:f.shop(a+.22,b-.44,s[0],2.75,dep=2.2,y=.02)
            else:f.shop(a+.22,b-.44,None,2.8,y=.02)
            if s and s[1]:board(k,a+.1,F1-.32,b-.2,.86,OUT+.02,s[1],.08,.3,-.12)
            if s and len(s)>2 and s[2] is not None:tarp(k,a+.1,a+b-.1,F1-.45,OUT-.2,TARP[s[2]],1.0,.95)
            if s and s[0] in(1,8,15):   # clothes hung in front of the shop, right under the balcony
                with k.level(1):
                    k.tube([(a+.2,F1-.62,OUT-.25),(a+b-.2,F1-.62,OUT-.25)],.014,STEEL,4,False)
                    for j in range(7):
                        x=a+.3+j*(b-.7)/6.6
                        if 2<j<5 and k.R()<.8:continue
                        c=['cloth0','cloth2','cloth5','cloth1','cloth7','cloth3'][int(k.R(0,6))];h=k.R(.75,1.15);k.quad((x,F1-.64-h,OUT-.25+k.R(-.06,.06)),(x+.42,F1-.64-h,OUT-.25),(x+.42,F1-.64,OUT-.25),(x,F1-.64,OUT-.25),{**P_(c,.1,.9),'na':1},two=True)
                    if k.R()<.7:
                        with k.at(a+k.R(.6,b-1.2),0,.75,k.R(-.4,.4)):   # clothes stand on the plinth
                            k.tube([(-.5,1.45,0),(.5,1.45,0)],.015,STEEL,4,False);[k.tube([(q,0,0),(q,1.45,0)],.015,STEEL,4,False) for q in(-.48,.48)]
                            for j in range(5):k.quad((-.45+j*.18,.5,-.18),(-.3+j*.18,.5,.18),(-.3+j*.18,1.42,.18),(-.45+j*.18,1.42,-.18),{**P_('cloth%d'%[0,2,5,1,7][(i+j)%5],.1,.9),'na':1},two=True)
            # pillars: at the front edge of the plinth none; at the wall line
            k.cur=(name+str(i//4),0)
            # upper floor: shutters or windows behind the balcony
            for lv,(ya,yb) in enumerate(((F1,F2),(F2,F3))[:2 if i<tall else 1]):
                q=k.R()
                if q<.62:g.h.append((a+.3,a+b-.3,ya+.05,ya+2.7));k.reveal(a+.3,a+b-.3,ya+.05,ya+2.7,.12,WALL);k.quad((a+.3,ya+.05,-.1),(a+b-.3,ya+.05,-.1),(a+b-.3,ya+2.7,-.1),(a+.3,ya+2.7,-.1),P_('shutter',0,.6,(190,196,200)));k.box(a+.2,ya+2.7,-.02,a+b-.2,ya+3.05,.28,P(0x77838a,.6),f='frlb')
                elif q<.8:g.win(a+.5,ya+.9,b-1.0,1.7,'win2',DARK,4,sill=False);
                else:g.h.append((a+.7,a+1.7,ya+.05,ya+2.3));k.reveal(a+.7,a+1.7,ya+.05,ya+2.3,.14,WALL);k.quad((a+.7,ya+.05,-.12),(a+1.7,ya+.05,-.12),(a+1.7,ya+2.3,-.12),(a+.7,ya+2.3,-.12),P(0x5e4632,.7));g.win(a+2.1,ya+.9,1.5,1.4,'win',BRNF,2)
        f.done(-1,F1);k.wall(W,F1,F2,[h for h in g.h if h[2]<F2-.1],WALL,0,0)
        # slabs with a mossy parapet, red stubs, red-brown roof edge
        k.cur=(name,0)
        L=[(F1,0,W),(F2,0,tall*b)] if tall else [(F1,0,W)]
        for y,x0,x1 in L:
            if y==F1:k.box(x0,y-.18,0,x1,y,OUT,OLD,f='frltb');k.box(x0,y,OUT-.12,x1,y+.55,OUT,OLD2,f='fkrlt');k.solid([(x0,OUT-.14),(x1,OUT-.14),(x1,OUT),(x0,OUT)],y0+y,.75);k.solid([(x0,0),(x1,0),(x1,OUT),(x0,OUT)],y0+y-.18,.18)
            else:
                k.box(x0,y-.2,0,x1,y,OUT,WALL,f='frltb')
                with k.level(1):
                    for h in(.35,.7,1.05):k.tube([(x0,y+h,OUT-.08),(x1,y+h,OUT-.08)],.022,BRNF,4,False)
                    for j in range(int((x1-x0)/1.4)+1):k.box(x0+j*1.4,y,OUT-.1,x0+j*1.4+.04,y+1.05,OUT-.06,BRNF,f='fkrl')
        for i in range(nb+1):
            x=min(W-.36,max(0,i*b-.18));k.box(x,F1-.18,OUT-.3,x+.34,F1+1.15,OUT+.04,REDP,f='fkrlt')
        for y,x0,x1 in([(F2,tall*b,W),(F3,0,tall*b)] if tall else [(F2,0,W)]):
            # the roof slab juts out, its edge red-brown, a sloping beam under it at every bay
            k.quad((x0,y+.02,OUT+.2),(x1,y+.02,OUT+.2),(x1,y+.3,-.1),(x0,y+.3,-.1),OLD2);k.quad((x0,y-.12,-.0),(x1,y-.12,-.0),(x1,y-.16,OUT+.2),(x0,y-.16,OUT+.2),WALL);k.box(x0,y-.16,OUT+.14,x1,y+.04,OUT+.22,SLAB,f='frltb')
            k.quad((x0,y+.3,-.1),(x1,y+.3,-.1),(x1,y+.3,-dep),(x0,y+.3,-dep),OLD2)
            for i in range(int(round(x0/b)),int(round(x1/b))+1):
                x=min(W-.3,max(.0,i*b-.14));V=[(x,y-.12,0),(x,y-.12,OUT+.1),(x,y-.3,OUT+.1),(x,y-.75,0)]
                for q,o in((0,1),(.26,-1)):R=[(a_+q,b_,c_) for a_,b_,c_ in V];k.quad(*(R if o<0 else R[::-1]),WALL,two=True)
                k.quad((x,y-.75,0),(x+.26,y-.75,0),(x+.26,y-.3,OUT+.1),(x,y-.3,OUT+.1),mul(WALL,.8),two=True)
                with k.level(2):   # rods for a storey that never came
                    [k.tube([(x+q,y+.25,-.4+w),(x+q+.02,y+k.R(.9,1.5),-.4+w)],.012,RUST,3,False) for q in(.04,.2) for w in(0,.2)]
        for i,(n,c,lv) in upper.items():board(k,i*b,F1+2.45+(F2-F1 if lv else 0),n*b,1.05,OUT+.26,c,.1,.3,.1)
        # the other three sides
        H=F3 if tall else F2
        for yw,x,z,w,h in((math.pi/2,W,0,dep,F2),(-math.pi/2,0,-dep,dep,H)):
            with k.at(x,0,z,yw):
                f=Face(k,w,WALL);[f.win(1.6+j*4,F1*q+1,1.4,1.4,fr=BRNF) for j in range(int(w//4.2)) for q in range(1,2+(h>8))];f.done(-1,h+.3);k.box(0,F1-.2,-.02,w,F1,.05,OLD,f='ftb')
        with k.at(W,0,-dep,math.pi):
            f=Face(k,W,mul(WALL,.94))
            for i in range(nb):
                f.shop(i*b+.4,b-.8,None,2.6,y=.02);u=(nb-1-i)<tall
                for q in range(1,3 if u else 2):f.win(i*b+1.1,q*3.6+.9,1.5,1.4,'win' if i%3 else 'curtain',BRNF)
            f.done(-1,F2+.3);k.box(0,F1-.25,-.02,W,F1-.05,.7,OLD,f='frltb')
            if tall:
                z=W-tall*b;k.quad((z,F2+.3,0),(W,F2+.3,0),(W,F3+.3,0),(z,F3+.3,0),mul(WALL,.94))
        if tall:
            with k.at(tall*b,0,0,math.pi/2):k.quad((0,F2+.3,0),(dep,F2+.3,0),(dep,F3+.3,0),(0,F3+.3,0),WALL)
            with k.at(0,0,0,0):k.wall(tall*b,F2,F3+.02,[h for h in g.h if h[2]>F2-.1],WALL,0,0)
        with k.level(1):   # tanks, plants on the balcony, an air conditioner
            for x in(W*.18,W*.55,W*.83):tank(k,x,-dep*.6,(F3 if x<tall*b else F2)+.3,0x1c1d20 if x>W/2 else 0x2d56a0)
            for x in(9.4,10.2,W-14,W-22):k.lathe([(.12,F1+.55),(.17,F1+.85)],M(PL,0xa14d2c,.9),6,x,OUT-.06);leaves(k,x,F1+1.05,OUT-.06,.34,'leafA',4)
    return y0
def row(k):
    """low shops under one tin roof on a dark plinth, east side"""
    k.cur=('row',0);x0,z0,z1=32.4,-534.4,-567;W=z0-z1;n=9;b=W/n;y0=max(k.g(x0-1,z) for z in np.linspace(z1,z0,8))+.45;dep=6.6
    S={0:(15,None),1:(10,'m_hair'),2:(10,None),3:(3,'m_g7'),4:(12,'m_khaja'),5:(5,None),6:(0,'m_g4'),7:(4,'m_g5'),8:(3,None)}
    with k.at(x0,y0,z1,-math.pi/2):
        put(k,W,dep,3.2);k.box(0,-1,0,W,0,1.5,OLD2,f='frlt');k.solid([(0,0),(W,0),(W,1.5),(0,1.5)],y0-1,1);k.box(0,-1,1.5,W,-.22,1.86,OLD,f='frlt');k.solid([(0,1.5),(W,1.5),(W,1.86),(0,1.86)],y0-1,.78)
        f=Face(k,W,P(0x7d8a90,.8))
        for j in range(n):
            i=n-1-j;a=j*b;s=S[i];k.cur=('row'+str(j//3),0)
            f.shop(a+.15,b-.3,s[0] if i not in(0,5) else None,2.45,dep=2.4,y=.02)
            for x in(a+.02,):k.box(x-.05,0,1.3,x+.05,2.7,1.4,STEEL,f='fkrl')
            m=TIN if i%4 else TIN2;w=k.R(-.04,.04)
            nn=2;[k.quad((a+b*q/nn,2.62+w,1.95),(a+b*(q+1)/nn,2.62+w,1.95),(a+b*(q+1)/nn,3.55+w,-dep*.35),(a+b*q/nn,3.55+w,-dep*.35),mul(m,k.R(.85,1.1)),two=True) for q in range(nn)]
            k.quad((a+b,2.7,-dep-.3),(a,2.7,-dep-.3),(a,3.55+w,-dep*.35),(a+b,3.55+w,-dep*.35),mul(m,k.R(.8,1)),two=True)
            if s[1]:
                w2=b+1.4 if s[1]=='m_hair' else b-.3;board(k,a+.1,2.72,w2,1.35 if s[1]=='m_hair' else .85,1.9,s[1],.08,.35,.1)
            if i in(2,4):
                with k.level(1):   # glass counter with fried snacks
                    k.box(a+.5,0,.35,a+2.1,.75,.95,P(0xc9372c,.5),f='fkrlt');k.box(a+.52,.75,.38,a+2.08,1.45,.92,P_('snack',.4,.2),f='fkrl');k.box(a+.5,1.45,.35,a+2.1,1.5,.95,STEEL,f='fkrlt')
            if i in(6,7,8):
                with k.level(1):
                    for q in range(4):
                        with k.at(a+.35+q*.78,0,.8,k.R(-.2,.2)):k.lathe([(.26,0),(.3,.12),(.27,.4),(.2,.46)],P_('sack',0,.95),8);k.lathe([(.22,.42),(.02,.52)],P_(['h_tomato','h_cauli','h_banana'][(q+i)%3],0,.8),8)
        f.done(-.9,2.75)
        with k.level(1):
            with k.at(b*7.6,0,1.15,.35):k.quad((-.5,.05,0),(.5,.05,0),(.5,.85,-.12),(-.5,.85,-.12),P_('m_hair2',.1),two=True)
        for yw,x,z,w in((math.pi/2,W,0,dep),(-math.pi/2,0,-dep,dep),(math.pi,W,-dep,W)):
            with k.at(x,0,z,yw):f=Face(k,w,mul(P(0xa8a294,.9),.95));f.done(-.9,2.75)
    # painted kerb: yellow and black
    kerb(k,[(x0-3.3,z) for z in np.linspace(z0,z1,6)],P(0xe0b21e,.7),P(0x1d1d1f,.7),.2,.26,.6,None,False,0)
def cream(k):
    k.cur=('cream',0);S,N=np.array((43.9,-558.2)),np.array((42.2,-577.4));t=N-S;W=np.linalg.norm(t);t/=W;y0=k.g(41,-567)
    # front faces west: local +x goes south
    with k.at(N[0],y0,N[1],math.atan2(t[1],-t[0])):
        d=10.4;H=10.6;put(k,W,d,H)
        for yw,x,z,w in((0,0,0,W),(math.pi/2,W,0,d),(-math.pi/2,0,-d,d),(math.pi,W,-d,W)):
            with k.at(x,0,z,yw):
                f=Face(k,w,CRM);n=int(w//2.6)
                for q in range(3):
                    for i in range(n):f.win((w-n*2.6)/2+i*2.6+.6,q*3.45+1.0,1.25,1.4,'win' if (i+q)%3 else 'curtain',BRNF,2,hood=False)
                    k.box(0,q*3.45+3.12,-.02,w,q*3.45+3.3,.06,mul(CRM,.85),f='ftb')
                f.done(-.8,H)
        k.box(-.7,H,-d-.7,W+.7,H+.16,.7,SLAB,f='fkrltb');roofbox=[(0,0),(W,0)];k.box(W-4.6,H+.16,-6.5,W-.6,H+2.7,-2.4,CRM,f='fkrlt');tank(k,W-2.6,-4.4,H+2.7,0x1c1d20);k.box(W-3.2,H+1.0,-2.42,W-2.2,H+2.1,-2.36,P_('win',.1),f='f')
def ground(k,L,m,lift=.045,step=2.0,tint=.12):
    """a skin over the ground between two lines given as (z, x west, x east), so that the street is as wide as it really is"""
    Z=[r[0] for r in L];z=min(Z);n=max(1,round((max(Z)-z)/step));Z0=sorted(L)
    f=lambda z,c:float(np.interp(z,[r[0] for r in Z0],[r[c] for r in Z0]))
    for i in range(n):
        a,b=z+(max(Z)-z)*i/n,z+(max(Z)-z)*(i+1)/n;w=max(1,round((f(a,2)-f(a,1))/step))
        for j in range(w):
            q=lambda z,t:(f(z,1)+(f(z,2)-f(z,1))*t,z);P_=[q(b,j/w),q(b,(j+1)/w),q(a,(j+1)/w),q(a,j/w)];k.quad(*[(x,k.g(x,zz)+lift,zz) for x,zz in P_],m)
def build(k):
    k.hide=[(15,-525),(8,-589),(35,-546),(47,-570)];k.clear=[[24,-483,29,-483,20,-556,15,-556],[10,-611,14,-611,21,-558,16,-558],[20,-531,41,-531,41,-569,17,-569]]
    A={0:(3,'m_g7'),1:(0,'m_g4'),2:(5,'m_g3',0),3:(7,'m_g3'),5:(1,'m_g2'),6:(2,'m_g1',2),7:(8,'m_g0'),8:(4,'m_g5',3),9:(15,None,0),10:(5,'m_g3',0),12:(1,'m_bhatta'),13:(8,'m_inlook'),14:(15,'m_binit'),15:(1,'m_mana'),16:(8,None,1)}
    block(k,'west',(24.0,-484),(15.0,-554),10.2,A,{11:(1.35,'m_mirror',0),13:(.9,'m_coll',0),15:(1.5,'m_btl',0),4:(1,'m_g6',0)})
    B={0:(1,'m_g2',1),1:(8,None),2:(15,'m_g0'),3:(1,'m_g2'),5:(2,'m_g1'),6:(3,'m_g7',2),7:(0,'m_g4'),9:(5,'m_g3'),10:(6,'m_g6'),11:(4,'m_g5',3)}
    block(k,'west2',(16.2,-559),(10,-610),11.6,B,{5:(1.3,'m_g0',0)},tall=4)
    row(k);cream(k)
    # Amarpath is as wide as the whole gap here: worn tarmac up to the painted kerb, slabs behind it
    k.cur=('ground',0);ground(k,[(-532,22,29.0),(-546,20.5,29.0),(-558,18.5,29.0),(-568,17.4,29.0)],M(AS,0x8b8782,.95));ground(k,[(-534.4,29.2,30.7),(-567,29.2,30.7)],M(PV,0xb3aa9c,.9),.2)
