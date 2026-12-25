"""East side of the highway around z -650 as Street View shows it (May 2024): the white office of four storeys with tall stripes of black glass between white piers and stepped pale blue roofs, a golden tank on its small tower; north of it
the low white workshops with saw-tooth roofs of pale blue sheets, a grey-green gate, a low wall, weeds. No name could be read, so none is shown."""
from parts import *
from hat import ground
CENTRE=(418,-668)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
WHI=P(0xf0efe8,.8);PIER=P(0xf7f6f0,.7);RF=M(CI,0x8fb7bd,.6,.15);RF2=M(CI,0x7ea4ad,.65,.15);GLS={**P_('win2',.12,.12,(70,74,84)),'na':1};CRW=P(0xe6e2d4,.9);GG=P(0x7f9a90,.7,metal=.2);DMP=P(0x9c9a92,.95);GLD=P(0xc99a2e,.4,metal=.6)
def line(A,B):
    A,B=np.array(A,float),np.array(B,float);t=B-A;return float(np.linalg.norm(t)),math.atan2(-t[1],t[0])
def hip(k,x0,x1,z0,z1,y,over,rise,m,cap=0):
    """sheet roof falling to all four sides, z0 = front"""
    a=[(x0-over,y,z0+over),(x1+over,y,z0+over),(x1+over,y,z1-over),(x0-over,y,z1-over)];q=min(x1-x0,z0-z1)/2-cap;b=[(x0+q,y+rise,z0-q),(x1-q,y+rise,z0-q),(x1-q,y+rise,z1+q),(x0+q,y+rise,z1+q)]
    for i in range(4):j=(i+1)%4;k.quad(a[i],a[j],b[j],b[i],m,two=True)
    k.quad(*b,m)
    for i in range(4):
        j=(i+1)%4;u,v=a[i],a[j];k.quad((u[0],y-.22,u[2]),(v[0],y-.22,v[2]),v,u,WHI,two=True)
def office(k):
    k.cur=('office',0);N,S=(414.6,-657.5),(409.6,-630.5);W,yaw=line(N,S);d=15;y=max(k.g(*N),k.g(*S),k.g(428,-650),k.g(424,-628))+.35;H=13.2
    with k.at(N[0],y,N[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'f'),(math.pi/2,W,0,d,'s'),(-math.pi/2,0,-d,d,'n'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,WHI)
                if kind in'fb':
                    for i in range(5):f.win(1.6+i*(w-4)/4.4,.7,1.9,.6,'win2',P(0x3a3f48,.6),2)
                    n=4;b=w/n
                    for i in range(n):   # tall dark stripes over three storeys
                        a=i*b+1.1;q=b-2.2;f.h.append((a,a+q,2.6,H-1.0));k.reveal(a,a+q,2.6,H-1.0,.35,PIER)
                        for r in range(3):k.quad((a,2.6+r*3.2,-.33),(a+q,2.6+r*3.2,-.33),(a+q,5.75+r*3.2,-.33),(a,5.75+r*3.2,-.33),GLS)
                        with k.level(1):
                            for r in range(1,10):k.box(a,2.6+r*.96,-.33,a+q,2.64+r*.96,-.28,P(0x202329,.5),f='ftb')
                            for r in range(1,4):k.box(a+q*r/4,2.6,-.33,a+q*r/4+.05,H-1.0,-.28,P(0x202329,.5),f='frl')
                    for i in range(n+1):x_=min(max(0,i*b-.45),w-.9);k.box(x_,-.6,0,x_+.9,H,.35,PIER,f='frl')
                else:
                    for q in range(4):f.win(2.0,q*3.2+.9,2.6,1.5,'win2',P(0x202329,.5),2);f.win(w-4.8,q*3.2+.9,2.6,1.5,'win2' if q%2 else 'win',P(0x202329,.5),2)
                f.done(-.7,H);k.box(-.05,-.7,-.02,w+.05,.45,.08,P(0xe3d9b2,.85),f='ft')
        hip(k,0,W,0,-d,H,1.1,1.9,RF,2.4)
        k.box(W*.22,H+.6,-d+3,W*.78,H+4.2,-3,WHI,f='fkrl')
        with k.at(W*.22,H+1.4,-3):f=[pane(k,1+i*2.7,2.8+i*2.7,.4,1.9,.02,'win2') for i in range(5)]
        hip(k,W*.22,W*.78,-3,-d+3,H+4.2,.9,1.6,RF2,1.6);k.box(W*.44,H+5.2,-d/2-1.6,W*.56,H+7.4,-d/2+1.6,WHI,f='fkrl')
        a=(W*.44-.5,H+7.4);b=(W*.56+.5,H+7.4);c=(W*.5,H+8.6)
        for s in((-d/2+2.1),(-d/2-2.1)):k.tri((a[0],a[1],s),(b[0],b[1],s),(c[0],c[1],s),WHI);k.tri((b[0],b[1],s),(a[0],a[1],s),(c[0],c[1],s),WHI)
        k.quad((a[0],a[1],-d/2+2.1),(c[0],c[1],-d/2+2.1),(c[0],c[1],-d/2-2.1),(a[0],a[1],-d/2-2.1),RF,two=True);k.quad((c[0],c[1],-d/2+2.1),(b[0],b[1],-d/2+2.1),(b[0],b[1],-d/2-2.1),(c[0],c[1],-d/2-2.1),RF,two=True)
        k.box(W*.56+1,H+5.6,-d/2-.9,W*.56+2.8,H+7.1,-d/2+.9,GLD,.05,f='fkrlt')
        # porch at the north end with its own small roof
        with k.at(-4.6,0,-3.0):
            put(k,4.6,5,3.0);f=Face(k,4.6,WHI);f.win(.6,.9,1.2,1.4);f.h.append((2.4,3.6,0,2.3));k.reveal(2.4,3.6,0,2.3,.3,WHI);k.quad((2.4,0,-.3),(3.6,0,-.3),(3.6,2.3,-.3),(2.4,2.3,-.3),P_('win2',.6,.2));f.done(-.6,3);shell(k,4.6,5,3,WHI,wins=False);hip(k,0,4.6,0,-5,3.0,.6,1.2,RF)
def sheds(k):
    """saw-tooth workshops, white, pale blue sheets"""
    k.cur=('sheds',0);N,S=(402.6,-713),(397.4,-683.4);W,yaw=line(N,S);d=44;y=max(k.g(*N),k.g(*S),k.g(440,-700))+.25;H=4.2;n=4;b=W/n;T=2.3
    with k.at(N[0],y,N[1],yaw):
        put(k,W,d,H)
        for yw,x,z,w,kind in((0,0,0,W,'f'),(math.pi/2,W,0,d,'s'),(-math.pi/2,0,-d,d,'n'),(math.pi,W,-d,W,'b')):
            with k.at(x,0,z,yw):
                f=Face(k,w,WHI)
                for i in range(int(w//4.2)):
                    if kind=='s' and i in(2,6):f.shop(i*4.2+.4,3.2,None,3.0,y=.02);continue
                    f.win(i*4.2+1.1,1.2,1.9,1.4,'win2' if i%2 else 'win',P(0x6e7378,.6),2,grille=i%3==0)
                f.done(-.6,H);k.box(-.02,-.6,-.02,w+.02,.7,.05,DMP,f='ft')
        for i in range(n):   # steep pane side to the north, sheets falling south
            a=i*b;e=a+b;k.quad((a,H,-d-.3),(a,H,.3),(a,H+T,.3),(a,H+T,-d-.3),P_('win2',.15,.3,(200,210,215)),sub=(0,0,1,1),two=True)
            m=8
            for j in range(m):z0,z1=.3-(d+.6)*j/m,.3-(d+.6)*(j+1)/m;k.quad((a-.2,H+T+.05,z0),(e+.1,H+.05,z0),(e+.1,H+.05,z1),(a-.2,H+T+.05,z1),mul(RF if (i+j)%3 else RF2,k.R(.9,1.06)),two=True)
            k.tri((a,H,.02),(e,H,.02),(a,H+T,.02),WHI);k.tri((e,H,-d),(a,H,-d),(a,H+T,-d),WHI)
    # two halls behind the office
    k.cur=('halls',0)
    for N,S,d,H in(((433.5,-655.5),(428.5,-628.5),27,5.4),):
        W,yaw=line(N,S);y=max(k.g(*N),k.g(*S),k.g(458,-646))+.2
        with k.at(N[0]+2.6,y,N[1],yaw):
            put(k,W,d,H)
            for yw,x,z,w in((0,0,0,W),(math.pi/2,W,0,d),(-math.pi/2,0,-d,d),(math.pi,W,-d,W)):
                with k.at(x,0,z,yw):f=Face(k,w,CRW);[f.win(i*5+1.4,1.6,2.4,1.3,'win2',P(0x6e7378,.6),2) for i in range(int(w//5))];f.done(-.6,H)
            for s in(0,1):
                x0,x1=(W/2,-.5) if s else (W/2,W+.5);k.quad((x0,H+3.2,.5),(x1,H-.1,.5),(x1,H-.1,-d-.5),(x0,H+3.2,-d-.5),RF2,two=True)
            for z,o in((0,1),(-d,-1)):q=[(0,H,z),(W,H,z),(W/2,H+3.1,z)];k.tri(*(q if o>0 else [q[1],q[0],q[2]]),CRW)
def wall(k):
    """low white wall along the highway with a grey-green gate and an open drain's edge before it"""
    A,B=(391.6,-716),(379.6,-622);L,yaw=line(A,B);n=int(L/3.4);l=L/n;A=np.array(A);t=(np.array(B,float)-A)/L
    for i in range(n):
        a=A+t*l*i;b=a+t*l;y=min(k.g(*a),k.g(*b));k.cur=('wall%d'%(i//10),0);gate=14<=i<=15
        with k.at(a[0],y,a[1],yaw):
            if gate:
                if i==14:
                    for x in(-.2,2*l-.2):k.box(x,-.5,-.4,x+.4,2.4,.05,WHI,f='fkrlt');k.solidbox(x,-.4,x+.4,.05,2.4)
                    for x in(.25,l+.05):
                        k.box(x,.1,-.2,x+l-.3,2.05,-.14,GG,f='fkrlt')
                        with k.level(1):[k.box(x+q*.42,.1,-.13,x+q*.42+.05,2.2,-.1,mul(GG,.8),f='frl') for q in range(int((l-.3)/.42))]
                    k.solid([(.2,-.12),(2*l-.2,-.12),(2*l-.2,-.24),(.2,-.24)],y-.3,2.3)
                continue
            k.box(0,-.6,-.18,l,1.35,0,mul(WHI,k.R(.85,1)),f='fkrl');k.box(0,1.35,-.22,l,1.45,.04,DMP,f='fkrltb');k.box(0,-.6,0,l,.3,.03,DMP,f='ft');k.solid([(0,0),(l,0),(l,-.18),(0,-.18)],y-.5,1.9)
            with k.level(1):
                for q in range(4):x=k.R(.1,l-.4);w=k.R(.1,.3);h=k.R(.2,.8);k.quad((x+w*.3,1.34-h,.012),(x+w*.6,1.34-h,.012),(x+w,1.34,.012),(x,1.34,.012),P(0x9a988f,.98))
                if k.R()<.5:leaves(k,k.R(.5,l-.5),.35,.5,k.R(.3,.55),'leafA',4)
    k.cur=('drive',0);g0=A+t*l*14.2;ground(k,[(g0[1]-.2,g0[0]+.2,409),(g0[1]+5.6,g0[0]-.4,408)],M(CO,0xa09a8e,.95),.05,2.2)
def build(k):
    k.hide=[(421,-681),(422,-689),(424,-698),(439,-704),(434,-647),(434,-631),(399,-670),(393,-651)]
    k.clear=[[395,-715,480,-701,478,-690,446,-672,394,-682],[392,-680,412,-680,412,-626,380,-626,379,-640],[404,-662,468,-652,460,-616,404,-624]]
    office(k);sheds(k);wall(k)
