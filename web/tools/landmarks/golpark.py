"""Golpark as Street View shows it (May 2024, docs/streetview_butwal.json): the wide highway with a gravel square on both sides; north-east a grey two-storey house with arches and a railing on the roof, a lane, then the orange
house with stepped brown balconies and gables, a mint green one and a white one; south-west the five-storey house that is red and yellow to the highway and pale green to the lane, with red tile edges; the old filling station
with its curved roof on lattice columns, a cream office with a red iron gate, a brick wall with an open drain. No round park was seen."""
from parts import *
from hat import tarp,ground
CENTRE=(300,-1128)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
GR=M(BB,0x84868c,.9);GR2=P(0x9a9ca0,.8);CRM=P(0xe6dcc2,.85);ORA=P(0xe2a685,.85);BRO=P(0xa9702f,.8);MINT=P(0x7fcfa4,.85);YG=P(0xc3cf86,.85);RED=P(0xb5261f,.75);YEL=P(0xe0a92c,.8);TILE=P(0xa32a2c,.75);ORR=P(0xd9482a,.75);WOOD=P(0x5a2e22,.7);BRK=M(BR,0x9a5a44,.95);TINR=M(CI,0x8f8a80,.7,.15);LAT=M(AT,0xffffff,.6,.3,0,'truss');GATE=P(0x5c2226,.7,metal=.2);OLD=M(CO,0xaaa294,.95)
def line(k,A,B):
    A,B=np.array(A,float),np.array(B,float);t=B-A;L=np.linalg.norm(t);return L,math.atan2(-t[1],t[0])
def grey(k):
    """two storeys, corner house: west front to the square, south front to the lane"""
    k.cur=('grey',0);x0,x1,z0,z1=326.5,341.5,-1154,-1140.6;y=max(k.g(x,z) for x in(325,334,342) for z in(-1154,-1147,-1140))+.25;H=7.6
    with k.at(x0,y,z1,0):
        w,d=x1-x0,z1-z0;put(k,w,d,H+.9)
        for yw,x,z,W,kind in((0,0,0,w,'s'),(-math.pi/2,0,-d,d,'w'),(math.pi/2,w,0,d,'e'),(math.pi,w,-d,w,'n')):
            with k.at(x,0,z,yw):
                f=Face(k,W,GR);n=round(W/2.95);b=W/n
                for i in range(n):
                    a=i*b
                    if kind in'sw':
                        s={('w',0):(3,'m_g3'),('w',1):(6,'m_tailor'),('w',2):(0,'m_store'),('w',3):(5,'m_g4'),('s',0):(5,'m_g7'),('s',1):None,('s',2):(12,None),('s',3):None,('s',4):None}.get((kind,i))
                        f.shop(a+.3,b-.6,s[0] if s else None,2.6,dep=2.4,y=.03)
                        if s and s[1]:f.board(a+.1,2.82,b-.2,.62,s[1],.1,.3)
                    if kind in'sw' and i%2==1:   # open arch with a small railing
                        f.h.append((a+.75,a+b-.75,3.9,6.7));k.reveal(a+.75,a+b-.75,3.9,6.7,.9,GR2);arch(k,a+.75,3.9,b-1.5,2.8,GR2,0,.2,rise=.75);k.quad((a+.75,3.9,-.9),(a+b-.75,3.9,-.9),(a+b-.75,6.7,-.9),(a+.75,6.7,-.9),P(0xb8a7a0,.8))
                        with k.level(1):[k.tube([(a+.75,4.2+q*.3,-.05),(a+b-.75,4.2+q*.3,-.05)],.02,P(0xf0efe8,.5),4,False) for q in range(3)]
                    elif kind in'sw':
                        f.win(a+.55,4.3,b-1.1,1.75,'curtain' if i%4 else 'win',P(0xf0efe8,.6),2);k.box(a+.45,6.1,0,a+b-.45,6.2,.14,GR2,f='frltb')
                        A=[(a+b/2+math.cos(t)*(b/2-.55),6.2+math.sin(t)*.55,.03) for t in np.linspace(math.pi,0,7)];[k.tri((a+b/2,6.2,.03),A[j+1],A[j],P(0xf0efe8,.7)) for j in range(6)]
                    else:f.win(a+.8,1.2,1.3,1.4);f.win(a+.8,4.4,1.3,1.5)
                    k.box(a-.13,0,-.02,a+.13,H-.25,.1,GR2,f='frl')
                f.done(-1,H);k.box(-.1,3.42,-.02,W+.1,3.75,.35,GR2,f='frltb');k.box(-.1,H-.3,-.02,W+.1,H,.4,GR2,f='frltb')
                nn=int(W/.85)
                with k.level(1):   # white and rusty railing on the roof
                    for i in range(nn):k.box(i*W/nn,H,.12,i*W/nn+.06,H+.85,.18,P(0xc9a08c if i%5 else 0xe8e4da,.7),f='fkrl')
                k.box(0,H+.8,.1,W,H+.9,.2,P(0xb9795f,.7),f='fkrltb')
        k.quad((0,H,0),(w,H,0),(w,H,-d),(0,H,-d),OLD);tank(k,w*.7,-d*.6,H);tank(k,w*.3,-d*.7,H,0x2d56a0)
        with k.level(1):[leaves(k,w*q,H+.6,-1.0,.6,c,5) for q,c in((.62,'leafA'),(.75,'g_bougain'),(.88,'leafA'))]
        tarp(k,8.9,11.7,2.9,.1,P(0x2b56a8,.8),2.0,.7) if False else None
        with k.at(0,0,-d,-math.pi/2):tarp(k,d*.5,d*.98,2.85,.1,P(0x2b56a8,.8),2.1,.7);[k.tube([(q,-.2,2.15),(q+.1,2.2,2.2)],.035,P(0xb79a63,.8),5,False) for q in(d*.5,d*.75,d*.98)]
def balc(k,x0,x1,y,out,m,step=True):
    """balcony with a stepped solid front, brown, white pipes in the gaps"""
    k.box(x0,y-.2,0,x1,y,out,m,f='frltb');w=x1-x0;n=max(3,round(w/1.6));b=w/n
    for i in range(n):
        h=(.95 if i%3==0 else .55 if i%3==1 else .75) if step else .85;k.box(x0+i*b,y,out-.12,x0+(i+1)*b,y+h,out,m,f='fkrlt')
    with k.level(1):
        for h in(.75,1.0):k.tube([(x0,y+h,out-.06),(x1,y+h,out-.06)],.022,P(0xf0efe8,.5),4,False)
    for x in(x0,x1-.12):k.box(x,y,0,x+.12,y+.6,out-.12,m,f='frlt')
def orange(k):
    k.cur=('orange',0);S,N=(333.9,-1131.6),(334.6,-1119.2);W,yaw=line(k,S,N);y=max(k.g(333,-1131),k.g(333,-1120),k.g(346,-1131))+.3;d=12.6;H=13.4
    with k.at(S[0],y,S[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'f'),(math.pi/2,W,0,d,'s'),(-math.pi/2,0,-d,d,'n'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,ORA);n=round(w/4.1);b=w/n
                for i in range(n):
                    a=i*b
                    if kind=='f':
                        s=[None,(3,'m_g3'),None][i];f.shop(a+.25,b-.5,s[0] if s else None,2.75,dep=2.4,y=.03)
                        if not s:k.quad((a+.27,.9,-.08),(a+b-.27,.9,-.08),(a+b-.27,2.6,-.08),(a+.27,2.6,-.08),P_('m_lube',.05))
                        f.board(a+.1,3.0,b-.2,.95,['m_coop','m_plain','m_coop'][i],.15,.25,.1)
                    elif kind=='n':
                        f.shop(a+.4,b-.8,None,2.6,y=.03) if i<2 else f.win(a+1,1,1.6,1.4,fr=WOOD)
                        if i<2:k.quad((a+.42,.7,-.08),(a+b-.42,.7,-.08),(a+b-.42,2.4,-.08),(a+.42,2.4,-.08),P_('m_lube',.05))
                    for q in(1,2,3):
                        yy=q*3.35+.75
                        if kind in'fn':
                            f.h.append((a+.7,a+b-.7,yy,yy+2.1));k.reveal(a+.7,a+b-.7,yy,yy+2.1,.16,ORA);k.quad((a+.7,yy,-.14),(a+b-.7,yy,-.14),(a+b-.7,yy+2.1,-.14),(a+.7,yy+2.1,-.14),P_('win',.12 if (i+q)%3 else .5,.3));arch(k,a+.7,yy,b-1.4,2.1,BRO,.02,.12,rise=.8)
                            for j in range(4):k.box(a+.7+j*(b-1.46)/3,yy,-.13,a+.76+j*(b-1.46)/3,yy+2.1,-.05,WOOD,f='frl')
                        elif q<4:f.win(a+1.1,yy,1.4,1.4,fr=WOOD)
                f.done(-1,H)
                for q in(1,2,3):k.box(-.05,q*3.35-.05,-.02,w+.05,q*3.35+.12,.1,BRO,f='frltb')
        for q,o in((1,1.5),(2,1.35),(3,1.5)):
            balc(k,.0,W,q*3.4+.12,o,BRO)
            with k.at(0,0,-d,-math.pi/2):balc(k,d*.45,d,q*3.4+.12,1.1,BRO)
        # two gables with a golden wheel over the front
        k.box(-.6,H,-d,W+.4,H+.25,1.4,BRO,f='fkrltb')
        for c,s,y0 in((W*.3,2.3,H+.25),(W*.72,2.6,H+.25),(W*.4,2.0,8.6)):
            z=1.42 if y0>9 else 1.45;k.tri((c-s,y0,z),(c+s,y0,z),(c,y0+s*.62,z),ORA);k.tri((c+s,y0,z-.3),(c-s,y0,z-.3),(c,y0+s*.62,z-.3),ORA)
            for a,b in(((c-s-.2,y0),(c,y0+s*.62+.15)),((c,y0+s*.62+.15),(c+s+.2,y0))):k.quad((a[0],a[1],z+.12),(b[0],b[1],z+.12),(b[0],b[1]+.16,z+.12),(a[0],a[1]+.16,z+.12),BRO);k.quad((a[0],a[1]+.16,z+.12),(b[0],b[1]+.16,z+.12),(b[0],b[1]+.16,z-.35),(a[0],a[1]+.16,z-.35),BRO)
            with k.level(1):k.lathe([(0,0),(.34,0),(.36,.05),(.3,.06),(.12,.02),(0,.05)],P(0xd9a52a,.4,metal=.5),10) if False else k.box(c-.28,y0+.35,z,c+.28,y0+.9,z+.05,P(0xd9a52a,.4,metal=.4),f='frltb')
        tank(k,W*.6,-d*.6,H+.25)
def minty(k):
    """the green one with round columns and the white one with the blue board, south of the orange house"""
    k.cur=('mint',0);S,N=(335.2,-1118.9),(336.2,-1112.2);W,yaw=line(k,S,N);y=max(k.g(334,-1112),k.g(334,-1119))+.3;d=10.5;H=10.4
    with k.at(S[0],y,S[1],yaw):
        put(k,W,d,H);f=Face(k,W,MINT);f.shop(.4,W-.8,None,2.8,y=.03);k.quad((.45,.8,-.08),(W-.45,.8,-.08),(W-.45,2.6,-.08),(.45,2.6,-.08),P_('m_lube',.05))
        for q in(1,2):
            yy=q*3.45;f.h.append((.5,W-.5,yy,yy+2.9));k.reveal(.5,W-.5,yy,yy+2.9,1.5,MINT);k.quad((.5,yy,-1.5),(W-.5,yy,-1.5),(W-.5,yy+2.9,-1.5),(.5,yy+2.9,-1.5),mul(MINT,.9));k.quad((W*.3,yy+.8,-1.47),(W*.7,yy+.8,-1.47),(W*.7,yy+2.3,-1.47),(W*.3,yy+2.3,-1.47),P_('win',.2))
            for x in(W*.36,W*.64):
                k.tube([(x,yy,-.15),(x,yy+2.4,-.15)],.15,MINT,8,False)
                with k.level(1):k.lathe([(.16,yy+2.35),(.32,yy+2.8),(.32,yy+2.9)],P(0xd9a52a,.5),8,x,-.15)
            with k.level(1):[k.lathe([(.05,yy),(.09,yy+.3),(.04,yy+.55),(.07,yy+.85)],P(0xe9f2e4,.6),5,.6+j*(W-1.2)/16,.05) for j in range(17)]
            k.box(.4,yy+.85,-.05,W-.4,yy+.95,.15,P(0xe9f2e4,.6),f='fkrltb');k.box(0,yy-.2,-.02,W,yy,.25,MINT,f='frltb')
        f.board(W*.2,7.0-.1,W*.6,.7,'m_plain',.1,.2);f.done(-1,H);k.tri((0,H,.02),(W,H,.02),(W/2,H+1.5,.02),MINT);k.tri((W,H,-.3),(0,H,-.3),(W/2,H+1.5,-.3),MINT)
        for a,b in(((-.2,H),(W/2,H+1.65)),((W/2,H+1.65),(W+.2,H))):k.quad((a[0],a[1],.15),(b[0],b[1],.15),(b[0],b[1]+.18,.15),(a[0],a[1]+.18,.15),TILE);k.quad((a[0],a[1]+.18,.15),(b[0],b[1]+.18,.15),(b[0],b[1]+.18,-.6),(a[0],a[1]+.18,-.6),TILE)
        shell(k,W,d,H,MINT,MINT);k.quad((0,H,0),(W,H,0),(W,H,-d),(0,H,-d),OLD)
    k.cur=('white',0);S,N=(336.3,-1111.9),(337.6,-1104.6);W,yaw=line(k,S,N);y=max(k.g(335,-1104),k.g(334,-1112))+.3;d=9.6;H=10
    with k.at(S[0],y,S[1],yaw):
        put(k,W,d,H);f=Face(k,W,CRM);f.shop(.3,W/2-.5,10,2.7,y=.03);f.shop(W/2+.2,W/2-.5,None,2.7,y=.03);f.board(.2,2.95,W-.4,.75,'m_college',.12,.35)
        for q in(1,2):f.win(.8,q*3.3+.8,1.9,1.6,fr=P(0xf0efe8,.6));f.win(W-2.9,q*3.3+.8,1.9,1.6,'curtain',fr=P(0xf0efe8,.6));k.box(-.05,q*3.3+.05,-.02,W+.05,q*3.3+.25,.7,CRM,f='frltb')
        f.board(W*.25,H-.3,W*.7,1.0,'m_college',.15,.3);f.done(-1,H);shell(k,W,d,H,CRM);k.quad((0,H,0),(W,H,0),(W,H,-d),(0,H,-d),OLD);tank(k,W*.4,-d*.6,H)
def tall(k):
    """five storeys: red with yellow fields to the highway, pale green to the lane, red tiled edges, balconies on the corner"""
    k.cur=('tall',0);N,S=(291.2,-1106.2),(295.2,-1091.4);W,yaw=line(k,S,N);y=max(k.g(292,-1106),k.g(296,-1091),k.g(277,-1108))+.2;d=17;H=16.6
    with k.at(S[0],y,S[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'r'),(math.pi/2,W,0,d,'g'),(-math.pi/2,0,-d,d,'s'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,RED if kind=='r' else YG);n=round(w/3.7);b=w/n
                for i in range(n):
                    a=i*b
                    if kind=='r':f.shop(a+.3,b-.6,[5,None,0,None][i%4],2.7,y=.03)
                    for q in range(0 if kind!='r' else 1,5):
                        yy=q*3.3+1.0
                        if kind=='r':k.box(a+.35,yy-.75,.0,a+b*(.62 if i%2 else 1)-.2,yy+1.75,.03,YEL,f='f') if False else None
                        f.win(a+(b-1.75)/2,yy,1.75,1.35,'win2' if kind=='r' else 'win',P(0xf0efe8,.6),2)
                        if kind=='r':
                            for u,v in((a+.2,a+(b-1.75)/2),(a+(b+1.75)/2,a+b-.2)):k.quad((u,yy-.6,.02),(v,yy-.6,.02),(v,yy+1.7,.02),(u,yy+1.7,.02),YEL if (i+q)%2 else RED)
                            k.quad((a+.2,yy-.6,.02),(a+b-.2,yy-.6,.02),(a+b-.2,yy,.02),(a+.2,yy,.02),YEL)
                        elif kind=='g' and i==1 and q in(1,3):acbox(k,a+b-1.0,yy-.2,.02)
                f.done(-1,H)
                for q in range(1,6):   # tile edge
                    yy=q*3.3;m=TILE if kind!='r' else RED;k.quad((-.1,yy-.05,.62),(w+.1,yy-.05,.62),(w+.1,yy+.32,0),(-.1,yy+.32,0),m);k.quad((w+.1,yy-.07,.62),(-.1,yy-.07,.62),(-.1,yy-.02,0),(w+.1,yy-.02,0),mul(m,.6))
        for q in range(1,5):   # corner balconies to the north-east
            y0=q*3.3+.1;k.box(W-1.0,y0-.15,0,W+1.5,y0+.1,1.5,ORR,f='fkrltb');k.box(W,y0-.15,-3,W+1.5,y0+.1,0,ORR,f='fkrltb')
            with k.level(1):
                for h in(.45,.8,1.1):k.tube([(W-1,y0+h,1.42),(W+1.42,y0+h,1.42),(W+1.42,y0+h,-3)],.022,P(0xe6e3da,.5),4,False)
                for p in((W-.9,1.42),(W+1.42,1.42),(W+1.42,-1.4),(W+1.42,-2.9),(W+.3,1.42)):k.box(p[0]-.02,y0,p[1]-.02,p[0]+.02,y0+1.1,p[1]+.02,P(0xe6e3da,.5),f='fkrl')
        k.box(-.3,H,-d-.3,W+1.7,H+.2,1.7,ORR,f='fkrltb');k.box(W-3,H+.2,-6,W+1.4,H+.9,1.4,ORR,f='fkrlt');k.box(1.4,H+.2,-9,6.5,H+2.9,-3,YG,f='fkrlt');TB=M(CI,0x2a3f7d,.6,.1);k.quad((.4,H+3.1,-1.6),(7.6,H+3.1,-1.6),(7.6,H+3.6,-11),(.4,H+3.6,-11),TB,two=True);tank(k,W-4,-d*.7,H+.2);tank(k,W-6,-d*.7,H+.2,0x2c7a45)
def lane(k):
    """brick wall, open drain with planks, workshop with tyres along the south side of the west lane"""
    k.cur=('lane',0)
    for (x0,z0),(x1,z1),h,m in(((258,-1121.6),(279,-1121.9),2.5,BRK),):
        L,yaw=line(k,(x0,z0),(x1,z1));n=6
        for i in range(n):
            a=np.array((x0,z0))+(np.array((x1,z1))-(x0,z0))*i/n;b=np.array((x0,z0))+(np.array((x1,z1))-(x0,z0))*(i+1)/n;y=min(k.g(*a),k.g(*b))
            with k.at(a[0],y,a[1],yaw):
                l=L/n;k.box(0,-.6,-.2,l,h,0,m,f='fkrlt',top=OLD);k.box(0,h*.52,-.02,l,h*.52+.22,.015,OLD,f='f');k.box(-.15,-.6,-.24,.15,h+.05,.04,OLD,f='fkrlt');k.solidbox(0,-.2,l,0,h)
                if i in(2,4):k.quad((l*.3,h*.2,.02),(l*.8,h*.2,.02),(l*.8,h*.8,.02),(l*.3,h*.8,.02),P(0x5a2622,.8,metal=.1))
    y=k.g(286,-1121)+.15   # north side at z -1123.4, clear of the lane
    with k.at(279.6,y,-1117.4,0):
        w=10;d=6;put(k,w,d,2.9);f=Face(k,w,P(0xdf9c84,.85))
        # its open side looks north to the lane
        with k.at(w,0,-d,math.pi):f=Face(k,w,P(0xdf9c84,.85));f.shop(.4,4.2,14,2.4,y=.03);f.shop(5.2,4.3,None,2.4,y=.03);f.done(-.8,2.8);f.board(.6,2.35,3.8,.6,'m_tyre',.1,.3)
        for yw,x,z,W in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d)):
            with k.at(x,0,z,yw):Face(k,W,P(0xdf9c84,.85)).done(-.8,2.8)
        k.quad((-.4,2.75,.4),(w+.4,2.75,.4),(w+.4,3.35,-d-1.3),(-.4,3.35,-d-1.3),M(CI,0xb0604f,.75,.1),two=True)
        with k.level(1):
            for i,(x,z) in enumerate(((1,-d-1.1),(1.2,-d-1.2),(5,-d-.9),(9,-d-1.1))):k.lathe([(.18,.02+i%2*.24),(.34,.02+i%2*.24),(.36,.13+i%2*.24),(.34,.24+i%2*.24),(.18,.24+i%2*.24)],BLACK,12,x,z)
    # the drain: two concrete lips, dark water between, slabs across
    for i in range(12):
        x=258+i*2.8;y=k.g(x+1.4,-1129.4 if False else -1123.2)
        with k.at(x,y,-1123.1,0):k.box(0,-.4,-.22,2.8,.12,-.06,OLD,f='fkt');k.box(0,-.4,.52,2.8,.12,.68,OLD,f='fkt');k.quad((0,.0,.52),(2.8,.0,.52),(2.8,.0,-.06),(0,.0,-.06),P(0x24261f,.12))
        if i in(3,6,8,9):
            with k.at(x+.6,y,-1123.1,0,0):k.box(0,.12,-.35,1.1,.24,.85,OLD,f='fkrlt')
    with k.level(1):k.tube([(258+i*3,k.g(258+i*3,-1123)+.16,-1122.6+.08*math.sin(i)) for i in range(12)],.05,P(0x2f9a66,.5),5,False)
def station(k):
    k.cur=('station',0)
    # cream office on the old footprint, its shops to the north and east
    x0,x1,z0,z1=269.8,279.2,-1141,-1132;y=max(k.g(280,-1141),k.g(270,-1132),k.g(280,-1132))+.15
    with k.at(x0,y,z1,0):
        w,d=x1-x0,z1-z0;put(k,w,d,3.5)
        for yw,x,z,W,s in((0,0,0,w,0),(math.pi/2,w,0,d,1),(-math.pi/2,0,-d,d,0),(math.pi,w,-d,w,2)):
            with k.at(x,0,z,yw):
                f=Face(k,W,M(BB,0xddc7a0,.9))
                if s:f.shop(.5,3.4,None if s==1 else 5,2.4,y=.03);f.shop(4.4,3.2,None,2.4,y=.03)
                else:f.win(1.2,1.1,1.6,1.4,fr=WOOD);f.h.append((4.2,5.4,.05,2.3));k.reveal(4.2,5.4,.05,2.3,.12,CRM);k.quad((4.2,.05,-.1),(5.4,.05,-.1),(5.4,2.3,-.1),(4.2,2.3,-.1),WOOD)
                f.done(-.8,3.2)
        k.box(-.8,3.2,-d-.8,w+.8,3.45,.8,OLD,f='fkrltb')
    # curved roof on two lattice columns
    cx,cz=278.6,-1147.2;y=k.g(cx,cz);W,D=15.5,9.6;yaw=.12;h=lambda u:5.0+1.5*math.sin(u*2.6+.35)+.25*u
    with k.at(cx,y,cz,yaw):
        n=12;X=lambda i:-W/2+W*i/n
        for i in range(n):
            a,b=X(i),X(i+1);ha,hb=h(i/n),h((i+1)/n);k.quad((a,ha,D/2),(b,hb,D/2),(b,hb,-D/2),(a,ha,-D/2),TINR);k.quad((b,hb-.1,D/2),(a,ha-.1,D/2),(a,ha-.1,-D/2),(b,hb-.1,-D/2),mul(TINR,.62))
            for z in(D/2,-D/2):k.quad((a,ha-.5,z),(b,hb-.5,z),(b,hb,z),(a,ha,z),LAT,two=True)
            if i%3==0:
                k.quad((a,ha-.45,-D/2),(a,ha-.45,D/2),(a,ha-.05,D/2),(a,ha-.05,-D/2),LAT,two=True)
        for x,z in((-2.9,0),(5.0,.4)):
            u=(x+W/2)/W;t=h(u)-.1
            for a,b in(((-.45,-.45),(.45,-.45)),((.45,-.45),(.45,.45)),((.45,.45),(-.45,.45)),((-.45,.45),(-.45,-.45))):
                m=5;[k.quad((x+a[0],t*j/m,z+a[1]),(x+b[0],t*j/m,z+b[1]),(x+b[0],t*(j+1)/m,z+b[1]),(x+a[0],t*(j+1)/m,z+a[1]),LAT,two=True) for j in range(m)]
            k.box(x-.6,-.4,z-.6,x+.6,.3,z+.6,OLD,f='fkrlt');k.solidbox(x-.5,z-.5,x+.5,z+.5,4)
        k.box(-1.5,-.2,-.35,-.7,.18,.35,OLD,f='fkrlt');k.box(-1.45,.18,-.28,-.75,1.75,.28,P(0x5d6468,.5),f='fkrlt');k.solidbox(-1.5,-.35,-.7,.35,1.75);k.box(-.2,5.35,-.1,.5,5.5,.1,M(PL,(230,240,255),.4,0,1),f='fb')
    # red iron gate with spear tops beside the office, low wall with wire mesh
    for a,b in(((270,-1130.6),(276.4,-1130.6)),):
        L,yw=line(k,a,b);y=min(k.g(*a),k.g(*b))
        with k.at(a[0],y,a[1],yw):
            for h in(.25,1.0,1.75):k.box(0,h,-.03,L,h+.06,.03,GATE,f='fktb')
            for i in range(int(L/.17)+1):k.box(i*.17,.12,-.014,i*.17+.028,2.05,.014,GATE,f='fkrl')
            for x in(0,L/2,L):k.box(x-.07,-.2,-.07,x+.07,2.2,.07,GATE,f='fkrlt')
            k.solidbox(0,-.1,L,.1,2.1)
    # white railing with a yellow and black foot between the side lane and the highway
    R=[(287.6,-1136),(286.6,-1140),(285.6,-1145),(284.8,-1149.6)];kerb(k,R,P(0xe0b21e,.7),P(0x1d1d1f,.7),.24,.3,.7,None,False,0);WH=P(0xeeece4,.55)
    for a,b in zip(R,R[1:]):
        for h in(.55,.85,1.15):k.tube([(a[0],k.g(*a)+h,a[1]),(b[0],k.g(*b)+h,b[1])],.035,WH,5,False)
        L,yw=line(k,a,b);n=round(L/1.6)
        for i in range(n):x,z=a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n;g=k.g(x,z);k.box(x-.05,g,z-.05,x+.05,g+1.2,z+.05,WH,f='fkrl')
        k.solid([(a[0]-.15,a[1]),(a[0]+.15,a[1]),(b[0]+.15,b[1]),(b[0]-.15,b[1])],min(k.g(*a),k.g(*b))-.2,1.35)
def square(k):
    """gravel and trodden earth beside the road, a heap of broken bricks, poles"""
    k.cur=('square',0);DU=M(DG,0xb7a68c,.98)
    ground(k,[(-1155,318.5,326.2),(-1140,322,326.4),(-1139,322,333.7),(-1132,323.5,333.6),(-1118,326.5,334.6),(-1104,330,336)],DU,.03,2.4)
    ground(k,[(-1154,272,281),(-1142,271,281.4),(-1141.4,280,282),(-1130,280,284),(-1128,269,287)],DU,.03,2.2)
    rng=np.random.default_rng(4)
    for i in range(46):
        a,r=rng.uniform(0,6.28),rng.uniform(0,1)**.7*1.9;x,z=328+math.cos(a)*r,-1138.6+math.sin(a)*r*.8;h=max(0,.75*(1-r/1.9));s=rng.uniform(.12,.26)
        with k.at(x,k.g(x,z)+h*rng.uniform(.4,1),z,rng.uniform(0,3),rng.uniform(-.5,.5),rng.uniform(-.5,.5)):k.box(-s,-s*.5,-s*.7,s,s*.6,s*.7,[BRK,OLD,M(CO,0xb98d75,.95)][i%3],f='fkrlt')
    k.solid([(326.6,-1139.8),(329.4,-1139.8),(329.4,-1137.4),(326.6,-1137.4)],k.g(328,-1138.6)-.2,.5)
def build(k):
    k.hide=[(334,-1148),(342,-1128),(341,-1122),(343,-1117),(342,-1110),(275,-1137),(287,-1100),(280,-1096)]
    k.clear=[[317,-1156,336,-1156,336,-1102,328,-1102],[268,-1156,287,-1156,289,-1122,256,-1120,256,-1125,268,-1127]]
    grey(k);orange(k);minty(k);tall(k);lane(k);station(k);square(k)
