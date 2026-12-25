from parts import *
# the road runs a little east of north; f(s,t): s metres along it to the south, t metres to the east of its middle, seen from the mast
DX,DZ=-.1702,.9854;CX,CZ=243.3,-36.7
YW=math.atan2(-DZ,DX)   # heading a front on the east side looks at (west)
YE=YW+math.pi
def build(k):
    k.hide=[]
    k.hide=[(217,-14)];k.cur=('mast',0);mast(k)
    k.cur=('east',0);east(k)
    k.cur=('west',0);west(k)
    k.cur=('yard',1);yard(k)
def mast(k):
    y=k.g(CX,CZ)
    BLUE=M(PL,0x1f4fa0,.55);RED=M(PL,0xc3202c,.55);NAVY=M(PL,0x1c2230,.6);WH=M(PL,0xe8e6de,.6);YEL=M(PL,0xe0ad16,.75);BK=M(PL,0x26262a,.8)
    with k.at(CX,y,CZ,math.atan2(DX,DZ)):   # +z = south along the road
        # island: an oval with painted kerb stones
        E=[(2.75*math.sin(a),3.6*math.cos(a)) for a in np.linspace(0,2*math.pi,48,endpoint=False)];W=[k.world(x,0,z) for x,z in E]
        T=k.T;k.T=np.eye(4);kerb(k,[(p[0],p[2]) for p in W],YEL,BK,.3,.26,.58,y=None);k.T=T
        k.prism([(x*.9,z*.92) for x,z in E],-.1,.235,M(CO,0xaaa395,.93));k.solid([(x,z) for x,z in E[::4]],y-.5,.78)
        # booth: a wall with painted stripes, open at the back
        n=6;r=1.62;A=[math.pi*(-.80)+i*(1.6*math.pi)/n for i in range(n+1)];pt=lambda a,q:(math.sin(a)*q,math.cos(a)*q);st=[(.235,.42,BLUE),(.42,.60,NAVY),(.60,.80,RED),(.80,.98,WH),(.98,1.10,BLUE)]
        for a,b in zip(A,A[1:]):
            p,q,p2,q2=pt(a,r),pt(b,r),pt(a,r-.13),pt(b,r-.13)
            for u,v,m in st:k.quad((p[0],u,p[1]),(q[0],u,q[1]),(q[0],v,q[1]),(p[0],v,p[1]),m)
            k.quad((q2[0],.235,q2[1]),(p2[0],.235,p2[1]),(p2[0],1.1,p2[1]),(q2[0],1.1,q2[1]),WH);k.quad((p[0],1.1,p[1]),(q[0],1.1,q[1]),(q2[0],1.1,q2[1]),(p2[0],1.1,p2[1]),WH)
            with k.level(1):k.tube([(p[0],1.11,p[1]),(q[0],1.11,q[1])],.035,BLUE,6)
        for a in(A[0],A[-1]):p,q=pt(a,r),pt(a,r-.13);k.quad((q[0],.235,q[1]),(p[0],.235,p[1]),(p[0],1.1,p[1]),(q[0],1.1,q[1]),WH,two=True)
        for a in(-2.3,-.8,.8,2.3):p=pt(a,r-.07);k.tube([(p[0],.23,p[1]),(p[0],2.75,p[1])],.05,WH,8)
        for a,b in zip(A,A[1:]):p,q,p2,q2=pt(a,r+.04),pt(b,r+.04),pt(a,r-.17),pt(b,r-.17);k.solid([p,q,q2,p2],y,1.35)
        k.solid([(-.3,-.3),(.3,-.3),(.3,.3),(-.3,.3)],y,12)
        # the slanted boards round the top: a wide three-sided box
        q=2.05;C=[(-q*1.02,-1.2),(q*1.02,-1.2),(q*1.02,.75),(0,1.9),(-q*1.02,.75)];h0,h1=2.72,4.28;fr=M(PL,0xdad8d0,.5)
        k.prism(C,h0,h0+.02,M(PL,0xc9c6bc,.8),top=False,bottom=True);k.prism(C,h1-.02,h1,M(PL,0xb0ada4,.8))
        F=[(C[4],C[3],'booth0'),(C[3],C[2],'booth1'),(C[2],C[1],'booth2'),(C[1],C[0],'booth1'),(C[0],C[4],'booth2')]
        for a,b,c in F:
            d=np.array(b)-np.array(a);l=np.linalg.norm(d)
            with k.at(a[0],h0,a[1],math.atan2(-d[1],d[0])):
                k.quad((0,0,0),(l,0,0),(l,h1-h0,0),(0,h1-h0,0),P_(c,.35,.4))
                with k.level(1):
                    for u in((-.03,-.05,l+.03,.05),(-.03,h1-h0-.05,l+.03,h1-h0+.05)):k.box(u[0],u[1],-.05,u[2],u[3],.05,fr,.01)
                    for x in(-.035,l-.035):k.box(x,0,-.05,x+.07,h1-h0,.05,fr,.01)
        # the mast itself: a tapering steel tube, 22 m
        H=22.5;R=lambda t:.29-.15*t/H;b=[(.235,1.0,WH),(1.0,1.35,BLUE),(1.35,1.7,WH),(1.7,2.05,BLUE),(2.05,2.4,WH),(2.4,2.72,BLUE)];G=M(PL,0x9aa0a4,.42,.75)
        for u,v,m in b:k.lathe([(R(u),u),(R(v),v)],m,16)
        k.lathe([(R(h1-1.6),2.72),(R(8),8),(R(8)+.03,8.02),(R(8)+.03,8.14),(R(8),8.16),(R(15),15),(R(15)+.03,15.02),(R(15)+.03,15.14),(R(15),15.16),(R(H),H)],G,16)
        k.lathe([(R(0)+.12,.235),(R(0)+.12,.3),(R(0),.32)],G,16)
        # head: a round working platform with a rail and floodlights
        k.lathe([(.35,20.3),(1.25,20.55),(1.3,20.6),(1.3,20.72),(0,20.72)],G,18);
        for i in range(10):
            a=i/10*6.2832;k.tube([(math.sin(a)*1.25,20.7,math.cos(a)*1.25),(math.sin(a)*1.25,21.6,math.cos(a)*1.25)],.02,G,4,False)
        for yy in(21.15,21.6):k.tube([(math.sin(a)*1.25,yy,math.cos(a)*1.25) for a in np.linspace(0,6.2832,19)],.025,G,4,False)
        for i in range(8):
            a=i/8*6.2832+.2
            with k.at(math.sin(a)*1.5,20.95,math.cos(a)*1.5,a,.55):
                k.box(-.3,-.24,-.12,.3,.24,.1,M(PL,0x54595e,.5,.6),.03);k.quad((-.26,-.2,.105),(.26,-.2,.105),(.26,.2,.105),(-.26,.2,.105),M(PL,0xfff2d2,.15,0,1))
        k.tube([(0,H,0),(0,H+1.3,0)],.02,G,4)
        with k.level(1):
            for x in(-.17,.17):k.tube([(x,14,-R(14)-.18),(x,20.4,-R(20)-.18)],.016,G,4,False)
            for i in range(17):yy=14.2+i*.37;k.tube([(-.17,yy,-R(yy)-.18),(.17,yy,-R(yy)-.18)],.011,G,3,False)
            for a,yy in((.4,7.3),(2.6,7.3)):    # cameras
                with k.at(0,yy,0,a):k.tube([(0,0,.2),(0,.1,.75)],.025,WH,5);k.lathe([(.02,-.32),(.11,-.26),(.14,-.12),(.14,.02),(.05,.06)],WH,12,0,.78);k.lathe([(.0,-.36),(.09,-.31),(.12,-.24)],BLACK,12,0,.78)
            k.box(.22,5.6,-.18,.5,6.2,.12,M(PL,0x8a8f93,.6),.02);k.tube([(.27,5.6,0),(.24,4.3,0)],.02,BLACK,5)
            # inside: stool, bottle, whistle board
            k.lathe([(.17,.235),(.13,.25),(.13,.66),(.18,.68),(.18,.71),(0,.71)],M(PL,0xb12a24,.5),10,.75,.2);k.lathe([(.04,.235),(.045,.42),(.015,.47),(.015,.52),(0,.52)],M(PL,0x3a7fc4,.2),8,-.8,.5)
            with k.at(-.95,.24,-1.95,.35):   # a concrete block that fell off a lorry years ago
                k.prism([(-.75,-.28),(.75,-.28),(.75,.28),(-.75,.28)],-.05,.18,M(CO,0x8d877b,.95));V=[(-.7,.18),(.7,.18)]
                k.quad((-.72,.18,.26),(.72,.18,.26),(.7,.62,.09),(-.7,.62,.09),M(CO,0x8d877b,.95));k.quad((.72,.18,-.26),(-.72,.18,-.26),(-.7,.62,-.09),(.7,.62,-.09),M(CO,0x8d877b,.95));k.quad((-.7,.62,.09),(.7,.62,.09),(.7,.62,-.09),(-.7,.62,-.09),M(CO,0x9d968a,.95))
                for q in(-1,1):k.quad((q*.72,.18,-.26*q*-1),(q*.72,.18,.26*q*-1),(q*.7,.62,.09*q*-1),(q*.7,.62,-.09*q*-1),M(CO,0x8d877b,.95))
def east(k):
    """fronts facing west; s = metres south of the mast where the front begins (its left end is north)"""
    def front(s0,w,d,t=26.2):x,z=CX+DX*s0+DZ*t*1.0,CZ+DZ*s0-DX*t;return k.at(x,k.g(x-2,z)+.02,z,YW),d,w
    B=lambda i:'n_'+i
    # ---- the narrow tower with green boards
    c,d,w=front(7.6,7.4,13)
    with c:
        m=M(PL,0xb9bcc2,.75);g=M(PL,0x2a4a86,.5);f=Face(k,w,g);H=16.6;put(k,w,d,H)
        f.shop(.35,2.9,1);f.shop(3.7,3.3,9,awn=None)
        for i in range(4):f.glass(.3,3.75+i*3.15,3.3,2.0,3,1);f.glass(4.0,3.75+i*3.15,3.0,2.0,2,1,'win2')
        f.done(-.6,H);shell(k,w,d,H,M(PL,0x9fa6b4,.8));roof(k,w,d,H,g,.7,over=.0)
        k.box(-.25,H-.2,-d,w+.25,H+.12,.7,M(PL,0xd9d6cc,.8),.03)
        for i in range(4):
            y=2.98+i*3.15;f.board(.15,y,3.5,.72,B(['popular','mob','popular','mob'][i]));f.board(3.9,y,3.3,.72,B(['mob','popular','mob','popular'][i]))
        for i in range(3):f.board(4.0,5.95+i*3.15-.05,3.0,.62,B(['popular','mob','popular'][i]),.1)
        with k.level(1):
            for i in range(4):acbox(k,3.05,4.1+i*3.15,.02)
    # ---- white, five floors, blue curtains, one shutter of iron after the other
    c,d,w=front(15.3,8.3,14)
    with c:
        m=M(PL,0xdcdad4,.7);f=Face(k,w,m);H=17.2;put(k,w,d,H)
        f.shop(.35,3.6,2);f.shop(4.35,3.6,10)
        for i in range(4):
            y=3.95+i*3.2
            for j in range(3):f.win(.45+j*2.6,y,2.2,1.75,'curtain',DARK,3,grille=(i<3),ac=(j==1 and i%2==0))
        f.done(-.6,H);shell(k,w,d,H,M(PL,0xc6c2b8,.85));roof(k,w,d,H,m,.8)
        for i in range(4):k.box(-.03,3.15+i*3.2+.38,-.02,w+.03,3.15+i*3.2+.6,.16,M(PL,0xefede6,.7),.02)
        f.board(.2,2.92,7.9,.82,B('comph'));f.board(.5,6.0,4.6,.72,B('canada'))
        with k.at(0,H,0):
            for x in(.2,2.8,5.4,7.9):k.tube([(x,.8,-.1),(x,2.9,-.1)],.04,STEEL,5)
            k.quad((-.1,2.75,.5),(w+.1,2.75,.5),(w+.1,3.25,-5),(-.1,3.25,-5),M(CI,0xa9b4bb,.75,0),two=True)
        tank(k,2,-8,H);tank(k,3.4,-8,H,0x2a6fb0)
    # ---- cream and peach, balcony rails, a small red roof room
    c,d,w=front(23.9,9.0,14)
    with c:
        m=M(PL,0xe3cda6,.8);t=M(PL,0xb9885a,.8);f=Face(k,w,m);H=13.6;put(k,w,d,H)
        f.shop(.3,4.1,3);f.shop(4.7,4.0,2)
        for i in range(3):
            y=3.95+i*3.2
            for j in range(3):f.win(.6+j*2.85,y,2.1,1.8,'win',M(PL,0x3b2a20,.6),3,hood=(i==2))
        f.done(-.6,H);shell(k,w,d,H,M(PL,0xcfb68e,.88));roof(k,w,d,H,m,.0)
        for i in range(4):k.box(-.05,3.1+i*3.2+.42,-.02,w+.05,3.1+i*3.2+.62,.2,t,.02)
        for x in(0,3.0,5.85,8.75):k.box(x,3.3,-.02,x+.25,H,.1,t,.02,f='frl')
        f.board(.15,2.9,8.6,.95,B('planet'));f.board(.4,6.05,3.9,.8,B('japan'),.1)
        with k.at(0,H,0):
            k.box(0,0,-.15,w,.95,0,m,f='fkt');red=M(PL,0x8d2623,.75)
            with k.at(1.0,0,-3.2):
                g=Face(k,6.8,M(PL,0xd9b98d,.85));g.win(.6,.9,1.6,1.3);g.win(4.2,.9,1.6,1.3);g.h.append((2.8,3.7,0,2.1));pane(k,2.8,3.7,0,2.1,-.1,'win');g.done(0,2.7);shell(k,6.8,5,2.7,M(PL,0xd9b98d,.85),wins=False)
                for a,b in(((-.5,2.55,.7),(7.3,2.55,.7)),):k.quad(a,b,(6.6,3.7,-2.5),(.2,3.7,-2.5),red,two=True);k.quad((7.3,2.55,-5.7),(-.5,2.55,-5.7),(.2,3.7,-2.5),(6.6,3.7,-2.5),red,two=True);k.tri((-.5,2.55,-5.7),(-.5,2.55,.7),(.2,3.7,-2.5),red);k.tri((7.3,2.55,.7),(7.3,2.55,-5.7),(6.6,3.7,-2.5),red)
    # ---- pale green with a brick side and a telephone mast
    c,d,w=front(33.2,9.2,15)
    with c:
        m=M(PL,0xa9c6ab,.8);f=Face(k,w,m);H=13.8;put(k,w,d,H)
        f.shop(.4,4.0,12);f.shop(4.8,4.0,7,awn=None);f.glass(1.2,4.0,6.6,2.0,5,1,'win2',WHITE)
        for j in range(2):f.win(.8+j*4.3,7.3,3.2,1.7,'win',WHITE,3);f.win(.8+j*4.3,10.5,3.2,1.7,'win',WHITE,3)
        f.done(-.6,H);br=M(RB if 0 else BR,0xa3553a,.92);shell(k,w,d,H,br,M(PL,0xb8ad9a,.9),brick=True,wins=False);roof(k,w,d,H,m,.9)
        for i in range(3):k.box(-.05,3.3+i*3.25+.2,-.02,w+.05,3.3+i*3.25+.4,.3,M(PL,0xdfe7dc,.8),.02)
        f.board(.3,2.95,4.2,.85,B('dnk'),.14);f.board(4.7,2.95,4.2,.85,B('optic'),.14)
        lattice(k,4.6,-6,H,7.5);tank(k,1.4,-9,H)
        k.box(6,H,-13,8.8,H+2.6,-9,M(PL,0xc9d3c6,.85))
    # ---- Hotel Delbia: seven floors, a cream frame round black glass
    c,d,w=front(42.7,12.4,14)
    with c:
        m=M(PL,0xe2d6bb,.7);g=M(PL,0x22252a,.35,.3);f=Face(k,w,m);H=22.6;put(k,w,d,H)
        f.shop(.6,5.2,10,3.0,2.0);f.shop(6.6,5.2,6,3.0,2.0)
        for i in range(6):f.glass(1.5,3.95+i*3.05,w-3.0,2.75,6,2,'win2',DARK,.22)
        f.done(-.6,H);shell(k,w,d,H,M(PL,0xcfc6b2,.85));roof(k,w,d,H,m,1.0)
        for x in(0,w-1.35):k.box(x,3.3,-.02,x+1.35,H+1.2,.32,m,.03)
        k.box(-.02,H-.35,-.02,w+.02,H+1.2,.36,m,.03);k.box(-.02,3.25,-.02,w+.02,3.9,.3,g,.03)
        for i in range(1,6):k.box(1.4,3.78+i*3.05,-.05,w-1.4,3.95+i*3.05,.08,g,.01,f='ftb')
        f.board(3.4,2.95,5.6,.95,B('delbia'),.34);f.board(1.7,20.6,9.0,1.5,B('delbia'),.2,.5);tank(k,2,-9,H);tank(k,3.5,-9,H)
    # ---- the grey corner house north of the lane: boards on both streets
    x,z=CX+DX*.4+DZ*24.6,CZ+DZ*.4-DX*24.6   # its south-west corner
    w,d,H=15.5,11.5,13.4;m=M(PL,0xb7b9bb,.7)
    with k.at(x-DX*w,k.g(x-3,z-6)+.02,z-DZ*w,YW):
        put(k,w,d,H);f=Face(k,w,m)
        f.shop(.4,3.3,6);f.shop(4.0,3.4,0);f.shop(7.7,3.5,11);f.shop(11.6,3.5,4)
        for i in range(3):
            for j in range(4):f.win(.7+j*3.75,3.95+i*3.2,2.6,1.7,'win',WHITE if j%2 else DARK,3,grille=(j==2),ac=(i==1 and j==0))
        f.done(-.6,H);roof(k,w,d,H,m,.8);k.box(-.3,H-.15,-d-.0,w+.3,H+.12,.55,M(PL,0xc9cac9,.8),.03)
        for i in range(3):k.box(-.05,3.1+i*3.2+.4,-.02,w+.05,3.1+i*3.2+.62,.45,M(PL,0xd3d4d2,.8),.02)
        for a,b,h,n,x0 in((.2,6.4,.85,'comp',0),(7.6,7.7,.85,'bhawani',0)):f.board(a,2.9,b,h,B(n),.14)
        for a,y,b,h,n in((9.2,6.25,5.6,.8,'pauri'),(8.6,9.4,5.4,.75,'hotelt')):f.board(a,y,b,h,B(n),.1)
        with k.at(w,0,0,math.pi/2):   # the side on the lane
            g=Face(k,d,m);g.shop(.5,3.3,1);g.shop(4.2,3.2,None);g.shop(7.8,3.3,14)
            for i in range(3):
                for j in range(3):g.win(.7+j*3.7,3.95+i*3.2,2.5,1.7,'win',WHITE,3,ac=(i==2 and j==1))
            g.done(-.6,H)
            for a,b,n in((.3,3.6,'bhawani'),(7.7,3.5,'lunch')):g.board(a,2.9,b,.8,B(n),.14)
            g.board(.5,6.2,5.0,.8,B('pauri'),.1)
            for i in range(3):board(k,.1,4.2+i*3.1,.9,2.6,.02,'up%d'%i,.5)
        with k.at(w,0,-d,math.pi):f=Face(k,w,m);f.done(-.6,H)
        with k.at(0,0,-d,-math.pi/2):f=Face(k,d,M(BR,0x9d5439,.92));f.done(-.6,H)
        k.box(2,H,-9,6.5,H+2.6,-4.5,M(PL,0xc4c4c0,.85));tank(k,10,-7,H);tank(k,11.4,-7,H);tank(k,4,-7,H+2.6,0x2a6fb0)
        # frame of a hoarding on the roof
        for q in(8,11.5,15):k.tube([(q,H,-1.2),(q,H+4.4,-1.2)],.05,RUST,5);k.tube([(q,H,-3),(q,H+3,-1.2)],.035,RUST,4)
        board(k,7.8,H+1.4,7.4,3.0,-1.15,'bill2',.1,.35)
def west(k):
    """fronts facing east; +x of a front runs north"""
    B=lambda i:'n_'+i
    def front(s1,t=-25.6):x,z=CX+DX*s1+DZ*t,CZ+DZ*s1-DX*t;return k.at(x,k.g(x+2,z)+.02,z,YE)   # s1 = its south end
    # ---- south corner: low, grey and white, an open floor under a sheet roof
    with front(26.8,-24.6):
        w,d,H=12.2,9.4,7.6;m=M(PL,0xd4d5d4,.6);g=M(PL,0x6f747b,.55);put(k,w,d,H+3.2);f=Face(k,w,m)
        for i,(p,a) in enumerate(((3,None),(5,None),(1,None),(6,None))):f.shop(.35+i*2.95,2.65,p,2.5)
        f.glass(.7,4.6,10.8,1.8,7,1,'win',DARK);f.done(-.6,H)
        for y,h in((3.35,.42),(6.75,.5)):
            k.box(-.05,y,-.02,w+.05,y+h,.3,g,.03)
        for i in range(3):k.box(-.03,3.85+i*.24,-.01,w+.03,3.85+i*.24+.05,.05,g,f='ftb')
        for i in range(4):awning(k,.2+i*2.95,3.05+i*2.95,2.6,.05,[0xdedad0,0xc9cdd2,0xdedad0,0xb9c2c9][i],1.6,.35)
        f.board(6.2,2.75,2.7,.6,B('mob'),.1);f.board(9.15,2.75,2.7,.6,B('khusi'),.1)
        with k.at(w,0,0,math.pi/2):
            e=Face(k,d,m);
            for i in range(2):e.shop(.5+i*4.4,3.9,[4,15][i],2.5)
            e.glass(.8,4.6,7,1.8,4,1,'win',DARK);e.done(-.6,H);k.box(-.05,3.35,-.02,d,3.77,.3,g,.03);k.box(-.05,6.75,-.02,d,7.25,.3,g,.03)
            e.board(.5,2.75,3.9,.62,B('khusi'),.1);e.board(4.9,2.75,3.9,.62,B('cloth'),.1)
        with k.at(0,0,-d,-math.pi/2):f2=Face(k,d,M(PL,0xb9b9b4,.85));f2.done(-.6,H)
        with k.at(w,0,-d,math.pi):f2=Face(k,w,M(PL,0xb9b9b4,.85));f2.done(-.6,H)
        k.quad((0,H,0),(w,H,0),(w,H,-d),(0,H,-d),M(CO,0x98938a,.9))   # the open floor
        for x in(.1,3.1,6.0,8.9,11.8):
            for z in(-.4,-4.8,-d+.4):k.box(x,H,z,x+.3,H+3.0,z+.3,M(PL,0x54585e,.6),f='fkrl')
        for z in(-.1,):
            k.box(0,H,z-.08,w,H+.9,z,M(PL,0x3a3d42,.55),f='fkt')
        k.box(w-.08,H,-d,w,H+.9,0,M(PL,0x3a3d42,.55),f='rlt');k.box(1,H,-6.6,w-1,H+2.9,-6.4,M(PL,0x2b2d31,.9),f='f')
        s=M(CI,0x8fa0aa,.75,0);k.quad((-.6,H+2.9,1.2),(w+.6,H+2.9,1.2),(w+.6,H+3.7,-d-.5),(-.6,H+3.7,-d-.5),s);k.quad((w+.6,H+2.88,1.2),(-.6,H+2.88,1.2),(-.6,H+3.68,-d-.5),(w+.6,H+3.68,-d-.5),mul(s,.5));k.box(-.6,H+2.72,1.15,w+.6,H+2.95,1.25,g)
    # ---- narrow and blue
    with front(31.3,-24.9):
        w,d,H=4.2,12,9.6;m=M(PL,0x5d9fc4,.75);put(k,w,d,H);f=Face(k,w,m);f.shop(.4,3.4,11)
        for i in range(2):f.win(.6,4.0+i*3.1,2.9,1.6,'win',WHITE,3,hood=True)
        f.done(-.6,H);shell(k,w,d,H,mul(m,.85),wins=False);roof(k,w,d,H,m,.8);f.board(.2,2.9,3.8,.75,B('comp'))
    # ---- cream, three floors, cafe board
    with front(42.4,-25.2):
        w,d,H=10.8,14,11.2;m=M(PL,0xe8dcbf,.75);put(k,w,d,H);f=Face(k,w,m);f.shop(.5,4.6,6,2.8);f.shop(5.6,4.7,7,2.8)
        for i in range(2):
            for j in range(3):f.win(.9+j*3.3,4.9+i*3.2,2.1,1.8,'win',M(PL,0x3b2a20,.6),2,hood=(i==1))
        f.done(-.6,H);shell(k,w,d,H,M(CO,0xa79f92,.9),wins=False);roof(k,w,d,H,m,.5)
        k.box(-.1,3.35,-.02,w+.1,4.45,.55,M(PL,0x3a2516,.7),.04);board(k,2.2,3.45,6.4,.95,.52,B('black'),.1);k.box(-.1,H-.35,-.02,w+.1,H,.4,M(PL,0xf3ecd8,.8),.03)
        lattice(k,6,-6,H,8.5,1.5,.8);tank(k,2,-8,H)
    # ---- salmon with rows of balconies and a red roof
    with front(52.4,-25.6):
        w,d,H=9.6,14,16.4;m=M(PL,0xe0977a,.8);put(k,w,d,H);f=Face(k,w,m);f.shop(.5,4.1,9);f.shop(5.1,4.0,2)
        for i in range(4):
            y=3.9+i*3.2;f.win(.8,y,1.9,1.7,'win',WHITE,2);f.h.append((5.2,6.2,y-.65,y+1.6));k.reveal(5.2,6.2,y-.65,y+1.6,.15,m);pane(k,5.2,6.2,y-.65,y+1.6,-.13);f.win(7.1,y,1.7,1.5,'win',WHITE,2);balcony(k,4.2,9.4,y-.65,1.15,'wall',m=M(PL,0xf0d8c8,.8))
        f.done(-.6,H);shell(k,w,d,H,mul(m,.9));roof(k,w,d,H,m,0);f.board(.3,2.9,4.3,.8,B('abroad'));f.board(4.9,2.9,4.4,.8,B('mob'))
        for x in(.1,3.2,6.4,9.2):
            for z in(-.4,-6):k.box(x,H,z,x+.3,H+2.7,z+.3,m,f='fkrl')
        r=M(CI,0x9c2f28,.7);k.quad((-.5,H+2.5,.9),(w+.5,H+2.5,.9),(w+.5,H+3.5,-3),(-.5,H+3.5,-3),r,two=True);k.quad((w+.5,H+2.5,-7),(-.5,H+2.5,-7),(-.5,H+3.5,-3),(w+.5,H+3.5,-3),r,two=True);k.box(0,H,-.14,w,H+.9,0,M(PL,0xf0d8c8,.8),f='fkt');tank(k,2,-10,H)
    # ---- north corner: the long low block of grey panels and glass; its corner is cut off
    x,z=CX+DX*4.4-DZ*21.0,CZ+DZ*4.4+DX*21.0
    H=12.6;acp=M(PL,0xb9bbbd,.45,.15);pea=M(PL,0xb58a6d,.6);L=33;D=20
    with k.at(x,k.g(x+3,z-10)+.02,z,YE):   # +x = north along the highway
        P=[(3,0),(L,0),(L,-D),(0,-D),(0,-3)];k.solid(P,k.world(0,0,0)[1]-1,H+1)
        def side(w,shops,boards,off):
            f=Face(k,w,acp);n=len(shops);u=w/n
            for i,p in enumerate(shops):f.shop(i*u+.2,u-.4,p,2.7,1.9)
            n2=max(1,round(w/3.4));q=w/n2
            for i in range(n2):
                f.glass(i*q+.18,4.25,q-.36,2.35,3,1,'win' if (i+off)%2 else 'win2',M(PL,0x8d9296,.4,.5));f.glass(i*q+.18,8.0,q-.36,2.1,3,1,'win2' if (i+off)%3 else 'curtain',M(PL,0x8d9296,.4,.5))
            f.done(-.6,H)
            with k.level(1):   # joints between the panels
                for i in range(1,int(w/1.2)):k.box(i*1.2-.01,3.95,-.01,i*1.2+.01,4.2,.006,DARK,f='f');k.box(i*1.2-.01,6.7,-.01,i*1.2+.01,7.95,.006,DARK,f='f')
                for y in(7.3,):k.box(0,y,-.01,w,y+.02,.006,DARK,f='f')
            k.box(-.0,10.35,-.02,w,11.6,.32,pea,.03);k.box(0,11.6,-.02,w,H+.05,.16,acp,.03);k.box(0,6.85,-.02,w,7.02,.12,M(PL,0xe4e4e0,.5),.02)
            for (a,b,y,h,c) in boards:f.board(a,y,b,h,c,.16)
        with k.at(3,0,0):side(L-3,[2,9,None,10,3,8,1,0],[(.1,3.7,2.98,.95,B('mob')),(3.9,3.6,2.98,.95,B('ezzy')),(7.7,3.5,2.98,.95,B('mob')),(11.4,3.6,2.98,.95,B('cloth')),(15.1,3.6,2.98,.95,B('medical')),(18.8,3.6,2.98,.95,B('sale')),(22.6,3.5,2.98,.95,B('sale')),(26.3,3.5,2.98,.95,B('cloth')),(.6,5.2,6.75,1.15,B('ezzy')),(7.2,4.6,6.75,1.1,B('sale')),(13.0,5.6,6.8,1.1,B('abroad')),(20.2,3.2,4.6,1.6,'bill1'),(24.6,4.6,6.75,1.1,B('japan'))],0)
        l=math.hypot(3,3)
        with k.at(0,0,-3,-math.pi/4):side(l,[1],[(.1,l-.2,2.98,.95,B('cloth')),(.3,l-.6,4.5,2.0,'bill3'),(.3,l-.6,6.9,1.3,B('mob'))],1)
        with k.at(0,0,-D,-math.pi/2):side(D-3,[7,6,None,14,11],[(.1,3.2,2.98,.9,B('khusi')),(3.5,3.2,2.98,.9,B('cloth')),(6.9,3.2,2.98,.9,B('emp')),(10.3,3.2,2.98,.9,B('abroad')),(13.7,3.2,2.98,.9,B('cloth')),(1.0,6.2,6.75,1.1,B('comp')),(9.0,6.0,6.75,1.1,B('japan'))],1)
        with k.at(L,0,0,math.pi/2):f=Face(k,D,M(PL,0xc2beb4,.85));f.done(-.6,H)
        with k.at(L,0,-D,math.pi):f=Face(k,L,M(PL,0xc2beb4,.85));f.done(-.6,H)
        for t in ears([(p[0],p[1]) for p in P][::-1]):k.tri(*[(q[0],H,q[1]) for q in t],M(CO,0x9c978d,.92))
        # on the roof: a long white board on legs, and an empty red frame
        for q in(8,11,14):k.tube([(q,H,-1.5),(q,H+2.0,-1.5)],.05,STEEL,5)
        board(k,6.6,H+.9,9.2,1.15,-1.45,B('abroad'),.1)
        rd=M(PL,0xc81f26,.5)
        with k.at(20,H,-2.4,-.25):
            for a in((-.0,1.2,9,1.6),(0,5.0,9,5.4),(0,1.2,.4,5.4),(8.6,1.2,9,5.4)):k.box(a[0],a[1],-.35,a[2],a[3],0,rd,.02)
            for i in range(9):k.box(.4+i*.98,1.6,-.25,.5+i*.98,5.0,-.18,DARK)
            for i in range(4):k.box(.4,1.7+i*.95,-.2,8.6,1.78+i*.95,-.12,DARK)
            for q in(1,4.5,8):k.tube([(q,0,-.2),(q,1.3,-.2)],.07,RUST,5);k.tube([(q,0,-2.2),(q,3.5,-.3)],.05,RUST,5)
        k.box(18,H,-14,25,H+2.7,-9,M(PL,0xb0a99c,.88));tank(k,14,-12,H);tank(k,15.4,-12,H);tank(k,13.0,-13.4,H,0x2a6fb0)
def yard(k):
    """what stands at the roadside: women selling vegetables, poles full of wires, the police room"""
    # poles along the west side
    P=[(222.6,-33.6),(224.6,-46.5),(226.6,-59.5)];Q=[]
    for x,z in P:pole(k,x,z,yaw=math.atan2(-DZ,DX)+1.57);Q.append((x,k.g(x,z)+8.15,z));k.solidbox(x-.18,z-.18,x+.18,z+.18,8)
    for a,b in zip(Q,Q[1:]):
        for o in(-.6,-.2,.2,.6):wire(k,(a[0]+o,a[1],a[2]),(b[0]+o,b[1],b[2]),.45)
        for i in range(6):y=-1.2-i*.16+k.R(-.05,.05);wire(k,(a[0]+.15,a[1]+y,a[2]),(b[0]+.15,b[1]+y,b[2]),.3+k.R(0,.5),.018)
    for (x,y,z) in Q:
        for i in range(7):a=k.R(0,6.28);r=k.R(.25,.45);yy=y-1.4-k.R(0,.6);k.tube([(x+.16+math.cos(t)*r*.6,yy+math.sin(t)*r,z+math.sin(a)*.1+math.cos(t)*.1) for t in np.linspace(0,6.28,11)],.012,BLACK,3,False)
        k.box(x+.12,y-2.6,z-.2,x+.4,y-2.0,z+.2,M(PL,0x6e7277,.6),.02)
    # umbrellas, baskets and mats
    V=['h_tomato','h_cauli','h_banana','h_marigold']
    for i,(x,z) in enumerate(((224.9,-38.6),(225.4,-41.8),(226.1,-44.6),(226.9,-49.6),(227.4,-52.6))):
        g=k.g(x,z);umbrella(k,x-.6,z,g,2.42,1.15,[0xb8241c,0x2c6f52,0xc2273f,0x2a4f9a,0xd07a1c][i],[0xe9d9c2,0xe9e4d2,0x7a1a2a,0xe9e4d2,0xf0dfb8][i],tilt=.12*(-1)**i)
        for j in range(4):heap(k,x+.15+(j%2)*.62,z-.75+(j//2)*.75,g+.02,V[(i+j)%4],.3,.24)
        k.box(x-1.0,g+.01,z-.9,x-.35,g+.05,z+.9,P_('sack',0,.95),f='tfkrl')
    # signpost at the lane
    x,z=221.4,-36.2;g=k.g(x,z);k.tube([(x,g,z),(x,g+3.1,z)],.04,STEEL,6);
    with k.at(x,g,z,YE):
        for i,c in enumerate(('n_abroad','n_medical')):k.box(-.75,2.35+i*.36,.04,.75,2.65+i*.36,.08,BLUEB);k.quad((-.73,2.37+i*.36,.085),(.73,2.37+i*.36,.085),(.73,2.63+i*.36,.085),(-.73,2.63+i*.36,.085),P_(c,.1))
    # the police room, 60 m up the road
    x,z=235.6-3.0,-95.0;g=k.g(x+2,z)
    with k.at(x,g+.02,z,YE):
        BL=M(PL,0x2a62a8,.65);W=M(PL,0xe6e4dc,.6);w,d=4.2,3.5
        k.cur=('police',0);k.solid([(-w/2,d/2),(w/2,d/2),(w/2,-d/2),(-w/2,-d/2)],g-1,4)
        k.box(-w/2-.25,-.3,-d/2-.25,w/2+.25,.2,d/2+.9,CON,.03)
        for yaw,W_,D_ in((0,w,d/2),(math.pi/2,d,w/2),(math.pi,w,d/2),(-math.pi/2,d,w/2)):
            with k.at(0,0,0,yaw):
                with k.at(-W_/2,0,D_):
                    f=Face(k,W_,BL)
                    if yaw==0:f.h.append((W_-1.15,W_-.2,.2,2.15));pane(k,W_-1.15,W_-.2,.2,2.15,-.05);f.win(.25,1.05,W_-1.6,1.1,'win',W,4)
                    else:f.win(.25,1.05,W_-.5,1.1,'win',W,4)
                    f.done(.2,2.2);k.box(0,2.2,-.05,W_,2.75,.06,M(PL,0x17305f,.6))
                    if yaw in(0,math.pi/2):k.quad((.2,2.24,.07),(W_-.2,2.24,.07),(W_-.2,2.72,.07),(.2,2.72,.07),P_('police',.35))
        r=M(CI,0x7fa0b8,.5,.35);a,b,y0,y1=w/2+.35,d/2+.35,2.75,3.55
        for V in(((-a,y0,b),(a,y0,b),(.5,y1,0),(-.5,y1,0)),((a,y0,-b),(-a,y0,-b),(-.5,y1,0),(.5,y1,0))):k.quad(*V,r)
        k.tri((a,y0,b),(a,y0,-b),(.5,y1,0),r);k.tri((-a,y0,-b),(-a,y0,b),(-.5,y1,0),r);k.box(-a,y0-.06,-b,a,y0,b,W)
        with k.level(1):
            k.box(-1.9,.2,d/2+.35,-.3,.62,d/2+.7,M(PL,0x8a5a34,.7),.02)
            for q in(-2.3,2.7):
                k.lathe([(.2,0),(.2,.04),(.13,.06),(.05,.7),(.03,.72),(0,.72)],M(PL,0xe0561c,.6),12,q,d/2+1.3);k.lathe([(.108,.26),(.085,.42)],M(PL,0xf2f0ea,.5),12,q,d/2+1.3)
BLUEB=M(PL,0x1f4fa0,.6)
