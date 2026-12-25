from parts import *
"""The Buddha garden on the island beside Amarpath: a big peepal on a stone platform, a white shrine, prayer wheels, a pillar with a golden Buddha"""
CENTRE=(105,84);WH=M(PL,0xe6e3da,.75);BR_=M(PL,0x9a5646,.8);ST=M(CO,0x5f5d5a,.92);GD=M(PL,0xd9a62e,.3,.95);GY=M(PL,0x8d9196,.4,.7);BRK=M(BB,0x94604f,.92)
P=[(99.8,73.6),(111.3,73.6),(110.9,84),(109.3,91.5),(107.6,95.2),(105.2,95.2),(102.6,86)]
def wall_(k,a,b,y,h=1.35):
    """pattern of black, grey and white bricks, with a red wavy top"""
    a,b=np.array(a),np.array(b);t=b-a;L=float(np.linalg.norm(t));n=max(1,round(L/1.5));u=L/n
    with k.at(a[0],y,a[1],math.atan2(-t[1],t[0])):
        k.box(0,-.5,-.1,L,h,.1,M(PL,0x9a9b9b,.8),0,f='fk');k.solidbox(0,-.12,L,.12,h+.3,y)
        with k.level(1):
            m=int(L/.42)
            for sd in(1,-1):
                for r in range(4):
                    for i in range(m):
                        c=(i+r)%3
                        if c==2:continue
                        x=i*L/m+(.0 if r%2 else L/m*.0);z=.104*sd;A,B=(x+.02,x+L/m-.02) if sd>0 else (x+L/m-.02,x+.02);k.quad((A,.12+r*.3,z),(B,.12+r*.3,z),(B,.38+r*.3,z),(A,.38+r*.3,z),M(PL,0x26272a if c==0 else 0xe4e2da,.7))
        for i in range(n):
            pts=[(i*u+u*j/6,h+.05+.28*math.sin(math.pi*j/6)) for j in range(7)]
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):k.box(x0,h-.02,-.13,x1,(y0+y1)/2+.04,.13,BR_,0,f='fkt')
def peepal(k,x,z,y):
    k.cur=('leaf_tree',0);B=M(CO,0x7d7060,.95);k.tube([(x,y-.4,z),(x+.1,y+1.2,z),(x-.1,y+3.0,z+.1),(x+.1,y+4.6,z)],[1.05,.78,.62,.5],B,12,False)
    for j in range(7):a=j*.9;k.tube([(x+math.sin(a)*1.5,y-.1,z+math.cos(a)*1.5),(x+math.sin(a)*.75,y+.5,z+math.cos(a)*.75),(x+math.sin(a+.2)*.5,y+1.8,z+math.cos(a+.2)*.5)],[.12,.26,.2],B,6,False)
    for j in range(8):
        a=j*.785+.2;r=k.R(3.2,5.0);h=k.R(6.0,9.6);e=(x+math.sin(a)*r,y+h,z+math.cos(a)*r);k.tube([(x,y+3.2+j%3*.5,z),(x+math.sin(a)*r*.45,y+4.4+(h-6)*.4,z+math.cos(a)*r*.45),e],[.32,.2,.08],B,6,False)
        for q in range(4):leaves(k,e[0]+k.R(-1.5,1.5),e[1]+k.R(-1.0,1.4),e[2]+k.R(-1.5,1.5),k.R(1.5,2.1),'g_peepal',5,(225,240,205),.8)
    for q in range(9):a=q*.7;leaves(k,x+math.sin(a)*k.R(.4,2.6),y+k.R(8.4,11.2),z+math.cos(a)*k.R(.4,2.6),2.1,'g_peepal',6,(235,245,215),.8)
def buddha(k,x,y,z,s=1,yaw=0):
    with k.at(x,y,z,yaw,sc=s):
        k.lathe([(.5,0),(.56,.06),(.5,.13),(.58,.2),(.5,.26)],GD,16)
        with k.at(0,.26,0):
            k.lathe([(.44,0),(.5,.08),(.42,.2),(.27,.26)],GD,14)   # crossed legs
            k.lathe([(.26,.2),(.25,.4),(.29,.62),(.27,.74),(.12,.8),(.09,.86)],GD,14);k.lathe([(.08,.84),(.13,.92),(.145,1.02),(.12,1.13),(.07,1.18),(.07,1.23),(0,1.27)],GD,12)
            for q in(-1,1):k.tube([(q*.27,.7,0),(q*.36,.45,.06),(q*.22,.27,.24),(0,.25,.3)],[.075,.07,.06,.05],GD,7,False)
def build(k):
    k.hide=[];k.clear=[[v for p in ((98.8,72.8),(112,72.8),(111.6,84),(110,92),(108.2,96.2),(104.4,96.2),(101.4,86)) for v in p]];y=max(k.g(*p) for p in P)+.02;k.cur=('garden',0)
    k.prism(P[::-1],-.0,0,ST) if 0 else None
    # ---- platform of dark stone with steps, rusty railings and the tree
    x0,x1,z0,z1=101.0,110.8,74.0,81.2;h=.95
    k.box(x0,y-.6,z0,x1,y+h,z1,ST,.05,top=M(CO,0x77736c,.92));k.box(x0-.08,y+h-.12,z0-.08,x1+.08,y+h+.02,z1+.08,M(CO,0x6d6963,.9),.03);k.solid([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y-1,1+h)
    G_=k.g(105.9,82.4);n=6;U=(y+h-G_)/(n+1)
    for i in range(n):t=y+h-(i+1)*U;q=z1+i*.2;k.box(104.4,G_-.4,q,107.4,t,q+.2,ST,.02);k.solid([(104.4,q),(107.4,q),(107.4,q+.2),(104.4,q+.2)],t-1,1)
    k.box(104.2,y+h,76,107.6,y+h+.42,79.2,M(CO,0x6d6963,.9),.05);k.solidbox(104.4,76.2,107.4,79,h+1.6,y)
    with k.level(1):
        for a,b in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x0,z1),(x0,z0)),((x0,z1),(104.3,z1)),((107.5,z1),(x1,z1))):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,round(L/1.2))
            for r in(.45,.9):k.tube([(a[0],y+h+r,a[1]),(b[0],y+h+r,b[1])],.022,RUST,5)
            for i in range(n+1):t=i/n;k.tube([(a[0]+(b[0]-a[0])*t,y+h,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,y+h+.95,a[1]+(b[1]-a[1])*t)],.028,RUST,5)
        for i in range(5):k.quad((104.25+i*.62,y+h+.05,79.22),(104.7+i*.62,y+h+.05,79.22),(104.7+i*.62,y+h+.4,79.22),(104.25+i*.62,y+h+.4,79.22),M(PL,[0xc8321f,0xe0a020][i%2],.8))
    peepal(k,105.9,77.6,y+h+.3)
    # ---- the white shrine
    k.cur=('garden',0)
    with k.at(104.2,y,88.0,-math.pi/2):   # door to Amarpath (west); +x = south
        pass
    sx0,sx1,sz0,sz1=104.6,109.4,83.6,87.8
    for yaw,x,z,w in((-math.pi/2,sx0,sz0,sz1-sz0),(0,sx0,sz1,sx1-sx0),(math.pi/2,sx1,sz1,sz1-sz0),(math.pi,sx1,sz0,sx1-sx0)):
        with k.at(x,y,z,yaw):
            f=Face(k,w,WH)
            if yaw<0:
                f.h.append((w/2-.8,w/2+.8,.2,2.5));k.reveal(w/2-.8,w/2+.8,.2,2.5,.25,WH);k.quad((w/2-.8,.2,-1.6),(w/2+.8,.2,-1.6),(w/2+.8,2.5,-1.6),(w/2-.8,2.5,-1.6),{**M(PL,0xb0602a,.8,0,.5),'na':1});k.quad((w/2-.8,.2,-.25),(w/2+.8,.2,-.25),(w/2+.8,.2,-1.6),(w/2-.8,.2,-1.6),MARB)
                for q in(-1,1):X=w/2+q*.8;V=[(X,.2,-.25),(X,.2,-1.6),(X,2.5,-1.6),(X,2.5,-.25)];k.quad(*(V if q<0 else V[::-1]),WH)
                k.quad((w/2-.8,2.5,-1.6),(w/2+.8,2.5,-1.6),(w/2+.8,2.5,-.25),(w/2-.8,2.5,-.25),WH);buddha(k,w/2,.75,-1.15,.95);k.box(w/2-.6,.2,-1.5,w/2+.6,.75,-.75,BR_,.02)
                f.board(.35,2.82,w-.7,.55,'n_namo',.12,.45);k.box(w/2-1.0,-.3,.0,w/2+1.0,.18,.7,MARB,.02)
            else:f.win(w/2-.6,1.1,1.2,1.1,'win',BR_,2,grille=True)
            f.done(-.5,3.6);k.box(-.02,2.7,-.02,w+.02,3.45,.09,BR_,.02,f='ftb');k.box(-.15,3.5,-.02,w+.15,3.68,.22,WH,.02)
    k.solid([(sx0,sz0),(sx1,sz0),(sx1,sz1),(sx0,sz1)],y-1,5.2);k.quad((sx0,y+3.68,sz1),(sx1,y+3.68,sz1),(sx1,y+3.68,sz0),(sx0,y+3.68,sz0),WH)
    with k.at(107,y+3.68,85.7):   # golden stupa top on a white dome, eyes left out
        k.box(-1.5,0,-1.5,1.5,.28,1.5,WH,.03);k.lathe([(1.35,.28),(1.33,.7),(1.1,1.15),(.7,1.45),(.42,1.55)],WH,22);k.box(-.38,1.5,-.38,.38,2.0,.38,GD,.03);k.lathe([(.4,2.0),(.36,2.1),(.33,2.2),(.3,2.3),(.26,2.42),(.22,2.55),(.17,2.68),(.11,2.82),(.05,2.95),(.12,3.02),(.05,3.1),(.02,3.3),(0,3.35)],GD,14)
    # ---- patterned walls round the southern part, prayer wheels on the side of Amarpath
    for a,b in(((102.0,82.6),(103.1,86.4)),((103.1,86.4),(105.3,94.7)),((105.3,94.7),(107.3,94.7)),((107.3,94.7),(109.0,91.0)),((109.0,91.0),(110.5,84.2)),((110.5,84.2),(110.7,82.6))):wall_(k,a,b,min(k.g(*a),k.g(*b))+.05)
    k.cur=('wheels',1)
    for i in range(9):
        t=(i+.5)/9;x=103.35+t*1.75+.42;z=86.5+t*6.6;g=y;k.box(x-.25,g-.3,z-.25,x+.25,g+.75,z+.25,WH,.02);k.lathe([(.05,.78),(.2,.82),(.21,.9),(.19,.95),(.19,1.35),(.21,1.4),(.2,1.48),(.05,1.52)],GY,14,x,z) if 0 else None
        with k.at(x,g,z):k.lathe([(.05,.78),(.2,.82),(.21,.9),(.19,.95),(.19,1.35),(.21,1.4),(.2,1.48),(.05,1.52)],GY,14);k.lathe([(.192,1.1),(.2,1.11),(.2,1.2),(.192,1.21)],GD,14)
        k.solidbox(x-.25,z-.25,x+.25,z+.25,1.5,g)
    for a,b in(((103.7,86.3),(105.6,93.3)),):
        for dx in(-.05,.65):k.tube([(a[0]+dx,y+1.75,a[1]),(b[0]+dx,y+1.75,b[1])],.03,BR_,5)
        for t in(0,.33,.66,1):k.tube([(a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,y+1.8,a[1]+(b[1]-a[1])*t)],.035,BR_,5)
    # ---- brick pillar with the little golden Buddha under a white parasol
    k.cur=('garden',0);px,pz=107.0,92.6
    k.box(px-.75,y-.5,pz-.75,px+.75,y+.5,pz+.75,WH,.04);k.box(px-.45,y+.5,pz-.45,px+.45,y+4.5,pz+.45,BRK,.02);k.box(px-.62,y+4.5,pz-.62,px+.62,y+4.72,pz+.62,WH,.03);buddha(k,px,y+4.72,pz,.75,math.pi*.0);k.solidbox(px-.75,pz-.75,px+.75,pz+.75,4.8,y)
    k.tube([(px-.3,y+4.7,pz-.35),(px-.3,y+6.5,pz-.35),(px,y+6.75,pz)],.025,GD,5);k.lathe([(.8,6.3),(.72,6.42),(.45,6.62),(.12,6.75),(0,6.78)],WH,16,px,pz) if 0 else None
    with k.at(px,y,pz):k.lathe([(.8,6.15),(.8,6.3),(.72,6.42),(.45,6.62),(.12,6.75),(.04,6.95),(0,7.0)],M(PL,0xf0ede2,.8),16);k.lathe([(.12,6.7),(.45,6.58),(.78,6.28)],M(PL,0xc9b98a,.8),16)
    k.cur=('green',1)
    for i in range(16):x=k.R(105.8,109.0);z=k.R(88.4,91.2);leaves(k,x,y+.35,z,.45,['g_weed','leafA','g_bougain','leafA'][i%4],4)
    for i,(a,b) in enumerate((((105.9,77.6,8),(107,92.6,6.6)),((102,83,4.4),(105.9,77.6,7)),((110,84,4.2),(105.9,77.6,7.4)))):flagstring(k,(a[0],y+a[2],a[1]),(b[0],y+b[2],b[1]),.8,16,'flags',.34)
MARB=M(TI,0xe6e4dc,.35)
