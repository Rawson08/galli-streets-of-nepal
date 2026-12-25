from parts import *
"""The red temple on the Siddhartha Highway, as Street View of July 2024 shows it: shops below, a tower with three roofs and four bell domes on top"""
CENTRE=(196,107);SAL=M(PL,0xcc6d5c,.85);SAL2=M(PL,0xb65c4d,.85);RED=M(PL,0xa04234,.7);OR=M(PL,0xd4491f,.75);BRW=M(PL,0x5a3426,.85);QU=M(BB,0x8f3f33,.9);GN=M(PL,0x2f7d4c,.6);GD=M(PL,0xd9a62e,.35,.85);WH=M(PL,0xe8e2d2,.7)
def lattice_win(k,f,x,y,w=1.0,h=1.15):
    f.h.append((x,x+w,y,y+h));k.reveal(x,x+w,y,y+h,.14,SAL2);k.quad((x,y,-.12),(x+w,y,-.12),(x+w,y+h,-.12),(x,y+h,-.12),DARK);k.quad((x,y,-.08),(x+w,y,-.08),(x+w,y+h,-.08),(x,y+h,-.08),M(AT,(120,80,55),.8,0,0,'steelgate'),two=True)
    for d,u,t in((.16,.0,.10),(.28,.1,.10),(.4,.2,.09)):k.box(x-d,y+h+u,-.02,x+w+d,y+h+u+t,.06+d*.5,BRW,.015)
    k.box(x-.25,y-.1,-.02,x+w+.25,y,.16,BRW,.015)
SALN=M(PL,0xcc6d5c,.85,0,.11);REDN=M(PL,0xa04234,.7,0,.09);ORN=M(PL,0xd4491f,.75,0,.17);GDN=M(PL,0xd9a62e,.35,.85,.3)   # lit from below in the evening
def bell(k,x,z,y,r=1.15,h=2.6):
    with k.at(x,y,z):
        k.lathe([(r,0),(r*.99,h*.2),(r*.93,h*.42),(r*.8,h*.63),(r*.6,h*.82),(r*.42,h*.92)],SALN,18)
        for j in range(6):
            a=j*1.0472
            with k.at(0,0,0,a):k.tube([(0,0.02,r*1.0),(0,h*.42,r*.94),(0,h*.63,r*.81),(0,h*.82,r*.61),(0,h*.92,r*.43)],.045,REDN,5,False)
        k.lathe([(r*.42,h*.9),(r*.55,h*.94),(r*.5,h*1.0),(r*.36,h*1.03)],GN,16);k.lathe([(r*.36,h*1.02),(r*.42,h*1.06),(r*.3,h*1.12),(r*.14,h*1.17)],WH,14);k.lathe([(r*.14,h*1.16),(r*.2,h*1.22),(r*.06,h*1.3),(r*.03,h*1.42),(0,h*1.46)],GDN,8)
        k.tube([(.12,h*1.1,0),(.12,h*1.75,0)],.014,STEEL,4);k.tri((.12,h*1.75,0),(.12,h*1.5,0),(.62,h*1.6,.05),REDN);k.tri((.12,h*1.5,0),(.12,h*1.75,0),(.62,h*1.6,.05),REDN)
def tower(k,x,z,y):
    with k.at(x,y,z):
        def sq(a,y0,y1,m):k.box(-a,y0,-a,a,y1,a,m,.02,f='fkrlt')
        def rf(e,t,y0,h,th=.16):   # square roof: eaves e, top t, orange-red below
            for q in range(4):
                with k.at(0,0,0,q*math.pi/2):k.quad((-e,y0,e),(e,y0,e),(t,y0+h,t),(-t,y0+h,t),REDN);k.quad((-t,y0-.05,t),(t,y0-.05,t),(e,y0-th,e),(-e,y0-th,e),ORN);k.quad((-e,y0-th,e),(e,y0-th,e),(e,y0,e),(-e,y0,e),mul(REDN,.8))
            with k.level(1):
                for q in range(4):
                    with k.at(0,0,0,q*math.pi/2):
                        for i in range(7):u=-1+2*i/6;k.tube([(u*t*.98,y0-.1,t),(u*e*.96,y0-th-.03,e*.97)],.03,SAL2,4,False)
        sq(1.95,0,2.55,SALN);rf(3.65,1.5,2.75,1.0);sq(1.45,3.6,4.75,SALN);rf(2.75,1.05,4.95,.85);sq(1.0,5.7,6.55,SALN);rf(2.0,.12,6.75,1.15)
        k.lathe([(.16,7.85),(.34,7.95),(.3,8.05),(.42,8.2),(.36,8.45),(.14,8.62),(.2,8.75),(.07,8.9),(.04,9.25),(0,9.3)],GDN,12)
        with k.level(1):   # a small door and white lines
            k.box(-.45,.05,1.94,.45,1.95,1.99,SAL2,.01);k.box(-.52,1.95,1.94,.52,2.05,2.02,WH)
            for q in(-1,1):k.tube([(q*3.6,2.72,3.6),(q*3.6,2.35,3.6)],.012,STEEL,3);k.lathe([(.0,2.38),(.05,2.35),(.09,2.2),(.1,2.18)],GDN,7,q*3.6,3.6)
def build(k):
    k.hide=[(196,102),(196,112),(198.3,117.6)];y=k.g(202,104)+.08;H=5.9;k.cur=('temple',0)
    with k.at(201.1,y,110.1,math.pi/2):   # front to the highway (east); +x = north
        w,d=12.3,10.3;put(k,w,d,H);f=Face(k,w,SAL)
        f.shop(.4,2.7,6,2.35);f.shop(3.5,2.6,0,2.35);f.shop(6.5,2.3,None,2.35);f.shop(9.2,2.6,10,2.35)
        for x in(1.2,4.6,8.6):lattice_win(k,f,x,3.55)
        for x in(1.1,4.5,8.5):f.h.append((x,x+1.25,5.12,5.42));k.reveal(x,x+1.25,5.12,5.42,.2,SAL2);k.quad((x,5.12,-.19),(x+1.25,5.12,-.19),(x+1.25,5.42,-.19),(x,5.42,-.19),BLACK)
        f.done(-.6,H);k.box(-.1,H-.02,-d,w+.35,H+.26,.55,SAL2,.03);k.box(-.05,2.72,-.02,w+.05,2.9,.22,SAL2,.02)
        k.box(-.0,H+.24,-d+.2,w+.1,H+.3,.4,M(CO,0x9d8f86,.92),0,f='t')
        with k.level(1):
            for i in range(14):   # brick corner, long and short
                q=.55 if i%2 else .35;k.box(w-q,.1+i*.41,-.01,w+.03,.46+i*.41,.05,QU,.012,f='flt');k.box(w-.01,.1+i*.41,-(.9-q),w+.05,.46+i*.41,.03,QU,.012,f='rkt')
        f.board(3.4,2.95,2.7,.62,'n_anil',.14,.35);f.board(9.1,2.95,2.8,.78,'n_busw',.14,.35);board(k,9.2,.25,2.6,.75,.42,'n_busw',.06,.1);awning(k,.3,3.2,2.45,.05,0x2c6f52,1.5,.4)
        with k.at(w,0,0,math.pi/2):   # north side along the lane
            g=Face(k,d,SAL);g.shop(.5,2.5,7,2.35);
            for x in(3.8,7.4):lattice_win(k,g,x,3.55)
            lattice_win(k,g,.9,3.55);g.done(-.6,H);k.box(0,2.72,-.02,d,2.9,.14,SAL2,.02,f='ftb')
        with k.at(w,0,-d,math.pi):g=Face(k,w,SAL2);g.win(2,3.6,1.2,1.2);g.win(7,3.6,1.2,1.2);g.done(-.6,H)
        with k.at(0,0,-d,-math.pi/2):g=Face(k,d,SAL2);g.done(-.6,H)
        R=H+.28;tower(k,6.1,-4.7,R)
        for x,z in((2.4,-1.45),(9.9,-1.45),(9.9,-8.4),(2.4,-8.4)):bell(k,x,z,R)
        for i in range(5):leaves(k,.5+i*.42,R+.45,-.3-i%2*.4,.5,'leafA' if i%2 else 'g_bougain',5)
        with k.at(11.6,R+.3,-4,.8,math.pi/2):k.lathe([(.05,0),(.1,.2),(.3,.5)],M(PL,0xc9ccc8,.5,.3),12)
    with k.at(200.6,y,118.6,math.pi/2):   # the south wing: a dark wooden balcony, water tank, plants
        w,d,h=8.5,5.0,5.5;put(k,w,d,h);f=Face(k,w,SAL);f.shop(.5,2.6,None,2.35);f.shop(3.6,1.9,6,2.35);f.shop(6.0,2.1,0,2.35);f.win(.8,3.7,1.1,1.3,'win',BRW,2);f.win(6.4,3.6,1.1,1.5,'win',BRW,2);f.h.append((2.7,5.4,2.95,5.0));k.reveal(2.7,5.4,2.95,5.0,1.0,SAL2);k.quad((2.7,2.95,-1),(5.4,2.95,-1),(5.4,5.0,-1),(2.7,5.0,-1),mul(SAL2,.7))
        f.done(-.6,h);k.box(2.6,2.85,-.95,5.5,3.0,.35,BLACK,.02)
        for i in range(12):k.box(2.65+i*.255,3.0,.24,2.71+i*.255,3.95,.3,DARK,0,f='fkrl')
        k.box(2.6,3.95,.2,5.5,4.05,.34,DARK,.01);k.box(2.6,5.0,-.02,5.5,5.12,.4,BLACK,.02)
        shell(k,w,d,h,SAL2,wins=False);roof(k,w,d,h,SAL,.55,trim=SAL2);tank(k,1.4,-2.5,h);tank(k,2.9,-2.5,h,0x2f8a4a)
        for i in range(6):leaves(k,4.6+i*.6,h+.8,-.3,.45,'leafA' if i%3 else 'g_bougain',5)
        with k.level(1):   # evening lamps and shoes before the porch, a string of white paper flags over it
            for i in range(5):x=3.75+i*.36;k.lathe([(0,.03),(.05,.04),(.065,.075),(.045,.07)],M(PL,0xb5593a,.9),7,x,.35);k.lathe([(.012,.07),(.018,.1),(0,.15)],M(PL,0xffb844,.4,0,2.2),5,x,.35)
            k.lathe([(.06,.03),(.03,.07),(.05,.13),(0,.13)],GD,7,5.75,.4)
            for i in range(6):
                for q in(0,.1):k.box(3.4+i*.3+q-.035,.02,.75,3.4+i*.3+q+.03,.07,.97,M(PL,[0x3a2a20,0x20242c,0xa33a4a][i%3],.8),.012)
            flagstring(k,(2.6,2.7,.35),(5.5,2.7,.35),.12,10,'bunting',.2)
    k.cur=('yard',1)   # flower garlands, an umbrella and a red drinks table before the shops
    for i in range(7):
        z=106.4-i*.32;k.quad((201.25,y+1.2,z),(201.25,y+1.2,z-.24),(201.25,y+2.4,z-.24),(201.25,y+2.4,z),{**P_('garland',.1,.9),'na':1},two=True)
    x,z=202.3,112.6;g=k.g(x,z);umbrella(k,x,z,g,2.15,1.15,0xe0b52c,0xc8321f);k.box(x-.4,g,z-.6,x+.4,g+.85,z+.6,M(PL,0xb8221c,.55),.03);k.solidbox(x-.4,z-.6,x+.4,z+.6,.9,g)
    for i in range(4):heap(k,202.0,107.2+i*.5,y,'h_marigold',.24,.2)
