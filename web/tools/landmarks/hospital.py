"""Lumbini Provincial Hospital and the foot bridge beside it, as Street View shows them in May 2024 (docs/streetview_butwal.json, places.hospital): the long blue building-site fence on a black and white stone wall,
the yellow gate with the small golden Buddha, piling rigs behind it, the yellow, grey and cream ward block, the cream four-storey block, the round water tower; the red and white old front is from a June 2018 view.
An open flat yard is left free around x 85, z 527 (r 14) as a landing place for a helicopter."""
from parts import *
CENTRE=(72,505)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
YEL=P(0xe6d08c,.85);CRM=P(0xded6bd,.85);GRY=P(0x9aa2ad,.7);RED=P(0x8e1c22,.7);WHT=P(0xe9e6dc,.8);BLU=M(CI,0x1e4f9e,.55,.1);BLU2=P(0x1b468e,.6);STN=P_('b_stone',0,.7);BRN=P(0x4a3530,.6,metal=.3);TEAL=P(0x55a6ad,.75);GATE=P(0xe9c47c,.8);SPEAR=M(AT,0xffffff,.6,.3,0,'b_spear')
def rail(k,p,q,h=1.1,m=BRN,posts=1.6,rows=4,r=.022):
    """pipe railing between two points (they may differ in height)"""
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);n=max(1,round(L/posts))
    for i in range(rows):y=np.array([0,h*(i+1)/rows,0]);k.tube([tuple(p+y),tuple(q+y)],r if i<rows-1 else r*1.35,m,4,False)
    for i in range(n+1):c=p+(q-p)*i/n;k.box(c[0]-.025,c[1]-.05,c[2]-.025,c[0]+.025,c[1]+h,c[2]+.025,m,f='fkrl')
def flight(k,x0,x1,z,dz,y,n,rise,run,y1):
    """stairs that go down from height y at z in the direction dz (+1 = south), n steps, thick sloping slab, low kerbs and railings"""
    C=M(CO,0xa49c90,.92);D=M(CO,0x8d8579,.92);e=lambda i:z+dz*run*i;top=lambda i:y-rise*i
    for i in range(1,n+1):
        a,b=sorted((e(i-1),e(i)));t=top(i);k.quad((x0,t,b),(x1,t,b),(x1,t,a),(x0,t,a),C);f=e(i-1);v=[(x0,t,f),(x1,t,f),(x1,t+rise,f),(x0,t+rise,f)];k.quad(*(v if dz>0 else [v[1],v[0],v[3],v[2]]),D);k.solid([(x0,a),(x1,a),(x1,b),(x0,b)],t-.5,.5)
    ya,yb,za,zb=y,top(n),z,e(n)
    for X,s in((x0,-1),(x1,1)):
        for q,w in((X,s),(X-s*.16,-s)):   # side slabs, 35 cm above the steps
            v=[(q,ya-.45,za),(q,yb-.45,zb),(q,yb+.35,zb),(q,ya+.35,za)];k.quad(*(v if (dz*w>0)==(False) else v[::-1]),C) if 0 else k.quad(*v,C,two=True)
        a,b=(X-s*.16,X) if s>0 else (X,X-s*.16);v=[(a,ya+.35,za),(b,ya+.35,za),(b,yb+.35,zb),(a,yb+.35,zb)];k.quad(*(v[::-1] if dz>0 else v),D,n=(0,1,0),two=True)
        with k.level(1):rail(k,(X-s*.08,ya+.33,za),(X-s*.08,yb+.33,zb),.95)
        for i in range(0,n,4):
            j=min(n,i+4);a,b=sorted((e(i),e(j)));k.solid([(X-s*.2,a),(X,a),(X,b),(X-s*.2,b)],top(j),rise*4+1.15)
    k.quad(*([(x0,yb-.45,zb),(x1,yb-.45,zb),(x1,ya-.45,za),(x0,ya-.45,za)][::-1 if dz<0 else 1]),D,two=True)
def bridge(k):
    k.cur=('fbridge',0);g=k.g(124,604);Y=g+5.9;C=M(CO,0xa49c90,.92);D=M(CO,0x8a8276,.92);IR=P(0x6d3f34,.6,metal=.2);z0,z1=602.5,605.5
    def col(x,z,y,s=.26):
        q=k.g(x,z);k.box(x-s,q-.3,z-s,x+s,y,z+s,C,f='fkrl');k.solid([(x-s,z-s),(x+s,z-s),(x+s,z+s),(x-s,z+s)],q-.3,y-q)
        with k.level(1):
            for f in range(2):
                yy=q+1.1+f*.95
                if k.R()<.75:k.quad((x+s+.01,yy,z+s-.05),(x+s+.01,yy,z-s+.05),(x+s+.01,yy+.8,z-s+.05),(x+s+.01,yy+.8,z+s-.05),P_('posters',0,.9),sub=(k.R(0,.2),.1,k.R(.6,.95),.9))
    k.box(120.9,Y-.32,z0,165.3,Y,z1,C,f='fkrltb')   # the walkway
    k.solid([(120.9,z0),(165.3,z0),(165.3,z1),(120.9,z1)],Y-.95,.95)
    for z in(602.8,605.2):k.box(127,Y-1.0,z-.08,160,Y-.32,z+.08,IR,f='fkb');[k.box(127+i*3,Y-.98,602.88,127.1+i*3,Y-.4,605.12,IR,f='rlb') for i in range(12)] if z<604 else 0
    for x in(121.3,126.6,159.6,164.9):
        for z in(602.8,605.2):col(x,z,Y-.32)
    for x in(121.3,159.6):   # frame of the towers: beams at 2.1 m, half walls with painted slogans
        for z in(602.8,605.2):k.box(x,k.g(x,z)+1.9,z-.12,x+5.3,k.g(x,z)+2.35,z+.12,C,f='fktb')
        [k.box(x+q-.12,k.g(x,604)+1.9,602.8,x+q+.12,k.g(x,604)+2.35,605.2,C,f='rltb') for q in(0,5.3)]
        k.box(x,k.g(x,604)-.2,602.62,x+5.3,k.g(x,604)+.55,602.8,C);k.box(x,k.g(x,604)-.2,605.2,x+5.3,k.g(x,604)+.55,605.38,C);k.solidbox(x,602.62,x+5.3,605.38,.6)
    y=k.g(143,604);k.lathe([(.42,-.3),(.42,Y-y-1.0)],P(0x8f6a5c,.8),12,143,604) if 0 else None
    with k.at(143,y,604):k.lathe([(.42,-.3),(.42,Y-y-1.0)],M(CO,0x9a7467,.85),12);k.box(-.9,Y-y-1.35,-1.5,.9,Y-y-1.0,1.5,IR);k.box(-1,-.2,-2.2,1,.32,2.2,P(0xa32a22,.8),.04,f='fkrlt',top=M(FF,0x6d7a48,.95));k.solidbox(-1,-2.2,1,2.2,.36);k.solidbox(-.45,-.45,.45,.45,5)
    # green boards of the road department along both sides, small roof with an old board on it in the middle
    for s,z in((1,z1+.06),(-1,z0-.06)):
        for i,c in enumerate(('fb0','fb1','fb2') if s>0 else ('fb2','fb_ad','fb1')):
            a,b=128+i*10.05,138+i*10.05;v=[(a,Y-.12,z),(b,Y-.12,z),(b,Y+1.42,z),(a,Y+1.42,z)];k.quad(*(v if s>0 else [v[1],v[0],v[3],v[2]]),P_(c,.12,.5));v=[(p[0],p[1],z-s*.04) for p in v];k.quad(*(v[::-1] if s>0 else [v[1],v[0],v[3],v[2]][::-1]),P(0x6c7671,.8))
        k.solid([(121,z-.1),(165.2,z-.1),(165.2,z+.1),(121,z+.1)],Y-.1,1.5) if 0 else None
        for a,b in((126.8,159.4),):k.solid([(a,z-.12),(b,z-.12),(b,z+.12),(a,z+.12)],Y-.1,1.5)
        with k.level(1):rail(k,(121 if s<0 or 1 else 0,Y,z-s*.1),(128,Y,z-s*.1),1.1) if 0 else None;rail(k,(127,Y,z-s*.12),(159.4,Y,z-s*.12),1.55,posts=3.2)
    for a,b in(((120.95,z0),(120.95,z1)),((165.25,z0),(165.25,z1))):
        with k.level(1):rail(k,(a[0],Y,a[1]),(b[0],Y,b[1]),1.1)
        k.solid([(a[0]-.08,a[1]),(a[0]+.08,a[1]),(b[0]+.08,b[1]),(b[0]-.08,b[1])],Y,1.15)
    k.box(141.2,Y+2.5,602.3,146.4,Y+2.62,605.7,P(0x5c6a70,.7,metal=.3),f='fkrltb');k.box(141.6,Y+2.62,604,146,Y+3.05,604.2,IR)
    with k.level(1):[k.box(x-.04,Y,z-.04,x+.04,Y+2.5,z+.04,IR,f='fkrl') for x in(141.5,146.1) for z in(602.7,605.3)]
    # stairs. west: one long flight south, two flights with a landing north. east: one flight each way
    n=22;r=5.9/n;flight(k,123.9,126.8,z1,1,Y,n,r,.5,g);q=k.g(125.3,611);col(125.3,611,Y-5.9*.5-.5,.24)
    flight(k,123.9,126.8,z0,-1,Y,12,r,.5,g);yl=Y-12*r;k.box(120.9,yl-.35,594.1,126.8,yl,596.5,C,f='fkrltb');k.solid([(120.9,594.1),(126.8,594.1),(126.8,596.5),(120.9,596.5)],yl-.4,.4);col(123.9,595.3,yl-.35,.34)
    m=10;flight(k,120.9,123.7,596.5,1,yl,m,(yl-k.g(122.3,602))/m,.56,g)
    with k.level(1):rail(k,(120.95,yl,594.15),(126.75,yl,594.15),1.1);rail(k,(120.95,yl,594.15),(120.95,yl,596.5),1.1);rail(k,(126.75,yl,594.15),(126.75,yl,596.5),1.1)
    for a,b,c,d in((120.9,594.05,126.8,594.2),(120.85,594.1,121,596.5),(126.7,594.1,126.85,596.5)):k.solid([(a,b),(c,b),(c,d),(a,d)],yl,1.15)
    for s,z in((1,z1),(-1,z0)):flight(k,159.5,162.3,z,s,Y,n,(Y-k.g(161,604+s*13))/n,.5,g);col(160.9,604+s*7,Y-5.9*.5-.5,.24)
    for a,b in((121,123.8),(162.4,165.3)):   # railings where no stairs join
        for z in((z0,z1) if a>150 else (z1,)):
            with k.level(1):rail(k,(a,Y,z),(b,Y,z),1.1)
            k.solid([(a,z-.08),(b,z-.08),(b,z+.08),(a,z+.08)],Y,1.15)
    with k.level(1):rail(k,(121,Y,z0),(123.8,Y,z0),1.1)
    k.solid([(121,z0-.08),(123.8,z0-.08),(123.8,z0+.08),(121,z0+.08)],Y,1.15)
def fence(k,pts,h=2.45,wall=.78,solid=True):
    """blue sheets on a low wall of split stone; pts in the order seen from outside, left to right"""
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(1,round(L/6));t=(b-a)/L;yaw=math.atan2(-t[1],t[0])
        for i in range(n):
            p=a+(b-a)*i/n;q=a+(b-a)*(i+1)/n;y=min(k.g(*p),k.g(*q));l=L/n
            with k.at(p[0],y,p[1],yaw):
                for j in range(3):k.quad((l*j/3,-.3+.3,.1),(l*(j+1)/3,0,.1),(l*(j+1)/3,wall,.1),(l*j/3,wall,.1),STN)
                k.quad((0,-.4,.1),(l,-.4,.1),(l,0,.1),(0,0,.1),CON);k.box(0,wall,-.14,l,wall+.07,.14,PALE,f='ftk');k.quad((l,-.4,-.1),(0,-.4,-.1),(0,wall,-.1),(l,wall,-.1),CON)
                k.quad((0,wall+.07,.02),(l,wall+.07,.02),(l,wall+h,.02),(0,wall+h,.02),mul(BLU,k.R(.88,1.08)));k.quad((l,wall+.07,0),(0,wall+.07,0),(0,wall+h,0),(l,wall+h,0),mul(BLU,.72))
                with k.level(1):
                    for v in(wall+.5,wall+1.5,wall+2.25):k.box(0,v,-.07,l,v+.06,0,STEEL,f='kt')
                    k.box(.02,0,-.12,.1,wall+h,-.04,STEEL,f='fkrl')
                k.solid([(0,-.16),(l,-.16),(l,.16),(0,.16)],y-1,wall+h+1)
def ward(k):
    """the long ward block: yellow part with ledges and red words, grey middle with green tanks, cream part with rows of four windows"""
    k.cur=('ward',0);y=k.g(46,470)
    with k.at(44,y,502,math.pi/2):
        w=66;d=26;H=10.4;put(k,w,d,H);f=Face(k,27,YEL)
        for j in range(3):
            yy=.9+j*3.4
            for i in range(9):
                if j or i!=4:f.win(.7+i*2.92,yy+.15,1.35 if i%3 else .95,1.45,'curtain' if (i*3+j)%5==0 else 'win',WHITE,2,sill=False)
        f.h.append((12.4,14.2,0,2.6));f.k.quad((12.4,0,-.5),(14.2,0,-.5),(14.2,2.6,-.5),(12.4,2.6,-.5),P_('win'));f.done(-.6,H)
        for j,c in((1,'h_ward1'),(2,'h_ward0')):
            v=j*3.4+.1;k.box(-.1,v,-.02,27,v+.42,.62,P(0xd9cfae,.85),f='frltb');k.quad((.2,v+.03,.63),(13.4,v+.03,.63),(13.4,v+.39,.63),(.2,v+.39,.63),P_(c,.1,.7))
            with k.level(1):
                for i in range(3):acbox(k,5+i*7.7,v+.5,0)
        k.box(-.2,H-.25,-.02,27,H+.12,.5,YEL,f='frltb');k.box(1.2,H-1.5,.03,2.6,H-.5,.08,P_('white',0,.7,(236,226,220)),f='frltb')
        with k.at(27,0,.5):   # grey middle, a little in front and higher
            f=Face(k,15,GRY);T=11.6
            for j in range(3):
                f.glass(.6,1.25+j*3.55,13.8,1.35,9,1,'win',WHITE,.12);k.box(-.05,.2+j*3.55,-.02,15.05,.42+j*3.55,.25,mul(GRY,1.18),f='frltb')
            f.done(-.6,T);k.quad((0,-.6,-8),(0,-.6,0),(0,T,0),(0,T,-8),GRY);k.quad((15,-.6,0),(15,-.6,-8),(15,T,-8),(15,T,0),GRY);k.quad((15,H,-8),(0,H,-8),(0,T,-8),(15,T,-8),GRY);k.quad((0,T,0),(15,T,0),(15,T,-8),(0,T,-8),CON);k.box(-.1,T-.02,-.1,15.1,T+.35,.12,mul(GRY,1.15),f='fkrlt')
            for i in range(3):tank(k,4.4+i*1.5,-2.5,T,0x2d8a56 if i!=1 else 0x24282c,1.5,.6)
        with k.at(42,0,0):
            f=Face(k,24,CRM)
            for j in range(3):
                for i in range(3):f.win(1.1+i*7.7,1.15+j*3.4,5.4,1.3,'win',WHITE,5,sill=True)
                [k.box(q*3,j*3.4+3.0,-.02,q*3+3,j*3.4+3.35,.12,PALE,f='ftb') for q in range(8)]
            f.done(-.6,H)
        # ends, back, roof
        for yaw,x,z,W,m in((math.pi/2,w,0,d,CRM),(-math.pi/2,0,-d,d,YEL),(math.pi,w,-d,w,CRM)):
            with k.at(x,0,z,yaw):
                f=Face(k,W,m)
                for j in range(3):
                    for i in range(int(W//5.2)):f.win(1.6+i*5.1,1.05+j*3.4,1.8,1.4,'win',WHITE,2,sill=False)
                f.done(-.6,H)
        roof(k,w,d,H,CRM,.75);tank(k,6,-9,H,0x1c1d20);tank(k,10,-12,H,0x1c1d20);k.box(20,H,-9,25,H+2.6,-4,YEL,f='fkrlt',top=CON);k.box(50,H,-14,55,H+2.6,-9,CRM,f='fkrlt',top=CON)
def old(k):
    """the red and white front of 2018: red columns and wire grilles below, a row of open white bays above, a slanting red wing"""
    k.cur=('old',0);y=k.g(33,536)
    with k.at(29.5,y,553,math.pi/2):
        w=34;d=33;H=7.4;put(k,w,d,H)
        # ground floor: red, between red columns white wire grilles before dark rooms
        f=Face(k,w,RED);b=w/10
        for i in range(10):
            a=i*b+.32;q=b-.64
            if i==4:f.h.append((a,a+q,0,2.75));k.reveal(a,a+q,0,2.75,1.6,RED);k.quad((a,0,-1.6),(a+q,0,-1.6),(a+q,2.75,-1.6),(a,2.75,-1.6),P_('curtain',.5,.5));k.quad((a,.02,0),(a+q,.02,0),(a+q,.02,-1.6),(a,.02,-1.6),M(CO,0xa39b8f,.6));continue
            f.h.append((a,a+q,.95,2.75));k.reveal(a,a+q,.95,2.75,.35,RED);pane(k,a,a+q,.95,2.75,-.33,'win');g=M(AT,0xffffff,.6,.1,0,'b_mesh')
            for j in range(2):k.quad((a+q*j/2,.95,-.05),(a+q*(j+1)/2,.95,-.05),(a+q*(j+1)/2,2.75,-.05),(a+q*j/2,2.75,-.05),g)
        f.done(-.6,3.55);k.box(-.1,3.0,-.02,w+.1,3.55,.22,RED,f='frltb')
        for i in range(11):k.box(i*b-.22,-.6,-.02,i*b+.22,3.0,.2,mul(RED,1.15),f='frl')
        # upper floor: open corridor, white fins, dark rain pipes
        k.quad((0,3.55,0),(w,3.55,0),(w,3.55,-2.2),(0,3.55,-2.2),M(CO,0xb0a99c,.7));k.quad((0,H-.3,-2.2),(w,H-.3,-2.2),(w,H-.3,0),(0,H-.3,0),mul(WHT,.85));f=Face(k,w,mul(WHT,.95),-2.2)
        for i in range(10):
            if i%2:f.win(i*b+.9,3.6,1.0,2.1,'win',WOOD,1,sill=False)
            else:f.win(i*b+.7,4.5,1.7,1.3,'win',WHITE,2,sill=False)
        f.done(3.55,H-.3);k.box(0,3.55,-.12,w,4.55,.04,WHT,f='fkt');k.box(-.1,H-.62,-.12,w+.1,H-.2,.06,WHT,f='fktb');k.box(-.25,H-.2,-.02,w+.25,H+.05,.75,RED,f='frltb')
        for i in range(11):
            x=i*b;v=[(x-.13,3.55,.1),(x+.13,3.55,.1),(x+.13,H-.2,.62),(x-.13,H-.2,.62)];k.quad(*v,WHT);[k.quad((q,3.55,-.12),(q,3.55,.1),(q,H-.2,.62),(q,H-.2,-.12),WHT,two=True) for q in(x-.13,x+.13)]
            if i%2:
                with k.level(1):k.tube([(x+.25,-.2,.24),(x+.25,H-.3,.2)],.045,DARK,5,False)
        for yaw,x,z,W in((math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yaw):
                f=Face(k,W,WHT)
                for j in range(2):
                    for i in range(int(W//4.6)):f.win(1.5+i*4.5,1.0+j*3.6,1.5,1.35,'win',RED,2,sill=False)
                f.done(-.6,H);k.quad((0,-.6,.01),(W,-.6,.01),(W,.8,.01),(0,.8,.01),RED)
        roof(k,w,d,H,WHT,.6,trim=RED);tank(k,8,-12,H,0x1c1d20);tank(k,24,-20,H,0x2a6fb0);tank(k,26,-20,H,0x1c1d20)
        # porch slab and ramp, red letters over the door, kiosk of the social service desk, flower beds with red walls
        k.box(4*b-1.6,2.85,0,5*b+1.6,3.02,3.6,PALE,.02,f='frltb');[k.lathe([(.14,-.3),(.14,2.86)],WHT,8,x,3.3) for x in(4*b-1.2,5*b+1.2)]
        k.quad((4*b,-.02,4.6),(5*b,-.02,4.6),(5*b,.16,0),(4*b,.16,0),CON)
        with k.level(1):
            k.quad((4*b-1.2,3.05,3.5),(5*b+1.2,3.05,3.5),(5*b+1.2,3.62,3.5),(4*b-1.2,3.62,3.5),P_('h_gate',.25),two=True)
            for a,c in((.4,3.6*b),(5.6*b,8.2*b)):
                k.box(a,-.3,.9,c,.42,1.05,RED,f='fktrl');k.quad((a,.3,1.0),(c,.3,1.0),(c,.3,.1),(a,.3,.1),M(FF,0x6d6048,.95));[leaves(k,a+.7+i*1.25,.75,.6,.5,'leafA' if i%3 else 'g_bougain',4) for i in range(int((c-a)/1.25))]
        with k.at(-3.2,0,1.6):k.box(0,-.3,-2,2.4,2.2,0,P(0xd7d6cf,.8),f='fkrl');k.box(-.3,2.2,-2.3,2.7,2.3,.7,M(CI,0x2d6fc0,.6),f='fkrltb');k.quad((.2,1.0,.01),(1.6,1.0,.01),(1.6,1.9,.01),(.2,1.9,.01),P_('win',.6));k.quad((.1,1.93,.03),(2.3,1.93,.03),(2.3,2.2,.03),(.1,2.2,.03),P_('h_social',.2));k.solidbox(0,-2,2.4,0,2.3)
        # the slanting red wing at the north end
        with k.at(w-.2,0,0):
            v=[(.2,-.5,.4),(3.6,-.5,3.4),(3.6,5.0,3.4),(.2,8.2,.4)];o=[(p[0]+.0,p[1],p[2]-.5) for p in v];k.quad(*v,RED);k.quad(*o[::-1],RED);k.quad(v[3],v[2],o[2],o[3],WHT,two=True);k.quad(v[1],o[1],o[2],v[2],RED,two=True);k.quad((1.1,1.2,1.24),(2.8,1.2,2.74),(2.8,3.6,2.74),(1.1,3.9,1.24),P_('win2',.3,.1));k.solid([(.2,-.1),(.2,.4),(3.6,3.4),(3.6,2.9)],y-1,6)
def cream(k):
    """the cream block of four storeys with dark eaves, right behind the steel shed"""
    k.cur=('cream',0);y=k.g(74,598);H=13.4;w,d=27,20;C=P(0xe8dfcf,.85)
    with k.at(60,y,609,0):
        put(k,w,d,H)
        for yaw,x,z,W in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yaw):
                f=Face(k,W,C);n=int(W//3.7);s=W/n
                for j in range(4):
                    for i in range(n):f.win(i*s+s/2-.8,1.05+j*3.3,1.6,1.25,'win',P(0x5c4a42,.6),2,sill=True,ac=(i+j*2)%5==3)
                    k.box(-.04,j*3.3+3.02,-.02,W+.04,j*3.3+3.2,.1,P(0xd4c8b2,.85),f='ftb')
                f.done(-.6,H)
        k.box(-1,H,-d-1,w+1,H+.28,1,P(0x3b3f45,.6),f='fkrltb');k.quad((0,H+.3,0),(w,H+.3,0),(w,H+.3,-d),(0,H+.3,-d),M(CO,0x8f8a80,.9));k.box(9,H+.28,-12,15,H+2.9,-6,C,f='fkrlt',top=CON);tank(k,17,-9,H+.28);tank(k,19,-9,H+.28,0x2d8a56)
def tower(k):
    """round yellow water tank on a frame of concrete legs"""
    k.cur=('tower',0);x,z=54,389;y=k.g(x,z);C=M(CO,0xcdb98a,.9);Q=[(math.sin(a)*3.1,math.cos(a)*3.1) for a in np.arange(6)*math.pi/3]
    with k.at(x,y,z):
        for a,b in Q:k.tube([(a*1.12,-.3,b*1.12),(a,13.2,b)],.26,C,6,False)
        for h in(4.2,8.6,13):[k.tube([(a[0]*(1.12-.12*h/13),h,a[1]*(1.12-.12*h/13)),(b[0]*(1.12-.12*h/13),h,b[1]*(1.12-.12*h/13))],.2,C,4,False) for a,b in zip(Q,Q[1:]+Q[:1])]
        k.lathe([(0,12.9),(3.2,13.1),(4.3,14.6),(4.3,18.2),(4.55,18.25),(4.5,18.5),(2.6,19.4),(.5,19.9),(.5,20.3),(0,20.4)],C,18,hard=.8);k.solid([(math.sin(a)*3.7,math.cos(a)*3.7) for a in np.arange(6)*math.pi/3],y-.3,3)
        with k.level(1):rail(k,(-.25,.4,4.6),(-.25,18.3,4.6),.0+.01,STEEL,20,1) if 0 else None;[k.box(-.3,.5+i*.45,4.35,.3,.54+i*.45,4.4,STEEL,f='fkt') for i in range(40)]
def rig(k,x,z,yaw,col,mast,h):
    """piling rig: tracks, house, tall mast with a cable and a drill rod"""
    y=k.g(x,z);C=P(col,.55,metal=.15)
    with k.at(x,y,z,yaw):
        for s in(-1,1):
            k.box(s*1.35-.35,.0,-2.1,s*1.35+.35,.85,2.1,P(0x26282b,.8),.12,f='fkrlt')
            with k.level(1):[k.lathe([(.0,-.36),(.3,-.36),(.3,.36),(0,.36)],DARK,8) if 0 else k.box(s*1.35-.38,.25,-1.7+i*.8,s*1.35+.38,.6,-1.35+i*.8,P(0x4b4d50,.7),f='rl') for i in range(5)]
        k.box(-1.3,.9,-2.6,1.3,2.5,.9,C,.08,f='fkrlt');k.box(-1.25,1.0,.9,-.2,2.75,2.0,C,.06,f='fkrlt');k.quad((-1.15,1.6,2.01),(-.3,1.6,2.01),(-.3,2.6,2.01),(-1.15,2.6,2.01),P_('win2',.05,.1));k.quad((-1.26,1.6,1.0),(-1.26,1.6,1.9),(-1.26,2.6,1.9),(-1.26,2.6,1.0),P_('win2',.05,.1))
        k.solidbox(-1.7,-2.6,1.7,2.1,2.7)
        k.box(.05,.5,2.5,.65,h,3.0,mast,f='fkrl');k.box(-.1,h,2.2,.8,h+.5,3.5,mast,.03);k.tube([(.35,.1,3.35),(.35,h-1,3.35)],.16,RUST,6);k.tube([(-.9,1.6,.6),(.2,h*.55,2.5)],.09,STEEL,5);k.tube([(1.0,1.6,.6),(.5,h*.55,2.5)],.09,STEEL,5);k.box(.0,3.2,3.0,.7,4.2,3.6,mul(C,.8),f='fkrltb');k.tube([(.1,h+.4,3.3),(.1,4,3.3)],.02,BLACK,3,False)
        with k.level(1):
            for i in range(int(h/1.6)):k.box(.0,1+i*1.6,2.45,.7,1.08+i*1.6,3.05,mul(mast,.7),f='fkrl')
        k.solidbox(0,2.4,.8,3.6,h)
def yard(k):
    """the building site: heaps of earth, cages of steel bars, a site hut, low sheds with tin roofs"""
    k.cur=('yard',0);rig(k,101,470,.6,0xd9d4c6,P(0xcfd0cc,.5,metal=.3),15.8);rig(k,111,446,2.2,0x79b530,P(0x86bd36,.5,metal=.2),19)
    E=M(DG,0xa0855f,.98)
    for x,z,r,h in((112,461,4.6,1.7),(118,456,3.2,1.2),(93,458,3.8,1.4),(108,492,3.4,1.1)):
        y=k.g(x,z)
        with k.at(x,y,z):n=11;R_=[k.R(.82,1.15) for _ in range(n)];p=lambda i,s,q:(math.sin(i/n*6.2832)*r*s*R_[i%n],q*h,math.cos(i/n*6.2832)*r*s*R_[i%n]);[(k.quad(p(i,1,-.15),p(i+1,1,-.15),p(i+1,.55,.62),p(i,.55,.62),E),k.tri(p(i,.55,.62),p(i+1,.55,.62),(0,h,0),E)) for i in range(n)]
        k.solid([(x+math.sin(a)*r*.6,z+math.cos(a)*r*.6) for a in np.arange(6)*math.pi/3],y-.2,h*.62+.2)
    for i,(x,z) in enumerate(((88,476),(88,478.2),(89,480.2),(116,480))):   # round cages of reinforcement
        y=k.g(x,z)+.45
        with k.level(1):
            for a in np.arange(7)*.8976:k.tube([(x-4.5,y+math.sin(a)*.42,z+math.cos(a)*.42),(x+4.5,y+math.sin(a)*.42,z+math.cos(a)*.42)],.022,RUST,3,False)
            for j in range(9):k.tube([(x-4.4+j*1.1,y+math.sin(a)*.42,z+math.cos(a)*.42) for a in np.linspace(0,6.2832,8)],.014,RUST,3,False)
        k.solidbox(x-4.5,z-.45,x+4.5,z+.45,.9)
    with k.at(114,k.g(114,508),508,math.pi/2):k.box(0,.1,-2.4,6,2.65,0,M(CI,0xd8d5c8,.6),f='fkrlt',top=M(CI,0x9fa6a8,.6));k.quad((.6,1.1,.01),(1.9,1.1,.01),(1.9,2.1,.01),(.6,2.1,.01),P_('win',.5));k.quad((2.7,.15,.01),(3.6,.15,.01),(3.6,2.2,.01),(2.7,2.2,.01),P(0x59646b,.6));k.solidbox(0,-2.4,6,0,2.7)
    for x,z,w,d in((57,476,9,36),(64,436,8,22)):   # tin roofs seen just over the fence
        y=k.g(x+w/2,z-d/2)
        with k.at(x,y,z,0):
            BR_=M(BR,0x9c6e5e,.9);put(k,w,d,3.1);[k.quad(*v,m) for v,m in(([(0,-1.2,0),(w,-1.2,0),(w,3.1,0),(0,3.1,0)],BR_),([(w,-1.2,0),(w,-1.2,-d),(w,3.1,-d),(w,3.1,0)],BR_),([(0,-1.2,-d),(0,-1.2,0),(0,3.1,0),(0,3.1,-d)],BR_),([(w,-1.2,-d),(0,-1.2,-d),(0,3.1,-d),(w,3.1,-d)],BR_))]
            T=M(CI,0x7d5a4c,.8);k.quad((-.5,2.95,.5),(w/2,4.3,.5),(w/2,4.3,-d-.5),(-.5,2.95,-d-.5),T,n=(-.4,.9,0),two=True);k.quad((w/2,4.3,.5),(w+.5,2.95,.5),(w+.5,2.95,-d-.5),(w/2,4.3,-d-.5),T,n=(.4,.9,0),two=True);k.tri((0,3.1,0),(w,3.1,0),(w/2,4.25,0),BR_);k.tri((w,3.1,-d),(0,3.1,-d),(w/2,4.25,-d),BR_)
            for i in range(int(d//4)):
                with k.at(w,0,-1.2-i*4,math.pi/2):pane(k,0,1.5,1,2.2,.02,'win');k.box(-.06,.94,.0,1.56,1.0,.08,PALE,f='ftb')
def front(k):
    """along the highway: fence, two gates, bus stop shelters, stone pillars with spear railings, steel shed"""
    k.cur=('front',0);X=lambda z:float(np.interp(z,[432,440,450,460,480,500,520,540,560,630],[132,131.2,130.2,129.2,127,126,125,123.4,122.6,122.2]))-.6
    fence(k,[(X(551),551),(X(530),530),(X(510),510),(X(486.4),486.4)]);fence(k,[(X(478.4),478.4),(X(455),455),(X(434),434)]);fence(k,[(X(434),434),(104,433.6)])
    # the gate
    zc=482.4;x=X(zc);y=k.g(x,zc)
    with k.at(x,y,zc,math.pi/2):
        k.cur=('gate',0)
        for s in(-1,1):
            c=s*3.35;k.box(c-.5,-.3,-.5,c+.5,4.55,.5,GATE,f='fkrl');k.solidbox(c-.55,-.55,c+.55,.55,5)
            for h in(1.55,3.05):k.box(c-.52,h,-.52,c+.52,h+.1,.52,RED,f='fkrltb')
            for q in(-.5,.42):k.box(c+q,.0,.5,c+q+.08,4.3,.52,RED,f='frl')
            k.box(c-.6,4.0,-.6,c+.6,4.3,.6,TEAL,f='fkrltb');k.box(c-.72,4.3,-.72,c+.72,4.6,.72,TEAL,.03,f='fkrltb')
            # small tiered roofs
            k.box(c-.55,5.5,-.55,c+.55,6.15,.55,GATE,f='fkrl');Z=[(.95,6.15),(.62,6.42),(.5,6.42),(.52,6.62),(.7,6.62),(.32,6.88),(.0,7.12)];k.lathe([(a*1.25,b) for a,b in Z],RED,4,c,0,math.pi/4,math.pi/4+2*math.pi,flat=True,hard=2)
        k.box(-4.3,4.6,-.42,4.3,5.35,.42,GATE,f='fkb');k.quad((-3.7,4.66,.43),(3.7,4.66,.43),(3.7,5.32,.43),(-3.7,5.32,.43),P_('h_gate',.25))
        k.box(-4.75,5.35,-.6,4.75,5.6,.6,TEAL,f='fkrltb')
        for s in(-1,1):v=[(s*4.75,5.35,.6),(s*5.15,5.95,.6),(s*4.4,5.6,.6)];k.tri(*(v if s>0 else [v[0],v[2],v[1]]),TEAL);k.tri(*[(a,b,-c) for a,b,c in(v if s<0 else [v[0],v[2],v[1]])],TEAL)
        # arch with the golden Buddha
        A=[(math.cos(t),math.sin(t)) for t in np.linspace(0,math.pi,11)]
        for(a,b),(c,d) in zip(A,A[1:]):
            r,q=1.65,1.05;k.quad((c*q,5.6+d*q*1.12,.3),(a*q,5.6+b*q*1.12,.3),(a*r,5.6+b*r*1.18,.3),(c*r,5.6+d*r*1.18,.3),GATE);k.quad((a*q,5.6+b*q*1.12,-.3),(c*q,5.6+d*q*1.12,-.3),(c*r,5.6+d*r*1.18,-.3),(a*r,5.6+b*r*1.18,-.3),GATE);k.quad((a*r,5.6+b*r*1.18,.3),(a*r,5.6+b*r*1.18,-.3),(c*r,5.6+d*r*1.18,-.3),(c*r,5.6+d*r*1.18,.3),GATE);k.quad((c*q,5.6+d*q*1.12,.3),(c*q,5.6+d*q*1.12,-.3),(a*q,5.6+b*q*1.12,-.3),(a*q,5.6+b*q*1.12,.3),GATE)
        k.box(-.75,7.45,-.5,.75,8.05,.5,GATE,f='fkrlt');k.lathe([(1.25,8.05),(.8,8.32),(.7,8.32),(.7,8.5),(.9,8.5),(.5,8.72),(.42,8.72),(.42,8.9),(0,9.2)],RED,4,0,0,math.pi/4,math.pi/4+2*math.pi,flat=True,hard=2,mats=[RED,RED,TEAL,TEAL,RED,TEAL,TEAL,RED])
        with k.level(1):k.lathe([(.42,5.62),(.46,5.75),(.34,5.86),(.3,5.95),(.22,6.0),(.24,6.2),(.17,6.38),(.08,6.44),(.12,6.52),(.12,6.64),(.05,6.74),(0,6.8)],GOLD,10,0,0);k.lathe([(.3,5.92),(.36,6.0),(.2,6.08)],GOLD,10,0,.1)
        # gate leaves of blue sheet: left one shut with the notice boards, right one stands open inwards
        k.box(-2.85,.1,-.3,.1,3.2,-.22,BLU,f='fkrlt');k.solidbox(-2.85,-.35,.1,-.15,3.2)
        with k.at(2.85,0,-.3,-math.pi/2+.25):k.box(-3.0,.1,-.04,0,3.2,.04,BLU,f='fkrlt');k.solidbox(-3,-.08,0,.08,3.2)
        with k.level(1):
            k.quad((-1.9,1.0,-.18),(-.5,1.0,-.18),(-.5,1.95,-.18),(-1.9,1.95,-.18),P_('h_closed',.2));k.box(.35,.0,.72,.42,3.3,.79,STEEL,f='fkrl') if 0 else None
        for q in(-4.55,-6.6):k.box(q,0,.35,q+.07,3.5,.42,STEEL,f='fkrl')
        k.quad((-6.7,1.35,.44),(-4.4,1.35,.44),(-4.4,3.55,.44),(-6.7,3.55,.44),P_('h_plan',.12),two=True)
    # second gate with the hospital board
    k.cur=('front',0);z=553.6;x=X(z);y=k.g(x,z)
    with k.at(x,y,z,math.pi/2):
        for s in(-1,1):
            c=s*2.1;k.solidbox(c-.35,-.35,c+.35,.35,2.6)
            for f_,yw in(((0,.35),0),((.35,0),math.pi/2),((0,-.35),math.pi),((-.35,0),-math.pi/2)):
                with k.at(c+f_[0],0,f_[1],yw):k.quad((-.35,-.3,0),(.35,-.3,0),(.35,2.6,0),(-.35,2.6,0),STN)
            k.box(c-.42,2.6,-.42,c+.42,2.75,.42,PALE,f='fkrltb')
        k.box(-2.5,2.75,-.12,2.5,2.9,.12,STEEL,f='fkrltb');k.quad((-2.3,2.95,.1),(2.3,2.95,.1),(2.3,4.75,.1),(-2.3,4.75,.1),P_('h_emerg',.35));k.box(-2.34,2.9,.02,2.34,4.79,.09,STEEL,f='krlt')
        with k.level(1):rail(k,(-.9,0,.5),(-.9,0,2.6),1.0,STEEL);rail(k,(1.1,0,.5),(1.1,0,2.6),1.0,STEEL)
        for q in(-.9,1.1):k.solidbox(q-.05,.5,q+.05,2.6,1)
    # stone pillars with spear railings down to the end of the grounds
    pts=[(X(z)-(2.6 if z>570 else 0),z) for z in(555.9,560,564.5,569,573.5,578,582.5,587,591.5,596,600.5,605,609.5,614,618.5,623,627)]
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        a,b=np.array(q),np.array(p);L=np.linalg.norm(b-a);t=(b-a)/L;y=min(k.g(*a),k.g(*b))
        with k.at(a[0],y,a[1],math.atan2(-t[1],t[0])):
            for x0,z_,yw in((0,.3,0),(.3,0,math.pi/2),(-.3,0,-math.pi/2),(0,-.3,math.pi)):
                with k.at(x0,0,z_,yw):k.quad((-.3,-.3,0),(.3,-.3,0),(.3,2.5,0),(-.3,2.5,0),STN)
            k.box(-.36,2.5,-.36,.36,2.62,.36,PALE,f='fkrltb');n=3
            for j in range(n):k.quad((.3+(L-.6)*j/n,0,.12),(.3+(L-.6)*(j+1)/n,0,.12),(.3+(L-.6)*(j+1)/n,.72,.12),(.3+(L-.6)*j/n,.72,.12),STN);k.quad((.3+(L-.6)*j/n,.75,0),(.3+(L-.6)*(j+1)/n,.75,0),(.3+(L-.6)*(j+1)/n,2.35,0),(.3+(L-.6)*j/n,2.35,0),SPEAR,two=True)
            k.box(.3,-.3,-.12,L-.3,.0,.12,CON,f='fk');k.quad((L-.3,0,-.12),(.3,0,-.12),(.3,.72,-.12),(L-.3,.72,-.12),CON);k.box(.3,.72,-.14,L-.3,.78,.14,PALE,f='fkt');k.solid([(-.3,-.3),(L,-.3),(L,.3),(-.3,.3)],y-.5,3.0)
    # the black steel shed behind them, blue boards stacked under it
    y=k.g(112,574);S=P(0x25272a,.6,metal=.4)
    for x in(106,111.5,117):
        for z in(565,572,579,586):k.box(x-.06,y-.2,z-.06,x+.06,y+4.1+(117-x)*.06,z+.06,S,f='fkrl');k.solidbox(x-.1,z-.1,x+.1,z+.1,4)
    k.quad((105.4,y+4.9,587),(117.8,y+4.15,587),(117.8,y+4.15,564),(105.4,y+4.9,564),M(CI,0x34383c,.6),two=True)
    with k.level(1):
        for z in(565,572,579,586):k.quad((106,y+4.2,z),(117,y+3.6,z),(117,y+4.15,z),(106,y+4.8,z),M(AT,0xffffff,.6,.3,0,'truss'),two=True)
    k.box(107,y,570,109.4,y+1.5,583,P(0xc5cdd4,.7),.03,f='fkrlt',top=BLU2);k.solidbox(107,570,109.4,583,1.5)
    # bus stops: a roof band with a board, a wall with posters, a bench
    for z,cell in((508.6,'b_everest'),(499,'bill2')):
        x=X(z)+1.0;y=k.g(x,z)
        with k.at(x,y,z+2.9,math.pi/2):
            w=5.8;k.box(-.15,2.55,-.5,w+.15,4.35,1.25,P(0xd9d7ce,.7),.03,f='rltbk');k.quad((-.15,2.55,1.25),(w+.15,2.55,1.25),(w+.15,4.35,1.25),(-.15,4.35,1.25),P_(cell,.35),sub=(0,.0,1,1) if cell=='b_everest' else (0,.18,1,.86));k.box(0,.0,-.42,w,2.4,-.32,P(0xd3cfc2,.8),f='fkrlt')
            for i in range(4):k.quad((.25+i*1.4,1.1,-.31),(1.4+i*1.4,1.1,-.31),(1.4+i*1.4,2.2,-.31),(.25+i*1.4,2.2,-.31),P_('posters',.1,.8) if i%2 else P_('bill%d'%(i//2),.15))
            k.box(.2,.0,-.3,w-.2,.45,.25,CON,.03,f='frlt');[k.box(q,0,1.0,q+.1,2.55,1.1,STEEL,f='fkrl') for q in(0,w-.1)];k.solidbox(0,-.45,w,.25,2.4)
            for q in(.0,w-.1):k.solidbox(q,1,q+.1,1.1,2.5)
    with k.level(1):k.box(150,0,0,150,0,0,CON) if 0 else None
    # a sign to stand before the old front, a flower bed round the bend of the drive with a low cream wall and red posts
    k.cur=('front',1)
    for x,z in((40,528),(38,549)):
        y=k.g(x,z)
        with k.at(x,y,z,1.2):k.quad((-.55,.45,.05),(.55,.45,.05),(.55,1.25,.0),(-.55,1.25,.0),P_('h_nopark',.05),two=True);[k.tube([(q,0,.25),(q,1.25,0),(q,0,-.25)],.018,DARK,4) for q in(-.55,.55)]
    k.cur=('front',0);CW=P(0xddc282,.85)
    for a,b in(((44,516),(53.6,516.6)),((44,512),(54.4,511.4)),((53.6,516.6),(56,505))   # the lane of the map (47,565)-(60,500) stays open
        ):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);t=(b-a)/L
        with k.at(a[0],min(k.g(*a),k.g(*b)),a[1],math.atan2(-t[1],t[0])):
            k.box(0,-.3,-.1,L,.85,.1,CW,f='fkrlt',top=PALE);k.solidbox(0,-.12,L,.12,.9)
            for i in range(int(L//3)+1):k.box(i*3-.14,-.2,-.13,i*3+.14,.9,.13,RED,f='fkrlt')
    # the flat roof of the empty yard needs nothing: free for a helicopter at 85, 527
def build(k):
    k.hide=[(94,514),(103,515),(87,517),(87,528),(88,547),(65,451),(48,451),(57,489),(103,455),(117,445),(91,451),(92,431),(86,511),(117,493),(118,472),(113,578),(93,596),(74,599),(32,470),(9,537),(58,413)][:20]
    k.clear=[[121.5,430,131.5,430,130.6,500,127.4,560,121.5,560],[29,502,59,502,59,557,29,557],[104.5,563,119,563,119,588,104.5,588],[120,593,127.4,593,127.4,618,120,618],[158.6,590,166,590,166,618,158.6,618],[68,510,103,510,103,545,68,545],[86,474,108,474,108,482,86,482]]
    front(k);bridge(k);ward(k);old(k);cream(k);tower(k);yard(k)
    k.cur=('wires',0)
