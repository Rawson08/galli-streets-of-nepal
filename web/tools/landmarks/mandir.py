"""Ram Mandir on Ram Mandir Line as Street View shows it (May 2024): an orange front of two floors with four round columns and white capitals, wide windows with white frames, in the middle a narrow round-arched gate of carved orange plaster with steel bars,
a red running-light board and a red mat; clothes shops left and right; to the right a lower white annex with the big blue words on an orange board. On the terrace a railing with yellow cloths, two horn loudspeakers, plant pots, an orange flag and a brown tin roof."""
from parts import *
CENTRE=(163,-179);OR=M(PL,0xe8691f,.78,0,.07);OR2=M(PL,0xcf5514,.8,0,.07);SALM=M(PL,0xe58a68,.8);CR=M(PL,0xf0ebdf,.65,0,.1);MAR=M(TI,0xe9e4da,.3);TIN=M(CI,0x6a4a3c,.7,.2);YL=M(PL,0xf2d21c,.85);RD=M(PL,0xb0201c,.9);WHF=M(PL,0xe9e9e6,.5)
HORN=M(PL,0x9a7a5c,.6);FL=M(PL,0xf0741a,.85);POT=M(PL,0xb5593a,.9);CLO=M(PL,0x5c5c70,.95);BLK=M(PL,0x26262c,.95)
def wide(k,f,a,b,y0,y1):   # window wall: white frame with a high and a low row
    f.win(a,y0,b-a,y1-y0,'win2',WHF,3,sill=False);n=max(2,round((b-a)/.62))
    with k.level(1):
        k.box(a,y0+(y1-y0)*.68,-.12,b,y0+(y1-y0)*.68+.05,-.05,WHF,f='ftb')
        for i in range(1,n):x=a+(b-a)*i/n;k.box(x-.022,y0,-.12,x+.022,y1,-.05,WHF,f='frl')
def build(k):
    A,B=np.array([155.6,-183.7]),np.array([157.9,-171.8]);t=B-A;W=float(np.linalg.norm(t));t/=W;yaw=math.atan2(-t[1],t[0]);D=14.2;y=k.g(154,-178)+.02;H=7.0;k.hide=[];k.cur=('mandir',0);V=8.1;c=3.95
    with k.at(A[0],y,A[1],yaw):
        put(k,W,D,H);k.clear=[[v for p in((-.5,0),(W+.5,0),(W+.5,2.6),(-.5,2.6)) for v in(k.world(p[0],0,p[1])[0],k.world(p[0],0,p[1])[2])]]
        f=Face(k,V,OR);f.shop(.4,2.5,15,2.5);f.shop(5.0,2.8,1,2.5)
        # gate: carved arch, inner hall with a curtain, lamps, bell, mat
        dw=1.25;x0=c-dw/2;yb=.3;f.h.append((x0,x0+dw,yb,3.15));dep=3.0
        k.quad((x0,yb,0),(x0+dw,yb,0),(x0+dw,yb,-dep),(x0,yb,-dep),MAR);k.quad((x0,yb,0),(x0,yb,-dep),(x0,3.15,-dep),(x0,3.15,0),CR);k.quad((x0+dw,yb,-dep),(x0+dw,yb,0),(x0+dw,3.15,0),(x0+dw,3.15,-dep),CR);k.quad((x0,yb,-dep),(x0+dw,yb,-dep),(x0+dw,3.15,-dep),(x0,3.15,-dep),{**M(PL,0xe9b768,.8,0,.45),'na':1});k.quad((x0,3.15,-dep),(x0+dw,3.15,-dep),(x0+dw,3.15,0),(x0,3.15,0),CR)
        arch(k,x0,yb,dw,2.85,OR2,.02,.26,.62,0,9,None)
        k.quad((c-.45,yb+.3,-dep+.06),(c+.45,yb+.3,-dep+.06),(c+.45,2.4,-dep+.06),(c-.45,2.4,-dep+.06),{**RD,'em':.3,'na':1});k.box(c-.55,yb,-dep+.03,c+.55,yb+.3,-dep+.5,MAR,.02)
        for s in(-1,1):k.tube([(c+s*.42,yb,-dep+.75),(c+s*.42,yb+.6,-dep+.75)],[.045,.025],GOLD,6);k.lathe([(0,yb+.6),(.08,yb+.63),(.09,yb+.67),(0,yb+.66)],GOLD,8,c+s*.42,-dep+.75);k.lathe([(.018,yb+.67),(.026,yb+.71),(0,yb+.79)],M(PL,0xffc860,.4,0,1.4),6,c+s*.42,-dep+.75)
        k.tube([(c,3.12,-.75),(c,2.62,-.75)],.01,GOLD,4)
        with k.at(c,2.32,-.75):k.lathe([(.15,0),(.13,.05),(.09,.19),(.05,.28),(0,.31)],GOLD,12);k.lathe([(0,-.05),(.026,-.02),(0,.03)],DARK,6)
        for s in(-1,1):   # carved posts with white caps; the two leaves of the steel gate stand open
            x=c+s*(dw/2+.19);k.box(x-.17,0,0,x+.17,2.3,.24,OR2,.03);k.quad((x-.16,.05,.245),(x+.16,.05,.245),(x+.16,2.25,.245),(x-.16,2.25,.245),P_('carve',.04));k.box(x-.21,2.3,0,x+.21,2.52,.3,CR,.03)
            with k.at(c+s*dw/2,0,.03,s*1.3):m={**M(AT,(235,235,240),.35,.7,0,'steelgate'),'na':1};a,b=(-.6,0) if s>0 else(0,.6);k.quad((a,yb+.03,0),(b,yb+.03,0),(b,2.45,0),(a,2.45,0),m,two=True)
        P=[(c+math.cos(a)*(dw/2+.2),2.5+math.sin(a)*.82,.12) for a in np.linspace(0,math.pi,13)];k.tube(P,.15,OR2,6);k.box(c-.09,3.3,.05,c+.09,3.55,.3,OR2,.02)
        k.box(c-1.15,0,-.02,c+1.15,.15,.75,MAR,.02,f='frlt');k.box(c-.95,.15,-.02,c+.95,.3,.42,MAR,.02,f='frlt');k.quad((c-.62,.012,1.55),(c+.62,.012,1.55),(c+.62,.012,.8),(c-.62,.012,.8),RD)
        k.box(c-.6,3.5,.1,c+.6,3.84,.24,BLACK,.01,f='frltb');k.quad((c-.57,3.53,.245),(c+.57,3.53,.245),(c+.57,3.81,.245),(c-.57,3.81,.245),P_('led',1.1));k.quad((c-1.05,3.92,.1),(c+1.05,3.92,.1),(c+1.05,4.16,.1),(c-1.05,4.16,.1),P_('mandir',.12))
        # bands, columns with white capitals, window walls, wall panels
        k.box(0,3.86,-.02,V,3.92,.12,OR2,.01,f='ftb')
        for i,x in enumerate((.32,2.98,4.92,7.78)):k.tube([(x,0,.14),(x,6.1,.14)],.2,OR,10,False);k.lathe([(.2,5.86),(.24,5.9),(.2,5.98),(.3,6.28),(.31,6.36),(.2,6.36)],CR,10,x,.14);k.box(x-.27,0,-.02,x+.27,.3,.42,OR2,.03,f='frlt')
        for a,b in((.62,2.72),(3.24,4.66),(5.2,7.5)):
            wide(k,f,a,b,4.42,6.0)
            with k.level(1):[k.box(x-.012,3.95,-.01,x+.012,4.36,.012,OR2,f='frl') for x in np.arange(a+.2,b,.3)]
        f.done(-.6,H)
        k.box(-.12,6.42,-.02,V+.1,6.62,.5,CR,.03);k.box(-.15,6.62,-.02,V+.12,7.0,.62,SALM,.03)
        q=[(c+math.cos(a)*1.0,7.0+math.sin(a)*.34) for a in np.linspace(math.pi,0,9)]
        for a,b in zip(q,q[1:]):k.quad((a[0],7.0,.62),(b[0],7.0,.62),(b[0],b[1],.62),(a[0],a[1],.62),SALM);k.quad((a[0],a[1],.62),(b[0],b[1],.62),(b[0],b[1],.45),(a[0],a[1],.45),SALM)
        # shops: awnings, clothes behind sagging cloths
        with k.at(.1,2.75,.05):
            for i in range(6):a=i*.5;k.quad((a,0,0),(a+.5,0,0),(a+.5,-.5,1.35),(a,-.5,1.35),M(PL,0x6f7f92 if i%2 else 0x7b8a9c,.95),two=True);k.quad((a,-.5,1.35),(a+.5,-.5,1.35),(a+.5,-.72,1.36),(a,-.72,1.36),M(PL,0x66758a,.95),two=True)
        k.quad((4.85,2.95,.05),(8.05,2.95,.05),(8.05,2.62,1.25),(4.85,2.62,1.25),M(CI,0xcbbf98,.8),two=True)
        k.quad((8.1,2.92,.05),(W+.6,2.92,.05),(W+.6,2.55,1.3),(8.1,2.55,1.3),M(CI,0xa77f6c,.8),two=True)
        for a,b,z,m in((5.1,6.7,.55,CLO),(9.0,11.8,.6,BLK)):   # cloths over the tables
            n=7
            for i in range(n):u,v=i/n,(i+1)/n;h=lambda q:.95-.22*math.sin(q*math.pi);k.quad((a+(b-a)*u,.06,z+.12),(a+(b-a)*v,.06,z+.12),(a+(b-a)*v,h(v),z),(a+(b-a)*u,h(u),z),m,two=True)
            k.solidbox(a,.1,b,z+.1,.9)
        with k.level(1):
            for i,cell in enumerate(('cloth0','cloth2','cloth5','cloth7','cloth1','cloth3')):x=5.15+i*.44;k.quad((x,1.25,.2+.03*(i%2)),(x+.4,1.25,.2+.03*(i%2)),(x+.4,2.55,.2),(x,2.55,.2),P_(cell,.08,.9),two=True)
            for i,cell in enumerate(('cloth3','cloth1','cloth0','cloth2')):x=9.1+i*.62;k.quad((x,1.3,.25),(x+.45,1.3,.25),(x+.45,2.5,.2),(x,2.5,.2),P_(cell,.08,.9),two=True)
            for i in range(9):   # shoes at the door
                x,z=c+1.25+(i%5)*.2,.55+(i//5)*.33
                for q in(0,.1):k.box(x+q-.035,0,z-.11,x+q+.03,.05,z+.11,M(PL,[0x3a2a20,0x20242c,0xa33a4a,0x345a8a][i%4],.8),.012)
            for i in range(5):x=x0+.08+i*(dw-.16)/4;d=abs(i-2)*.09;k.quad((x-.07,2.35+d,.05),(x+.07,2.35+d,.05),(x+.07,2.95+d*.4,.05),(x-.07,2.95+d*.4,.05),{**P_('garland',.1,.9),'na':1},two=True)
            # oil lamps on the step, burning; a brass holder with incense
            for i in range(6):x=c-.85+i*.34;k.lathe([(0,.3),(.05,.31),(.065,.345),(.045,.34)],POT,7,x,.33);k.lathe([(.012,.34),(.018,.37),(0,.42)],M(PL,0xffb844,.4,0,2.2),5,x,.33)
            k.lathe([(.06,.15),(.03,.19),(.05,.25),(0,.25)],GOLD,7,c-1.0,.6);[k.tube([(c-1.0+q*.02,.25,.6),(c-1.0+q*.05,.5,.6)],.004,DARK,3,False) for q in(-1,0,1)]
        # annex: white upper room over dark shop, orange board with blue words
        with k.at(V,0,0):
            w=W-V;g=Face(k,w,WHITE);g.shop(.5,w-.9,8,2.5,y=.05);wide(k,g,.3,w-.25,4.35,5.55);g.done(-.6,6.35);k.box(0,2.95,-.02,w,3.25,.6,CR,.02);k.box(-.02,3.25,-.02,w+.05,4.25,.72,OR,.02)
            k.quad((.15,3.4,.725),(w-.1,3.4,.725),(w-.1,4.15,.725),(.15,4.15,.725),P_('mandir2',.14,.5));k.box(-.02,6.35,-.05,w+.15,6.55,.35,SALM,.02);k.quad((0,6.54,.3),(w,6.54,.3),(w,6.54,-D),(0,6.54,-D),CON)
        # terrace: railing, yellow cloths, horns, pots, flag, tin roof
        R=7.0;k.quad((0,R,.3),(V,R,.3),(V,R,-D),(0,R,-D),CON)
        for h in(.35,.62,.92):k.tube([(0,R+h,.5),(V,R+h,.5)],.022,STEEL,4,False)
        with k.level(1):
            for x in np.arange(0,V+.01,.27):k.tube([(x,R,.5),(x,R+.92,.5)],.012,STEEL,3,False)
        for x,y0,w in((1.05,.25,.95),(c-.55,.55,1.2),(6.6,.1,1.0)):
            k.quad((x,R+y0,.54),(x+w,R+y0-.05,.56),(x+w,R+y0+.72,.53),(x,R+y0+.75,.53),YL,two=True)
            with k.level(1):
                for q in range(3):k.box(x+w*(.2+q*.23),R+y0+.3,.555,x+w*(.33+q*.23),R+y0+.42,.565,RD,f='f')
        for s in(-1,1):
            with k.at(c+s*.55,R+1.15,.35,s*1.2):
                a=[(0,0,z) for z in(0,.3,.55,.7)]
                k.tube(a,[.05,.08,.18,.3],HORN,9,False)
        for x in(4.9,5.5,6.0,.5):k.lathe([(.11,R),(.16,R+.28),(.13,R+.28)],POT,8,x,.1);leaves(k,x,R+.6,.1,.42,'leafA',5)
        k.tube([(7.55,R,.45),(7.55,R+2.0,.45)],.018,STEEL,4,False);k.tri((7.55,R+1.95,.45),(7.55,R+1.4,.45),(8.15,R+1.6,.5),FL);k.tri((7.55,R+1.4,.45),(7.55,R+1.95,.45),(8.15,R+1.6,.5),FL)
        for x in(.15,V/2,V-.1):
            for z in(.3,-5.5):k.tube([(x,R,z),(x,R+(2.55 if z>0 else 1.95),z)],.045,STEEL,5,False)
        k.quad((-.2,R+2.6,1.0),(V+1.0,R+2.6,1.0),(V+1.0,R+1.9,-6),(-.2,R+1.9,-6),TIN,two=True);k.tube([(-.2,R+2.55,1.0),(V+1.0,R+2.55,1.0)],.05,STEEL,5,False)
        k.box(1,R,-12.5,5,R+2.6,-8.5,OR,0,f='fkrl',top=CR);k.quad((1,R+2.6,-8.5),(5,R+2.6,-8.5),(5,R+2.6,-12.5),(1,R+2.6,-12.5),CON);tank(k,3,-10.5,R+2.6,0x2a6fb0)
        # sides and back: the south side along the lane has shops too
        for w2,x2,z2,yy,sh,h2 in((D,W,0,math.pi/2,True,6.35),(D,0,-D,-math.pi/2,False,7.0),(W,W,-D,math.pi,False,6.4)):
            with k.at(x2,0,z2,yy):
                g=Face(k,w2,WHITE if sh else OR2)
                if sh:
                    for i,p in enumerate((15,None,1,8)):g.shop(.5+i*3.42,2.95,p,2.5);g.board(.5+i*3.42,2.9,2.95,.6,['n_cloth','n_emp','n_cloth','n_sale'][i],.12,.3)
                for i in range(4 if w2>13 else 3):g.win(.8+i*3.4,4.4,2.0,1.4,'win2',CR,3)
                g.done(-.6,h2);k.box(0,3.6,-.02,w2,3.8,.14,CR,.03,f='ftb')
        k.quad((V,6.5,0),(V,6.5,-D),(V,7.0,-D),(V,7.0,0),OR2,two=True)
        with k.level(1):flagstring(k,(-.1,6.5,.7),(W+.1,6.3,.8),.5,14,'bunting',.35)
