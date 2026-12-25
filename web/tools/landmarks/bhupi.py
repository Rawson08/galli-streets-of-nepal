"""The memorial gate for the national poet Bhupi Sherchan at the mouth of the lane on the highway's east side, z about -235, as Street View shows it (July 2024): columns of black and cream stones, a white beam with slanting ends,
red tiles, a dark bust on top; beside it the yellow waiting shelter with benches, bins and flower pots, a yellow kiosk, a low fruit and grocery shop, a pole wrapped in wires."""
from parts import *
from hat import ground
CENTRE=(301,-234)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
WHI=P(0xf1ede0,.8);TILE=P(0xa3282c,.7);YEL=P(0xe9a812,.7);YED=P(0xc98a10,.8);BRZ=P(0x2f3034,.45,metal=.4);TIN=M(CI,0x9c9f9c,.75,.15)
def line(A,B):
    A,B=np.array(A,float),np.array(B,float);t=B-A;return float(np.linalg.norm(t)),math.atan2(-t[1],t[0])
def gate(k):
    k.cur=('gate',0);S,N=(296.4,-229.8),(299.6,-241.0);L,yaw=line(S,N);y=max(k.g(*S),k.g(*N),k.g(298,-235))
    with k.at(S[0],y,S[1],yaw):   # front looks east, into the lane; the back looks to the highway
        for x in(0,L-1.0):
            k.box(x-.1,-.8,-.6,x+1.1,.55,.6,P(0xb8b0a2,.9),.02,f='fkrlt');k.solidbox(x-.1,-.6,x+1.1,.6,4.3)
            for yw,X,Z in((0,x,.5),(math.pi,x+1,-.5),(math.pi/2,x+1,.5),(-math.pi/2,x,-.5)):
                with k.at(X,0,Z,yw):[k.quad((0,.55+j*1.2,0),(1,.55+j*1.2,0),(1,1.75+j*1.2,0),(0,1.75+j*1.2,0),P_('m_bw',.03,.8)) for j in range(3)]
            k.box(x-.12,4.15,-.62,x+1.12,4.32,.62,TILE,.02,f='fkrltb')
        # the beam: slanting ends, straight middle
        B=[(-.9,5.05),(0,4.32),(1.0,4.32),(2.3,5.3),(L-2.3,5.3),(L-1.0,4.32),(L,4.32),(L+.9,5.05),(L+1.5,6.5),(-1.5,6.5)]
        for z,o in((.42,1),(-.42,-1)):
            for T in((0,1,2),(0,2,3),(0,3,9),(3,4,8),(3,8,9),(4,5,7),(5,6,7),(4,7,8)):
                p=[(*B[i],z) for i in T];k.tri(*(p if o>0 else p[::-1]),WHI)
        for a,b in zip(B[:8],B[1:9]):k.quad((a[0],a[1],-.42),(b[0],b[1],-.42),(b[0],b[1],.42),(a[0],a[1],.42),mul(WHI,.85),two=True)
        k.quad((-.9,5.05,-.42),(-.9,5.05,.42),(-1.5,6.5,.42),(-1.5,6.5,-.42),WHI,two=True)
        for z,yw,x in((.44,0,0),(-.44,math.pi,L)):
            with k.at(x,0,z,yw):k.quad((1.3,5.42,0),(L-1.3,5.42,0),(L-1.3,6.22,0),(1.3,6.22,0),P_('m_bhupi',.25))
        k.box(-1.6,6.42,-.5,L+1.6,6.52,.5,P(0x7d1f22,.8),f='fkrltb')
        for s in(1,-1):   # tiles
            n=14
            for i in range(n):
                a,b=-1.9+(L+3.8)*i/n,-1.9+(L+3.8)*(i+1)/n;q=[(a,6.45,s*.95),(b,6.45,s*.95),(b,7.05,0),(a,7.05,0)];k.quad(*(q if s>0 else q[::-1]),mul(TILE,k.R(.85,1.1)),two=True)
        k.tube([(-1.95,7.07,0),(L+1.95,7.07,0)],.09,TILE,6)
        for x in(.4,L-.4):k.box(x-.2,7.05,-.2,x+.2,7.35,.2,WHI,f='fkrl');[k.tri(a,b,(x,7.7,0),TILE) for a,b in zip([(x-.32,7.35,.32),(x+.32,7.35,.32),(x+.32,7.35,-.32),(x-.32,7.35,-.32)],[(x+.32,7.35,.32),(x+.32,7.35,-.32),(x-.32,7.35,-.32),(x-.32,7.35,.32)])]
        with k.at(L/2,7.05,0):   # bust, dark: shoulders, neck, head with a side parting
            k.box(-.35,0,-.25,.35,.22,.25,WHI,.02);k.lathe([(.44,.22),(.5,.42),(.44,.6),(.17,.74),(.13,.86)],BRZ,12);k.lathe([(.0,.8),(.14,.86),(.2,1.02),(.21,1.16),(.15,1.31),(0,1.36)],BRZ,12);k.box(-.03,1.03,.17,.03,1.12,.25,BRZ,.01);k.lathe([(.225,1.13),(.215,1.28),(.1,1.4),(0,1.42)],mul(BRZ,.7),10)
        for x in(1.4,L-1.4):
            with k.at(x,0,1.05,0):k.lathe([(.18,0),(.26,.42),(.28,.45)],YEL,8);leaves(k,0,.65,0,.32,'leafA',5)
def shelter(k):
    k.cur=('shelter',0);x0,x1,z0,z1=297.4,303.6,-227.6,-224.4;y=max(k.g(x,z) for x in(297.5,303.5) for z in(-227.6,-224.4))+.14;W=x1-x0;d=z1-z0
    with k.at(x1,y,z0,math.pi):   # open to the lane (north)
        k.box(-.2,-.7,-d-.1,W+.2,0,.25,P(0x7c4438,.85),f='fkrlt');k.solid([(-.2,-d-.1),(W+.2,-d-.1),(W+.2,.25),(-.2,.25)],y-.7,.7)
        for x in(0,W-.16):
            for z in(-d,-.16):k.box(x,0,z,x+.16,2.75,z+.16,YED,f='fkrl');k.solidbox(x,z,x+.16,z+.16,2.7)
        k.box(-.7,2.72,-d-.5,W+.7,3.35,.75,YEL,f='fkrltb');k.box(-.75,3.33,-d-.55,W+.75,3.42,.8,YED,f='fkrltb');k.quad((W/2-1.35,2.8,.77),(W/2+1.35,2.8,.77),(W/2+1.35,3.26,.77),(W/2-1.35,3.26,.77),P_('m_wait',.35))
        k.box(W*.3,2.66,-d*.6,W*.7,2.71,-d*.6+.14,P(0xfff3dc,.4,em=1.9),f='fkrltb')
        k.box(.1,.0,-d,W-.1,.9,-d+.08,YED,f='fkrlt');k.solid([(.1,-d),(W-.1,-d),(W-.1,-d+.1),(.1,-d+.1)],y,1)
        for a,b in((.4,2.7),(3.3,5.7)):   # benches with a back
            for q in(.3,.44,.58):k.box(a,.44,-d+q,b,.48,-d+q+.1,YEL,f='fkrltb')
            for q in(.62,.78):k.box(a,q,-d+.2,b,q+.11,-d+.24,YEL,f='fkrltb')
            for x in(a+.1,b-.16):k.box(x,0,-d+.3,x+.06,.45,-d+.66,P(0x3a3a3c,.6,metal=.4),f='fkrl')
        with k.at(-.9,0,.6,-.3):   # two bins in a frame, red and blue
            for x,c in((-.45,0xc8202a),(.45,0x1f6fc0)):k.box(x-.33,.18,-.25,x+.33,.85,.25,P(c,.5),.03,f='fkrltb');k.box(x-.36,.85,-.28,x+.36,1.08,.28,P(0xf0c21a,.5),.03,f='fkrlt')
            for x in(-.92,.92):k.tube([(x,0,.2),(x,1.55,0),(x,0,-.2)],.025,STEEL,4,False)
            k.quad((-.9,1.12,.02),(.9,1.12,.02),(.9,1.5,.02),(-.9,1.5,.02),P(0x24406f,.6),two=True);k.solidbox(-1,-.3,1,.3,1.1)
        for x in(W+.35,W+.95):
            with k.at(x,0,.5):k.lathe([(.18,0),(.28,.42),(.3,.45)],YEL if x<W+.5 else P(0x2f6fb4,.6),8);leaves(k,0,.7,0,.36,'leafA',5)
    # yellow kiosk south of the shelter, roof of tin
    k.cur=('kiosk',0);y=k.g(303.2,-221.6)
    with k.at(304.6,y,-223.2,math.pi/2):
        put(k,3.0,2.0,2.4);f=Face(k,3.0,YEL);f.shop(.25,2.5,5,1.9,dep=1.0,y=.55);f.done(-.4,2.45);shell(k,3,2,2.45,YEL,wins=False);k.quad((-.3,2.4,.7),(3.3,2.4,.7),(3.3,2.75,-2.2),(-.3,2.75,-2.2),TIN,two=True)
def shop(k):
    """low fruit and grocery shop behind the north column"""
    k.cur=('fruit',0);W,d=5.6,3.6;S=(300.9,-242.2);y=k.g(303,-241.5)+.18
    with k.at(S[0],y,S[1],.12):
        put(k,W,d,2.7);k.box(0,-.6,0,W,0,1.2,P(0x9a938a,.95),f='frlt');k.solid([(0,0),(W,0),(W,1.2),(0,1.2)],y-.6,.6)
        f=Face(k,W,P(0x2c6d4a,.85));f.shop(.2,2.6,5,2.3,dep=1.8,y=.02);f.shop(3.0,2.4,5,2.3,dep=1.8,y=.02);f.done(-.5,2.7);shell(k,W,d,2.7,P(0x8f877a,.95),wins=False)
        k.quad((-.4,2.45,1.7),(W+.4,2.45,1.7),(W+.4,3.05,-d-.2),(-.4,3.05,-d-.2),TIN,two=True);board(k,.2,2.62,W-.4,.75,1.55,'m_frustore',.08,.4,.05)
        for x in(.1,W-.1):k.tube([(x,0,1.5),(x,2.5,1.6)],.035,STEEL,5,False)
        for i in range(5):
            for j in range(2):heap(k,.55+i*.72,.85-j*.55,.42+j*.28,['h_banana','h_tomato','h_cauli'][(i+j)%3],.32,.2)
        k.box(.2,0,.05,3.9,.42,1.15,WOOD,f='fkrlt')
        with k.level(1):
            for i in range(5):   # bananas hung in bunches
                x=.5+i*.45;k.tube([(x,2.45,1.1),(x,2.15,1.1)],.008,BLACK,3,False);leaves(k,x,1.95,1.1,.19,'leafA',3,(255,225,70))
    # pole wrapped in a thick bundle of wires
    k.cur=('wires',0);x,z=304.9,-228.4;y=k.g(x,z)
    with k.at(x,y,z,.4):
        k.tube([(0,-.4,0),(0,8.6,0)],.15,M(CO,0x9d968a,.95),7);k.solid([(-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15)],y,3)
        for h in(8.3,7.6):k.box(-1,h,-.05,1,h+.1,.05,DARK,f='fkrltb')
        for i in range(7):
            a=k.R(0,6.3);h=4.4+i*.33;r=k.R(.22,.42);k.tube([(math.cos(a+t)*r,h+math.sin(t*2)*.2,math.sin(a+t)*r) for t in np.linspace(0,6.28,9)],.03,BLACK,3,False)
        for h in(4.9,5.6,6.3):k.box(-.2,h,.12,.2,h+.35,.34,DARK,f='fkrlt')
def build(k):
    k.hide=[(299.5,-227)];k.clear=[[293,-229,298,-243,304,-243,303,-228],[296,-230,306,-230,306,-219,296,-219],[300,-247,307,-247,306,-239,300,-239]]
    k.cur=('ground',0);ground(k,[(-239.4,297.0,305),(-231.6,295.2,304)],M(CO,0x9b9284,.95),.045,2.0)
    gate(k);shelter(k);shop(k)
