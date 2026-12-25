from parts import *
CX,CZ=155.7,365.9
def build(k):
    k.hide=[];y=k.g(CX,CZ);Y=M(PL,0xdba814,.75);B=M(PL,0x242428,.8);k.cur=('obelisk',0)
    TILE=M(PL,0xe6e4dc,.28);CEM=M(CO,0x4d4a45,.95);GRN=M(PL,0x6b6e70,.25);PINK=M(PL,0xc79a86,.85);CREAM=M(PL,0xe8dcb8,.7);RAIL=M(PL,0x17181b,.45,.5)
    ring=lambda r,n:[(CX+math.sin(a)*r,CZ+math.cos(a)*r) for a in np.linspace(0,6.2832,n,endpoint=False)]
    kerb(k,ring(9.9,60),Y,B,.32,.3,1.0)
    with k.at(CX,y,CZ):
        # dry pool: a low pink ring, water-stained floor, a raised round bed of brick and cement in the middle
        k.lathe([(9.55,.18),(5.6,.2)],M(GS,0x8b8650,.95),40)if 0 else None
        k.lathe([(5.5,.0),(5.5,.62),(5.42,.66),(5.12,.66),(5.05,.62),(5.05,.12)],PINK,40);k.lathe([(5.05,.12),(0,.12)],M(CO,0x9a8d80,.9),40)
        for i in range(20):
            a=i/20*6.2832
            with k.at(math.sin(a)*5.5,0,math.cos(a)*5.5,a):k.box(-.12,0,-.02,.12,.62,.05,M(PL,0xb5866f,.85),.01,f='fkrlt')
        k.lathe([(3.05,.1),(3.05,.75)],M(BB,0xa2614a,.9),36);k.lathe([(3.05,.75),(3.16,.77),(3.16,.92),(3.1,.95),(2.6,.95)],M(CO,0xb4aea2,.9),36);k.lathe([(2.6,.95),(0,.98)],M(CO,0x8f8a7f,.95),36)
        # railing with golden tops
        n=16;pr=None
        for i in range(n+1):
            a=i/n*6.2832;p=(math.sin(a)*2.85,.95,math.cos(a)*2.85)
            if i<n:
                with k.at(*p):k.lathe([(.035,0),(.035,.92),(.05,.94),(.05,.98),(.03,1.0)],RAIL,6);k.lathe([(.042,.3),(.042,.36)],GOLD,6);k.lathe([(.042,.66),(.042,.72)],GOLD,6);k.lathe([(.02,1.0),(.045,1.05),(.03,1.12),(.0,1.2)],GOLD,6)
            if pr:
                for h in(.2,.85):k.tube([(pr[0],.95+h,pr[2]),(p[0],.95+h,p[2])],.022,RAIL,5,False)
                with k.level(1):
                    for q in range(1,6):
                        t=q/6;x,z=pr[0]+(p[0]-pr[0])*t,pr[2]+(p[2]-pr[2])*t;k.tube([(x,1.0,z),(x,1.95,z)],.011,RAIL,4,False);k.lathe([(.0,2.06),(.02,2.0),(.012,1.95)][::-1],GOLD,5,x,z)
            pr=p
        # the pillar: grey stone foot, ledge, tapering shaft of white tiles, round cream disc
        k.box(-.95,.95,-.95,.95,1.2,.95,M(CO,0x9d978b,.9),.03);k.box(-.8,1.2,-.8,.8,2.45,.8,GRN,.02)
        for yaw in(0,1.5708,3.1416,-1.5708):
            with k.at(0,0,0,yaw):
                k.box(-.5,1.45,.8,.5,2.2,.83,M(PL,0x1d1f22,.2),.01);k.box(-.53,1.42,.79,.53,2.23,.815,GOLD if yaw==0 else M(PL,0xb8b6ae,.3),.005)
                with k.level(1):
                    for i in range(6):k.box(-.4,2.06-i*.1,.83,.4-.12*(i%3),2.09-i*.1,.833,M(PL,0xc9b06a,.4,.6),f='f')
        k.box(-1.02,2.45,-1.02,1.02,2.62,1.02,M(PL,0xdcd9d0,.4),.03);y0,y1,w0,w1=2.62,8.1,.70,.40;k.rng=np.random.default_rng(3)
        for yaw in(0,1.5708,3.1416,-1.5708):
            with k.at(0,0,0,yaw):
                W=lambda t:w0+(w1-w0)*(t-y0)/(y1-y0);k.quad((-W(y0),y0,W(y0)-.012),(W(y0),y0,W(y0)-.012),(W(y1),y1,W(y1)-.012),(-W(y1),y1,W(y1)-.012),M(CO,0x77736a,.95))
                rows=18;h=(y1-y0)/rows
                for j in range(rows):
                    a,b=y0+j*h+.006,y0+(j+1)*h-.006
                    for i in range(4):
                        if (yaw==0 and (j,i) in((11,3),(12,3),(7,0))) or k.R()<.018:continue
                        u0,u1=-1+i*.5,-1+(i+1)*.5;g=.006;c=mul(TILE,k.R(.93,1.02));k.quad((u0*W(a)+g,a,W(a)),(u1*W(a)-g,a,W(a)),(u1*W(b)-g,b,W(b)),(u0*W(b)+g,b,W(b)),c)
        k.box(-.46,8.1,-.46,.46,8.24,.46,M(PL,0xd8d5cb,.5),.03)
        with k.at(0,8.24,0):   # the disc stands upright like a coin
            k.box(-.16,0,-.12,.16,.12,.12,CREAM,.02)
            with k.at(0,.62,0,0,math.pi/2):k.lathe([(0,-.15),(.5,-.15),(.54,-.11),(.54,.11),(.5,.15),(0,.15)],CREAM,28);k.lathe([(.38,.15),(.42,.17),(.46,.15)],mul(CREAM,.85),28)
        k.solid([(math.sin(a)*5.5,math.cos(a)*5.5) for a in np.linspace(0,6.2832,12,endpoint=False)],y-.3,1.0);k.solid([(math.sin(a)*3.1,math.cos(a)*3.1) for a in np.linspace(0,6.2832,10,endpoint=False)],y,3)
    # plants on the grass ring and old bunting
    k.cur=('green',1)
    for i in range(14):
        a=i/14*6.2832+.2;r=k.R(6.7,8.4);x,z=CX+math.sin(a)*r,CZ+math.cos(a)*r;leaves(k,x,k.g(x,z)+.38,z,.48,'g_bougain' if i%3==0 else 'leafA',5)
    for i in range(26):
        a=k.R(0,6.28);r=k.R(6,9);x,z=CX+math.sin(a)*r,CZ+math.cos(a)*r;leaves(k,x,k.g(x,z)+.14,z,.24,'g_grass',2)
