from parts import *
CENTRE=(-381,-291);WH=M(PL,0xe6e6de,.7);GN=M(PL,0x5a9560,.68);GN2=M(PL,0x3f6f4a,.7);TQ=M(PL,0x69a9a0,.65);RAW=M(CO,0x7f7b72,.95);GY=M(CO,0xa8a69e,.92);GD=M(PL,0xc99a34,.35,.8);DK=M(PL,0x2b3530,.8)
def dome(k,x,y,z,r,m=GN,n=18):
    with k.at(x,y,z):k.lathe([(r*.92,0),(r*.95,.12*r),(r*1.04,.35*r),(r*1.05,.6*r),(r*.94,.95*r),(r*.7,1.28*r),(r*.36,1.52*r),(r*.1,1.7*r),(0,1.8*r)],m,n);k.lathe([(r*.06,1.72*r),(r*.05,1.95*r),(r*.12,2.05*r),(r*.05,2.15*r),(r*.08,2.25*r),(0,2.6*r)],GD,8)
MB=M(TI,0xe9e8e2,.35);LG=M(PL,0x2f9a55,.65);BKS=M(PL,0x2a2d2c,.35)
def petals(k,r,y,n=18):   # a ring of white petals under a dome
    for i in range(n):
        a=i/n*6.2832
        with k.at(math.sin(a)*r,y,math.cos(a)*r,a,-.25):w=r*3.1416/n*.95;k.tri((-w,0,0),(w,0,0),(0,r*.42,.02),WH);k.tri((w,0,0),(-w,0,0),(0,r*.42,.02),WH)
def minar(k,x,z,y0,h,r,rings,tip='dome',n=14):
    """round tower: white with green and gold rings, a small gallery, then a green dome or a thin golden cone; h = up to the tip"""
    H=h-(2.6*r*1.05+.9 if tip=='dome' else 2.3)
    with k.at(x,y0,z):
        k.lathe([(r*1.25,-.6),(r*1.25,.5),(r*1.1,.65),(r,.8),(r*.86,H-.6),(r*1.05,H-.4),(r*1.42,H-.15),(r*1.42,H),(0,H)],WH,n)
        for i in range(rings):
            y=.8+(H-1.5)*(i+.6)/rings;q=r*(1-.14*(y/H));k.lathe([(q,y-.13),(q*1.13,y-.1),(q*1.13,y+.1),(q,y+.13)],LG,n);k.lathe([(q,y+.13),(q*1.07,y+.15),(q*1.07,y+.22),(q,y+.24)],GD,n)
        with k.level(1):
            for j in range(10):
                a=(j+.5)*.62832
                with k.at(math.sin(a)*r*1.36,H,math.cos(a)*r*1.36,a):w=r*.41;k.box(-w,.0,-.03,w,.5,.03,LG if j%2 else WH,0,f='fkt')
        if tip=='dome':
            k.lathe([(r*.8,H),(r*.8,H+.75),(r*1.02,H+.8),(r*1.02,H+.9)],WH,n);dome(k,0,H+.9,0,r*1.0,LG,14)
            for j in range(4):a=j*1.571+.78;k.box(math.sin(a)*r*.8-.05,H+.1,math.cos(a)*r*.8-.05,math.sin(a)*r*.8+.05,H+.7,math.cos(a)*r*.8+.05,GN2)
        else:k.lathe([(r*.75,H),(r*.75,H+.5),(r*.95,H+.6),(r*.6,H+.9),(r*.25,H+1.5),(r*.1,H+1.95),(r*.2,H+2.05),(0,H+2.3)],GD,10)
        k.solidbox(-r,-r,r,r,H,y0)
def lat(k,w,y,h,z,m=None):   # white open lattice rail with round-topped posts
    g=M(AT,(250,250,245),.7,0,0,'steelgate');n=max(1,round(w/1.65))
    for i in range(n):k.quad((w*i/n,y,z),(w*(i+1)/n,y,z),(w*(i+1)/n,y+h,z),(w*i/n,y+h,z),g,sub=(0,0,1,min(1,h/1.0)),two=True)
    k.box(0,y+h-.05,z-.05,w,y+h+.05,z+.05,m or WH,0,f='fktb')
    with k.level(1):
        for i in range(n+1):x=w*i/n;k.box(x-.09,y,z-.09,x+.09,y+h+.1,z+.09,WH,.01,f='fkrl');k.lathe([(.12,y+h+.1),(.13,y+h+.2),(.08,y+h+.3),(0,y+h+.34)],m or LG,8,x,z)
def building(k):
    """seen in Street View of 2024: the front looks EAST over a marble yard; three green domes in a row above it, a round tower at every corner"""
    X,Zs,W,D=-372.5,-287.5,16.5,18.5;y=k.g(-372.5,-296)+.1;H=7.5;k.cur=('masjid',0)
    with k.at(X,y,Zs,math.pi/2):   # +x = north along the front, +z = east
        put(k,W,D,H+.6);f=Face(k,W,WH);n=5;s=W/n
        for fl,(yb,h) in enumerate(((.25,3.0),(4.15,2.75))):
            for i in range(n):
                a=i*s+.55;w=s-1.1;f.h.append((a,a+w,yb,yb+h));arch(k,a,yb,w,h,WH,0,.5,w*.56,4,10,LG);k.reveal(a,a+w,yb,yb+h-w*.56,.5,WH,0)
                k.quad((a,yb,-.5),(a+w,yb,-.5),(a+w,yb+h,-.5),(a,yb+h,-.5),{**P_('win',.5 if fl==0 else .3,.4,(150,160,150)),'na':1})
                k.quad((a,yb,-.42),(a+w,yb,-.42),(a+w,yb+h,-.42),(a,yb+h,-.42),M(AT,(120,120,120),.5,.3,0,'steelgate'),two=True)
                with k.level(1):
                    for q in(.0,.33,.66,1):k.box(a+(w-.06)*q,yb,-.42,a+(w-.06)*q+.06,yb+h-.4,-.36,BLACK,0,f='frl')
                    k.box(a,yb+1.0,-.42,a+w,yb+1.07,-.36,GD,0,f='ftb')
        f.done(-.6,H)
        for fl,y0,y1 in((0,.12,3.35),(1,4.12,7.0)):   # pairs of round columns with green and gold heads
            for i in range(n+1):
                for q in(-.17,.17):
                    c=min(W-.16,max(.16,i*s+q));
                    with k.at(c,y0,.16):h=y1-y0;k.lathe([(.18,0),(.18,.18),(.125,.24),(.115,h-.5),(.13,h-.48)],WH,9);k.lathe([(.13,h-.48),(.2,h-.3),(.16,h-.24)],LG,9);k.lathe([(.16,h-.24),(.21,h-.12),(.21,h)],GD,9)
        # dark stone bands with pale panels between the floors and at the top; a step in front
        for yy in(3.4,6.98):
            k.box(-.05,yy,-.02,W+.05,yy+.62,.34,BKS,.03);
            for i in range(n):k.quad((i*s+.3,yy+.12,.345),(i*s+s-.3,yy+.12,.345),(i*s+s-.3,yy+.5,.345),(i*s+.3,yy+.5,.345),M(PL,0xd8d3bd,.5))
            k.box(-.08,yy+.6,-.02,W+.08,yy+.72,.44,LG,.02);k.box(-.08,yy-.08,-.02,W+.08,yy+.02,.4,GD,.01)
        k.box(-.1,-.6,0,W+.1,.12,1.1,MB,.02);k.box(-.1,-.6,0,W+.1,.22,.5,MB,.02)
        for w2,x2,z2,yy in((D,W,0,math.pi/2),(D,0,-D,-math.pi/2),(W,W,-D,math.pi)):
            with k.at(x2,0,z2,yy):
                g=Face(k,w2,WH);m=5;s2=w2/m
                for fl in(0,1):
                    for i in range(m):a=s2*i+s2/2-.65;yb=1.0+fl*3.6;g.h.append((a,a+1.3,yb,yb+2.0));arch(k,a,yb,1.3,2.0,WH,0,.2,.75,0,7,LG);k.reveal(a,a+1.3,yb,yb+1.25,.2,WH);pane(k,a,a+1.3,yb,yb+2.0,-.18,'win')
                g.done(-.8,H);k.box(0,3.4,-.02,w2,3.75,.12,LG,.02,f='ftb');k.box(0,H-.2,-.02,w2,H+.12,.2,WH,.03,f='ftb')
        k.quad((0,H,0),(W,H,0),(W,H,-D),(0,H,-D),CON)
        with k.at(0,H+.1,.1):lat(k,W,0,.8,0)
        for x2,z2,yy,w2 in((W,0,math.pi/2,D),(0,-D,-math.pi/2,D),(W,-D,math.pi,W)):
            with k.at(x2,H+.1,z2,yy):lat(k,w2,0,.8,-.06)
        for q in(.2,.5,.8):   # the three domes
            with k.at(W*q,H,-2.3):k.lathe([(1.85,0),(1.85,.75),(1.98,.82),(1.98,.95),(1.7,1.0)],WH,20);k.lathe([(1.87,.3),(1.92,.33),(1.92,.5),(1.87,.53)],LG,20);dome(k,0,1.0,0,1.62,LG,22);petals(k,1.72,1.0)
        minar(k,.1,.25,-.2,12.2,.86,5);minar(k,W-.1,.25,-.2,11.0,.74,5);minar(k,.2,-D+.2,-.2,13.0,.5,6,'cone',10);minar(k,W-.2,-D+.2,-.2,12.0,.44,5,'cone',10)
        with k.at(.1,8.6,.25):   # loudspeakers on the big tower
            for a in(.6,2.6,4.6):
                with k.at(math.sin(a)*.95,0,math.cos(a)*.95,a,math.pi/2):k.lathe([(.05,0),(.09,.18),(.26,.42)],M(PL,0xc9ccc8,.5,.3),12);k.lathe([(.25,.40),(.05,.2),(0,.2)],DARK,12)
        tank(k,5,-14,H,0x2f8a4a)
        # the marble yard, black lines in it
        L=8.0;k.box(0,-.5,1.1,W,.02,L,MB,0,f='ft')
        with k.level(1):
            for i in range(1,8):k.box(i*W/8-.03,.02,1.1,i*W/8+.03,.028,L-.2,BKS,0,f='t')
            for q in(2.8,4.5,6.2):k.box(.1,.02,q-.03,W-.1,.029,q+.03,BKS,0,f='t')
        # wall along the lane: off-white, bright green foot, outlines of arches; the gate near the north end
        OW=M(PL,0xddd9c8,.8);gx=14.0;go=1.2;hw=3.5
        for x0,x1 in((-.4,gx-go),(gx+go,W+1.4)):
            k.box(x0,-.8,L-.12,x1,hw,L+.12,OW,0,f='fkrlt');k.box(x0-.01,-.8,L-.13,x1+.01,.95,L+.15,LG,.01,f='fkrlt');k.box(x0-.02,hw-.06,L-.2,x1+.02,hw+.1,L+.2,LG,.02);k.solidbox(x0,L-.15,x1,L+.15,hw+.9,k.world(0,-.8,0)[1])
            with k.at(x0,hw+.1,L):lat(k,x1-x0,0,.85,0)
            m=max(1,round((x1-x0)/2.6));u=(x1-x0)/m
            for sd in(1,-1):
                with k.at(x0 if sd>0 else x1,0,L+.125*sd,0 if sd>0 else math.pi):
                    if x1-x0>3:
                        for i in range(m):
                            c=(i+.5)*u;r=u*.36;pts=[(c-r,1.0,0),(c-r,2.1,0)]+[(c-r*math.cos(t),2.1+r*.95*math.sin(t)+(.12 if abs(t-1.571)<.01 else 0),0) for t in np.linspace(.3,2.84,7)]+[(c+r,2.1,0),(c+r,1.0,0)];k.tube(pts,.05,LG,4,False)
        for sg_ in(-1,1):   # two small towers beside the gate
            q=gx+sg_*(go+.35)
            k.box(q-.35,-.8,L-.4,q+.35,4.6,L+.4,WH,.04);k.box(q-.38,-.8,L-.43,q+.38,.95,L+.43,LG,.02);k.box(q-.45,4.55,L-.5,q+.45,4.75,L+.5,LG,.03);k.solidbox(q-.38,L-.43,q+.38,L+.43,4.8,k.world(0,-.8,0)[1])
            k.lathe([(.3,4.75),(.3,5.4),(.38,5.45),(.38,5.55)],WH,10,q,L);dome(k,q,5.55,L,.34,LG,12)
        with k.at(gx-go,0,L+.3):   # scalloped arch over an iron door
            ow=2*go;arch(k,0,2.2,ow,1.75,WH,0,.6,1.45,4,12,LG);k.box(0,3.95,-.6,ow,4.9,0,WH,0,f='fkt');k.box(-.05,4.8,-.7,ow+.05,5.0,.1,LG,.03)
            k.quad((0,-.1,-.3),(ow,-.1,-.3),(ow,2.9,-.3),(0,2.9,-.3),M(PL,0x23272a,.45,.6));k.quad((ow,-.1,-.33),(0,-.1,-.33),(0,2.9,-.33),(ow,2.9,-.33),M(PL,0x23272a,.45,.6))
            with k.level(1):
                for i in range(9):k.box(.12+i*(ow-.24)/8-.02,0,-.3,.12+i*(ow-.24)/8+.02,2.75,-.26,M(PL,0x3a4044,.4,.7),0,f='frl')
                k.box(ow/2-.04,0,-.3,ow/2+.04,2.8,-.24,GD,0);k.lathe([(.42,0),(.42,.07),(0,.09)],LG,16) if 0 else None
            with k.at(ow/2,4.35,.02,0,math.pi/2):k.lathe([(.4,0),(.4,.06),(0,.07)],LG,16);k.lathe([(.3,.07),(.3,.09),(0,.1)],GD,16)
            with k.at(ow/2,5.0,-.3):k.lathe([(.62,0),(.62,.3),(.7,.36)],WH,14);dome(k,0,.36,0,.62,LG,16)
            for q in(-.35,ow+.35):k.tube([(q,5.9,-.3),(q,7.6,-.3)],.02,STEEL,4)
            k.solidbox(0,-.6,ow,0,5,k.world(0,-.8,0)[1])
    # veranda north of the yard, looking south
    with k.at(-371.9,y,-304.4,0):
        w=6.6;put(k,w,3.2,4.0);f=Face(k,w,WH)
        for i in range(3):a=.3+i*2.1;f.h.append((a,a+1.8,.1,2.9));arch(k,a,.1,1.8,2.8,WH,0,.4,1.0,4,8,LG);k.quad((a,.1,-1.2),(a+1.8,.1,-1.2),(a+1.8,2.9,-1.2),(a,2.9,-1.2),mul(WH,.55))
        f.done(-.5,3.7);k.box(-.1,3.6,-3.2,w+.1,3.85,.35,LG,.03);shell(k,w,3.2,3.7,WH,wins=False);k.quad((0,3.85,0),(w,3.85,0),(w,3.85,-3.2),(0,3.85,-3.2),CON)
def neighbours(k):
    """the two houses that belong to it on the lane"""
    k.cur=('side',0)
    with k.at(-363.0,k.g(-362,-312)+.05,-309.4,math.pi/2):   # white, green edges, long balcony, a shut shop
        w,d,H=6.3,7,9.4;put(k,w,d,H);f=Face(k,w,WH);f.shop(.5,2.6,None);f.win(3.9,1.0,1.6,1.5,'win',GN2,2,grille=True)
        for j in(0,1):f.win(.6,3.5+j*3.1,1.0,2.1,'win',GN2,1,sill=False);f.win(2.6,4.1+j*3.1,2.8,1.5,'win',GN2,3);balcony(k,.05,w-.05,3.35+j*3.1,1.0,'steelgate',WH)
        f.done(-.6,H);shell(k,w,d,H,mul(WH,.95));roof(k,w,d,H,WH,.8,trim=LG)
        for yy in(3.1,6.2,H-.1):k.box(-.04,yy,-.02,w+.04,yy+.18,.12,LG,.02,f='ftb')
    with k.at(-363.6,k.g(-362,-283)+.05,-279.0,math.pi/2):   # white, striped edge, green tank
        w,d,H=7.0,6.0,6.6;put(k,w,d,H);f=Face(k,w,WH);f.win(.6,1.0,1.5,1.5,'win',GN2,2,grille=True);f.h.append((3.0,4.1,.05,2.25));k.reveal(3.0,4.1,.05,2.25,.15,WH);k.quad((3,.05,-.13),(4.1,.05,-.13),(4.1,2.25,-.13),(3,2.25,-.13),GN2);f.win(4.9,1.0,1.5,1.5,'win',GN2,2,grille=True)
        for i in range(3):f.win(.6+i*2.15,4.2,1.5,1.5,'win',GN2,2)
        f.done(-.6,H);shell(k,w,d,H,mul(WH,.95));roof(k,w,d,H,WH,.8)
        for i in range(14):k.box(i*w/14,H-.2,-.02,(i+1)*w/14,H+.14,.16,(LG,TQ,WH)[i%3],0,f='ftb')
        tank(k,2,-3.4,H,0x2f8a4a);k.tube([(5,H,-1),(5,H+2.2,-1)],.03,STEEL,5)
        for a in(0,1.6,3.6):
            with k.at(5,H+2.0,-1,a,math.pi/2):k.lathe([(.04,.05),(.08,.2),(.24,.45)],M(PL,0xc9ccc8,.5,.3),10)
def hall(k):
    """the long wall towards the highway: high, grey and stained, a row of fourteen lobed arches along its top"""
    x0,x1,z0,z1=-394.8,-370.2,-280.6,-286;W=x1-x0;D=z0-z1;y=k.g(-383,-280);k.cur=('hall',0);H=9.0;yb=5.6
    with k.at(x0,y,z0,0):
        put(k,W,D,H+.3);f=Face(k,W,RAW);f.done(-.8,yb-.5);n=14;s=W/n;g=Face(k,W,GY)
        for i in range(8):x=i*(W-.35)/7;k.box(x,-.6,-.02,x+.35,yb-.5,.09,RAW,.02,f='frl')
        k.box(-.1,yb-.5,-.02,W+.1,yb-.25,.3,RAW,.03)
        for i in range(n):
            a=i*s+.25;w=s-.5;g.h.append((a,a+w,yb,yb+2.6));arch(k,a,yb,w,2.6,GY,0,.26,.95,3,9);k.reveal(a,a+w,yb,yb+1.65,.26,GY)
        g.done(yb-.25,H);k.box(-.1,H,-.3,W+.1,H+.2,.2,GY,.03);k.quad((0,yb-.25,-.26),(W,yb-.25,-.26),(W,yb-.25,-D),(0,yb-.25,-D),RAW);k.quad((0,yb-.25,-D+.02),(W,yb-.25,-D+.02),(W,H,-D+.02),(0,H,-D+.02),mul(GY,.8))
        for sgn,xx in((1,W),(-1,0)):
            with k.at(xx,0,-D if sgn<0 else 0,sgn*math.pi/2):q=Face(k,D,RAW);q.done(-.8,H)
        with k.at(W,0,-D,math.pi):q=Face(k,W,GY);q.done(-.8,H)
        k.quad((7,H,-.3),(W,H,-.3),(W,H,-D),(7,H,-D),CON)
        s_=M(CI,0x8d949a,.8);k.quad((-.4,H+.35,.6),(7.2,H+.35,.6),(7.2,H+1.3,-D-.2),(-.4,H+1.3,-D-.2),s_,two=True)
        with k.level(1):
            for i in range(9):   # stains that run down from the arches
                X=.6+k.R(0,W-1.4);w=k.R(.3,.9);k.quad((X+.1,yb-.6-k.R(1.2,3.6),.012),(X+w-.1,yb-.6-k.R(1.2,3.6),.012),(X+w,yb-.52,.012),(X,yb-.52,.012),M(CO,0x57544c,1))
def build(k):k.hide=[(-383,-283),(-376,-309),(-366.5,-312.5),(-366.6,-282.6)];building(k);neighbours(k);hall(k)   # the steps from the lane up to the highway are already in the map
