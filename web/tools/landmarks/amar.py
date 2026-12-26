from parts import *
CENTRE=(71,-84);BB_=lambda c,r=.9:M(BB,c,r)
cx=lambda z:float(np.interp(z,[-122,-98,-82,-50,-40],[68.6,69.1,70.4,73.7,74.8]))
def house(k,w,d,fl,m,trim,shops,style,top=None,g=3.35,h=3.05):
    """shops: [(width share, picture on the back wall or None = shut, board or None, awning colour or None)] from left to right"""
    H=g+fl*h;put(k,w,d,H);f=Face(k,w,m);tw=sum(q[0] for q in shops);x=0
    for sh,p,bd,aw in shops:
        s=w*sh/tw;f.shop(x+.15,s-.3,p,2.55,awn=aw)
        if bd:f.board(x+.07,2.78,s-.14,min(.82,max(.6,s*.2)),'n_'+bd,.16,.35)
        if p==12:   # gold and silver shops: a glass counter with red trays
            with k.level(1):k.box(x+.3,.18,-.55,x+s-.3,.95,-.12,M(PL,0x5a1420,.4),.02);k.quad((x+.34,.97,-.12),(x+s-.34,.97,-.12),(x+s-.34,.97,-.55),(x+.34,.97,-.55),P_('shop12',.5),sub=(0,.02,1,.3))
        x+=s
    nw=max(1,round(w/2.2));sw=w/nw
    for j in range(fl):
        y=g+j*h
        if style=='arch':
            for i in range(nw):a=i*sw+.4;b=sw-.8;f.h.append((a,a+b,y+.75,y+2.5));arch(k,a,y+.75,b,1.75,m,0,.2,b*.5,0,8,trim);k.reveal(a,a+b,y+.75,y+2.5-b*.5,.2,m);pane(k,a,a+b,y+.75,y+2.5,-.18,'win2');k.box(a-.08,y+.66,-.02,a+b+.08,y+.75,.12,trim,.015)
        elif style=='grille':
            for i in range(nw):f.win(i*sw+.35,y+.8,sw-.7,1.55,'curtain' if (i+j)%3==0 else 'win',trim,2,hood=True,grille=True)
        elif style in('glass','dark'):f.glass(.35,y+.4,w-.7,2.35,max(2,int(w//1.4)),1,'win2' if style=='glass' else 'win',DARK if style=='dark' else trim)
        elif style=='old':   # old house: narrow windows with wooden shutters, half of them open
            for i in range(nw):
                a=i*sw+sw/2-.5;f.win(a,y+.55,1.0,1.75,'win',WOOD,2,sill=True)
                for q,o in((-1,k.R()<.5),(1,k.R()<.5)):
                    if o:k.box(a-.52 if q<0 else a+1.02,y+.57,.0,a-.02 if q<0 else a+1.52,y+2.28,.05,mul(WOOD,.9),0,f='frltb')
                    else:k.box(a+.02 if q<0 else a+.5,y+.57,-.1,a+.5 if q<0 else a+.98,y+2.28,-.05,mul(WOOD,.8),0,f='f')
        else:   # balcony
            f.win(.45,y+.12,1.0,2.2,'win',WOOD,1,sill=False);f.win(1.9,y+.8,max(.9,w-2.5),1.5,'win',trim,2 if w<6 else 3);balcony(k,.1,w-.1,y,1.0,'grille',PALE)
            if k.R()<.6:
                with k.level(1):
                    for q in range(2):c=['cloth0','cloth2','cloth5','cloth3','cloth7'][int(k.R(0,5))];x=.6+q*(w-1.6)/2.4;k.quad((x,y+.15,1.0),(x+.5,y+.15,1.0),(x+.5,y+1.05,.97),(x,y+1.05,.97),{**P_(c,.06,.9),'na':1},two=True)
        k.box(-.02,y-.16,-.02,w+.02,y+.02,.14,trim,.02,f='ftb')
    f.done(-.6,H);shell(k,w,d,H,mul(M(CO,0xc2bbac,.92),1) if style!='grille' else M(BB,0x9a5a48,.92),wins=False);roof(k,w,d,H,m,.8,trim=trim);k.box(-.05,H-.12,-.02,w+.05,H+.06,.32,trim,.03)
    if 'tank' in(top or ''):tank(k,w*.4,-d*.45,H,0x2a6fb0 if '2' in top else 0x1c1d20)
    if top=='plants':[leaves(k,.5+i*(w-1)/4,H+1.05,-.25,.42,'leafA' if i%2 else 'g_bougain',4) for i in range(5)]
    if top in('shed','tin'):
        s_=M(CI,0x8e3a32 if top=='shed' else 0x8d949a,.75);e=.7 if top=='tin' else -.3;u=1.0 if top=='tin' else 2.3;k.quad((-.1,H+u,e),(w+.1,H+u,e),(w+.1,H+u+.9,-d+.2),(-.1,H+u+.9,-d+.2),s_,two=True);[k.box(x,H,z,x+.12,H+u+.1,z+.12,STEEL,f='fkrl') for x in(.2,w-.35) for z in(-.5,-d+.4)]
    return H
def row(k,side,L,z0):
    """houses along one side; side +1 = east side, fronts look west"""
    z=z0
    for i,(w,d,a) in enumerate(L):
        zb=z+w;xa,xb=cx(z)+side*4.75,cx(zb)+side*4.75
        A,B=(np.array([xa,z]),np.array([xb,zb])) if side>0 else (np.array([xb,zb]),np.array([xa,z]))   # left end first, seen from the street
        t=(B-A)/np.linalg.norm(B-A);k.cur=(('e' if side>0 else 'w')+('n' if (z+zb)/2<-88 else ''),0);mid=(A+B)/2;y=min(k.g(*A),k.g(*B))+.12
        with k.at(A[0],y,A[1],math.atan2(-t[1],t[0])):a(k,float(np.linalg.norm(B-A))-.06,d)
        z=zb
def build(k):
    """the real houses and shops in their real order, as Street View of July 2024 shows them (docs/streetview_butwal.json)"""
    k.hide=[];P=lambda c,r=.8:M(PL,c,r);WT=P(0xe8e3d6,.75);H=lambda *a,**q:(lambda k,w,d:house(k,w,d,*a,**q))
    # west side from north to south; the shops of a house are listed as seen from the street (left = south)
    row(k,-1,[(8.4,8.6,H(3,P(0xe0d6bb),WT,[(1,1,'saino',None),(1,15,'gwalior',None),(1,10,'himani',None)],'balcony','tank')),
     (5.3,9,H(3,P(0x6d7278,.5),P(0x9c2f28),[(1,15,'daura',None)],'dark','tank2')),
     (4.7,8.6,H(1,P(0x9a9c9c),WT,[(1,15,'kamana',0xa3123b)],'grille','plants')),
     (7.0,9.2,H(4,P(0xe2d8c0),WT,[(1,15,'sapana',None)],'dark','tank')),
     (5.8,8.6,H(4,BB_(0x9c4a38),WT,[(1,1,'firojah',None)],'grille','tank2')),
     (4.3,8.6,H(4,P(0xdcb9b4),WT,[(1,15,'mayur',None)],'balcony','tank')),
     (7.6,9.4,H(4,P(0xb9cfae),WT,[(1,15,'chandni',None)],'dark','tank')),
     (14.4,8.6,H(2,P(0xddd0a0,.9),P(0xe6e1cf),[(6.2,8,'aakriti',0x5f86a8),(2.2,15,'ina',None),(5.6,8,'option',0xd9d5c8)],'old','tin',h=2.8)),
     (5.0,8.6,H(3,P(0xe3b48f),WT,[(1,8,'lovely',0x5b2a86)],'balcony','tank')),
     (8.2,9.2,H(3,P(0xbd6a4c),WT,[(3.5,12,'gautam',None),(1.8,15,'silai',None),(2.9,8,'shoes',None)],'grille','shed')),
     (3.0,8.6,H(0,P(0x3f7f5a),WT,[(1,15,'sushma',None)],'grille','tin'))],-126.4)
    # east side from north to south (left = north)
    row(k,1,[(4.7,4.0,H(3,M(CO,0x9d968b,.93),WT,[(2.2,8,'butwalshoes',None),(2.7,12,'minakshi',None)],'balcony')),
     (9.9,5.4,H(3,P(0xc98550,.6),P(0x8a8f94,.5),[(3.5,1,'hamza',None),(3.2,None,'popularshoe',None),(3.8,15,'glamour',None)],'glass','tank')),
     (10.2,7.6,H(3,BB_(0x96442f),WT,[(5.6,12,'gandaki2',None),(4.6,9,'firojac',None)],'arch','tank2')),
     (6.3,7.6,H(2,P(0xc4bca9),WT,[(1,None,None,None)],'grille','tank')),
     (4.7,8.4,H(4,P(0x8fb09a,.5),WT,[(1,15,'sarees',None)],'glass','tank')),
     (6.6,8.6,H(4,P(0xe9e7df),WT,[(1,15,'aawas',None)],'glass','tank2')),
     (3.8,8.6,H(3,BB_(0xb25a50),WT,[(1,12,'nawa',None)],'grille','tank')),
     (4.2,8.6,H(2,P(0xe3d08f),WT,[(1,7,None,0xd9d5c8)],'balcony','shed')),
     (3.2,8.6,H(3,P(0xb02a22),P(0x8a8f94),[(1,15,'famous',None)],'dark','tank')),
     (4.6,8.6,H(3,P(0xe0d6bb),WT,[(1,8,'shoes',None)],'dark','tank2')),
     (5.0,8.6,H(2,P(0x7d9db5,.4),WT,[(2.1,11,'sagar',None),(2.9,12,'gulmeli',None)],'arch','plants')),
     (4.6,8.6,H(2,BB_(0xa05a40),P(0xa9a59b,.9),[(1,12,'parbat',None)],'grille','tank')),
     (4.9,8.6,H(3,P(0xe0bd52),WT,[(1,15,'emp',None)],'balcony','tank')),
     (3.4,8.6,H(3,P(0xe2b684),WT,[(1,12,'gulmeli',None)],'balcony','tank2'))],-122.0)
    # footpaths, black and white kerbs, tiled steps are part of the shops
    k.cur=('street',1);KB=M(PL,0x26262a,.8);YL=M(PL,0xe0ad16,.8);PAV=M(PV,0xb8ab98,.9)
    for side,z0,z1 in((-1,-126.4,-52.8),(1,-122,-46.5)):
        n=int((z1-z0)/1.6)
        for i in range(n):
            a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n;I,O=2.98*side,4.85*side;p=lambda z,o:(cx(z)+o,k.g(cx(z)+o,z)+.14,z);V=[p(a,I),p(b,I),p(b,O),p(a,O)];k.quad(*(V if side>0 else V[::-1]),PAV)
            for j in(0,1):
                c,e=a+(b-a)*j/2,a+(b-a)*(j+1)/2;q=(cx(c)+I,c),(cx(e)+I,e);ang=math.atan2(-(q[1][1]-q[0][1]),q[1][0]-q[0][0]);l=math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1])
                with k.at(q[0][0],k.g(*q[0]),q[0][1],ang):k.box(.005,-.1,-.09,l-.005,.16,.09,(YL if j else KB) if side<0 else PALE,.02,f='fkrlt')
    # poles with bundles of cables, wires over the street, strings of small flags, baskets and dummies outside the shops
    k.cur=('wires',0);P1=[(cx(z)-3.75,z) for z in(-116,-92,-68,-52)];P2=[(cx(z)+3.75,z) for z in(-104,-78,-57)]
    for x,z in P1+P2:pole(k,x,z,None,8.2,0);k.solid([(x-.15,z-.15),(x+.15,z-.15),(x+.15,z+.15),(x-.15,z+.15)],k.g(x,z),6)
    for L in(P1,P2):
        for a,b in zip(L,L[1:]):
            for i in range(7):o=k.R(-.3,.3);wire(k,(a[0]+o,k.g(*a)+6.4+i*.2,a[1]),(b[0]+o,k.g(*b)+6.4+i*.2,b[1]),k.R(.4,1.0),.014 if i%3 else .03,7)
    for i,(a,b) in enumerate(((P1[0],P2[0]),(P1[1],P2[0]),(P1[1],P2[1]),(P1[2],P2[1]),(P1[2],P2[2]))):
        for j in range(3):wire(k,(a[0],k.g(*a)+6.9+j*.25,a[1]),(b[0],k.g(*b)+6.9+j*.25,b[1]),.35+.2*j,.013,6)
    # yellow broken lines along both edges of the road
    k.cur=('street',1);YD=M(PL,0xd9a81c,.8)
    for side in(-1,1):
        for i in range(24):z=-124+i*3.2;q=lambda o,z_:(cx(z_)+side*o,k.g(cx(z_)+side*o,z_)+.03,z_);V=[q(2.6,z),q(2.6,z+1.6),q(2.72,z+1.6),q(2.72,z)];k.quad(*(V if side>0 else V[::-1]),YD)
    k.cur=('goods',1)   # taken in at night: landmarks.js shows them from 7 in the morning
    # suitcases before the bag shops, racks of cloth and dummies before the clothes shops
    for i in range(16):
        s=-1;z=-82.6+i*.82 if i<9 else -74.6+i*.1+(i-9)*.7;x=cx(z)-3.95;y=k.g(x,z)+.14;hh=k.R(.55,.8);C=M(PL,[0x23262b,0x8e1f2c,0x2a4f8f,0x5b2a6e,0x7a7f86,0xb0662a][i%6],.45)
        with k.at(x,y,z,math.pi/2+k.R(-.15,.15)):k.box(-.24,.05,-.14,.24,hh,.14,C,.05);k.tube([(-.13,hh,-.06),(-.13,hh+.3,-.06),(.13,hh+.3,-.06),(.13,hh,-.06)],.012,STEEL,4)
    for i,(s,z) in enumerate(((-1,-121.5),(-1,-99.5),(-1,-92.5),(1,-117.5),(1,-88),(1,-83),(-1,-104),(-1,-87),(1,-51.5))):
        x=cx(z)+s*4.0;y=k.g(x,z)+.14
        if i%3!=2:   # dummy in a kurta
            with k.at(x,y,z,-s*math.pi/2):k.lathe([(.2,0),(.2,.03),(.02,.05),(.02,.8)],DARK,8);k.lathe([(.24,.5),(.17,.95),(.14,1.1),(.19,1.35),(.12,1.48),(.05,1.52)],M(PL,[0xb8325f,0xd8cdb4,0xb03a2a,0x5a3f8f][i%4],.9),12);k.lathe([(.05,1.52),(.05,1.6),(.09,1.68),(.09,1.78),(0,1.86)],M(PL,0xd9b896,.6),10);k.solidbox(-.2,-.2,.2,.2,1.7,y)
        else:   # rack of clothes
            with k.at(x,y,z,-s*math.pi/2):
                k.tube([(-.8,0,0),(-.8,1.55,0),(.8,1.55,0),(.8,0,0)],.018,STEEL,5)
                for q in range(6):k.quad((-.72+q*.24,.35,.05*(q%2)),(-.36+q*.24,.35,.02),(-.36+q*.24,1.52,.0),(-.72+q*.24,1.52,.0),{**P_(['cloth0','cloth2','cloth5','cloth1','cloth7','cloth3'][q],.06,.9),'na':1},two=True)
                k.solidbox(-.8,-.12,.8,.12,1.5,y)
