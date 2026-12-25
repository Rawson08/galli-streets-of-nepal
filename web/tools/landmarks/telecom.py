"""Amarpath between the crossing at z -435 and Hatbazar as Street View shows it (July 2024, docs/streetview_butwal.json): east side the long light blue wall of the telecom office with dark blue posts and a row of blue banners on top, its
blue gate, tall royal palms, the white two-storey office with blue bands, the blue house with the round grey tower and a steel mast, a grey hall with a red roof edge; west side the walled sports ground with a round tin roof on steel arches,
a pavilion, an old two-storey market block and the mouth of the Hatbazar lane with yellow and blue cloths hung across it and a fruit stand."""
from parts import *
from hat import tarp,ground,TARP
CENTRE=(45,-478)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
BLU=P(0x7cb8ea,.85);BLD=P(0x3c54b0,.8);WHI=P(0xeceae2,.85);BAND=P(0x3c5fa8,.75);DAMP=P(0x8d8c86,.95);OLDW=P(0xcfcac0,.95);RED=P(0xa83a2c,.8);GREY=M(CI,0x8d939b,.75,.1);GRW=P(0x9a9ea3,.9);CLAD=P(0xb9bcc0,.45,metal=.25);SKY=P(0x4a90d4,.8)
PAV=M(PV,0xb3aa9c,.9);KY=P(0xe0b21e,.7);KB=P(0x1d1d1f,.7);TIN=M(CI,0x6f7a72,.7,.15);PIPE=P(0x59606a,.5,metal=.5);FR=P(0xf0efe8,.6);CLOY=P(0xe8b400,.85);CLOB=P(0x2b63c0,.85);TURQ=P(0x6cc9ae,.85);IRW=P(0xe9e7df,.6)
def line(A,B):
    A,B=np.array(A,float),np.array(B,float);t=B-A;L=float(np.linalg.norm(t));return L,math.atan2(-t[1],t[0])
WX=lambda z:36.5+(z+517)*8.6/77.5      # the blue wall
KX=lambda z:WX(z)-5.4                  # the kerb before it
def along(k,A,B,step,fn,h=2.3,thick=.24,solid=True):
    """walls that follow the ground: fn(i,L) draws one piece in its own frame (front +z)"""
    L,yaw=line(A,B);n=max(1,round(L/step));A=np.array(A,float);t=(np.array(B,float)-A)/L;l=L/n
    for i in range(n):
        a=A+t*l*i;y=min(k.g(*a),k.g(*(a+t*l)))
        with k.at(a[0],y,a[1],yaw):
            fn(i,l,max(k.g(*a),k.g(*(a+t*l)))-y)
            if solid:k.solid([(0,0),(l,0),(l,-thick),(0,-thick)],y-.5,h+.5)
def compound(k):
    """blue wall with the gate, facing west; pieces run from north to south"""
    cells=['m_tb0','m_tb1','m_tb2','m_tb1','m_tb0','m_tb2','m_tb3']
    def piece(i,l,d):
        k.cur=('bwall'+str(int((k.world(0,0,0)[2]+517)//20)),0)
        k.box(0,-.6,-.2,l,2.3,0,mul(BLU,k.R(.88,1.04)),f='fkrlt');k.box(-.18,-.6,-.28,.18,2.42,.09,BLD,f='fkrlt');k.box(0,-.6,0,l,.34+d,.05,DAMP,f='ft')
        # damp stains and torn bits of paper
        with k.level(1):
            if k.R()<.45:x=k.R(.5,l-.9);y=k.R(1.1,1.5);k.quad((x,y,.012),(x+.3,y+.02,.012),(x+.28,y+.42,.012),(x+.02,y+.4,.012),P(0xc9cdc9,.95))
            for q in range(6):x=k.R(.2,l-.3);w=k.R(.05,.16);h=k.R(.3,1.1);k.quad((x+w*.3,2.29-h,.011),(x+w*.6,2.29-h,.011),(x+w,2.29,.011),(x,2.29,.011),mul(BLU,k.R(.6,.75)))
            for w,x in((l/2-.06,.03),(l/2-.06,l/2+.03)):
                c=cells[(i*2+(x>1)+int(k.R(0,2)))%7];s=k.R(-.05,.05);k.quad((x,2.32+s,.05),(x+w,2.32-s,.05),(x+w,3.28-s,.0),(x,3.28+s,.0),P_(c,.05,.6),two=True)
            k.tube([(.02,2.3,-.02),(.02,3.35,-.02)],.025,PIPE,4,False)
    zg0,zg1=-484.6,-478.6
    along(k,(WX(-516),-516),(WX(zg0),zg0),3.15,piece);along(k,(WX(zg1),zg1),(WX(-447),-447),3.15,piece)
    def fence(i,l,d):
        k.cur=('bwall3',0);k.box(0,-.6,-.2,l,1.35,0,mul(BLU,k.R(.85,1)),f='fkrlt');k.box(-.15,-.6,-.26,.15,2.3,.07,BLD,f='fkrlt');k.box(0,-.6,0,l,.3+d,.05,DAMP,f='ft')
        n=int(l/.16);[k.box(q*l/n,1.35,-.12,q*l/n+.025,2.25,-.09,P(0x5a4a3a,.8,metal=.3),f='fkrl') for q in range(n)];k.box(0,2.1,-.13,l,2.14,-.08,P(0x5a4a3a,.8),f='fkrltb')
    along(k,(WX(-447),-447),(WX(-440),-440),3.0,fence)
    # the gate: two high posts, a double leaf with bars on top, a small open door on the south side
    k.cur=('gate',0);A=(WX(zg0),zg0);L,yaw=line(A,(WX(zg1),zg1));y=k.g(WX(-481.5)-.4,-481.5)
    with k.at(A[0],y,A[1],yaw):
        for x in(-.05,4.05,L-.45):
            k.box(x,-.5,-.4,x+.5,2.75,.1,BLD,f='fkrlt');k.solidbox(x,-.4,x+.5,.1,2.7)
        for s,a in((0,.48),(1,2.27)):   # leaves
            k.box(a,.12,-.16,a+1.76,1.45,-.1,mul(BLU,.92),f='fkrlt');k.box(a,1.45,-.17,a+1.76,1.53,-.09,BLD,f='fkrltb');k.box(a,2.32,-.17,a+1.76,2.38,-.09,BLD,f='fkrltb')
            for q in range(12):k.box(a+.03+q*.15,1.5,-.145,a+.06+q*.15,2.34,-.115,BLD,f='fkrl')
            k.box(a,.12,-.18,a+.07,2.4,-.08,BLD,f='fkrl');k.box(a+1.69,.12,-.18,a+1.76,2.4,-.08,BLD,f='fkrl')
        k.quad((2.4,1.1,-.08),(3.3,1.1,-.08),(3.3,1.42,-.08),(2.4,1.42,-.08),P_('m_tnop',.03));k.solid([(.45,-.1),(4.1,-.1),(4.1,-.2),(.45,-.2)],y-.3,2.7)
        with k.at(L-.4,0,-.15,-1.2):k.box(-1.0,.1,-.03,0,1.5,.03,mul(BLU,.92),f='fkrltb');[k.box(-1.0+q*.16,1.5,-.015,-.97+q*.16,2.3,.015,BLD,f='fkrl') for q in range(7)]
        # guard's hut with a pointed tin roof behind the wall
        with k.at(L+1.4,0,-2.0):
            k.box(-1,-.4,-1,1,2.5,1,WHI,f='fkrl');k.quad((-.6,1.1,1.02),(.6,1.1,1.02),(.6,2.1,1.02),(-.6,2.1,1.02),P_('win',.5,.2));k.solid([(-1,-1),(1,-1),(1,1),(-1,1)],y-.5,3)
            C=[(-1.5,2.5,1.5),(1.5,2.5,1.5),(1.5,2.5,-1.5),(-1.5,2.5,-1.5)];[k.tri(C[i],C[(i+1)%4],(0,3.5,0),P(0xb9bec2,.6,metal=.2)) for i in range(4)]
            [k.tri(C[(i+1)%4],C[i],(0,3.45,0),P(0x7f8488,.8)) for i in range(4)]
    # signs of the parking place, painted on the wall
    for z in(-505,-472):
        L,yaw=line((WX(z),z),(WX(z+2),z+2))
        with k.at(WX(z),k.g(WX(z)-.4,z),z,yaw):k.quad((0,1.45,.03),(1.7,1.45,.03),(1.7,2.15,.03),(0,2.15,.03),P_('m_tpark',.05))
    # paving with the painted kerb; it dips at the gate
    k.cur=('pave',0);ground(k,[(z,KX(z)+.1,WX(z)-.02) for z in np.linspace(-517,-440,14)],PAV,.05,2.0)
    for a,b in((-517,-486),(-477.5,-440)):kerb(k,[(KX(z),z) for z in np.linspace(a,b,9)],KY,KB,.24,.26,.6,None,False,0)
    ground(k,[(-485,WX(-485),58),(-478.4,WX(-478.4),58)],M(CO,0x9a958b,.95),.06,2.0);ground(k,[(-498,52,60.4),(-466,55,61.4)],M(CO,0x9a958b,.95),.05,2.2)
    # no parking plate on a post at the road, a street lamp with a solar panel
    x=KX(-452)+.5;y=k.g(x,-452)
    with k.at(x,y,-452,-math.pi/2):k.tube([(0,-.2,0),(.05,2.1,0)],.03,RUST,5,False);k.lathe([(0,0),(.36,.0)],RED,14) if False else None;k.quad((-.36,1.9,.04),(.36,1.9,.04),(.36,2.62,.04),(-.36,2.62,.04),P_('m_tnp',.05),two=True)
    for z in(-459,-488,-511):
        x=KX(z)+1.2;y=k.g(x,z)
        with k.at(x,y,z,-math.pi/2):k.tube([(0,-.3,0),(0,6.6,0)],.075,PIPE,6);k.tube([(0,6.1,0),(0,6.7,1.3)],.04,PIPE,5);k.box(-.14,6.62,1.1,.14,6.72,1.75,P(0xd9dcde,.5),f='fkrlt');k.quad((-.12,6.61,1.72),(.12,6.61,1.72),(.12,6.61,1.15),(-.12,6.61,1.15),P(0xfff2d8,.4,em=1.6),two=True);k.quad((-.8,6.8,.3),(.8,6.8,.3),(.8,7.3,-.6),(-.8,7.3,-.6),P(0x1d2a44,.25,metal=.3),two=True);k.solid([(-.1,-.1),(.1,-.1),(.1,.1),(-.1,.1)],y,3)
    # royal palms: seen at these spots (grey straight stems, tall)
    # planted by the trees' data (one royal palm model for the town): z -486.8 11 m, -477.6 12.5, -472.5 12, -466 12.8, -455 12.5, x WX(z)+3.4
    for z in(-469,-462,-458.5,-450.5,-492):   # clipped trees behind the wall
        x=WX(z)+2.4;y=k.g(x,z);k.tube([(x,y-.2,z),(x,y+2,z)],.09,WOOD,5,False)
        for q,r in((2.3,1.15),(3.2,1.05),(4.1,.75)):leaves(k,x,y+q,z,r,'leafA',6)
    x,z=WX(-487.5)-.7,-487.4;leaves(k,x,k.g(x,z)+1.7,z,1.5,'leafA',9);leaves(k,x-.3,k.g(x,z)+.8,z-1,1.1,'leafA',7)   # the round bush over the wall at the gate
def office(k):
    """white, two storeys, blue bands, two grey slatted panels, a balcony over the door"""
    k.cur=('office',0);N,S=(59.6,-499.5),(62.9,-470.5);W,yaw=line(N,S);y=max(k.g(59,-499),k.g(62,-471),k.g(61,-485))+.35;d=10.5;H=7.2
    with k.at(N[0],y,N[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'f'),(math.pi/2,W,0,d,'s'),(-math.pi/2,0,-d,d,'n'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,WHI);n=round(w/2.9);b=w/n
                for i in range(n):
                    a=i*b;pan=kind=='f' and i in(3,7)
                    for q in(0,1):
                        if pan:continue
                        if kind=='f' and i==5 and q==0:f.h.append((a+.5,a+2.3,.0,2.5));k.reveal(a+.5,a+2.3,0,2.5,.5,WHI);k.quad((a+.5,0,-.5),(a+2.3,0,-.5),(a+2.3,2.5,-.5),(a+.5,2.5,-.5),P_('win2',.6,.2));continue
                        f.win(a+.55,q*3.4+1.0,b-1.1,1.35,'win' if (i+q)%3 else 'curtain',P(0x3a3f48,.6),2,ac=(i+q)%4==2 and kind!='f')
                    if pan:
                        k.box(a+.15,0,0,a+b-.15,H-.3,.12,GRW,f='frl')
                        with k.level(1):
                            for j in range(26):k.box(a+.15,.15+j*.26,.12,a+b-.15,.27+j*.26,.17,CLAD,f='ftb')
                f.done(-.7,H);k.box(-.06,3.05,-.02,w+.06,3.35,.09,WHI,f='ftb');k.box(-.12,H-.35,-.02,w+.12,H+.35,.18,BAND,f='fkrltb');k.box(-.06,-.7,-.02,w+.06,.12,.06,BAND,f='ft')
        with k.level(0):
            a=5*W/round(W/2.9);k.box(a-2.8,3.2,0,a+5.6,3.4,1.9,WHI,f='frltb');k.box(a-2.8,3.4,1.8,a+5.6,4.2,1.9,P(0xd8d6cd,.8),f='fkrlt')
            for x in(a-2.5,a+5.2):k.box(x,-.4,1.5,x+.26,3.2,1.76,WHI,f='fkrl')
            for i in range(9):leaves(k,a-2.4+i*.95,4.35,1.75,.3,'leafA',4)
        k.quad((0,H+.1,0),(W,H+.1,0),(W,H+.1,-d),(0,H+.1,-d),M(CO,0xa9a49a,.95));tank(k,W*.7,-d*.6,H+.1);tank(k,W*.76,-d*.6,H+.1);k.box(W*.3,H,-7,W*.3+4,H+2.7,-3,WHI,f='fkrlt')
        strip(k,W*.52,2.9,.6) if False else None
def tower(k):
    """the blue house with the round tower clad in grey panels and the office's name on the roof edge"""
    k.cur=('tower',0);N,S=(64.8,-517),(66.4,-503);W,yaw=line(N,S);y=max(k.g(65,-516),k.g(66,-504),k.g(75,-510))+.3;d=10.5;H=14.2;F=3.5
    with k.at(N[0],y,N[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'f'),(math.pi/2,W,0,d,'s'),(-math.pi/2,0,-d,d,'n'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,SKY);n=round(w/3.4);b=w/n
                for i in range(n):
                    if kind=='f' and i in(1,):continue
                    for q in range(4):f.win(i*b+.55,q*F+.95,b-1.1,1.7,'win2' if (i+q)%2 else 'win',WHI,2)
                f.done(-.7,H)
                for q in range(1,4):k.box(-.05,q*F-.05,-.02,w+.05,q*F+.12,.06,WHI,f='ftb')
                k.box(-.7,H-.1,-.02,w+.7,H+1.15,.7,BLD,f='fkrltb')
        k.quad((0,H+.1,0),(W,H+.1,0),(W,H+.1,-d),(0,H+.1,-d),M(CO,0xa9a49a,.95))
        cx=W*.4;R_=2.35;T=17.4;k.solid([(cx+math.cos(a)*R_,.5+math.sin(a)*R_) for a in np.linspace(0,2*math.pi,9)[:-1]],y-.5,T)
        A=np.linspace(0,2*math.pi,21)
        for i in range(20):   # panels: shiny grey, a strip of glass to the street
            a,b=A[i],A[i+1];glass=abs((a+b)/2-math.pi/2)<.32
            for j in range(12):
                y0,y1=j*T/12-(.6 if j==0 else 0),(j+1)*T/12;p=[(cx+math.cos(t)*R_,yy,.5+math.sin(t)*R_) for t,yy in((b,y0),(a,y0),(a,y1),(b,y1))]
                k.quad(*p,P_('win2',.35 if j%3 else .7,.15) if glass and 0<j<11 else mul(CLAD,.9+.12*((i*7+j*3)%5)/4))
        k.lathe([(R_+.06,T),(R_+.06,T+.25),(R_*.8,T+.7),(0,T+1.0)],P(0xa4a8ad,.5,metal=.2),20,cx,.5)
        k.quad((W*.62,H+.12,.72),(W+.6,H+.12,.72),(W+.6,H+1.05,.72),(W*.62,H+1.05,.72),P_('m_ntc',.6))
        with k.at(W,0,0,math.pi/2):k.quad((-.6,H+.12,.72),(6.4,H+.12,.72),(6.4,H+1.05,.72),(-.6,H+1.05,.72),P_('m_ntc',.6))
    k.cur=('mast',0);x,z=74.5,-491.5;lattice(k,x,z,k.g(x,z)-.3,36,3.0,.8,P(0xc9cccd,.6,metal=.3));k.solid([(x-1.6,z-1.6),(x+1.6,z-1.6),(x+1.6,z+1.6),(x-1.6,z+1.6)],k.g(x,z),3)
def hall(k):
    """grey hall of corrugated sheets with a red roof edge and the low annex before it"""
    k.cur=('hall',0);x0,x1,z0,z1=56.5,75,-456.5,-443;y=max(k.g(x,z) for x in(56,75) for z in(-456,-443))+.1;W=z1-z0;d=x1-x0;E=7.4;C=10.6
    with k.at(x0,y,z0,-math.pi/2):   # front to the west
        put(k,W,d,E)
        for z,s in((0,1),(-d,-1)):
            Q=[(0,-.6,z),(W,-.6,z),(W,E,z),(0,E,z)];k.quad(*(Q if s>0 else [Q[1],Q[0],Q[3],Q[2]]),GREY);T=[(0,E,z),(W,E,z),(W/2,C,z)];k.tri(*(T if s>0 else [T[1],T[0],T[2]]),GREY)
        k.quad((W,-.6,0),(W,-.6,-d),(W,E,-d),(W,E,0),GREY);k.quad((0,-.6,-d),(0,-.6,0),(0,E,0),(0,E,-d),GREY)
        k.quad((-.4,E-.2,.4),(W/2,C+.05,.4),(W/2,C+.05,-d-.4),(-.4,E-.2,-d-.4),mul(GREY,1.1),two=True);k.quad((W/2,C+.05,.4),(W+.4,E-.2,.4),(W+.4,E-.2,-d-.4),(W/2,C+.05,-d-.4),mul(GREY,1.1),two=True)
        for a,b in(((-.4,E-.25),(W/2,C)),((W/2,C),(W+.4,E-.25))):k.quad((a[0],a[1]-.2,.43),(b[0],b[1]-.2,.43),(b[0],b[1]+.12,.43),(a[0],a[1]+.12,.43),RED,two=True)
        for i,s in enumerate((1,.7)):   # climbing green
            leaves(k,W*.8+i*.8,3+i*1.5,.1,1.2*s,'leafA',5)
        with k.at(.6,0,5.2):   # annex
            w=9.5;put(k,w,4.6,3.2);f=Face(k,w,P(0xe3d9b4,.9));[f.win(.8+i*2.9,1.0,1.5,1.2) for i in range(3)];f.done(-.6,3.1);shell(k,w,4.6,3.1,P(0xe3d9b4,.9),wins=False);k.box(-.4,3.0,-4.8,w+.4,3.25,.5,BAND,f='fkrlb');k.quad((-.4,3.25,.5),(w+.4,3.25,.5),(w+.4,3.6,-4.8),(-.4,3.6,-4.8),WHI)
def sports(k):
    """white damp wall with an iron gate; the round roof on arches over the court; a pavilion"""
    def piece(i,l,d):
        k.cur=('swall',0);k.box(0,-.6,-.2,l,1.75,0,mul(OLDW,k.R(.85,1.02)),f='fkrl');k.box(0,1.75,-.22,l,1.86,.02,DAMP,f='fkrltb')
        with k.level(1):
            for q in range(9):x=k.R(.05,l-.35);w=k.R(.1,.32);h=k.R(.25,1.2);k.quad((x+w*.35,1.74-h,.012),(x+w*.6,1.74-h,.012),(x+w,1.74,.012),(x,1.74,.012),P([0x8b8a83,0x77776f,0x9a988f][q%3],.98))
    G0,G1=-447.6,-443.4;SX=lambda z:25.2+(z+468)*4.2/30
    along(k,(SX(-438.6),-438.6),(SX(G1),G1),2.6,piece,1.8);along(k,(SX(G0),G0),(SX(-468.6),-468.6),2.6,piece,1.8)
    along(k,(3.5,-438.0),(SX(-438.6),-438.6),2.8,piece,1.8)
    k.cur=('sgate',0);L,yaw=line((SX(G1),G1),(SX(G0),G0));y=k.g(SX(-445)+.5,-445.5)
    with k.at(SX(G1),y,G1,yaw):
        for x in(-.2,L-.2):k.box(x,-.5,-.35,x+.4,2.35,.05,OLDW,f='fkrlt');k.box(x-.06,2.35,-.41,x+.46,2.5,.11,DAMP,f='fkrltb');k.solidbox(x,-.35,x+.4,.05,2.4)
        for a in(.22,L/2+.02):
            w=L/2-.24
            for yy in(.15,1.0,1.95):k.box(a,yy,-.15,a+w,yy+.07,-.09,IRW,f='fkrltb')
            for q in range(int(w/.13)):k.box(a+q*.13,.15,-.135,a+q*.13+.022,2.1,-.105,IRW,f='fkrl')
        k.solid([(.2,-.1),(L-.2,-.1),(L-.2,-.2),(.2,-.2)],y-.3,2.4);k.quad((.6,1.1,-.07),(L-.6,1.1,-.07),(L-.6,1.72,-.07),(.6,1.72,-.07),P_('m_volley',.05))
    # the round roof: steel arches from side to side (north to south), purlins, tin
    k.cur=('dome',0);x0,x1,zc,hw=-9,17,-457.5,9.6;y=max(k.g(x,z) for x in(-8,4,16) for z in(-466,-449));E=5.2;R_=3.6;n=10
    f=lambda t:(zc+hw*1.08*math.cos(t),y+E+R_*math.sin(t));T=np.linspace(.0,math.pi,n+1);A=[f(t) for t in T]
    nx=5
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        for s in(-1,1):k.tube([(x,y-.3,zc+s*hw),(x,y+E+.4,zc+s*hw*1.05)],.09,PIPE,6);k.solid([(x-.15,zc+s*hw-.15),(x+.15,zc+s*hw-.15),(x+.15,zc+s*hw+.15),(x-.15,zc+s*hw+.15)],y,3)
        k.tube([(x,b-.12,a) for a,b in A],.06,PIPE,5,False)
        with k.level(1):
            k.tube([(x,b-.75,zc+(a-zc)*.95) for a,b in A],.045,PIPE,4,False)
            for j in range(n):a,b=A[j],A[j+1];k.tube([(x,a[1]-.12,a[0]),(x,b[1]-.75,zc+(b[0]-zc)*.95)],.025,PIPE,3,False)
    for j in range(n):
        a,b=A[j],A[j+1]
        for i in range(nx):u,v=x0-.5+(x1-x0+1)*i/nx,x0-.5+(x1-x0+1)*(i+1)/nx;m=mul(TIN,k.R(.88,1.08));k.quad((u,a[1],a[0]),(v,a[1],a[0]),(v,b[1],b[0]),(u,b[1],b[0]),m,two=True)
        with k.level(1):k.tube([(x0,a[1]-.05,a[0]),(x1,a[1]-.05,a[0])],.03,PIPE,3,False)
    k.cur=('court',0);ground(k,[(zc-hw+1,x0,x1),(zc+hw-1,x0,x1)],M(CO,0x9c8f7c,.95),.05,2.2)
    LN=P(0xe9e6dc,.8)   # lines of a volleyball court, 18 x 9 m, net in the middle
    for a,b,c,d in((-5,-462,13,-461.9),(-5,-453.1,13,-453),(-5,-462,-4.9,-453),(12.9,-462,13,-453),(3.95,-462,4.05,-453),(.95,-462,1.05,-453),(6.95,-462,7.05,-453)):
        m=max(1,round((c-a)/2.2));[k.quad((a+(c-a)*i/m,k.g(a+(c-a)*i/m,d)+.075,d),(a+(c-a)*(i+1)/m,k.g(a+(c-a)*(i+1)/m,d)+.075,d),(a+(c-a)*(i+1)/m,k.g(a+(c-a)*(i+1)/m,b)+.075,b),(a+(c-a)*i/m,k.g(a+(c-a)*i/m,b)+.075,b),LN) for i in range(m)]
    for z in(-462.6,-452.4):k.tube([(4,y-.2,z),(4,y+2.5,z)],.05,P(0x2f6fb4,.5),6);k.solid([(3.9,z-.1),(4.1,z-.1),(4.1,z+.1),(3.9,z+.1)],y,2.4)
    k.quad((4,y+1.45,-462.6),(4,y+1.45,-452.4),(4,y+2.4,-452.4),(4,y+2.4,-462.6),M(AT,0xffffff,.8,0,0,'grille'),two=True)
    for x in(-2,10):k.box(x-.6,y+E+1.2,zc-.12,x+.6,y+E+1.3,zc+.12,P(0xfff3dc,.4,em=1.8),f='fkrltb')
    # pavilion: two-stepped tiled roof on posts
    k.cur=('pavi',0);x,z=11.5,-442.6;y=k.g(x,z)+.25
    with k.at(x,y,z):
        k.box(-3,-.6,-2.2,3,0,2.2,PALE,f='fkrlt');k.solid([(-3,-2.2),(3,-2.2),(3,2.2),(-3,2.2)],y-.6,.6)
        for a in(-2.6,2.6):
            for b in(-1.8,1.8):k.box(a-.16,0,b-.16,a+.16,2.9,b+.16,P(0xe2c56a,.85),f='fkrl');k.solidbox(a-.16,b-.16,a+.16,b+.16,2.9)
        for (a,b,h),(c,d,j) in(((3.7,2.9,2.8),(1.7,1.3,3.7)),((2.1,1.7,4.1),(.1,.05,5.0))):
            O=[(-a,h,b),(a,h,b),(a,h,-b),(-a,h,-b)];I=[(-c,j,d),(c,j,d),(c,j,-d),(-c,j,-d)]
            for i in range(4):e=(i+1)%4;k.quad(O[i],O[e],I[e],I[i],P(0x5d6673,.8),two=True)
        k.box(-1.6,3.6,-1.2,1.6,4.2,1.2,P(0xe2c56a,.85),f='fkrl')
    k.cur=('turq',0);y=k.g(0,-442)+.2
    with k.at(-3.4,y,-440.4,0):
        put(k,8.6,3.6,3.0);f=Face(k,8.6,TURQ);[f.win(.8+i*2.7,1,1.3,1.2) for i in range(3)];f.done(-.6,3);shell(k,8.6,3.6,3,TURQ,wins=False);k.quad((-.4,2.9,.5),(9,2.9,.5),(9,3.5,-4),(-.4,3.5,-4),M(CI,0x9aa3a0,.7,.15),two=True)
def corner(k):
    """old white market block south of the lane: two storeys, wide roof slab with a red-brown edge, balcony with red stubs; shops to the street and to the lane"""
    k.cur=('corner',0);S,N=(25.4,-470.2),(24.7,-478.0);W,yaw=line(S,N);d=17.5;y=max(k.g(26,-470),k.g(25.6,-478),k.g(8,-478),k.g(8,-470))+.35;H=6.9;OUT=1.3
    with k.at(S[0],y,S[1],yaw):
        put(k,W,d,H);k.box(0,-1,0,W+1.2,0,1.2,DAMP,f='frlt');k.solid([(0,0),(W+1.2,0),(W+1.2,1.2),(0,1.2)],y-1,1);k.box(-0,-1,1.2,W+1.2,-.18,1.55,DAMP,f='frlt')
        for yw,x,z,w,kind in((0,0,0,W,'e'),(math.pi/2,W,0,d,'n'),(-math.pi/2,0,-d,d,'s'),(math.pi,W,-d,W,'w')):
            with k.at(x,0,z,yw):
                f=Face(k,w,OLDW);n=round(w/3.6);b=w/n
                for i in range(n):
                    a=i*b
                    if kind in'en':
                        s=[(8,None),(1,'m_g2'),(15,None),(3,'m_g3'),(5,None)][i%5] if kind=='n' else [(15,'m_g2'),(8,None)][i%2];f.shop(a+.2,b-.4,s[0],2.6,dep=2.2,y=.02)
                        if s[1]:board(k,a+.1,2.86,b-.2,.62,OUT+.02,s[1],.08,.3,-.1)
                        if k.R()<.6 or kind=='e':f.win(a+.6,4.5,1.7,1.35,'win',P(0x6e7378,.6),2)
                        else:f.h.append((a+.3,a+b-.3,3.45,6.1));k.reveal(a+.3,a+b-.3,3.45,6.1,.12,OLDW);k.quad((a+.3,3.45,-.1),(a+b-.3,3.45,-.1),(a+b-.3,6.1,-.1),(a+.3,6.1,-.1),P_('shutter',0,.6,(190,196,200)))
                    else:f.win(a+1,4.3,1.4,1.3)
                f.done(-1,H)
                if kind in'en':
                    e=OUT if kind=='e' else 0;k.box(-0,3.2,0,w+e,3.4,OUT,DAMP,f='frltb');k.box(0,3.4,OUT-.1,w+e,3.85,OUT,OLDW,f='fkrlt')
                    with k.level(1):[k.tube([(0,3.85+q,OUT-.06),(w+e,3.85+q,OUT-.06)],.02,DARK,4,False) for q in(.25,.5)]
                    for i in range(n+1):x_=min(w-.3,i*b-.0);k.box(x_,3.05,OUT-.28,x_+.3,4.6,OUT+.04,RED,f='fkrlt')
        k.box(-.5,H,-d-.3,W+1.7,H+.18,1.75,OLDW,f='fkrltb');k.box(-.55,H-.05,1.74,W+1.75,H+.2,1.82,RED,f='fkrltb');k.box(W+1.68,H-.05,-d-.3,W+1.76,H+.2,1.8,RED,f='fkrltb')
        k.tube([(W*.4,H+.1,-1),(W*.4,H+3.2,-1)],.03,WOOD,5);k.quad((W*.4,H+2.2,-1),(W*.4+.8,H+2.1,-1),(W*.4+.8,H+2.5,-1),(W*.4,H+3.1,-1),P_('flag',.03),two=True)
        with k.level(1):   # cushions and blankets piled before the shop
            for j in range(9):
                with k.at(.6+j*.78,0,.62,k.R(-.2,.2)):[k.box(-.32,q*.17,-.36,.32,q*.17+.15,.36,P_(['cloth0','cloth2','cloth5','cloth1'][(j+q)%4],.05,.95),.03) for q in range(int(k.R(2,6)))]
def lane(k):
    k.cur=('lane',0);ground(k,[(-483.6,4,25.5),(-477.9,4,25.5)],M(CO,0x958e82,.95),.05,1.9)
    Y=k.g(24,-481)
    def cloth(x0,x1,y0,y1,m,s=.35):   # hung across the lane, sagging in the middle
        n=5
        for i in range(n):
            a,b=i/n,(i+1)/n;q=lambda t:(-478.4-(5.4)*t,-s*4*t*(1-t));A,B=q(a),q(b);k.quad((x0,Y+y0+A[1],A[0]),(x1,Y+y1+A[1],A[0]),(x1,Y+y1+B[1],B[0]),(x0,Y+y0+B[1],B[0]),mul(m,1-.08*(i%2)),two=True)
    cloth(22.4,25.6,3.55,2.95,CLOY);cloth(17.6,20.6,3.4,3.7,CLOY,.5);cloth(13.0,16.4,3.6,3.3,CLOB,.45);cloth(8.4,11.6,3.4,3.6,CLOB,.5);cloth(4.6,7.4,3.5,3.3,CLOY,.4)
    # the side of the northern block to the lane: shutters, cloths on a line, boards (its own wall has none)
    with k.at(14.1,k.g(18,-482)+.12,-482.62,.127):
        for i,(c,b) in enumerate((('m_g2','cloth0'),(None,None),('m_g3','cloth5'))):
            a=.3+i*3.0;k.box(a-.08,-.3,-.1,a+2.68,2.62,.0,P(0x8d8a80,.9),f='fkrlt');k.quad((a,.05,.012),(a+2.6,.05,.012),(a+2.6,2.5,.012),(a,2.5,.012),P_('shutter',0,.6,[(150,185,215),(196,186,170),(170,196,176)][i]))
            if c:board(k,a,2.7,2.6,.6,.12,c,.07,.3,-.08)
            if b:
                k.tube([(a,2.45,.35),(a+2.6,2.45,.35)],.012,STEEL,3,False);[k.quad((a+.1+j*.5,1.35+.1*(j%2),.35),(a+.52+j*.5,1.35+.1*(j%2),.35),(a+.52+j*.5,2.43,.35),(a+.1+j*.5,2.43,.35),{**P_(['cloth0','cloth2','cloth5','cloth1','cloth7'][(i+j)%5],.08,.9),'na':1},two=True) for j in range(5)]
    # fruit stand on the north corner, under a striped umbrella
    with k.at(25.6,k.g(25.6,-483.2),-483.3,math.pi/2):
        k.box(-.75,0,-1.3,.75,.75,1.3,WOOD,f='fkrlt');k.solid([(-.75,-1.3),(.75,-1.3),(.75,1.3),(-.75,1.3)],k.g(25.6,-483.2),1)
        for i in range(3):
            for j in range(2):heap(k,-.36+j*.72,-.85+i*.85,.76,['h_banana','h_tomato','h_orange','h_apple','h_banana','h_cauli'][i*2+j] if ['h_banana','h_tomato','h_orange','h_apple','h_banana','h_cauli'][i*2+j] in k.cells else 'h_tomato',.33,.2)
        for i in range(3):k.box(.8,.02+i*.32,-1.2,1.25,.3+i*.32,-.4,P_('crate',.02,.8),f='fkrlt')
    umbrella(k,25.5,-483.1,k.g(25.5,-483.1),2.5,1.5,0xe8c22c,0x4a7fc0)
    with k.level(1):
        for i,x in enumerate((20.5,18.4,15.2,12.4,9.2,6.6)):   # stalls along both sides
            s=i%2;z=-481.9+(x-6)*-.05 if s else -478.9;y=k.g(x,z)
            with k.at(x,y,z,0):
                k.box(-.9,0,-.42,.9,.6,.42,WOOD if i%3 else P(0x2f6f9a,.8),f='fkrlt');k.solid([(-.9,-.42),(.9,-.42),(.9,.42),(-.9,.42)],y,.6)
                for q in range(3):heap(k,-.58+q*.58,0,.61,['h_tomato','h_cauli','h_banana'][(i+q)%3],.27,.16)
        for x,z in((19,-483.3),(14,-478.6),(10.6,-483.2)):bulb(k,x,Y+2.7,z)
def bulb(k,x,y,z):k.tube([(x,y+.6,z),(x,y+.1,z)],.01,BLACK,3,False);k.box(x-.05,y-.06,z-.05,x+.05,y+.08,z+.05,P(0xfff0cf,.4,em=2.0),f='fkrltb')
def poles(k):
    """the pair of poles with a transformer before the sports ground, and one inside the blue wall"""
    k.cur=('trafo',0)
    for x,z,yaw in((27.4,-452.6,math.pi/2),(WX(-452)+2.2,-452.6,-math.pi/2)):
        y=k.g(x,z)
        with k.at(x,y,z,yaw):
            for q in(-1.3,1.3):k.tube([(q,-.4,0),(q,9.4,0)],.13,RUST if x<30 else P(0x6d675e,.9),7);k.solid([(q-.15,-.15),(q+.15,-.15),(q+.15,.15),(q-.15,.15)],y,3)
            for h in(3.4,5.2,7.2,9.1):k.box(-1.8,h,-.08,1.8,h+.12,.08,PIPE,f='fkrltb')
            for h in(7.4,9.3):[k.lathe([(.05,h),(.08,h+.12),(.04,h+.25)],P(0x5a3522,.4),6,q,0) for q in(-1.6,-.6,.6,1.6)]
            k.box(-.65,3.55,-.45,.65,4.75,.45,P(0x9aa39a,.6,metal=.2),.03,f='fkrltb')
            with k.level(1):[k.box(-.55+q*.2,3.65,.45,-.5+q*.2,4.6,.6,P(0x8c958c,.6),f='fkrl') for q in range(6)];[k.tube([(q,4.75,0),(q,5.2,0)],.03,P(0x5a3522,.4),4) for q in(-.4,0,.4)]
def build(k):
    k.hide=[(59.5,-487),(66.5,-487),(64.5,-468),(57,-448),(63,-511),(73,-507),(2,-459),(16,-474)]
    k.clear=[[KX(-517),-517,WX(-517)+1,-517,WX(-439)+1,-439,KX(-439),-439],[WX(-485),-486,60,-486,60,-477,WX(-477),-477],[55,-501,76,-501,76,-468,57,-468],[60,-519,78,-519,78,-500,60,-500],[45,-458,77,-458,77,-441,45,-441],[-12,-470,28,-470,31,-437,2,-437],[4,-485,27,-485,27,-469,4,-469],[70,-496,79,-496,79,-487,70,-487]]
    compound(k);office(k);tower(k);hall(k);sports(k);corner(k);lane(k);poles(k)
